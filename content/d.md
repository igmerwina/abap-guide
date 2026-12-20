@@ fi | Finance dan GL | Konsep akuntansi untuk developer | 18 | Konsep
Sebelum menulis kode posting, kamu harus paham apa yang diposting. Tenang, yang dibutuhkan hanya sedikit.

## Aturan tunggal: debit = kredit

Setiap transaksi dicatat minimal di dua akun, dan totalnya harus sama.

Contoh: perusahaan mencairkan pinjaman Rp10.000.000 ke nasabah lewat bank, dengan biaya admin Rp100.000 dipotong di depan.

| Akun | Debit | Kredit |
|---|---|---|
| Piutang pinjaman | 10.000.000 | |
| Bank | | 9.900.000 |
| Pendapatan admin | | 100.000 |

| Jenis akun | Bertambah di | Contoh |
|---|---|---|
| Aset | Debit | Kas, bank, piutang |
| Beban | Debit | Gaji, sewa |
| Kewajiban | Kredit | Hutang |
| Modal | Kredit | Modal disetor |
| Pendapatan | Kredit | Bunga, admin |

## Struktur organisasi di SAP

| Istilah | Field | Arti |
|---|---|---|
| Company code | `BUKRS` | Badan hukum yang punya laporan keuangan |
| Chart of accounts | `KTOPL` | Daftar akun |
| GL account | `HKONT` / `RACCT` | Satu akun, 10 digit |
| Fiscal year / period | `GJAHR` / `MONAT` | Tahun dan bulan buku |
| Ledger | `RLDNR` | Buku. `0L` = leading ledger |
| Cost center | `KOSTL` | Unit penanggung biaya |
| Profit center | `PRCTR` | Unit penghasil laba |
| Document type | `BLART` | SA = jurnal GL, KR = invoice vendor, DR = invoice customer |
| Posting key | `BSCHL` | 40 = debit GL, 50 = kredit GL |

## Anatomi dokumen

- **Header** (`BKPF`): nomor, company code, tanggal dokumen, tanggal posting, tipe, reference, mata uang.
- **Item** (`ACDOCA`, juga `BSEG`): akun, nilai, cost center, teks.

Key dokumen: **company code + nomor dokumen + fiscal year**. Nomor saja tidak unik. Ini penting saat kamu menyimpan referensi di sistem Java.

Tiga tanggal yang sering tertukar:

| Field | Arti |
|---|---|
| `BLDAT` document date | Tanggal di bukti transaksi |
| `BUDAT` posting date | Menentukan periode laporan |
| `CPUDT` entry date | Kapan diinput ke sistem |

## ACDOCA

Universal Journal menyimpan satu baris per item per ledger, lengkap dengan dimensi CO.

```abap
SELECT FROM I_JournalEntryItem
  FIELDS GLAccount,
         CompanyCodeCurrency,
         SUM( AmountInCompanyCodeCurrency ) AS Saldo
  WHERE CompanyCode = '1000'
    AND Ledger      = '0L'
    AND FiscalYear  = '2026'
  GROUP BY GLAccount, CompanyCodeCurrency
  INTO TABLE @DATA(lt_saldo).
```

::warn
Selalu filter `Ledger`. Tanpa itu, kalau perusahaan punya lebih dari satu ledger, nilainya terhitung berkali-kali. Debit tersimpan positif, kredit negatif.
::end

## Akun rekonsiliasi dan sub-ledger

Hutang dan piutang dicatat per vendor/customer di **sub-ledger**, otomatis masuk ke **reconciliation account** di GL. Kamu **tidak bisa** posting langsung ke akun rekonsiliasi lewat baris GL. Pakai baris vendor atau customer.

## Periode

Periode dibuka dan ditutup di `OB52`. Posting ke periode tertutup ditolak dengan F5 201. Interface harus siap dengan kondisi ini di awal bulan.

## T-code harian

| T-code | Fungsi |
|---|---|
| `FB50` | Input jurnal GL |
| `FB03` | Lihat dokumen |
| `FB08` | Reversal |
| `FS00` | Master GL account |
| `FAGLB03` / `FAGLL03` | Saldo dan detail akun |
| `OB52` | Buka/tutup periode |

::lat Buat jurnalnya
Nasabah membayar angsuran Rp1.200.000: pokok Rp1.000.000, bunga Rp200.000, masuk ke bank. Tulis debit dan kreditnya, lalu coba di simulator pada bab berikutnya.
::jawab
Debit Bank 1.200.000. Kredit Piutang pinjaman 1.000.000. Kredit Pendapatan bunga 200.000. Total debit = total kredit = 1.200.000.
::end

::quiz Apa key unik dokumen akuntansi?
- Nomor dokumen
- Nomor dokumen + tanggal
+ Company code + nomor dokumen + fiscal year
> Nomor yang sama bisa muncul lagi di tahun atau company code lain.
::end

::quiz Posting date dan document date: mana yang menentukan periode laporan?
+ Posting date (BUDAT)
- Document date (BLDAT)
- Entry date (CPUDT)
> Document date hanya tanggal di bukti transaksi.
::end

@@ glbapi | Finance dan GL | GL posting dengan BAPI | 20 | Klasik
`BAPI_ACC_DOCUMENT_POST` adalah BAPI posting paling umum di proyek SAP. Dengan satu fungsi kamu bisa posting GL, hutang, piutang, dan pajak.

## Coba dulu logikanya

Simulator ini meniru pengecekan dasar SAP. Ubah angkanya, buat tidak balance, lalu kosongkan cost center di akun beban.

{{SIM_GL}}

## Struktur parameter

| Parameter | Isi |
|---|---|
| `DOCUMENTHEADER` | Header: company code, tanggal, tipe |
| `ACCOUNTGL` | Baris GL |
| `ACCOUNTPAYABLE` | Baris vendor |
| `ACCOUNTRECEIVABLE` | Baris customer |
| `ACCOUNTTAX` | Baris pajak |
| `CURRENCYAMOUNT` | **Nilai** untuk semua baris |
| `EXTENSION2` | Field tambahan, diproses BAdI `ACC_DOCUMENT` |
| `RETURN` | Pesan |

Kuncinya: akun dan nilai ada di **tabel berbeda**, dihubungkan oleh `ITEMNO_ACC`.

## Kode lengkap

```abap
TYPES tt_gl  TYPE STANDARD TABLE OF bapiacgl09 WITH EMPTY KEY.
TYPES tt_cur TYPE STANDARD TABLE OF bapiaccr09 WITH EMPTY KEY.
TYPES tt_ret TYPE STANDARD TABLE OF bapiret2   WITH EMPTY KEY.

DATA lv_obj_key TYPE bapiache09-obj_key.
DATA lt_return  TYPE tt_ret.

DATA(ls_header) = VALUE bapiache09(
  bus_act    = 'RFBU'
  username   = sy-uname
  comp_code  = '1000'
  doc_date   = sy-datum
  pstng_date = sy-datum
  doc_type   = 'SA'
  ref_doc_no = 'LOAN-000123'
  header_txt = 'Pencairan pinjaman' ).

DATA(lt_gl) = VALUE tt_gl(
  ( itemno_acc = '1' gl_account = |{ '113100' ALPHA = IN WIDTH = 10 }|
    item_text = 'Piutang pinjaman' )
  ( itemno_acc = '2' gl_account = |{ '111200' ALPHA = IN WIDTH = 10 }|
    item_text = 'Bank' )
  ( itemno_acc = '3' gl_account = |{ '410500' ALPHA = IN WIDTH = 10 }|
    item_text = 'Pendapatan admin' profit_ctr = '0000001000' ) ).

" Debit positif, kredit negatif
DATA(lt_amount) = VALUE tt_cur(
  ( itemno_acc = '1' currency = 'IDR' amt_doccur = '10000000' )
  ( itemno_acc = '2' currency = 'IDR' amt_doccur = '-9900000' )
  ( itemno_acc = '3' currency = 'IDR' amt_doccur = '-100000' ) ).

" 1. Simulasi dulu
CALL FUNCTION 'BAPI_ACC_DOCUMENT_CHECK'
  EXPORTING documentheader = ls_header
  TABLES    accountgl      = lt_gl
            currencyamount = lt_amount
            return         = lt_return.

IF NOT line_exists( lt_return[ type = 'E' ] )
   AND NOT line_exists( lt_return[ type = 'A' ] ).

  " 2. Posting
  CLEAR lt_return.
  CALL FUNCTION 'BAPI_ACC_DOCUMENT_POST'
    EXPORTING documentheader = ls_header
    IMPORTING obj_key        = lv_obj_key
    TABLES    accountgl      = lt_gl
              currencyamount = lt_amount
              return         = lt_return.
ENDIF.

IF line_exists( lt_return[ type = 'E' ] ) OR line_exists( lt_return[ type = 'A' ] ).
  CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
ELSE.
  CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
  " 3. OBJ_KEY = nomor dokumen (10) + company code (4) + tahun (4)
  DATA(lv_belnr) = lv_obj_key(10).
  DATA(lv_bukrs) = lv_obj_key+10(4).
  DATA(lv_gjahr) = lv_obj_key+14(4).
ENDIF.
```

Nomor akun di atas hanya contoh. Pakai akun dari chart of accounts perusahaanmu.

::warn
**Rupiah di BAPI.** `AMT_DOCCUR` memakai format eksternal, jadi isi nilai asli: 10000000 untuk sepuluh juta. Jangan isi dengan nilai mentah dari kolom `CURR` (yang tersimpan 100000.00). Kalau sumbernya kolom CURR, konversi dulu dengan `BAPI_CURRENCY_CONV_TO_EXTERNAL`. Salah di sini membuat semua jurnal meleset 100 kali.
::end

## Error yang pasti kamu temui

| Pesan | Arti | Solusi |
|---|---|---|
| `RW 609` | Error in document (judul umum) | Baca pesan berikutnya |
| `F5 702` | Saldo tidak nol | Cek tanda minus dan pembulatan |
| `F5 201` | Periode belum dibuka | `OB52` atau ubah tanggal posting |
| `KI 235` | Akun butuh objek CO | Isi cost center / internal order |
| `RW 605` | Dokumen berhasil diposting | Jangan lupa commit |

## Posting dengan vendor

Ganti satu baris GL dengan baris `ACCOUNTPAYABLE`:

```abap
DATA lt_ap TYPE STANDARD TABLE OF bapiacap09 WITH EMPTY KEY.
lt_ap = VALUE #( ( itemno_acc = '2'
                   vendor_no  = |{ '100045' ALPHA = IN WIDTH = 10 }|
                   pmnttrms   = '0001'
                   bline_date = sy-datum ) ).
```

`ITEMNO_ACC` tetap harus unik di semua tabel item.

::lat Posting di DEV
Di sistem DEV, buka `SE37` → `BAPI_ACC_DOCUMENT_CHECK`, isi header dan dua baris GL, jalankan. Lihat tabel RETURN.
::jawab
Kalau benar, RETURN berisi `RW 614` tipe S ("Document check - no errors"). Untuk mencoba POST dan COMMIT lewat SE37, pakai menu **Function Module → Execute → Test Sequences** dan masukkan `BAPI_ACC_DOCUMENT_POST` lalu `BAPI_TRANSACTION_COMMIT`. Kalau dijalankan terpisah, commit-nya tidak berlaku untuk posting itu.
::end

::quiz Apa yang menghubungkan baris akun dan nilainya di BAPI ini?
- Urutan baris
- GL account
+ ITEMNO_ACC
> ACCOUNTGL dan CURRENCYAMOUNT dipasangkan lewat nomor item.
::end

::quiz Kredit Rp500.000 ditulis bagaimana di AMT_DOCCUR?
- 500000 dengan indikator H
+ -500000
- -5000.00
> Tanda minus berarti kredit. Nilainya format eksternal, tanpa digeser.
::end

@@ glrap | Finance dan GL | GL posting modern dengan I_JournalEntryTP | 18 | Modern
Pengganti clean core untuk BAPI posting adalah business object RAP **`I_JournalEntryTP`**. Dipanggil dengan EML, cocok untuk kode ABAP Cloud.

```abap
DATA lt_post TYPE TABLE FOR ACTION IMPORT i_journalentrytp~post.

TRY.
    DATA(lv_cid) = to_upper( cl_uuid_factory=>create_system_uuid( )->create_uuid_x16( ) ).
  CATCH cx_uuid_error.
    RETURN.
ENDTRY.

DATA(lv_today) = cl_abap_context_info=>get_system_date( ).

lt_post = VALUE #( (
  %cid   = lv_cid
  %param = VALUE #(
    companycode                = '1000'
    documentreferenceid        = 'LOAN-000123'
    createdbyuser              = sy-uname
    businesstransactiontype    = 'RFBU'
    accountingdocumenttype     = 'SA'
    documentdate               = lv_today
    postingdate                = lv_today
    accountingdocumentheadertext = 'Pencairan pinjaman'
    _glitems = VALUE #(
      ( glaccountlineitem = '001' glaccount = '0000113100'
        _currencyamount = VALUE #( ( currencyrole = '00' currency = 'IDR'
                                     journalentryitemamount = '10000000' ) ) )
      ( glaccountlineitem = '002' glaccount = '0000111200'
        _currencyamount = VALUE #( ( currencyrole = '00' currency = 'IDR'
                                     journalentryitemamount = '-9900000' ) ) )
      ( glaccountlineitem = '003' glaccount = '0000410500'
        _currencyamount = VALUE #( ( currencyrole = '00' currency = 'IDR'
                                     journalentryitemamount = '-100000' ) ) ) ) ) ) ).

MODIFY ENTITIES OF i_journalentrytp
  ENTITY journalentry
  EXECUTE post FROM lt_post
  MAPPED   DATA(ls_mapped)
  FAILED   DATA(ls_failed)
  REPORTED DATA(ls_reported).

IF ls_failed IS NOT INITIAL.
  LOOP AT ls_reported-journalentry INTO DATA(ls_rep).
    out->write( ls_rep-%msg->if_message~get_text( ) ).
  ENDLOOP.
  ROLLBACK ENTITIES.
  RETURN.
ENDIF.

COMMIT ENTITIES BEGIN
  RESPONSE OF i_journalentrytp
  FAILED   DATA(ls_commit_failed)
  REPORTED DATA(ls_commit_reported).
COMMIT ENTITIES END.

IF ls_commit_failed IS INITIAL.
  " nomor dokumen tersedia di response commit
  LOOP AT ls_commit_reported-journalentry INTO DATA(ls_ok).
    out->write( |{ ls_ok-companycode } { ls_ok-accountingdocument } { ls_ok-fiscalyear }| ).
  ENDLOOP.
ENDIF.
```

::warn
Kode ini disusun dari pola di dokumentasi dan blog, bukan hasil run di sistemmu. Nama field pada `%param` bisa berbeda antar rilis. Di ADT, taruh kursor di dalam `%param = VALUE #( )` lalu `Ctrl+Space`, atau buka dokumentasi behavior `I_JournalEntryTP` untuk daftar pastinya. Cek juga nilai Rupiah di `FB03` pada posting pertama.
::end

## Aturan mainnya

- Aksi `Post` hanya menyiapkan dokumen di buffer. Penulisan terjadi saat COMMIT ENTITIES.
- Di dalam BO RAP milikmu sendiri, **jangan** panggil COMMIT ENTITIES. Panggil `Post` dari determination on save (fase finalize), lalu ambil nomor final dengan `CONVERT KEY` di fase save.
- Debit positif, kredit negatif, sama dengan BAPI.
- Baris vendor lewat `_apitems`, customer lewat `_aritems`. Pajak punya node sendiri.

Contoh lengkap membungkusnya dalam RAP sendiri ada di [blog SAP ini](https://community.sap.com/t5/enterprise-resource-planning-blogs-by-sap/how-to-use-i-journalentrytp-in-custom-rap-bo/ba-p/13581164), dan contoh migrasi dari BAPI di [Software Heroes](https://software-heroes.com/en/blog/abap-cloud-migration-example).

## Pilih yang mana

| Situasi | Pilihan |
|---|---|
| S/4HANA 2022 ke atas, kode baru | `I_JournalEntryTP` |
| ECC atau S/4 rilis lama | `BAPI_ACC_DOCUMENT_POST` |
| Dari sistem luar, sinkron atau massal | SOAP API **Journal Entry - Post** |
| Field yang dibutuhkan belum didukung BO | BAPI dalam wrapper |

::java
Dari Spring Boot kamu punya tiga jalan: (1) SOAP API Journal Entry lewat middleware, (2) OData Web API buatanmu di atas RAP yang memanggil `I_JournalEntryTP`, (3) RFC lewat SAP JCo ke BAPI. Pilihan 2 paling fleksibel untuk validasi bisnis dan idempotency.
::end

## Reversal

BO yang sama punya aksi `Reverse` dengan key dokumen, alasan (`reversalreason`), dan tanggal posting. Jurnal yang sudah diposting **tidak dihapus atau diedit nilainya**, tapi dibalik dengan dokumen baru.

::lat Wrapper yang bisa ditukar
Rancang interface supaya aplikasi bisa pindah dari BAPI ke `I_JournalEntryTP` tanpa mengubah pemanggil.
::jawab
Interface `ZIF_JOURNAL_POSTER` dengan method `post( is_journal ) → rs_key RAISING zcx_journal_error`, memakai tipe **milikmu sendiri** (bukan `bapiache09`). Dua implementasi: `ZCL_JOURNAL_POSTER_BAPI` dan `ZCL_JOURNAL_POSTER_RAP`. Factory memilih berdasarkan konfigurasi. Commit tetap tanggung jawab pemanggil dan itu ditulis jelas di dokumentasi interface.
::end

::quiz Kapan dokumen benar-benar ditulis saat memakai I_JournalEntryTP?
- Saat EXECUTE post
+ Saat COMMIT ENTITIES
- Saat CREATE
> EXECUTE post baru menaruhnya di transactional buffer.
::end

@@ glrobust | Finance dan GL | Posting yang aman: idempotency, reversal, rekonsiliasi | 16 | Keduanya
Posting sekali itu mudah. Yang sulit: posting 50.000 jurnal per malam dari sistem luar, tanpa dobel dan tanpa hilang.

## Idempotency

Pengirim pasti pernah mengirim ulang karena timeout. SAP **tidak** menolak jurnal dobel secara otomatis. Siapkan tabel log:

```abap
define table zfi_post_log {
  key client      : abap.clnt not null;
  key source_sys  : abap.char(10) not null;
  key external_id : abap.char(40) not null;
  status          : abap.char(1);      // N baru, S sukses, E error
  company_code    : bukrs;
  belnr           : belnr_d;
  gjahr           : gjahr;
  message         : abap.char(220);
  changed_at      : abp_lastchange_tstmpl;
}
```

Alurnya:

1. Kunci `external_id` dengan lock object.
2. Baca log. Kalau status S, **kembalikan nomor dokumen lama**, jangan posting lagi.
3. Posting.
4. Tulis log S beserta nomor dokumen.
5. COMMIT sekali untuk posting dan log.

Karena posting dan log berada di satu LUW, keduanya berhasil atau gagal bersama.

::java
Sama dengan tabel `idempotency_key` di payment service. `REF_DOC_NO` / reference di header baik untuk pencarian manusia, tapi jangan jadi satu-satunya pengaman.
::end

## Satu error jangan menggagalkan semua

```abap
LOOP AT lt_journal INTO DATA(ls_journal).
  TRY.
      DATA(ls_key) = lo_poster->post( ls_journal ).
      lo_log->success( iv_id = ls_journal-external_id is_key = ls_key ).
      CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
    CATCH zcx_journal_error INTO DATA(lx).
      CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
      lo_log->error( iv_id = ls_journal-external_id iv_text = lx->get_text( ) ).
      COMMIT WORK.
  ENDTRY.
ENDLOOP.
```

Perhatikan urutan di CATCH: rollback dulu, baru tulis log error, lalu commit. Kalau dibalik, log error ikut hilang.

## Reversal

- Layar: `FB08` satu dokumen, `F.80` massal.
- BAPI: `BAPI_ACC_DOCUMENT_REV_POST` untuk dokumen yang dibuat lewat BAPI.
- RAP: aksi `Reverse`.
- Isi alasan reversal. Konfigurasinya menentukan apakah boleh tanggal lain dan apakah memakai *negative posting*.
- Dokumen dari modul lain (MM, SD) dibatalkan di modul asalnya, bukan di FI.

## Rekonsiliasi harian

| Cek | Bandingkan |
|---|---|
| Jumlah | Baris di file/pesan vs log S + E |
| Nilai | Total debit sumber vs total debit ACDOCA |
| Gantung | Status N lebih dari 1 jam |

```abap
SELECT FROM zfi_post_log AS l
  INNER JOIN I_JournalEntryItem AS j
    ON  j~CompanyCode        = l~company_code
    AND j~AccountingDocument = l~belnr
    AND j~FiscalYear         = l~gjahr
  FIELDS l~source_sys, j~CompanyCodeCurrency,
         SUM( j~AmountInCompanyCodeCurrency ) AS total_debit
  WHERE l~status = 'S' AND j~Ledger = '0L' AND j~DebitCreditCode = 'S'
  GROUP BY l~source_sys, j~CompanyCodeCurrency
  INTO TABLE @DATA(lt_recon).
```

`DebitCreditCode`: `S` = Soll (debit), `H` = Haben (kredit). Singkatan bahasa Jerman.

## Volume besar

- Satu dokumen FI punya batas 999 baris di BSEG. Kalau lebih, pecah dokumen atau aktifkan *summarization*.
- Gabungkan transaksi kecil jadi jurnal ringkasan per hari per akun. Detail tetap di sistem sumber.
- Paralelkan per company code, dan waspadai lock di number range.

::lat Kasus nyata
Spring Boot memanggil API posting, timeout 30 detik, lalu retry. Ternyata yang pertama sukses. Apa yang dilihat pengirim dengan desain di atas?
::jawab
Retry membawa `external_id` yang sama. SAP menemukan log status S dan mengembalikan nomor dokumen yang sama dengan HTTP 200. Tidak ada jurnal dobel. Kalau posting pertama masih berjalan, lock menolak dan pengirim mendapat 409/423 untuk dicoba lagi.
::end

::quiz Di blok CATCH, urutan yang benar?
- Tulis log error → rollback → commit
+ Rollback → tulis log error → commit
- Commit → rollback
> Rollback setelah menulis log akan menghapus log itu juga.
::end

::quiz Jurnal salah nilai dan sudah diposting. Cara memperbaiki?
- UPDATE BSEG
- Hapus dokumen
+ Reversal, lalu posting yang benar
> Dokumen akuntansi tidak boleh dihapus demi jejak audit.
::end
