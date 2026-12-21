@@ peta | Fondasi | Peta dunia SAP untuk orang Java | 12 | Konsep
SAP itu aplikasi bisnis raksasa yang sudah jadi: akuntansi, pembelian, penjualan, gudang, HR. Tugas developer ABAP biasanya bukan membuat aplikasi dari nol, tapi **menambah, menyambungkan, atau mengubah perilaku** aplikasi yang sudah ada.

## Istilah yang akan terus muncul

| Istilah | Artinya | Bayangkan sebagai |
|---|---|---|
| SAP ERP / ECC | Generasi lama, bisa jalan di Oracle, DB2, dll | Monolith versi lama |
| S/4HANA | Generasi sekarang, hanya jalan di database HANA | Monolith versi baru |
| HANA | Database in-memory, column store | PostgreSQL yang dioptimalkan untuk analitik dan transaksi |
| ABAP | Bahasa pemrograman dan runtime-nya | Java + JVM + Spring + IDE server jadi satu |
| NetWeaver / ABAP Platform | Application server yang menjalankan ABAP | Tomcat + Spring container |
| Fiori | UI web modern SAP | Frontend React/Angular, tapi pakai UI5 |
| BTP / Business AI Platform | Platform cloud SAP | PaaS, mirip OpenShift plus layanan siap pakai |

Nama platform cloud-nya sedang berganti. Di dokumentasi terbaru kamu akan melihat "SAP Business AI Platform, ABAP environment", sedangkan artikel lama menulis "SAP BTP ABAP environment" atau "Steampunk". Barangnya sama.

## Beda paling besar dengan Spring Boot

Di Spring Boot, source code ada di Git, di-build jadi JAR, lalu di-deploy. Di ABAP, **source code disimpan di dalam database server**. Saat kamu menekan Activate, kode di-compile dan langsung hidup di server itu. Tidak ada `mvn package`, tidak ada JAR.

::java
- Satu sistem SAP = satu server bersama. Semua developer bekerja di server DEV yang sama, bukan di laptop masing-masing.
- Tidak ada `main()` yang hidup terus. Setiap request dilayani **work process**, mirip thread pool Tomcat, tapi memorinya terpisah per sesi.
- Tabel bisnis, user, role, dan kode hidup di satu sistem yang sama.
::end

## Modul bisnis

- **FI** (Financial Accounting): jurnal, GL, hutang, piutang. Fokus kita di bagian Finance.
- **CO** (Controlling): cost center, profit center.
- **MM** (Materials Management): pembelian dan stok.
- **SD** (Sales & Distribution): penjualan.
- **HCM, PP, PM, EWM**: HR, produksi, maintenance, gudang.

## Landscape dan client

Umumnya ada tiga sistem: **DEV → QAS → PRD**. Di dalam satu sistem ada **client** (angka 3 digit, misalnya 100, 200). Client itu seperti tenant: hampir semua tabel bisnis punya kolom `MANDT` sebagai bagian primary key, dan ABAP SQL otomatis memfilternya.

## Tiga bentuk S/4HANA

| Bentuk | Kebebasan coding |
|---|---|
| On-premise | Bebas: klasik dan modern |
| Cloud Private Edition | Hampir sama dengan on-premise, tapi diarahkan ke clean core |
| Cloud Public Edition | Hanya ABAP Cloud, tanpa SAP GUI untuk development |

Kalau kantormu memakai PI/PO, AL11, dan SAP GUI, hampir pasti sistemnya on-premise atau private. Karena itu panduan ini mengajarkan **dua-duanya**: cara klasik supaya bisa membaca kode yang ada, dan cara modern untuk kode baru.

::lat Kenali sistemmu
Buka SAP GUI di kantor (atau minta tolong tim Basis), lalu cari: (1) versi S/4HANA atau ECC, (2) nomor client DEV, (3) nama sistem 3 huruf (SID).
::jawab
Menu **System → Status** menampilkan semuanya: SID, client, versi komponen, jenis database. Klik ikon kaca pembesar di "Product Version" untuk melihat rilis, misalnya SAP S/4HANA 2023. Catat rilisnya, karena fitur ABAP yang bisa dipakai bergantung ke situ.
::end

::quiz Di mana source code ABAP disimpan?
- Di repository Git lalu di-build jadi artefak
+ Di database sistem SAP itu sendiri
- Di laptop developer, lalu di-upload saat deploy
> Kode ABAP adalah objek repository di database server. Git bisa dipakai (abapGit, gCTS), tapi sebagai tambahan.
::end

::quiz Client 100 dan client 200 di satu sistem paling mirip dengan apa?
- Dua microservice yang berbeda
+ Dua tenant di aplikasi yang sama
- Dua versi kode yang berbeda
> Data bisnis terpisah lewat kolom MANDT, tapi program ABAP umumnya dipakai bersama oleh semua client.
::end

@@ setup | Fondasi | Setup tools dan sistem latihan | 15 | Keduanya
## Dua jendela kerja

1. **ADT (ABAP Development Tools)**: plugin untuk Eclipse, dan sekarang juga tersedia untuk VS Code. Ini IDE modern. CDS, RAP, dan AMDP hanya bisa dibuat di sini.
2. **SAP GUI**: aplikasi desktop klasik. Dipakai untuk T-code (transaksi) seperti AL11, SE16N, SM37, FB03.

::java
ADT itu IntelliJ-mu, SAP GUI itu gabungan admin console, database client, dan log viewer. Bedanya, ADT selalu tersambung ke server: membuka file berarti mengambil source dari server.
::end

## Sistem untuk latihan

Per Desember 2026 pilihannya begini:

| Opsi | Bisa untuk | Catatan |
|---|---|---|
| Sistem DEV/sandbox kantor | Semua bab | Paling ideal. Pakai package `$TMP` supaya aman |
| Trial atau Free Tier ABAP environment di cloud SAP | Bab bahasa, CDS, RAP, EML, Unit Test | Gratis, terbatas waktu, **hanya ABAP Cloud** |
| [Playground](#playground) di halaman ini | Bahasa, internal table, ABAP SQL, file, BAPI tiruan | Tanpa instalasi. Bukan sistem SAP asli, tanpa CDS dan RAP |
| ABAP Cloud Developer Trial (Docker) | - | **Sudah dihentikan SAP sejak 17 November 2026** |

::warn
Banyak tutorial dan video masih menyuruh `docker pull sapse/abap-cloud-developer-trial`. Image itu sudah tidak disediakan dan lisensi instalasi lama tidak bisa diperpanjang. Jangan buang waktu di sana. Baca pengumumannya di [SAP Community](https://community.sap.com/t5/technology-blog-posts-by-sap/discontinuation-of-the-abap-cloud-developer-trial/ba-p/14517552) dan [FAQ ABAP environment](https://pages.community.sap.com/topics/btp-abap-environment/faq).
::end

Konsekuensinya: AL11, SAP GUI, BAPI posting, dan PI/PO tidak bisa dilatih di trial cloud. Untuk bagian itu kamu butuh sistem kantor. Sebagai gantinya, panduan ini punya [Playground ABAP](#playground) yang meng-compile dan menjalankan kode langsung di browser, lengkap dengan tabel contoh, file AL11 tiruan, dan BAPI posting tiruan.

## Langkah setup ADT (Eclipse)

1. Install Eclipse IDE versi yang didukung ADT.
2. Help → Install New Software → masukkan URL dari [tools.hana.ondemand.com](https://tools.hana.ondemand.com/#abap).
3. Pilih ABAP Development Tools, install, restart.
4. New → **ABAP Project** untuk sistem kantor, atau **ABAP Cloud Project** untuk trial.
5. Login. Di Project Explorer muncul package dan objeknya.

## Hello world

Buat class baru (klik kanan package → New → ABAP Class), implement interface `if_oo_adt_classrun`:

```abap
CLASS zcl_hello DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
ENDCLASS.

CLASS zcl_hello IMPLEMENTATION.
  METHOD if_oo_adt_classrun~main.
    out->write( |Halo { sy-uname }, ABAP jalan!| ).
  ENDMETHOD.
ENDCLASS.
```

Tekan `Ctrl+F3` untuk activate, lalu `F9` untuk run. Hasilnya muncul di Console.

## Shortcut yang wajib

| Shortcut (Eclipse) | Fungsi |
|---|---|
| Ctrl+Shift+A | Cari objek apa pun |
| Ctrl+F3 | Activate |
| F9 | Jalankan class console |
| F3 | Lompat ke definisi |
| Ctrl+1 | Quick fix |
| Ctrl+Shift+F10 | Jalankan ABAP Unit |
| F2 | Info elemen |

::lat Hello world pertama
Buat class di atas dengan nama `ZCL_HELLO_<inisial>`. Ubah supaya mencetak juga tanggal hari ini.
::jawab
```abap
out->write( |Halo { sy-uname }| ).
out->write( |Tanggal: { cl_abap_context_info=>get_system_date( ) DATE = ISO }| ).
```
Di sistem klasik kamu juga bisa memakai `sy-datum`. `cl_abap_context_info` adalah cara yang diizinkan di ABAP Cloud.
::end

::quiz Objek apa yang hanya bisa dibuat lewat ADT, bukan SAP GUI?
- Report klasik
- Function module
+ CDS view entity dan behavior definition RAP
> Objek modern tidak punya editor di SAP GUI. Itu alasan utama untuk langsung membiasakan diri dengan ADT.
::end

::quiz Kamu ingin latihan AL11 tapi hanya punya trial cloud. Apa yang terjadi?
- Bisa, AL11 ada di semua sistem ABAP
+ Tidak bisa, trial cloud hanya mendukung ABAP Cloud tanpa akses file server
- Bisa, lewat Eclipse
> OPEN DATASET dan AL11 tidak tersedia di ABAP Cloud.
::end

@@ transport | Fondasi | Package, penamaan, dan transport request | 12 | Keduanya
## Semua objek punya nama global

Di Java ada `com.company.lending.LoanService`. Di ABAP tidak ada hierarki nama: `ZCL_LOAN_SERVICE` harus unik di seluruh sistem. Objek buatan customer wajib diawali **Z** atau **Y**. Awalan lain milik SAP.

Konvensi yang umum:

| Objek | Contoh |
|---|---|
| Class / interface | `ZCL_LOAN_POSTING`, `ZIF_LOAN_POSTING` |
| Exception class | `ZCX_LOAN_ERROR` |
| Tabel | `ZLOAN_HDR` |
| CDS view | `ZI_Loan` (interface), `ZC_Loan` (consumption), `ZR_Loan` (root RAP) |
| Report | `ZFI_UPLOAD_JURNAL` |
| Variabel lokal | `lv_` nilai, `ls_` struktur, `lt_` tabel, `lo_` object |

Awalan `lv_`, `ls_`, `lt_` bukan kewajiban bahasa. Panduan Clean ABAP menyarankan nama tanpa awalan. Ikuti standar tim kamu.

## Package

Package adalah folder sekaligus batas modul. `$TMP` adalah package lokal: objek di dalamnya tidak bisa dipindah ke QAS/PRD. Cocok untuk latihan.

## Transport request: pengganti CI/CD

Setiap perubahan objek di package non-lokal dicatat ke **transport request (TR)**, misalnya `DEVK900123`. TR berisi daftar objek, bukan diff.

1. Ubah objek → pilih atau buat TR.
2. Selesai → **release task**, lalu **release request** (T-code `SE10` atau view Transport Organizer di ADT).
3. Tim Basis mengimpor TR ke QAS (`STMS`), lalu ke PRD.

::java
| Git / CI | Transport |
|---|---|
| Commit | Task |
| Pull request | Transport request |
| Merge + pipeline | Release |
| Deploy ke env | Import di STMS |
| Rollback | Tidak ada. Buat TR baru berisi versi lama |
::end

::warn
Yang diangkut adalah **versi objek saat release**, bukan perubahanmu saja. Kalau rekanmu mengubah class yang sama dan belum selesai, perubahannya ikut terbawa. Urutan import TR juga penting: TR yang memakai tabel baru harus masuk setelah TR pembuat tabelnya.
::end

## Workbench dan customizing

- **Workbench request**: kode dan objek repository, berlaku lintas client.
- **Customizing request**: konfigurasi (`SPRO`) yang tergantung client.

Konfigurasi di SAP diangkut seperti kode. Kalau GL account atau document type ada di DEV tapi tidak di QAS, sering penyebabnya customizing request yang belum diimpor.

::lat Simulasi urutan
Kamu membuat tabel `ZLOAN_LOG` di TR-1 dan class `ZCL_LOAN_LOG` yang memakainya di TR-2. Basis mengimpor TR-2 dulu. Apa yang terjadi dan bagaimana mencegahnya?
::jawab
Import TR-2 selesai dengan error (return code 8) karena class tidak bisa di-generate: tabelnya belum ada. Solusi: impor TR-1 lalu ulangi TR-2. Pencegahan: gabungkan objek yang saling tergantung dalam satu TR, atau tulis urutannya di dokumen rilis.
::end

::quiz Bagaimana cara rollback di PRD?
- Klik "revert" di STMS
+ Buat transport baru berisi versi lama, lalu import
- Hapus transport request-nya
> Tidak ada tombol rollback standar. Versi lama bisa diambil dari Version Management, lalu diangkut lagi.
::end

@@ dasar | Fondasi | Sintaks dasar ABAP | 18 | Keduanya
ABAP terlihat seperti SQL bercampur COBOL, tapi konsepnya sudah kamu kenal. Empat aturan awal:

- Setiap statement diakhiri **titik**, bukan titik koma.
- Tidak case-sensitive.
- **Spasi itu penting**. `a = b + c.` benar, `a=b+c.` salah. Kurung method juga butuh spasi: `foo( x )`.
- Komentar: `*` di kolom pertama, atau `"` di tengah baris.

## Variabel dan tipe

```abap
" Deklarasi klasik
DATA lv_nama   TYPE string.
DATA lv_jumlah TYPE i VALUE 10.
DATA lv_nilai  TYPE p LENGTH 15 DECIMALS 2.   " BigDecimal versi ABAP
DATA lv_tgl    TYPE d.                          " YYYYMMDD

" Deklarasi inline, mirip var di Java
DATA(lv_kota) = `Jakarta`.

" Konstanta dan final
CONSTANTS c_idr TYPE c LENGTH 5 VALUE 'IDR'.
FINAL(lv_tetap) = lv_jumlah * 2.               " rilis 7.57 ke atas
```

| ABAP | Java | Catatan |
|---|---|---|
| `i`, `int8` | int, long | |
| `p` (packed) | BigDecimal | Wajib untuk uang |
| `string` | String | Panjang bebas |
| `c LENGTH n` | char[] | Panjang tetap, sisa diisi spasi |
| `n LENGTH n` | - | Angka sebagai teks, contoh `0000123456` |
| `d`, `t` | LocalDate, LocalTime | Disimpan sebagai teks 8 dan 6 karakter |
| `abap_bool` | boolean | Isinya `'X'` atau `' '` |
| `x`, `xstring` | byte[] | |

Tidak ada `null` untuk variabel biasa. Setiap tipe punya **nilai awal**: 0, string kosong, `00000000`. Ceknya dengan `IS INITIAL`.

## Kondisi dan perulangan

```abap
IF lv_jumlah > 5 AND lv_kota = `Jakarta`.
  out->write( `besar` ).
ELSEIF lv_jumlah IS INITIAL.
  out->write( `kosong` ).
ELSE.
  out->write( `kecil` ).
ENDIF.

CASE lv_status.
  WHEN 'A' OR 'B'. out->write( `aktif` ).
  WHEN OTHERS.     out->write( `lain` ).
ENDCASE.

DO 3 TIMES.
  out->write( sy-index ).       " mulai dari 1
ENDDO.

WHILE lv_jumlah > 0.
  lv_jumlah -= 1.
ENDWHILE.
```

Operator pembanding: `=`, `<>`, `>`, `>=`, `<`, `<=`. Tidak ada `==` dan `!=`.

## String template

```abap
DATA(lv_msg) = |Pinjaman { lv_id } sebesar { lv_nilai DECIMALS = 2 } { c_idr }|.
DATA(lv_iso) = |{ sy-datum DATE = ISO }|.              " 2026-12-19
DATA(lv_acc) = |{ '824004' ALPHA = IN WIDTH = 10 }|.   " 0000824004
```

::warn
**Leading zero** adalah sumber bug nomor satu untuk pemula. GL account `824004` di database tersimpan sebagai `0000824004`. Data dari CSV harus diberi `ALPHA = IN` sebelum dipakai di SELECT atau BAPI. Untuk ditampilkan, pakai `ALPHA = OUT`.
::end

## Variabel sistem `sy-`

| Variabel | Isi |
|---|---|
| `sy-subrc` | Kode hasil statement terakhir. 0 = sukses |
| `sy-tabix` | Nomor baris saat LOOP |
| `sy-index` | Iterasi DO/WHILE |
| `sy-uname` | User |
| `sy-datum`, `sy-uzeit` | Tanggal dan jam server |
| `sy-mandt` | Client |

::java
`sy-subrc` mirip exit code di shell. Banyak statement ABAP **tidak melempar exception** saat gagal, hanya mengisi `sy-subrc`. Lupa mengecek berarti error lewat diam-diam.
::end

::lat Hitung angsuran
Buat class console: pokok 10.000.000, bunga 1% per bulan flat, tenor 12 bulan. Cetak angsuran per bulan untuk bulan 1 sampai 3.
::jawab
```abap
CONSTANTS c_tenor TYPE i VALUE 12.
DATA lv_pokok TYPE p LENGTH 15 DECIMALS 2 VALUE 10000000.
DATA lv_angs  TYPE p LENGTH 15 DECIMALS 2.

lv_angs = lv_pokok / c_tenor + lv_pokok * 1 / 100.

DO 3 TIMES.
  out->write( |Bulan { sy-index }: { lv_angs NUMBER = USER }| ).
ENDDO.
```
Hasil per bulan: 933333.33. Tipe `p` membulatkan otomatis saat assignment, jadi tidak perlu `RoundingMode` seperti BigDecimal.
::end

::quiz Mana yang benar?
- `IF a == b.`
+ `IF a = b.`
- `if(a=b);`
> Pembanding sama dengan adalah satu `=`, dengan spasi di kiri kanan, dan statement ditutup titik.
::end

::quiz GL account dari CSV bernilai 110100 tapi SELECT tidak menemukan datanya. Penyebab paling mungkin?
- HANA case-sensitive
+ Belum ditambah leading zero
- Kolomnya bertipe integer
> Di database nilainya 0000110100. Gunakan ALPHA = IN dengan panjang 10.
::end

@@ ddic | Fondasi | Data Dictionary: tabel, structure, data element | 16 | Keduanya
**Data Dictionary (DDIC)** adalah katalog tipe data global. Semua program memakai tipe dari sini, jadi label, panjang field, dan validasinya konsisten.

## Tiga lapis tipe

1. **Domain**: tipe teknis dan nilai yang boleh. Contoh `ZD_STATUS`: CHAR 1, nilai A, P, C.
2. **Data element**: domain + arti bisnis + label. Contoh `ZE_LOAN_STATUS` dengan label "Status Pinjaman".
3. **Field** di tabel atau structure memakai data element.

::java
Domain ≈ `enum` + `@Size`. Data element ≈ value object yang membawa label i18n. Structure ≈ DTO. Tabel ≈ `@Entity`. Bedanya, di ABAP **tabel DDIC langsung menjadi tipe data**, jadi tidak perlu ORM mapping.
::end

## Membuat tabel di ADT

```abap
@EndUserText.label : 'Header pinjaman'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zloan_hdr {
  key client            : abap.clnt not null;
  key loan_id           : abap.numc(10) not null;
  customer_name         : abap.char(80);
  status                : abap.char(1);
  @Semantics.amount.currencyCode : 'zloan_hdr.currency'
  principal             : abap.curr(15,2);
  currency              : abap.cuky;
  start_date            : abap.dats;
  created_by            : abp_creation_user;
  created_at            : abp_creation_tstmpl;
  last_changed_by       : abp_locinst_lastchange_user;
  last_changed_at       : abp_lastchange_tstmpl;
}
```

Hal penting:

- Field pertama `client` membuat tabel terpisah per client.
- Field uang (`curr`) **wajib** punya pasangan field mata uang (`cuky`). Field jumlah (`quan`) wajib punya satuan (`unit`).
- Delivery class `A` = data aplikasi, `C` = konfigurasi yang ikut transport.
- Activate = `CREATE TABLE` atau `ALTER TABLE` otomatis di HANA. Tidak perlu Flyway.

::warn
**Jebakan Rupiah.** IDR umumnya dikonfigurasi 0 desimal di tabel `TCURX`, sedangkan kolom `CURR` punya 2 desimal. Akibatnya Rp1.000.000 tersimpan di database sebagai `10000.00`. SAP menampilkannya benar asal kamu memformat dengan mata uang: `|{ lv_amt CURRENCY = 'IDR' }|`. Kalau kamu ekspor kolom mentah ke CSV atau ke Java, nilainya akan 100 kali lebih kecil.
::end

## Structure dan table type

```abap
" Structure lokal = class data kecil
TYPES: BEGIN OF ty_angsuran,
         ke     TYPE i,
         jatuh  TYPE d,
         nilai  TYPE zloan_hdr-principal,   " ambil tipe dari tabel
       END OF ty_angsuran,
       tt_angsuran TYPE STANDARD TABLE OF ty_angsuran WITH EMPTY KEY.

DATA ls_loan TYPE zloan_hdr.                 " satu baris tabel
ls_loan-customer_name = 'Budi'.              " akses field pakai tanda minus
```

## Melihat isi tabel

- `SE16N`: lihat data tabel, seperti DBeaver.
- `SE11`: lihat definisi tabel.
- Di ADT: buka tabel lalu tekan `F8` untuk data preview.
- `SM30`: edit tabel konfigurasi yang punya maintenance dialog.

::lat Rancang tabel detail
Buat tabel `ZLOAN_ITM` untuk jadwal angsuran: nomor pinjaman, angsuran ke-, jatuh tempo, pokok, bunga, mata uang, status bayar. Tentukan key-nya.
::jawab
```abap
define table zloan_itm {
  key client         : abap.clnt not null;
  key loan_id        : abap.numc(10) not null;
  key installment_no : abap.numc(3) not null;
  due_date           : abap.dats;
  @Semantics.amount.currencyCode : 'zloan_itm.currency'
  principal          : abap.curr(15,2);
  @Semantics.amount.currencyCode : 'zloan_itm.currency'
  interest           : abap.curr(15,2);
  currency           : abap.cuky;
  paid               : abap.char(1);
}
```
Key gabungan client + loan_id + installment_no. Di ABAP composite key itu normal, tidak perlu surrogate ID. Untuk objek RAP baru, UUID lebih disarankan.
::end

::quiz Kenapa field CURR harus punya pasangan CUKY?
- Supaya bisa dijumlahkan
+ Karena jumlah desimal tergantung mata uangnya
- Karena HANA tidak punya tipe decimal
> Nilai tanpa mata uang tidak bisa ditafsirkan, khususnya untuk IDR dan JPY yang tanpa desimal.
::end

::quiz IDR di kolom CURR tersimpan 25000.00. Nilai sebenarnya (TCURX = 0 desimal)?
- Rp25.000
+ Rp2.500.000
- Rp250
> Penyimpanan selalu bergeser 2 digit: 25000.00 dibaca tanpa titik desimal menjadi 2.500.000.
::end

@@ itab | Fondasi | Internal table: List, Map, dan Stream versi ABAP | 18 | Keduanya
Internal table adalah koleksi di memori. Ini struktur data yang paling sering kamu pakai. Tidak ada `ArrayList` atau `HashMap` terpisah, semuanya internal table dengan jenis berbeda.

| Jenis | Java | Kapan |
|---|---|---|
| `STANDARD TABLE` | ArrayList | Default, diproses berurutan |
| `SORTED TABLE` | TreeMap | Butuh urut dan sering dicari sebagian key |
| `HASHED TABLE` | HashMap | Data banyak, dicari dengan key lengkap |

```abap
TYPES: BEGIN OF ty_loan,
         id     TYPE n LENGTH 10,
         nama   TYPE string,
         nilai  TYPE p LENGTH 15 DECIMALS 2,
         status TYPE c LENGTH 1,
       END OF ty_loan.

DATA lt_loan TYPE STANDARD TABLE OF ty_loan WITH EMPTY KEY.
DATA lt_map  TYPE HASHED TABLE OF ty_loan WITH UNIQUE KEY id.
```

## Operasi dasar

```abap
" Isi, seperti List.of(...)
lt_loan = VALUE #( ( id = '1' nama = `Budi` nilai = 500 status = 'A' )
                   ( id = '2' nama = `Sari` nilai = 900 status = 'C' ) ).

" Tambah
APPEND VALUE #( id = '3' nama = `Tono` nilai = 700 status = 'A' ) TO lt_loan.
INSERT VALUE #( id = '3' ) INTO TABLE lt_map.      " untuk sorted dan hashed

" Iterasi
LOOP AT lt_loan INTO DATA(ls_loan) WHERE status = 'A'.
  out->write( |{ sy-tabix } { ls_loan-nama }| ).
ENDLOOP.

" Ubah isi baris langsung lewat field symbol (seperti reference)
LOOP AT lt_loan ASSIGNING FIELD-SYMBOL(<loan>).
  <loan>-nilai = <loan>-nilai * 2.
ENDLOOP.

" Ambil satu baris
DATA(ls_satu) = lt_loan[ id = '2' ].          " exception kalau tidak ada
DATA(ls_opt)  = VALUE #( lt_loan[ id = '9' ] OPTIONAL ).  " kosong kalau tidak ada
IF line_exists( lt_loan[ id = '1' ] ).
  out->write( `ada` ).
ENDIF.

" Hapus, urut, hitung
DELETE lt_loan WHERE status = 'C'.
SORT lt_loan BY nilai DESCENDING nama.
DATA(lv_n) = lines( lt_loan ).
```

::java
- `INTO DATA(ls)` menyalin baris. Mengubah `ls` **tidak** mengubah tabel. Ini beda dengan Java, di mana list berisi reference.
- `ASSIGNING <fs>` menunjuk langsung ke baris. Mengubahnya mengubah tabel.
- Index mulai dari **1**.
- Assignment `lt_b = lt_a` menghasilkan salinan secara logika (deep copy), bukan reference.
::end

## Pembacaan cara klasik

Kamu akan banyak menemui ini di kode lama:

```abap
READ TABLE lt_loan INTO ls_loan WITH KEY id = '1'.
IF sy-subrc = 0.
  " ketemu
ENDIF.
```

## Performa

`READ` atau `LOOP ... WHERE` pada standard table adalah pencarian linear, O(n). Kalau ada di dalam LOOP lain jadi O(n²). Dengan 100 ribu baris, program bisa jalan berjam-jam. Pakai hashed/sorted table, atau secondary key:

```abap
DATA lt_item TYPE STANDARD TABLE OF ty_loan WITH EMPTY KEY
             WITH NON-UNIQUE SORTED KEY by_status COMPONENTS status.

LOOP AT lt_item INTO DATA(ls_item) USING KEY by_status WHERE status = 'A'.
ENDLOOP.
```

::lat Gabungkan dua tabel
Ada `lt_header` (10.000 baris) dan `lt_item` (200.000 baris). Untuk tiap header, jumlahkan nilai item-nya. Apa jenis tabel yang tepat untuk `lt_item`?
::jawab
Sorted table dengan non-unique key `header_id`:
```abap
DATA lt_item TYPE SORTED TABLE OF ty_item WITH NON-UNIQUE KEY header_id.

LOOP AT lt_header ASSIGNING FIELD-SYMBOL(<hdr>).
  LOOP AT lt_item INTO DATA(ls_item) WHERE header_id = <hdr>-id.
    <hdr>-total += ls_item-nilai.
  ENDLOOP.
ENDLOOP.
```
Dengan sorted key, loop dalam langsung lompat ke baris yang cocok. Lebih baik lagi: hitung dengan `SUM ... GROUP BY` di database (lihat bab code pushdown).
::end

::quiz Kamu mengubah `ls_loan-nilai` di dalam `LOOP AT lt_loan INTO ls_loan`. Isi `lt_loan`?
- Ikut berubah
+ Tidak berubah
- Dump
> INTO membuat salinan. Pakai ASSIGNING FIELD-SYMBOL atau MODIFY untuk mengubah tabel.
::end

::quiz `lt_loan[ id = '99' ]` padahal tidak ada. Hasilnya?
- Mengembalikan null
- sy-subrc = 4
+ Exception CX_SY_ITAB_LINE_NOT_FOUND
> Table expression melempar exception. Pakai OPTIONAL, line_exists, atau TRY/CATCH.
::end

@@ modern | Fondasi | Ekspresi ABAP modern | 16 | Keduanya
Sejak 7.40 ABAP punya ekspresi yang membuat kode jauh lebih pendek. Kalau kode lama terlihat seperti Java 1.4, gaya ini setara Java 17.

## VALUE dan CORRESPONDING

```abap
" VALUE: builder untuk structure dan table
DATA(ls) = VALUE ty_loan( id = '1' nama = `Budi` ).

" BASE: tambah ke isi lama
lt_loan = VALUE #( BASE lt_loan ( id = '4' nama = `Rina` ) ).

" CORRESPONDING: MapStruct bawaan
DATA(ls_dto) = CORRESPONDING ty_dto( ls_loan MAPPING nama_nasabah = nama
                                             EXCEPT status ).
```

Tanda `#` artinya "tebak tipenya dari konteks", mirip diamond `<>` di Java.

## COND, SWITCH, CONV

```abap
DATA(lv_label) = COND string( WHEN lv_nilai > 1000 THEN `besar`
                              WHEN lv_nilai > 100  THEN `sedang`
                              ELSE `kecil` ).

DATA(lv_teks) = SWITCH string( ls_loan-status
                  WHEN 'A' THEN `Aktif`
                  WHEN 'C' THEN `Lunas`
                  ELSE THROW zcx_loan_error( ) ).

DATA(lv_int) = CONV i( '42' ).
```

## FOR, FILTER, REDUCE: Stream API

```abap
" map()
DATA(lt_nama) = VALUE string_table( FOR ls IN lt_loan ( ls-nama ) ).

" filter().map()
DATA(lt_aktif) = VALUE string_table( FOR ls IN lt_loan WHERE ( status = 'A' )
                                     ( |{ ls-id }-{ ls-nama }| ) ).

" reduce(): total
DATA(lv_total) = REDUCE decfloat34( INIT t = CONV decfloat34( 0 )
                                    FOR ls IN lt_loan
                                    NEXT t = t + ls-nilai ).
```

`FILTER #( ... )` juga ada, tapi butuh sorted atau hashed key.

## Group by di internal table

```abap
LOOP AT lt_loan INTO DATA(ls_l)
     GROUP BY ( status = ls_l-status jumlah = GROUP SIZE )
     INTO DATA(ls_grp).
  out->write( |Status { ls_grp-status }: { ls_grp-jumlah } pinjaman| ).
  LOOP AT GROUP ls_grp INTO DATA(ls_member).
    out->write( |  - { ls_member-nama }| ).
  ENDLOOP.
ENDLOOP.
```

Ini `Collectors.groupingBy` versi ABAP.

## Chaining

```abap
DATA(lv_hasil) = to_upper( condense( lv_input ) ).
NEW zcl_loan_service( )->approve( iv_id = '1' )->notify( ).
IF xsdbool( lv_a > lv_b ) = abap_true.
ENDIF.
```

::warn
Jangan memakai ekspresi bertumpuk hanya supaya terlihat pendek. Debugger ABAP berhenti per statement, jadi satu `REDUCE` 15 baris sulit di-debug. Kalau lebih dari dua tingkat, pecah.
::end

::lat Ubah kode lama
Tulis ulang dengan satu ekspresi:
```abap
DATA lt_id TYPE TABLE OF string.
DATA lv_id TYPE string.
LOOP AT lt_loan INTO ls_loan.
  IF ls_loan-nilai > 600.
    lv_id = ls_loan-id.
    APPEND lv_id TO lt_id.
  ENDIF.
ENDLOOP.
```
::jawab
```abap
DATA(lt_id) = VALUE string_table( FOR ls IN lt_loan WHERE ( nilai > 600 )
                                  ( CONV string( ls-id ) ) ).
```
::end

::quiz CORRESPONDING paling mirip dengan apa?
- Jackson ObjectMapper
+ MapStruct / BeanUtils.copyProperties
- Optional.map
> Menyalin field yang namanya sama, dengan opsi MAPPING dan EXCEPT.
::end

@@ sql | Fondasi | ABAP SQL untuk yang biasa JPA | 18 | Keduanya
Di ABAP, SQL adalah **bagian dari bahasa**. Tidak ada string query, tidak ada JDBC, syntax dicek saat compile.

```abap
" findAll dengan filter
SELECT FROM zloan_hdr
  FIELDS loan_id, customer_name, principal, currency
  WHERE status = @lv_status
    AND start_date BETWEEN @lv_from AND @lv_to
  ORDER BY principal DESCENDING
  INTO TABLE @DATA(lt_loan)
  UP TO 100 ROWS.

" findById
SELECT SINGLE FROM zloan_hdr
  FIELDS *
  WHERE loan_id = @lv_id
  INTO @DATA(ls_loan).
IF sy-subrc <> 0.
  " tidak ketemu
ENDIF.

" existsBy
SELECT SINGLE @abap_true FROM zloan_hdr
  WHERE loan_id = @lv_id INTO @DATA(lv_ada).
```

Tanda `@` menandai variabel ABAP di dalam SQL (host variable). Aman dari SQL injection karena selalu jadi bind parameter.

## Join dan agregasi

```abap
SELECT FROM zloan_hdr AS h
  INNER JOIN zloan_itm AS i ON i~loan_id = h~loan_id
  FIELDS h~loan_id,
         h~customer_name,
         SUM( i~interest )            AS total_bunga,
         COUNT( * )                   AS jml_angsuran,
         CASE h~status WHEN 'A' THEN 'Aktif' ELSE 'Lain' END AS status_txt
  WHERE i~paid = @abap_false
  GROUP BY h~loan_id, h~customer_name, h~status
  HAVING SUM( i~interest ) > 0
  INTO TABLE @DATA(lt_rekap).
```

Kolom dengan alias tabel memakai `~`, bukan titik.

## Tulis data

```abap
INSERT zloan_hdr FROM @ls_loan.
INSERT zloan_hdr FROM TABLE @lt_loan.       " batch insert
UPDATE zloan_hdr SET status = 'C' WHERE loan_id = @lv_id.
MODIFY zloan_hdr FROM TABLE @lt_loan.       " upsert
DELETE FROM zloan_hdr WHERE loan_id = @lv_id.

IF sy-subrc = 0.
  COMMIT WORK.
ELSE.
  ROLLBACK WORK.
ENDIF.
```

::warn
**Jangan pernah INSERT/UPDATE langsung ke tabel standar SAP** (`BKPF`, `ACDOCA`, `MARA`, dan lainnya). Satu jurnal menyentuh banyak tabel dan aturan. Selalu lewat BAPI atau API resmi. Untuk tabel Z sendiri boleh.
::end

## N+1 dan FOR ALL ENTRIES

Pola buruk yang sama dengan JPA: SELECT di dalam LOOP. Solusi klasik:

```abap
IF lt_loan IS NOT INITIAL.                  " WAJIB dicek
  SELECT FROM zloan_itm
    FIELDS loan_id, installment_no, interest
    FOR ALL ENTRIES IN @lt_loan
    WHERE loan_id = @lt_loan-loan_id
    INTO TABLE @DATA(lt_item).
ENDIF.
```

Kalau tabel driver kosong, kondisi WHERE diabaikan dan **seluruh tabel terbaca**. Ini bug produksi klasik. `FOR ALL ENTRIES` juga membuang baris duplikat dari hasil. Di HANA, lebih baik pakai JOIN atau CDS.

## Range: filter dinamis

```abap
DATA lr_status TYPE RANGE OF zloan_hdr-status.
lr_status = VALUE #( ( sign = 'I' option = 'EQ' low = 'A' )
                     ( sign = 'I' option = 'EQ' low = 'P' ) ).
SELECT FROM zloan_hdr FIELDS * WHERE status IN @lr_status INTO TABLE @DATA(lt_r).
```

Range kosong berarti "semua". Mirip `Specification` yang tidak menambah predicate.

::java
| JPA | ABAP SQL |
|---|---|
| Persistence context | Tidak ada. Selalu ke DB |
| Dirty checking | Tidak ada. UPDATE eksplisit |
| `@Transactional` | COMMIT WORK / ROLLBACK WORK |
| Pageable | `UP TO n ROWS OFFSET m` |
| Second level cache | Table buffering di DDIC |
::end

## Latihan dengan flight model

Hampir semua buku dan tutorial ABAP memakai *flight model*: tabel maskapai, rute, penerbangan, dan booking. Perannya seperti PetClinic di dunia Spring. Playground di sini punya tabel dengan nama dan field yang sama, jadi contoh dari tutorial SAP bisa langsung dicoba.

| Tabel | Isi | Kunci | Padanan JPA |
|---|---|---|---|
| `SCARR` | Maskapai dan mata uangnya | `CARRID` | `@Entity Carrier` |
| `SPFLI` | Rute tetap, misalnya GA 0402 Jakarta ke Denpasar | `CARRID`, `CONNID` | `@ManyToOne Carrier` |
| `SFLIGHT` | Satu penerbangan pada satu tanggal, kapasitas, kursi terisi | `CARRID`, `CONNID`, `FLDATE` | composite key `@IdClass` |
| `SBOOK` | Satu booking satu penumpang | `CARRID`, `CONNID`, `FLDATE`, `BOOKID` | `@ManyToOne Flight` |
| `SCUSTOM` | Pelanggan dan diskonnya | `ID` | `@Entity Customer` |

Kursi terisi di `SFLIGHT` (`SEATSOCC` ekonomi, `SEATSOCC_B` bisnis, `SEATSOCC_F` first) selalu sama dengan jumlah booking yang tidak batal di `SBOOK`. Kamu bisa mencocokkannya sendiri dengan `COUNT(*)`.

```abap
" Penerbangan Garuda yang belum berangkat, beserta nama maskapainya
SELECT FROM sflight AS f
  INNER JOIN scarr AS c ON c~carrid = f~carrid
  FIELDS c~carrname, f~connid, f~fldate,
         f~seatsocc + f~seatsocc_b + f~seatsocc_f AS terisi
  WHERE f~carrid = 'GA'
    AND f~fldate >= @sy-datum
  ORDER BY f~fldate
  INTO TABLE @DATA(lt_flight).
```

::warn
**Mata uang tanpa desimal.** Seperti di SAP asli, harga IDR dan JPY di kolom `CURR` tersimpan dibagi 100. Harga GA 0402 sebesar Rp1.450.000 tersimpan `14500.00`. Selalu tampilkan dengan `|{ price CURRENCY = currency }|`, dan jangan menjumlahkan nilai dari mata uang berbeda.
::end

Perbedaan dengan sistem asli: tabel di sini tidak punya kolom `MANDT`, kapasitas pesawat diperkecil supaya datanya ringan, dan semua jadwal serta pelanggan adalah data contoh. Coba contoh *Flight model* di [editor bebas](#bebas), lalu kerjakan soal kode di bawah.

::lat Perbaiki query
```abap
LOOP AT lt_loan INTO DATA(ls).
  SELECT SUM( interest ) FROM zloan_itm
    WHERE loan_id = @ls-loan_id INTO @DATA(lv_sum).
ENDLOOP.
```
::jawab
Satu query untuk semuanya:
```abap
SELECT FROM zloan_itm AS i
  INNER JOIN zloan_hdr AS h ON h~loan_id = i~loan_id
  FIELDS i~loan_id, SUM( i~interest ) AS total
  WHERE h~status = 'A'
  GROUP BY i~loan_id
  INTO TABLE @DATA(lt_sum).
```
::end

::quiz `FOR ALL ENTRIES IN @lt_x` dijalankan saat lt_x kosong. Apa yang terjadi?
- Tidak ada data yang dibaca
+ Semua baris tabel dibaca
- Syntax error
> Selalu bungkus dengan IF lt_x IS NOT INITIAL.
::end

::quiz Kenapa tidak boleh UPDATE BKPF langsung?
- Karena kecepatannya lambat
+ Karena merusak konsistensi antar tabel dan jejak audit
- Karena ABAP SQL tidak mengenal BKPF
> Dokumen akuntansi tersebar di beberapa tabel dan punya validasi. Gunakan API resmi.
::end

@@ oop | Fondasi | OOP: class, interface, dan dependency injection | 16 | Keduanya
OOP ABAP mirip Java: class, interface, inheritance tunggal, abstract, final. Bedanya, **definisi dan implementasi dipisah** seperti C++.

```abap
INTERFACE zif_loan_repo PUBLIC.
  TYPES tt_loan TYPE STANDARD TABLE OF zloan_hdr WITH EMPTY KEY.
  METHODS find_active RETURNING VALUE(rt_loan) TYPE tt_loan.
ENDINTERFACE.

CLASS zcl_loan_service DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    METHODS constructor
      IMPORTING io_repo TYPE REF TO zif_loan_repo OPTIONAL.
    METHODS total_active
      RETURNING VALUE(rv_total) TYPE zloan_hdr-principal
      RAISING   zcx_loan_error.
  PRIVATE SECTION.
    DATA mo_repo TYPE REF TO zif_loan_repo.
ENDCLASS.

CLASS zcl_loan_service IMPLEMENTATION.
  METHOD constructor.
    mo_repo = COND #( WHEN io_repo IS BOUND THEN io_repo
                      ELSE NEW zcl_loan_repo_db( ) ).
  ENDMETHOD.

  METHOD total_active.
    LOOP AT mo_repo->find_active( ) INTO DATA(ls_loan).
      rv_total += ls_loan-principal.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

| Java | ABAP |
|---|---|
| `obj.method()` | `obj->method( )` |
| `Class.staticMethod()` | `zcl_x=>static_method( )` |
| `new Foo(x)` | `NEW zcl_foo( x )` |
| `this.repo` | `mo_repo` atau `me->mo_repo` |
| `static` | `CLASS-METHODS`, `CLASS-DATA` |
| implements | `INTERFACES zif_x` |
| method interface | `zif_x~method` |
| `instanceof` | `IS INSTANCE OF` |
| cast | `CAST zcl_x( lo_obj )` |
| `null` | `IS BOUND` / `IS NOT BOUND` |

## Parameter

- `IMPORTING`: masukan, tidak boleh diubah.
- `RETURNING VALUE(...)`: satu nilai balik. Selalu utamakan ini.
- `EXPORTING`: banyak nilai keluaran, banyak di kode lama.
- `CHANGING`: masuk dan keluar.

## Dependency injection tanpa Spring

Tidak ada container bawaan. Pola yang umum:

1. **Constructor injection** dengan default, seperti contoh di atas.
2. **Factory class** dengan `CREATE PRIVATE` dan method `get_instance( )`.
3. **Injector untuk test** yang mengganti instance di factory.

```abap
CLASS zcl_loan_factory DEFINITION PUBLIC FINAL CREATE PRIVATE.
  PUBLIC SECTION.
    CLASS-METHODS get_repo RETURNING VALUE(ro_repo) TYPE REF TO zif_loan_repo.
    CLASS-METHODS set_repo IMPORTING io_repo TYPE REF TO zif_loan_repo.
  PRIVATE SECTION.
    CLASS-DATA go_repo TYPE REF TO zif_loan_repo.
ENDCLASS.
```

::java
Variabel static (`CLASS-DATA`) hidup **per sesi user**, bukan per server. Singleton di ABAP tidak dibagi antar user. Untuk berbagi data antar sesi pakai database, shared memory object, atau table buffering.
::end

## Local class

Di dalam global class kamu bisa membuat local class (tab "Local Types" di ADT), mirip inner class private. Test class juga ditaruh di sana.

::lat Service dengan interface
Buat `ZIF_INTEREST_CALC` dengan method `calculate( iv_principal ) → rv_interest`, lalu dua implementasi: flat 1% dan gratis. Service memilih lewat constructor.
::jawab
```abap
INTERFACE zif_interest_calc PUBLIC.
  TYPES ty_amt TYPE p LENGTH 15 DECIMALS 2.
  METHODS calculate IMPORTING iv_principal       TYPE ty_amt
                    RETURNING VALUE(rv_interest) TYPE ty_amt.
ENDINTERFACE.

CLASS zcl_interest_flat DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES zif_interest_calc.
ENDCLASS.
CLASS zcl_interest_flat IMPLEMENTATION.
  METHOD zif_interest_calc~calculate.
    rv_interest = iv_principal / 100.
  ENDMETHOD.
ENDCLASS.
```
Strategy pattern yang sama persis dengan Java. Implementasi "gratis" cukup mengembalikan nilai awal (method kosong).
::end

::quiz Singleton lewat CLASS-DATA di ABAP dibagi ke siapa?
- Semua user di server
+ Hanya sesi yang sama
- Semua server di cluster
> Setiap sesi punya memori sendiri. Ini beda besar dengan bean singleton Spring.
::end

@@ exception | Fondasi | Exception, message, dan sy-subrc | 12 | Keduanya
Ada tiga gaya error handling dan kamu akan menemui semuanya dalam satu program.

## 1. Class-based exception (pakai ini)

```abap
TRY.
    lo_service->approve( '0000000001' ).
  CATCH zcx_loan_error INTO DATA(lx).
    out->write( lx->get_text( ) ).
  CATCH cx_root INTO DATA(lx_any).         " Throwable
    out->write( lx_any->get_text( ) ).
  CLEANUP.
    " jalan kalau exception diteruskan ke atas
ENDTRY.

RAISE EXCEPTION NEW zcx_loan_error( textid = zcx_loan_error=>not_found
                                    loan_id = lv_id ).
```

| Superclass | Java |
|---|---|
| `CX_STATIC_CHECK` | Checked exception. Harus ditulis di RAISING |
| `CX_DYNAMIC_CHECK` | Hampir seperti RuntimeException, dicek saat terjadi |
| `CX_NO_CHECK` | Unchecked penuh |

Exception yang tidak tertangkap membuat **short dump**, tercatat di `ST22`. Ini stack trace versi SAP, jauh lebih detail: ada isi variabel dan potongan source.

## 2. sy-subrc

```abap
SELECT SINGLE ... .
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_loan_error( ).
ENDIF.
```

Umum: 0 sukses, 4 tidak ketemu atau peringatan, 8 ke atas error. Cek **segera** setelah statement, karena statement berikutnya menimpanya.

## 3. Message

Pesan ke user disimpan di **message class** (`SE91`), bukan hardcode. Formatnya: class + nomor + tipe.

```abap
MESSAGE e001(zloan) WITH lv_id INTO DATA(lv_text).
```

| Tipe | Arti |
|---|---|
| S | Success |
| I | Info |
| W | Warning |
| E | Error |
| A | Abort |
| X | Sengaja dump |

Message class ≈ `messages.properties`, lengkap dengan terjemahan. Kalau user mengirim "error F5 702", artinya message class `F5` nomor `702`. Buka di `SE91` untuk membaca teks dan penjelasannya. Ini trik debugging yang sangat berguna.

::lat Bungkus error
BAPI mengembalikan tabel `lt_return` bertipe `BAPIRET2` (field `type`, `id`, `number`, `message`). Tulis kode yang melempar exception kalau ada tipe E atau A.
::jawab
```abap
DATA lv_text TYPE string.
LOOP AT lt_return INTO DATA(ls_ret) WHERE type = 'E' OR type = 'A' OR type = 'X'.
  lv_text = |{ lv_text }{ ls_ret-id }{ ls_ret-number } { ls_ret-message }; |.
ENDLOOP.
IF lv_text IS NOT INITIAL.
  RAISE EXCEPTION NEW zcx_loan_error( reason = lv_text ).
ENDIF.
```
`lv_text` dideklarasikan di atas LOOP karena ikut dibaca di ekspresinya sendiri. Kumpulkan **semua** pesan, jangan hanya yang pertama, karena pesan pertama sering umum ("Error in document").
::end

::quiz User melaporkan "Error ZL 015". Langkah tercepat?
- Cari teks ZL 015 di Google
+ Buka SE91, message class ZL, nomor 015, lalu where-used
- Restart server
> Dari where-used kamu langsung menemukan program yang memunculkan pesan itu.
::end

@@ modular | Fondasi | Function module, BAPI, dan transaksi (LUW) | 16 | Klasik
## Function module

Sebelum OOP, kode reusable ditulis sebagai **function module (FM)** di dalam **function group**. Dilihat di `SE37`. FM masih ada di mana-mana.

```abap
CALL FUNCTION 'Z_GET_LOAN'
  EXPORTING  iv_loan_id = lv_id
  IMPORTING  es_loan    = ls_loan
  EXCEPTIONS not_found  = 1
             OTHERS     = 2.
IF sy-subrc <> 0.
  " tangani
ENDIF.
```

`SE37` bisa langsung mengeksekusi FM dengan input manual, seperti Postman untuk fungsi.

## RFC dan BAPI

- **RFC** (Remote Function Call): FM yang dicentang *Remote-Enabled*, bisa dipanggil dari luar. Ini gRPC-nya SAP.
- **BAPI**: FM RFC resmi dari SAP dengan kontrak stabil. Contoh `BAPI_ACC_DOCUMENT_POST`.

Jenis pemanggilan:

| Jenis | Perilaku |
|---|---|
| sRFC | Sinkron, tunggu jawaban |
| aRFC (`STARTING NEW TASK`) | Asinkron, untuk paralel |
| tRFC / qRFC | Dijamin sekali, dan berurutan untuk qRFC |
| bgRFC | Pengganti modern tRFC/qRFC |

## LUW: @Transactional versi SAP

**SAP LUW** (Logical Unit of Work) adalah satu transaksi bisnis. Berakhir di `COMMIT WORK` atau `ROLLBACK WORK`.

::java
Di Spring, proxy yang melakukan commit. Di ABAP, **kamu** yang menentukan. Aturannya: method atau class jangan COMMIT sendiri. Biarkan pemanggil paling luar yang commit. BAPI juga begitu: tidak commit sendiri, kamu wajib memanggil `BAPI_TRANSACTION_COMMIT`.
::end

```abap
CALL FUNCTION 'BAPI_XXX' TABLES return = lt_return.

IF line_exists( lt_return[ type = 'E' ] ) OR line_exists( lt_return[ type = 'A' ] ).
  CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
ELSE.
  CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
ENDIF.
```

## Update task

Banyak transaksi standar menulis ke DB secara asinkron lewat **update work process** (`CALL FUNCTION ... IN UPDATE TASK`). Fungsi baru berjalan saat `COMMIT WORK`. Karena itu:

- `wait = abap_true` penting kalau kamu langsung membaca hasilnya.
- Kalau update gagal, user tidak selalu tahu. Cek di `SM13`.

::warn
**Implicit commit** terjadi saat pemanggilan sRFC/HTTP, `WAIT`, atau pergantian layar. Data yang sudah di-INSERT bisa ter-commit di tengah proses tanpa kamu minta. Jangan memanggil service luar di antara INSERT dan COMMIT.
::end

::lat Urutan yang benar
Susun: (a) COMMIT, (b) panggil API notifikasi eksternal, (c) insert tabel Z, (d) BAPI posting, (e) cek RETURN.
::jawab
d → e → c → a → b. Posting dan insert tabel Z ada di satu LUW, commit sekali, baru panggil sistem luar. Kalau notifikasi gagal, data tetap konsisten dan notifikasi bisa diulang. Idenya sama dengan outbox pattern.
::end

::quiz BAPI posting sukses dan mengembalikan nomor dokumen, tapi dokumennya tidak ada di FB03. Penyebab?
- Client salah
+ Lupa BAPI_TRANSACTION_COMMIT
- HANA sedang cache
> Nomor dokumen sudah diambil tapi data belum ditulis. Ini kesalahan paling umum saat pertama memakai BAPI.
::end

@@ classic | Fondasi | Membaca kode klasik: report, ALV, dynpro | 14 | Klasik
Sebagian besar kode di sistem lama berbentuk **report**. Kamu tidak disarankan membuat yang baru dengan gaya ini, tapi wajib bisa membacanya.

```abap
REPORT zfi_loan_list.

TABLES zloan_hdr.

PARAMETERS     p_bukrs TYPE bukrs OBLIGATORY DEFAULT '1000'.
SELECT-OPTIONS s_date  FOR zloan_hdr-start_date.
PARAMETERS     p_test  AS CHECKBOX DEFAULT 'X'.

INITIALIZATION.
  " isi default

AT SELECTION-SCREEN.
  " validasi input

START-OF-SELECTION.
  PERFORM get_data.
  PERFORM show_alv.

FORM get_data.
  SELECT * FROM zloan_hdr INTO TABLE @gt_loan WHERE start_date IN @s_date.
ENDFORM.

FORM show_alv.
  cl_salv_table=>factory( IMPORTING r_salv_table = DATA(lo_alv)
                          CHANGING  t_table      = gt_loan ).
  lo_alv->get_functions( )->set_all( ).
  lo_alv->display( ).
ENDFORM.
```

| Elemen | Padanan |
|---|---|
| `PARAMETERS` | `@RequestParam` tunggal |
| `SELECT-OPTIONS` | Filter rentang, hasilnya range table |
| Event `START-OF-SELECTION` | Isi method controller |
| `FORM` / `PERFORM` | Method prosedural, sudah usang |
| ALV | Data grid dengan sort, filter, ekspor Excel |
| Dynpro (`SE51`, PBO/PAI) | Halaman server-side rendering |
| Variant | Parameter tersimpan, dipakai job |
| T-code (`SE93`) | Route URL |

## Cara membaca program lama

1. Cari T-code → `SE93` untuk tahu nama programnya.
2. Buka program, cari `START-OF-SELECTION`.
3. Ikuti `PERFORM`. Di ADT, F3 untuk lompat.
4. Cari `SELECT`, `CALL FUNCTION`, dan `MODIFY` untuk tahu data apa yang dibaca dan ditulis.
5. Program sering dipecah ke `INCLUDE`, biasanya TOP (variabel global), F01 (form), O01/I01 (layar).

::java
Variabel global di `TOP` include dipakai di semua FORM. Anggap program lama sebagai satu class 5.000 baris dengan semua field public. Refactor bertahap: pindahkan logika ke class baru, biarkan report hanya memanggil.
::end

## Pola report yang sehat

```abap
REPORT zfi_loan_list.
PARAMETERS p_bukrs TYPE bukrs OBLIGATORY.

START-OF-SELECTION.
  TRY.
      NEW zcl_loan_list_app( )->run( p_bukrs ).
    CATCH zcx_loan_error INTO DATA(lx).
      MESSAGE lx->get_text( ) TYPE 'E'.
  ENDTRY.
```

Report jadi "controller" tipis. Logikanya bisa di-unit test dan nanti dipakai ulang oleh RAP.

::lat Bedah satu program
Ambil satu report Z di sistem kantormu. Catat: T-code, tabel yang dibaca, tabel yang ditulis, BAPI yang dipanggil.
::jawab
Tips cepat: di `SE38`/ADT gunakan pencarian `CALL FUNCTION`, `SELECT`, `UPDATE`, `MODIFY`. Alternatif: jalankan dengan trace `ST05` aktif, lalu lihat daftar tabel yang tersentuh. Itu lebih cepat daripada membaca 5.000 baris.
::end

::quiz SELECT-OPTIONS s_date yang dikosongkan user akan...
- Tidak mengembalikan data
+ Mengembalikan semua tanggal
- Error
> Range kosong berarti tanpa batasan. Untuk tabel besar, jadikan OBLIGATORY.
::end

@@ debug | Fondasi | Debugging dan analisis error | 12 | Keduanya
## Debugger ADT

- Klik dua kali di margin kiri untuk breakpoint.
- `F5` masuk, `F6` lewati, `F7` keluar dari method, `F8` lanjut.
- Breakpoint di ADT adalah **external breakpoint**: berlaku untuk user-mu juga saat request datang dari Fiori, RFC, atau HTTP.
- Bisa kondisional: `lv_id = '0000000005'`.

## Debugger SAP GUI

- Ketik `/h` di kotak T-code lalu Enter, aksi berikutnya masuk debugger.
- Job background: di `SM37` pilih job, ketik `JDBG`, Enter.
- Watchpoint: berhenti saat nilai variabel berubah.

::java
Debug di ABAP menahan satu work process di server bersama. Jangan tinggalkan debugger terbuka di DEV, apalagi QAS. Di PRD, debug dengan hak ubah variabel dilarang karena alasan audit.
::end

## Alat analisis

| T-code | Fungsi | Padanan |
|---|---|---|
| `ST22` | Short dump | Stack trace + heap snapshot |
| `SM21` | System log | journalctl |
| `SLG1` | Application log | Kibana untuk log aplikasi |
| `SM13` | Update gagal | Dead letter update |
| `ST05` | Trace SQL, RFC, HTTP | p6spy |
| `SAT` | Profiler | JProfiler |
| `SM50` / `SM66` | Work process aktif | Thread dump |
| `/IWFND/ERROR_LOG` | Error OData V2 | Log API gateway |

Di ADT ada **Feed Reader** yang menampilkan dump dan error gateway tanpa SAP GUI.

## Membaca dump ST22

Urutan yang efektif:

1. **Runtime error name**, misalnya `ITAB_LINE_NOT_FOUND`, `TIME_OUT`, `DBSQL_SQL_ERROR`.
2. **Source code extract**: baris dengan tanda `>>>>`.
3. **Active calls**: call stack.
4. **Chosen variables**: nilai variabel saat kejadian.

| Dump umum | Penyebab |
|---|---|
| `TIME_OUT` | Dialog melewati batas (sering 10 menit). Pindah ke background |
| `TSV_TNEW_PAGE_ALLOC_FAILED` | Memori habis, SELECT terlalu banyak |
| `CONVT_NO_NUMBER` | Teks diisi ke field angka |
| `SAPSQL_ARRAY_INSERT_DUPREC` | Insert key duplikat |
| `OBJECTS_OBJREF_NOT_ASSIGNED` | NullPointerException |

::lat Baca dump
Program upload berhenti dengan `CONVT_NO_NUMBER` pada baris `lv_amount = ls_csv-amount.` Nilai variabel `1.500.000,00`. Apa masalah dan solusinya?
::jawab
Format angka Indonesia tidak bisa langsung dikonversi. Bersihkan dulu dan tangkap exception:
```abap
DATA(lv_txt) = replace( val = ls_csv-amount sub = `.` with = `` occ = 0 ).
lv_txt = replace( val = lv_txt sub = `,` with = `.` ).
TRY.
    lv_amount = lv_txt.
  CATCH cx_sy_conversion_no_number.
    " catat baris salah, jangan hentikan seluruh file
ENDTRY.
```
Lebih baik lagi, sepakati format file: titik untuk desimal, tanpa pemisah ribuan.
::end

::quiz Error terjadi saat Fiori memanggil OData-mu. Bagaimana debug?
- Tidak bisa, harus lewat SAP GUI
+ Pasang breakpoint di ADT, lalu ulangi aksi di Fiori
- Tambah WRITE di method
> Breakpoint ADT bersifat external, berlaku untuk request HTTP dengan user yang sama.
::end
