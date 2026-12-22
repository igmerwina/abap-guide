@@ ricefw | RICEFW | RICEFW: enam jenis pekerjaan developer ABAP | 12 | Konsep
Di proyek SAP, hampir semua pekerjaan ABAP dikelompokkan jadi enam jenis. Singkatannya **RICEFW**. Kalau kamu paham enam ini, kamu paham isi backlog developer SAP.

| Huruf | Nama | Arti sederhana | Contoh | Padanan di dunia Java |
|---|---|---|---|---|
| **R** | [Report](#rice-r) | Menampilkan data | Daftar pinjaman jatuh tempo | Halaman list dan export Excel |
| **I** | [Interface](#rice-i) | Tukar data dengan sistem lain | Jurnal dari aplikasi Java ke SAP | REST client, Kafka consumer, batch file |
| **C** | [Conversion](#rice-c) | Memindahkan data lama ke SAP, umumnya sekali saat go-live | Saldo awal dari sistem lama | Script migrasi data |
| **E** | [Enhancement](#rice-e) | Menambah perilaku ke proses standar SAP | Validasi tambahan saat posting | Plugin, hook, interceptor |
| **F** | [Form](#rice-f) | Dokumen cetak atau PDF | Surat tagihan, slip, faktur | Template JasperReports atau Thymeleaf ke PDF |
| **W** | [Workflow](#rice-w) | Alur persetujuan | Approval pencairan bertingkat | Camunda, Flowable |

Sebagian perusahaan menyebutnya **WRICEF** (hurufnya sama, urutannya beda). Ada juga yang hanya memakai RICEF dan memasukkan workflow ke E.

{{D:ricefw}}

## Bagaimana satu objek dikerjakan

1. **Fit-gap**. Konsultan fungsional membandingkan kebutuhan bisnis dengan fitur standar. Yang tidak tercakup disebut *gap*.
2. **Pendaftaran**. Tiap gap yang butuh kode diberi ID, misalnya `FI-R-001` (modul FI, jenis Report, nomor 1). Format ID mengikuti aturan proyek.
3. **FS (Functional Spec)**. Ditulis konsultan fungsional: apa yang diminta, contoh data, aturan bisnis.
4. **TS (Technical Spec)**. Ditulis developer: objek apa dibuat, tabel apa dibaca, cara penanganan error.
5. **Build** di DEV, lalu **unit test** oleh developer.
6. **Transport** ke QAS, **SIT** (tes antar sistem), lalu **UAT** oleh user.
7. **Go-live**, lalu masa **hypercare** (dukungan intensif).

## Menilai tingkat kesulitan

Proyek biasanya memberi label S, M, L (simple, medium, complex) untuk estimasi.

| Tanda | Cenderung simple | Cenderung complex |
|---|---|---|
| Data | Satu atau dua tabel | Banyak tabel, volume besar |
| Aturan | Tampilkan apa adanya | Banyak hitungan dan pengecualian |
| Perubahan data | Hanya baca | Posting atau update |
| Sistem luar | Tidak ada | Beberapa sistem, real-time |

## Isi Technical Spec yang cukup

- Tujuan dalam dua kalimat, dan ID objek.
- Daftar objek yang dibuat: class, CDS, tabel, T-code, role otorisasi.
- Sumber data dan kunci join.
- Alur proses, termasuk apa yang terjadi saat gagal.
- Otorisasi, log, dan cara support memperbaiki data.
- Skenario test: data normal, data kosong, data salah, data banyak.

::java
RICEFW mirip pembagian tiket di Jira: feature UI, integrasi, script migrasi, customisasi, template dokumen, dan proses bisnis. Bedanya, di SAP hampir selalu ada **standar** yang harus dicek dulu sebelum membuat apa pun.
::end

::warn
Jangan langsung coding saat menerima FS. Cek dulu: apakah report standar, konfigurasi, atau aplikasi Fiori yang sudah ada bisa memenuhi? Objek custom harus dirawat di setiap upgrade.
::end

::lat Klasifikasikan
Golongkan: (1) upload saldo nasabah lama saat go-live, (2) PDF surat peringatan, (3) kirim status pencairan ke aplikasi mobile, (4) tolak posting kalau cost center kosong, (5) approval kepala cabang, (6) rekap pencairan harian.
::jawab
(1) C. (2) F. (3) I. (4) E, atau cukup konfigurasi validasi kalau bisa. (5) W. (6) R.
::end

::lat Tulis TS mini
Ambil kebutuhan "rekap angsuran jatuh tempo per cabang". Tulis TS singkat memakai daftar di atas.
::jawab
Contoh: ID `LN-R-001`. Objek: CDS `ZI_DueInstallment`, class `ZCL_DUE_REPORT`, report `ZLN_DUE_REPORT`, T-code `ZLNDUE`. Sumber: `ZLOAN_HDR` join `ZLOAN_ITM` lewat `LOAN_ID`. Filter: tanggal jatuh tempo dan cabang. Otorisasi per cabang. Data kosong menampilkan pesan, bukan dump. Test: cabang tanpa data, 100 ribu baris, user tanpa otorisasi.
::end

::quiz Saldo hutang dari sistem lama dipindahkan sekali saat go-live. Itu objek jenis apa?
- Interface
+ Conversion
- Report
> Interface berjalan terus-menerus selama operasional. Conversion dipakai untuk memindahkan data ke sistem baru.
::end

::quiz Siapa yang umumnya menulis Functional Spec?
+ Konsultan fungsional
- Tim Basis
- Developer ABAP
> Developer menerjemahkan FS menjadi Technical Spec.
::end

@@ rice-r | RICEFW | R: Report dan ALV | 20 | Keduanya
Report adalah program yang **membaca data lalu menampilkannya**. Ini pekerjaan pertama yang biasanya diberikan ke developer ABAP baru.

## Jenis report

| Jenis | Ciri | Kapan dipakai |
|---|---|---|
| Classical (`WRITE`) | Teks baris demi baris | Kode lama, log sederhana |
| Interactive | Klik baris membuka detail | Kode lama dengan `AT LINE-SELECTION` |
| **ALV** | Tabel dengan sort, filter, subtotal, export | Standar di SAP GUI |
| **ALV with IDA** | ALV yang mengambil data dari database sesuai yang tampil di layar | Data sangat banyak |
| **Fiori Elements List Report** | Web, dari CDS dan annotation | Pengembangan modern |
| Analytical (CDS analytical query) | Angka teragregasi, drill-down | Dashboard keuangan |

{{D:report}}

## Bagian sebuah report klasik

```abap
REPORT zln_due_report.

TABLES sflight.

SELECT-OPTIONS s_carr FOR sflight-carrid.
PARAMETERS p_date TYPE d DEFAULT sy-datum.

INITIALIZATION.
  " isi nilai awal layar pilihan

AT SELECTION-SCREEN.
  IF p_date IS INITIAL.
    MESSAGE 'Tanggal wajib diisi' TYPE 'E'.
  ENDIF.

START-OF-SELECTION.
  SELECT carrid, connid, fldate, price, currency, seatsocc
    FROM sflight
    WHERE carrid IN @s_carr
      AND fldate <= @p_date
    ORDER BY carrid, connid, fldate
    INTO TABLE @DATA(lt_flight).

  IF lt_flight IS INITIAL.
    MESSAGE 'Data tidak ditemukan' TYPE 'S' DISPLAY LIKE 'W'.
    RETURN.
  ENDIF.
```

Nama-nama di huruf besar (`INITIALIZATION`, `AT SELECTION-SCREEN`, `START-OF-SELECTION`) disebut **event**. SAP memanggilnya sendiri dalam urutan tetap, mirip lifecycle hook.

`SELECT-OPTIONS` menghasilkan tabel *range*: user bisa mengisi banyak nilai, rentang, dan pengecualian. Di query cukup ditulis `IN @s_carr`. Range kosong berarti semua data.

## Menampilkan dengan ALV

```abap
  TRY.
      cl_salv_table=>factory(
        IMPORTING r_salv_table = DATA(lo_alv)
        CHANGING  t_table      = lt_flight ).

      lo_alv->get_functions( )->set_all( abap_true ).
      lo_alv->get_columns( )->set_optimize( abap_true ).
      lo_alv->get_columns( )->get_column( 'SEATSOCC' )->set_medium_text( 'Kursi terisi' ).

      DATA(lo_sum) = lo_alv->get_aggregations( ).
      lo_sum->add_aggregation( columnname = 'SEATSOCC'
                               aggregation = if_salv_c_aggregation=>total ).

      DATA(lo_sort) = lo_alv->get_sorts( ).
      lo_sort->add_sort( columnname = 'CARRID' subtotal = abap_true ).

      lo_alv->display( ).
    CATCH cx_salv_msg cx_salv_not_found cx_salv_data_error cx_salv_existing INTO DATA(lx).
      MESSAGE lx->get_text( ) TYPE 'E'.
  ENDTRY.
```

## Klik ke detail (drill-down)

```abap
CLASS lcl_handler DEFINITION.
  PUBLIC SECTION.
    METHODS on_double_click FOR EVENT double_click OF cl_salv_events_table
      IMPORTING row column.
ENDCLASS.

" sebelum display( )
DATA(lo_handler) = NEW lcl_handler( ).
SET HANDLER lo_handler->on_double_click FOR lo_alv->get_event( ).
```

Di dalam `on_double_click`, baca baris nomor `row` dari tabel, lalu buka transaksi atau tampilkan detail.

## Data besar: ALV with IDA

```abap
cl_salv_gui_table_ida=>create( iv_table_name = 'SFLIGHT' )->fullscreen( )->display( ).
```

Tidak perlu `SELECT` sendiri. Sort, filter, dan paging dikerjakan database. Untuk CDS view pakai `create_for_cds_view`. Fitur ini hanya untuk tabel datar di SAP GUI.

## Versi modern: CDS dan Fiori Elements

```abap
@EndUserText.label: 'Angsuran jatuh tempo'
@AccessControl.authorizationCheck: #CHECK
define view entity ZC_DueInstallment
  as select from zloan_itm
{
      @UI.lineItem: [{ position: 10 }]
  key loan_id        as LoanId,
      @UI.lineItem: [{ position: 20 }]
  key installment_no as InstallmentNo,
      @UI: { lineItem: [{ position: 30 }], selectionField: [{ position: 10 }] }
      due_date       as DueDate
}
```

Setelah diberi service definition dan service binding, kamu dapat halaman daftar dengan filter tanpa menulis kode UI. Lihat [CDS](#cds) dan [OData dan Fiori Elements](#odata).

## Menjalankan di background

Report besar jangan dijalankan di layar. Buat **variant** (simpanan isi layar pilihan), lalu jadwalkan lewat `SM36` atau **F9** di layar report. Hasilnya masuk spool (`SP01`). Lihat [background job](#job).

## Checklist sebelum selesai

- `AUTHORITY-CHECK` sesuai kebutuhan, misalnya per company code atau cabang.
- Filter wajib untuk tabel besar, supaya user tidak menarik semua data.
- Tidak ada `SELECT` di dalam `LOOP`. Pakai join atau CDS.
- Nilai uang diberi kolom mata uang (`set_currency_column`) supaya desimalnya benar.
- Teks layar lewat text elements atau message class, bukan string tertanam.
- Buat T-code (`SE93`) dan masukkan ke role.

::java
`SELECT-OPTIONS` seperti form filter yang sekaligus membuat `Specification` JPA. ALV seperti data grid yang sudah jadi: kamu hanya memberi `List` dan mengatur kolom.
::end

::warn
ALV mengatur ulang tampilan dari struktur tabelmu. Kalau kolom uang tidak dihubungkan ke mata uangnya, IDR dan JPY bisa tampil 100 kali lebih kecil.
::end

::lat Report pertama
Buat report yang menampilkan booking yang tidak dibatalkan untuk satu maskapai, diurutkan per tanggal. Coba query-nya di [Playground](#bebas).
::jawab
Query: `SELECT carrid, connid, fldate, bookid, loccuram FROM sbook WHERE carrid = @p_carr AND cancelled <> 'X' ORDER BY fldate INTO TABLE @DATA(lt).` Di SAP tampilkan dengan `cl_salv_table`. Playground tidak punya ALV, jadi cetak dengan `out->write( lt )`.
::end

::lat Report lambat
User mengeluh report butuh 10 menit. Apa yang kamu cek?
::jawab
Ukur dulu dengan `SAT` dan `ST05`. Cek `SELECT` di dalam loop, `FOR ALL ENTRIES` dengan tabel kosong, `SELECT *`, filter yang tidak memakai index, dan hitungan yang bisa dipindah ke CDS. Lihat [performance tuning](#perf).
::end

::quiz Report harus menampilkan jutaan baris dengan sort dan filter cepat di SAP GUI. Pilihan paling cocok?
- `WRITE` di dalam loop
+ ALV with IDA
- `cl_salv_table` setelah mengambil semua baris
> IDA hanya mengambil baris yang tampil, sort dan filter dikerjakan database.
::end

::quiz `SELECT-OPTIONS` dikosongkan user. Apa hasil `WHERE carrid IN @s_carr`?
- Tidak ada baris
+ Semua baris lolos
- Error saat runtime
> Range kosong berarti tidak ada batasan. Ini sebabnya filter wajib perlu dipaksa di layar.
::end

@@ rice-i | RICEFW | I: Interface | 20 | Keduanya
Interface adalah **jalur tukar data otomatis** antara SAP dan sistem lain. Buat developer Java, ini bagian yang paling akrab.

## Tentukan empat hal dulu

| Pertanyaan | Pilihan |
|---|---|
| Arah | **Inbound** (masuk SAP) atau **outbound** (keluar dari SAP) |
| Waktu | **Synchronous** (pengirim menunggu jawaban) atau **asynchronous** |
| Frekuensi | Real-time, per menit, atau batch harian |
| Jalur | Point-to-point atau lewat middleware (PI/PO, Integration Suite) |

## Pilihan teknologi

| Teknologi | Sifat | Cocok untuk | Monitor |
|---|---|---|---|
| [File di AL11](#al11) | Async, batch | Volume besar, sistem lama | Log program, `SM37` |
| [IDoc](#idoc) | Async | Dokumen standar antar SAP atau EDI | `WE02`, `BD87` |
| [RFC atau BAPI](#http) | Sync (atau tRFC/bgRFC) | Dipanggil lewat JCo | `SM58`, `SBGRFCMON` |
| ABAP proxy (SOAP) | Sync atau async | Lewat [PI/PO](#pipo3) | `SXMB_MONI` |
| [OData](#odata) dan REST | Sync | Aplikasi web dan mobile | `/IWFND/ERROR_LOG`, `SICF` |
| [Event](#event) | Async | Memberi tahu sistem lain bahwa sesuatu terjadi | Monitor event broker |

{{D:interface}}

## Outbound: ABAP memanggil REST

Versi klasik, memakai destination yang dibuat di `SM59` tipe G:

```abap
cl_http_client=>create_by_destination(
  EXPORTING destination = 'ZLOAN_API'
  IMPORTING client      = DATA(lo_http)
  EXCEPTIONS OTHERS     = 4 ).
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_interface( ).
ENDIF.

lo_http->request->set_method( if_http_request=>co_request_method_post ).
lo_http->request->set_content_type( 'application/json' ).
lo_http->request->set_header_field( name = 'Idempotency-Key' value = CONV #( lv_uuid ) ).
lo_http->request->set_cdata( /ui2/cl_json=>serialize( data = ls_payload
                                                      pretty_name = /ui2/cl_json=>pretty_mode-camel_case ) ).

lo_http->send( EXCEPTIONS OTHERS = 4 ).
IF sy-subrc = 0.
  lo_http->receive( EXCEPTIONS OTHERS = 4 ).
ENDIF.
IF sy-subrc = 0.
  lo_http->response->get_status( IMPORTING code = DATA(lv_code) ).
ENDIF.
lo_http->close( ).
```

Di ABAP Cloud, kelasnya berbeda: `cl_http_destination_provider` dan `cl_web_http_client_manager`, dengan alamat yang diatur lewat communication arrangement.

## Inbound: pola yang aman

1. **Terima** pesan, langsung simpan mentahnya di tabel staging beserta ID dari pengirim.
2. **Cek duplikat** berdasarkan ID itu.
3. **Validasi** semua field, kumpulkan semua error sekaligus.
4. **Proses** lewat BAPI atau business object, bukan update tabel langsung.
5. **Catat hasil**: sukses dengan nomor dokumen, atau gagal dengan pesan.
6. Sediakan **cara proses ulang** tanpa meminta pengirim mengirim lagi.

```abap
SELECT SINGLE status, belnr FROM zfi_post_log
  WHERE external_id = @is_request-external_id
  INTO @DATA(ls_log).
IF sy-subrc = 0 AND ls_log-status = 'S'.
  rv_belnr = ls_log-belnr.   " sudah pernah, kembalikan hasil lama
  RETURN.
ENDIF.
```

Detailnya ada di [posting yang aman](#glrobust).

## Isi spesifikasi interface

- Sistem pengirim dan penerima, serta pemilik masing-masing.
- Kontrak data: nama field, tipe, panjang, wajib atau tidak, contoh payload.
- **Value mapping**: kode di sistem luar ke kode SAP (cabang ke cost center, produk ke GL).
- Volume normal dan puncak.
- Error: siapa diberi tahu, bagaimana proses ulang.
- Keamanan: user teknis, sertifikat, otorisasi minimal.
- Rekonsiliasi: cara membuktikan jumlah terkirim sama dengan jumlah diterima.

::java
Sama seperti integrasi antar microservice: kontrak, idempotency, retry, dead letter, dan observability. Yang berbeda hanya alatnya. IDoc berstatus error itu kira-kira pesan di dead letter queue yang bisa kamu proses ulang dari layar.
::end

::warn
Jangan memanggil sistem luar di tengah transaksi yang belum di-commit. Kalau posting batal tetapi sistem luar sudah menerima kabar sukses, datamu tidak sinkron. Commit dulu, baru kirim, atau pakai mekanisme asinkron seperti bgRFC.
::end

::lat Pilih teknologi
(1) Aplikasi mobile ingin tahu saldo pinjaman saat ini. (2) Bank mengirim 50 ribu mutasi tiap malam. (3) Aplikasi Java perlu tahu setiap ada jurnal baru.
::jawab
(1) OData atau REST synchronous. (2) File batch dengan job, atau lewat middleware. (3) Event asynchronous. Polling tiap detik akan membebani SAP.
::end

::lat Rancang penanganan error
Interface jurnal gagal karena periode akuntansi tertutup. Apa yang harus terjadi?
::jawab
Simpan pesan dengan status E dan teks error asli dari SAP. Jangan hilangkan payload. Beri tahu pemilik proses. Setelah periode dibuka, user bisa menekan proses ulang. Request yang sama dari pengirim tidak boleh membuat dokumen ganda.
::end

::quiz Pengirim mengulang request karena timeout. Apa yang mencegah dokumen ganda?
- Timeout yang lebih lama
+ Cek ID unik dari pengirim sebelum memproses
- Commit dua kali
> Timeout tidak menjamin request pertama gagal. Hanya idempotency yang aman.
::end

::quiz Di mana melihat IDoc yang gagal?
+ `WE02`
- `ST22`
- `SE11`
> `ST22` untuk dump, `SE11` untuk dictionary. IDoc dipantau di `WE02` dan diproses ulang lewat `BD87`.
::end

@@ rice-c | RICEFW | C: Conversion dan migrasi data | 20 | Keduanya
Conversion adalah **memindahkan data dari sistem lama ke SAP**, umumnya sekali saat go-live. Sekali jalan bukan berarti boleh asal: data yang salah akan hidup bertahun-tahun.

## Jenis data

| Jenis | Contoh | Catatan |
|---|---|---|
| **Master data** | Business partner, GL account, cost center, material | Dimuat lebih dulu |
| **Transaksi terbuka** | Invoice belum lunas, pinjaman aktif | Butuh master data |
| **Saldo** | Saldo awal GL | Harus cocok sampai rupiah terakhir |
| Riwayat | Transaksi lama yang sudah selesai | Sering disimpan di luar SAP saja |

Di S/4HANA, customer dan vendor dikelola sebagai **Business Partner**.

## Tahapan

{{D:conversion}}

Latihan muat berulang di QAS disebut **mock load**. Hari pemindahan sungguhan disebut **cutover**.

## Pilihan alat

| Alat | Cara kerja | Status |
|---|---|---|
| **Migrate Your Data** (Migration Cockpit) | Aplikasi Fiori, template file atau staging table, objek siap pakai | Pilihan utama di S/4HANA |
| **LTMOM** | Memodifikasi atau membuat objek migrasi untuk cockpit | Dipakai bila ada field tambahan |
| Program sendiri + **BAPI** atau EML | Kamu baca file dan panggil API | Untuk objek yang tidak tersedia |
| **BDC** (`CALL TRANSACTION`) | Menirukan user mengisi layar | Jalan terakhir |
| **LSMW** | Alat lama | Tidak disarankan untuk S/4HANA |
| `LTMC` | Cockpit versi lama | Sudah digantikan Migrate Your Data |

## Program upload sendiri

```abap
LOOP AT lt_rows INTO DATA(ls_row).
  DATA(lv_line) = sy-tabix.

  DATA(lt_err) = validate( ls_row ).
  IF lt_err IS NOT INITIAL.
    add_log( line = lv_line status = 'E' messages = lt_err ).
    CONTINUE.
  ENDIF.

  IF p_test = abap_false.
    create_record( ls_row ).          " panggil BAPI, commit per objek
  ENDIF.
  add_log( line = lv_line status = 'S' ).
ENDLOOP.
```

Empat ciri program upload yang baik:

1. **Mode test** aktif secara default.
2. **Log per baris**, dengan nomor baris file.
3. **Bisa diulang**: data yang sudah masuk dilewati.
4. **Control total**: jumlah baris dan jumlah nilai sebelum dan sesudah.

File dari laptop dibaca dengan `cl_gui_frontend_services=>gui_upload`. File di server dibaca dengan `OPEN DATASET`, lihat [AL11](#al11). Job background tidak bisa membaca file di laptop.

## BDC secara singkat

Rekam langkah layar di `SHDB`, lalu isi tabel `BDCDATA` dan jalankan:

```abap
CALL TRANSACTION 'ZLOAN01' USING lt_bdcdata
  MODE   'N'                 " tanpa layar ('A' untuk debug)
  UPDATE 'S'                 " tunggu sampai tersimpan
  MESSAGES INTO DATA(lt_msg).
```

BDC rapuh: perubahan layar merusak rekaman. Pakai hanya kalau tidak ada API.

## Pemetaan dan kebersihan data

| Masalah | Contoh | Penanganan |
|---|---|---|
| Kode beda | Cabang `JKT01` di lama, `0000010001` di SAP | Tabel mapping |
| Leading zero | `12345` harus `0000012345` | `ALPHA = IN` |
| Format tanggal | `31/12/2026` | Ubah ke `YYYYMMDD` |
| Duplikat | Nasabah ganda | Bersihkan **sebelum** muat |
| Field wajib kosong | Alamat tidak ada | Minta pemilik data melengkapi |

::java
Mirip migrasi data satu kali dengan Spring Batch: reader, processor, writer, skip log, dan restart. Bedanya, kamu tidak boleh `INSERT` langsung ke tabel standar.
::end

::warn
Yang bertanggung jawab atas **isi** data adalah tim bisnis. Developer menjamin pemindahannya benar. Sepakati angka rekonsiliasi dan minta tanda tangan sebelum go-live.
::end

::lat Rekonsiliasi
Kamu memuat 10.000 pinjaman. Bukti apa yang kamu tunjukkan bahwa semuanya benar?
::jawab
Jumlah record di sumber = berhasil + ditolak. Total pokok di sumber = total di SAP, per cabang dan per mata uang. Daftar yang ditolak beserta alasannya. Sampel acak dibandingkan field demi field oleh user.
::end

::lat Urutan muat
Urutkan: saldo awal GL, business partner, cost center, invoice terbuka.
::jawab
Cost center dan master lain seperti GL account, lalu business partner, lalu invoice terbuka, lalu sisa saldo GL. Akun rekonsiliasi terisi dari invoice terbuka, jadi jangan diisi dua kali.
::end

::quiz Alat utama untuk migrasi data di S/4HANA?
- LSMW
+ Migrate Your Data (Migration Cockpit)
- SE16N dengan edit langsung
> Migration cockpit memakai objek migrasi resmi beserta validasinya.
::end

::quiz Kenapa program upload perlu mode test?
+ Memvalidasi seluruh file tanpa menulis data
- Supaya lebih cepat di produksi
- Menghindari transport
> Semua error bisa diperbaiki dulu sebelum ada data yang tersimpan.
::end

@@ rice-e | RICEFW | E: Enhancement | 20 | Keduanya
Enhancement adalah **menambah logika ke proses standar SAP tanpa mengubah kode aslinya**. Ringkasan tekniknya ada di bab [enhancement](#enhance). Bab ini fokus ke cara mengerjakannya.

## Urutan memilih

{{D:enhancement}}

## Peta teknik

| Teknik | Cara mencari | Cara mengisi |
|---|---|---|
| **Released BAdI** | ADT: Released Objects, dokumentasi aplikasi | Class di ADT |
| **BAdI baru** (kernel) | `SE18`, breakpoint `GET BADI` | `SE19` atau ADT |
| **BAdI klasik** | `SE18`, breakpoint `CL_EXITHANDLER=>GET_INSTANCE` | `SE19` |
| **Customer exit** | `SMOD` (daftar), cari `CALL CUSTOMER-FUNCTION` | `CMOD`, include `ZX...` |
| **User exit SD** | Include seperti `MV45AFZZ` | `FORM userexit_...` |
| **Enhancement point/section** | Menu di editor: Enhance | Implementasi enhancement |
| **Substitution/validation** | Konfigurasi FI | `GGB0`, `GGB1` |

## Cara BAdI baru dipanggil

SAP menulis kira-kira begini di program standarnya:

```abap
DATA lo_badi TYPE REF TO zbadi_loan_check.
GET BADI lo_badi
  FILTERS company_code = ls_header-bukrs.
CALL BADI lo_badi->check
  EXPORTING is_header   = ls_header
  CHANGING  ct_messages = lt_messages.
```

Kamu hanya menulis class yang mengimplementasi interface BAdI. **Filter** membuat implementasimu hanya jalan untuk nilai tertentu, misalnya satu company code.

## Implementasi yang rapi

```abap
CLASS zcl_im_loan_check IMPLEMENTATION.
  METHOD zif_ex_loan_check~check.
    " 1. keluar secepatnya kalau bukan urusan kita
    IF is_header-doc_type <> 'SA'.
      RETURN.
    ENDIF.
    " 2. delegasikan ke class yang bisa diuji
    NEW zcl_loan_rules( )->validate( EXPORTING is_header   = is_header
                                     CHANGING  ct_messages = ct_messages ).
  ENDMETHOD.
ENDCLASS.
```

Logika bisnis ditaruh di class biasa supaya bisa diuji dengan [ABAP Unit](#test). BAdI hanya pintu masuk.

## User exit SD (kode lama yang sering ditemui)

```abap
FORM userexit_save_document_prepare.
  IF vbak-auart = 'ZLN'.
    PERFORM zz_check_loan_order.
  ENDIF.
ENDFORM.
```

`MV45AFZZ` adalah include yang memang disediakan untuk diubah. Pisahkan logikamu ke include atau class sendiri supaya mudah dilacak.

## Screen dan field tambahan

- **Append structure** atau **Custom Fields app** untuk menambah field.
- Screen exit atau BAdI khusus untuk menampilkan field di layar standar.
- Pastikan field ikut sampai ke database, API, dan report yang memakainya.

## Saat upgrade

| Transaksi | Untuk menyesuaikan |
|---|---|
| `SPDD` | Perubahan di Dictionary |
| `SPAU` | Modifikasi objek repository |
| `SPAU_ENH` | Implementasi enhancement |

Semakin mendekati modifikasi, semakin banyak pekerjaan di sini. Lihat [clean core](#clean).

::java
BAdI ≈ interface SPI yang dipanggil framework. Filter BAdI ≈ `@ConditionalOnProperty` per company code. Modification ≈ mengubah source library pihak ketiga lalu harus merge ulang tiap naik versi.
::end

::warn
Di dalam exit dilarang `COMMIT WORK` dan `ROLLBACK WORK`, kecuali dokumentasi exit itu menyatakan lain. Kamu sedang berada di tengah transaksi milik SAP.
::end

::lat Temukan titik enhancement
User minta validasi tambahan saat menyimpan dokumen di sebuah transaksi. Sebutkan langkah mencarinya.
::jawab
Cek konfigurasi dulu (validation, field status). Cari released BAdI di dokumentasi. Pasang breakpoint di `CL_EXITHANDLER=>GET_INSTANCE` dan statement `GET BADI`, jalankan transaksi sampai simpan, catat yang lewat. Cek `SMOD` berdasarkan package transaksi. Pilih titik yang punya data lengkap dan boleh menampilkan error.
::end

::lat Perbaiki desain
Developer menulis 300 baris logika langsung di method BAdI. Apa sarannya?
::jawab
Pindahkan ke class `ZCL_..._RULES` dengan method kecil. BAdI hanya memeriksa kondisi lalu memanggil class. Tambahkan unit test untuk aturannya.
::end

::quiz Apa kegunaan filter pada BAdI?
+ Membatasi implementasi hanya untuk nilai tertentu
- Menyaring isi tabel database
- Mempercepat transport
> Framework hanya memanggil implementasi yang filternya cocok.
::end

::quiz Apa yang paling dulu dicek sebelum membuat enhancement?
- Implicit enhancement
- Access key untuk modifikasi
+ Apakah konfigurasi standar sudah cukup
> Tanpa kode berarti tanpa biaya perawatan.
::end

@@ rice-f | RICEFW | F: Form dan output PDF | 18 | Keduanya
Form adalah **dokumen yang dicetak, dikirim email, atau disimpan sebagai PDF**: faktur, purchase order, slip, surat.

## Tiga bagian yang selalu ada

{{D:form}}

Aturan penting: **ambil data di program, atur tampilan di form**.

## Teknologi form

| Teknologi | Transaksi | Status |
|---|---|---|
| **SAPscript** | `SE71` | Paling lama. Cukup bisa membaca |
| **Smart Forms** | `SMARTFORMS` | Masih banyak di sistem berjalan |
| **Adobe Forms** | `SFP` (LiveCycle Designer) | Pilihan untuk form baru di on-premise |
| **SAP Forms service by Adobe** | Layanan di BTP dan cloud | Jalur cloud |

## Memanggil Smart Form

Nama function module Smart Form dibuat otomatis dan **bisa berbeda di tiap sistem**, jadi selalu dicari dulu:

```abap
DATA lv_fm TYPE rs38l_fnam.

CALL FUNCTION 'SSF_FUNCTION_MODULE_NAME'
  EXPORTING formname = 'ZSF_LOAN_LETTER'
  IMPORTING fm_name  = lv_fm
  EXCEPTIONS OTHERS  = 1.
IF sy-subrc <> 0.
  MESSAGE 'Form tidak ditemukan' TYPE 'E'.
ENDIF.

CALL FUNCTION lv_fm
  EXPORTING  is_header = ls_header
  TABLES     it_items  = lt_items
  EXCEPTIONS OTHERS    = 1.
```

Di dalam form ada **page**, **window** (main window untuk isi yang mengalir), **table** untuk baris berulang, dan **global definitions** untuk variabel.

## Memanggil Adobe Form

```abap
DATA ls_out TYPE sfpoutputparams.
DATA lv_fm  TYPE funcname.

CALL FUNCTION 'FP_JOB_OPEN'
  CHANGING ie_outputparams = ls_out
  EXCEPTIONS OTHERS        = 1.

CALL FUNCTION 'FP_FUNCTION_MODULE_NAME'
  EXPORTING i_name     = 'ZAF_LOAN_LETTER'
  IMPORTING e_funcname = lv_fm.

CALL FUNCTION lv_fm
  EXPORTING  is_header = ls_header
             it_items  = lt_items
  EXCEPTIONS OTHERS    = 1.

CALL FUNCTION 'FP_JOB_CLOSE' EXCEPTIONS OTHERS = 1.
```

Di `SFP` ada tiga hal: **interface** (data masuk), **context** (data yang dipakai layout), dan **layout**. Perenderan PDF dikerjakan **ADS** (Adobe Document Services). Kalau PDF gagal di semua form, curigai koneksi ADS, bukan kodemu.

## Menempel ke dokumen bisnis

Cetakan standar (PO, invoice) dipicu oleh **output management**:

| Cara | Konfigurasi | Catatan |
|---|---|---|
| NAST (klasik) | `NACE`: output type, program, form | ECC dan sebagian S/4HANA |
| S/4HANA output management | Aturan di **BRF+** | Menentukan form, channel, penerima |

Jangan mengubah form standar. **Salin** ke nama `Z`, ubah salinannya, lalu arahkan konfigurasi ke salinan itu.

## Debug dan masalah umum

| Gejala | Periksa |
|---|---|
| Tidak ada output | Status output di dokumen, kondisi output, log |
| Data kosong di form | Interface, context, dan kondisi tampil (condition) |
| Tabel terpotong | Pengaturan page break dan main window |
| Huruf aneh | Font dan bahasa |
| Cetak tidak keluar | Spool `SP01` dan setting printer `SPAD` |

::java
Sama dengan JasperReports: query menghasilkan data, template mengatur tata letak, engine membuat PDF. `SFP` interface ≈ DTO untuk template.
::end

::warn
Nilai uang dan tanggal mengikuti mata uang dan setting negara. Uji dengan IDR, angka besar, nama sangat panjang, dan 100 baris item supaya pindah halaman ikut teruji.
::end

::lat Pilih teknologi
Sistem on-premise S/4HANA minta surat persetujuan pinjaman baru dalam bentuk PDF. Apa pilihanmu?
::jawab
Adobe Forms, dengan data disiapkan di class terpisah. Pakai Smart Forms hanya kalau ADS tidak tersedia atau standar proyek memang begitu.
::end

::lat Telusuri masalah
Form tercetak tetapi tabel item kosong. Urutan cekmu?
::jawab
Debug sebelum memanggil function module form: apakah tabel berisi? Kalau berisi, cek apakah parameternya terkirim, lalu context dan data binding di layout, lalu condition yang menyembunyikan baris.
::end

::quiz Kenapa nama function module Smart Form harus dicari lewat `SSF_FUNCTION_MODULE_NAME`?
+ Namanya digenerate dan bisa berbeda antar sistem
- Supaya form terenkripsi
- Karena dibutuhkan untuk transport
> Nama yang ditulis langsung bisa salah setelah transport ke QAS atau PRD.
::end

::quiz Komponen yang merender Adobe Form menjadi PDF?
- SAPscript
+ Adobe Document Services (ADS)
- `SP01`
> ADS membuat PDF dari template dan data. `SP01` hanya daftar spool.
::end

@@ rice-w | RICEFW | W: Workflow dan approval | 20 | Keduanya
Workflow adalah **alur kerja otomatis yang membagi tugas ke orang**: siapa harus melakukan apa, urutannya, dan apa yang terjadi kalau disetujui atau ditolak.

## Tiga pilihan di SAP

| Pilihan | Alat | Cocok untuk |
|---|---|---|
| **SAP Business Workflow** (klasik) | `SWDD`, developer | Alur custom yang rumit, on-premise |
| **Flexible Workflow** | Aplikasi Fiori Manage Workflows | Approval standar yang diatur key user |
| **SAP Build Process Automation** | BTP, low-code | Proses lintas sistem |

Flexible workflow berjalan di atas mesin SAP Business Workflow yang sama. Cek dulu apakah dokumenmu (misalnya purchase order atau jurnal) sudah punya skenario flexible workflow sebelum membuat sendiri.

## Istilah inti

| Istilah | Arti | Padanan di BPM |
|---|---|---|
| Workflow template (`WS...`) | Definisi alur | Process definition |
| Task (`TS...`) | Satu langkah kerja | User task atau service task |
| Work item | Tugas nyata untuk seseorang | Task instance |
| Agent | Orang yang boleh mengerjakan | Assignee atau candidate group |
| Event | Kejadian yang memicu alur | Message start event |
| Container | Variabel alur | Process variables |

{{D:workflow}}

## Memicu workflow dari ABAP

Class yang dipakai workflow mengimplementasi interface `IF_WORKFLOW` dan punya event. Memunculkannya:

```abap
cl_swf_evt_event=>raise(
  im_objcateg = cl_swf_evt_event=>mc_objcateg_cl
  im_objtype  = 'ZCL_LOAN_APPROVAL'
  im_event    = 'APPROVAL_REQUESTED'
  im_objkey   = CONV #( lv_loan_id ) ).
COMMIT WORK.
```

Di contoh ini `COMMIT WORK` ada di pemanggil paling luar. Tanpa commit, event tidak pernah diproses.

Hubungan event ke workflow diatur di **event linkage** (`SWETYPV` atau di tab basic data template). Linkage harus **aktif**.

## Menentukan siapa yang approve

| Cara | Contoh |
|---|---|
| User atau role tetap | Semua user role `ZLN_APPROVER` |
| Struktur organisasi | Atasan langsung pemohon |
| **Rule** (`PFAC`) | Kepala cabang berdasarkan cabang dan nominal |
| BAdI (flexible workflow) | Logika khusus |

Contoh aturan bertingkat: sampai 50 juta cukup kepala unit, di atasnya kepala cabang, di atas 500 juta kantor wilayah. Simpan batasnya di tabel konfigurasi, jangan di-hardcode.

## Merancang alur yang lengkap

- Apa yang terjadi kalau **ditolak**? Kembali ke pemohon atau berakhir?
- Kalau approver **cuti**? Ada substitusi.
- Kalau **tidak direspons**? Deadline dan eskalasi.
- Kalau pemohon sekaligus approver? **Segregation of duties**: tidak boleh menyetujui sendiri.
- Kalau dokumen **diubah** saat menunggu? Batalkan dan mulai ulang.

## Alat support

| Transaksi | Kegunaan |
|---|---|
| `SWU3` | Cek konfigurasi dasar workflow |
| `SWI1` | Cari work item |
| `SWIA` | Administrasi: teruskan, ulangi |
| `SWEL` | Jejak event (aktifkan dulu di `SWELS`) |
| `SWU_OBUF` | Segarkan buffer organisasi |
| `SWDD` | Workflow Builder |
| `SBWP` | Inbox di SAP GUI. Di Fiori: **My Inbox** |

::java
Sama idenya dengan Camunda atau Flowable: definisi proses, user task, assignee, event, dan variabel. Jangan menulis approval bertingkat dengan kolom status dan `IF` kalau mesin workflow tersedia.
::end

::warn
Masalah paling sering: work item tidak muncul di inbox siapa pun. Penyebabnya biasanya agent tidak ditemukan, linkage event tidak aktif, atau task belum diberi agent assignment (`PFTC`).
::end

::lat Rancang approval
Pencairan pinjaman: sampai 50 juta satu approver, di atas itu dua approver. Gambarkan langkahnya.
::jawab
Event pengajuan memicu workflow. Langkah 1: kepala unit approve atau reject. Kalau reject, status ditolak dan pemohon diberi tahu. Kondisi: nominal di atas batas → langkah 2 kepala cabang. Setelah semua setuju, background task mengubah status dan memicu pencairan. Deadline 2 hari dengan eskalasi.
::end

::lat Telusuri
Pengajuan sudah disimpan tetapi workflow tidak jalan. Apa yang dicek?
::jawab
Aktifkan event trace (`SWELS`), ulangi, lihat `SWEL`: apakah event muncul? Kalau tidak, cek pemicu dan `COMMIT WORK`. Kalau muncul, cek linkage aktif. Kalau workflow jalan tetapi berhenti, buka log di `SWI1` dan cek agent.
::end

::quiz Alat untuk mengatur approval standar tanpa coding di S/4HANA?
+ Manage Workflows (flexible workflow)
- `SE38`
- `SM30` saja
> Key user mengatur langkah, kondisi, dan approver lewat aplikasi Fiori.
::end

::quiz Event sudah dipanggil tetapi workflow tidak pernah start. Penyebab yang mungkin?
- Terlalu banyak approver
+ Event linkage belum aktif
- Form belum dibuat
> Tanpa linkage aktif, event tidak diteruskan ke workflow template.
::end
