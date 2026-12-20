@@ job | Operasional | Background job dan proses paralel | 12 | Keduanya
## Job klasik

Report + **variant** (parameter tersimpan) dijadwalkan di `SM36`, dipantau di `SM37`.

| Status | Arti |
|---|---|
| Scheduled | Dibuat, belum dirilis |
| Released | Menunggu jadwal |
| Ready | Menunggu work process |
| Active | Jalan |
| Finished | Selesai, **belum tentu benar** |
| Canceled | Dump atau error |

Job bisa dipicu oleh waktu, job lain selesai, atau **event** (`SM62`, dipicu dari luar lewat `sapevt` atau FM `BP_EVENT_RAISE`).

::java
Job ≈ `@Scheduled` + Spring Batch, tapi jadwalnya dikelola di luar kode oleh tim operasi. Output `WRITE` masuk ke **spool**, pesan `MESSAGE` masuk ke **job log**.
::end

```abap
IF sy-batch = abap_true.
  " jangan menampilkan popup atau ALV grid interaktif
ENDIF.
```

Job yang "Finished" padahal 300 jurnal gagal adalah bencana sunyi. Akhiri dengan `MESSAGE ... TYPE 'E'` kalau ada kegagalan fatal, atau kirim email/alert.

## Job modern

Di ABAP Cloud: buat **application job catalog entry** dan template, implement `if_apj_rt_exec_object` (dan `if_apj_dt_exec_object` untuk parameter). User menjadwalkan sendiri lewat aplikasi Fiori **Application Jobs**. Rilis terbaru menyederhanakan interface ini, jadi cek dokumentasi rilismu.

## bgPF

**Background Processing Framework** menjalankan satu tugas secara asinkron setelah commit, mirip `@Async` yang tahan crash:

```abap
CLASS zcl_notify_op DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_bgmc_op_single.
    METHODS constructor IMPORTING iv_loan_id TYPE string.
  PRIVATE SECTION.
    DATA mv_loan_id TYPE string.
ENDCLASS.
```

```abap
DATA(lo_proc) = cl_bgmc_process_factory=>get_default( )->create( ).
lo_proc->set_name( 'Notifikasi pinjaman'
       )->set_operation( NEW zcl_notify_op( '0000000001' ) ).
lo_proc->save_for_execution( ).
COMMIT WORK.
```

## Merancang job besar

1. Bisa diulang (restartable): simpan progres per paket.
2. Cegah dua job jalan bersamaan dengan lock.
3. Commit per paket, bukan per baris atau di akhir.
4. Catat mulai, selesai, jumlah sukses dan gagal.

::lat Job restartable
Job memproses 1 juta baris dan mati di 600 ribu. Bagaimana supaya run berikutnya lanjut?
::jawab
Beri kolom status di tabel kerja. Job selalu membaca `WHERE status = 'N'` per 5.000 baris, memproses, mengubah status, lalu commit dalam LUW yang sama. Run berikutnya otomatis melanjutkan sisa 400 ribu.
::end

::quiz Job status Finished berarti semua data berhasil?
- Ya
+ Belum tentu, hanya berarti program tidak dump
- Ya kalau tanpa spool
> Selalu cek job log, application log, dan angka rekonsiliasi.
::end

@@ lock | Operasional | Lock, number range, dan application log | 14 | Keduanya
Tiga layanan dasar yang akan kamu pakai di hampir semua program serius.

## Lock object

Lock SAP adalah **lock logis** di enqueue server, bukan row lock DB. Dibuat di `SE11` (nama wajib `EZ...`), lalu FM-nya ter-generate:

```abap
CALL FUNCTION 'ENQUEUE_EZLOAN'
  EXPORTING  loan_id        = lv_id
  EXCEPTIONS foreign_lock   = 1
             system_failure = 2
             OTHERS         = 3.
IF sy-subrc = 1.
  RAISE EXCEPTION NEW zcx_loan_error( reason = |Sedang diproses { sy-msgv1 }| ).
ENDIF.

" ... proses ...

CALL FUNCTION 'DEQUEUE_EZLOAN' EXPORTING loan_id = lv_id.
```

ABAP Cloud:

```abap
DATA(lo_lock) = cl_abap_lock_object_factory=>get_instance( iv_name = 'EZLOAN' ).
lo_lock->enqueue( it_parameter = VALUE #( ( name = 'LOAN_ID' value = REF #( lv_id ) ) ) ).
```

::java
Mirip distributed lock Redis (Redisson). Semua pihak harus sepakat memakainya: program yang langsung UPDATE tanpa enqueue tetap bisa menimpa data. Pantau dan lepaskan di `SM12`.
::end

Di RAP, `lock master` membuat semua ini otomatis.

## Number range

Pembuat nomor berurutan, didefinisikan di `SNRO`:

```abap
CALL FUNCTION 'NUMBER_GET_NEXT'
  EXPORTING  nr_range_nr = '01'
             object      = 'ZLOAN'
  IMPORTING  number      = lv_number
  EXCEPTIONS OTHERS      = 1.
```

ABAP Cloud: `cl_numberrange_runtime=>number_get`.

- **Buffered**: cepat, tapi bisa ada nomor loncat. Pilihan default.
- **Tanpa buffer**: lebih rapat, tapi jadi titik antre saat volume tinggi.

Dokumen FI harus berurutan tanpa celah di banyak aturan, jadi buffering untuk objek `RF_BELEG` jangan diubah tanpa persetujuan Finance.

## Application log

Log terstruktur yang dilihat di `SLG1`. Buat object dan subobject di `SLG0`.

```abap
" ABAP Cloud
DATA(lo_log) = cl_bali_log=>create( ).
lo_log->set_header( cl_bali_header_setter=>create(
  object = 'ZLOAN' subobject = 'POST' external_id = 'LOAN-000123' ) ).
lo_log->add_item( cl_bali_free_text_setter=>create(
  severity = if_bali_constants=>c_severity_error
  text     = 'Periode belum dibuka' ) ).
cl_bali_log_db=>get_instance( )->save_log( log = lo_log ).
COMMIT WORK.
```

Versi klasik: `BAL_LOG_CREATE`, `BAL_LOG_MSG_ADD`, `BAL_DB_SAVE`. Banyak tim membungkusnya jadi satu class logger. Library open source **abap-logger** juga populer.

Isi `external_id` dengan ID transaksi supaya bisa dicari. Atur masa berlaku dan hapus rutin dengan `SLG2`, karena tabel `BALDAT` cepat membesar.

::lat Gabungkan
Tulis urutan langkah fungsi "approve pinjaman" yang aman dari dua user bersamaan dan tercatat.
::jawab
Enqueue `loan_id` → **baca ulang** status dari DB setelah lock didapat → validasi masih boleh approve → update → tulis log → commit → dequeue. Membaca sebelum lock adalah race condition klasik, sama dengan check-then-act di Java.
::end

::quiz Lock SAP mencegah UPDATE langsung dari program yang tidak enqueue?
- Ya, di level database
+ Tidak, ini lock kooperatif
- Ya untuk tabel Z
> Sama dengan distributed lock lain: hanya berguna kalau semua pihak memakainya.
::end

@@ tcode | Operasional | Panduan support harian dan daftar T-code | 12 | Keduanya
## Alur saat ada laporan error

1. **Siapa, kapan, transaksi apa, pesan apa** (minta ID dan nomor pesan).
2. Pesan jelas → `SE91`, cari artinya. Sering masalah data atau konfigurasi.
3. Dump → `ST22`.
4. Tidak ada jejak → `SLG1`, `SM21`, `SM13`.
5. Interface → monitor sesuai jalurnya (tabel di bawah).
6. Bisa diulang di QAS? → debug.
7. Cek apa yang berubah: transport terakhir di `STMS`, sertifikat, periode.

## Jalur interface

| Jalur | Cek |
|---|---|
| File | `AL11`, `SM37`, log Z |
| IDoc | `WE02`, `BD87`, `SM58` |
| PI/PO | `/pimon`, `SXMB_MONI`, `SMQ1`, `SMQ2` |
| OData | `/IWFND/ERROR_LOG`, `ST22` |
| HTTP keluar | `SM59`, `STRUST`, `SMICM` |
| SOAP web service | `SRT_MONI`, `SOAMANAGER` |
| bgRFC | `SBGRFCMON` |

## T-code developer

| T-code | Fungsi |
|---|---|
| `SE80` | Object navigator |
| `SE38` / `SE37` / `SE24` | Report / function / class |
| `SE11` / `SE16N` | Tabel: definisi / isi |
| `SE18` / `SE19` | BAdI definisi / implementasi |
| `SE10` / `STMS` | Transport |
| `SE91` / `SE93` | Message / T-code |
| `SM30` | Maintain tabel konfigurasi |
| `SPRO` | Semua konfigurasi SAP |
| `ST05` / `SAT` | Trace SQL / profiler |
| `SCC4` | Pengaturan client |

## T-code operasional

| T-code | Fungsi |
|---|---|
| `SM36` / `SM37` | Jadwal / monitor job |
| `SM12` / `SM13` | Lock / update gagal |
| `SM50` / `SM66` | Work process lokal / global |
| `SM51` | Daftar app server |
| `SP01` | Spool |
| `SU01` / `PFCG` / `SU53` | User / role / cek otorisasi |
| `DBACOCKPIT` | Monitor database |

Trik navigasi: `/n<tcode>` pindah, `/o<tcode>` buka jendela baru, `/nex` keluar.

::warn
Jangan mengubah data langsung di PRD lewat debugger atau `SE16N` mode edit, walau diminta cepat. Selain merusak konsistensi, jejaknya tidak masuk change document dan akan jadi temuan audit.
::end

::lat Latihan triase
"Jurnal dari aplikasi pinjaman tadi malam tidak masuk." Tulis 4 cek pertamamu secara berurutan.
::jawab
(1) Job atau interface jalan? `SM37` atau `/pimon`. (2) Ada log? `SLG1` atau tabel `ZFI_POST_LOG`. (3) Kalau ada error, baca pesannya. Periode tutup (F5 201) kandidat utama di awal bulan. (4) Kalau tidak ada jejak sama sekali, cek file di `AL11` atau pesan di sisi pengirim.
::end

::quiz Pesan error "KI 235" muncul saat posting. Tindakan?
- Debug BAPI
+ Cek apakah akun beban itu sudah diberi cost center
- Restart job
> KI 235 berarti akun membutuhkan objek CO. Ini masalah data, bukan kode.
::end

@@ devops | Operasional | Git, CI, dan AI untuk ABAP | 10 | Modern
## Pilihan Git

| Alat | Bentuk | Cocok untuk |
|---|---|---|
| **abapGit** | Open source, serialize objek ke Git | Backup, berbagi, open source, belajar |
| **gCTS** | Git sebagai pengangkut transport resmi | Landscape on-premise yang mau CI |
| Plugin abapGit di ADT + Manage Software Components | Bawaan cloud | ABAP environment di cloud |

Meski pakai Git, source of truth tetap sistem DEV. Branch paralel sulit karena satu objek hanya punya satu versi aktif per sistem.

## Pipeline

1. Developer release task.
2. ATC otomatis (blok kalau ada prioritas 1).
3. ABAP Unit otomatis.
4. Import ke QAS.
5. Test regresi.
6. Persetujuan, lalu import ke PRD.

Alat: **SAP Cloud ALM** atau **ChaRM** (Solution Manager) untuk alur persetujuan, **Project Piper** untuk Jenkins/GitHub Actions, dan [abaplint](https://abaplint.org) untuk lint di luar SAP.

::java
Kalau timmu terbiasa feature branch dan PR, ganti dengan: transport kecil, review di ADT (Compare with transport), ATC sebagai gate, dan feature toggle lewat tabel konfigurasi Z atau switch framework.
::end

## AI untuk ABAP

- **SAP Joule for Developers**: asisten resmi di ADT.
- Asisten umum seperti Claude bisa membantu membaca kode lama, menulis unit test, dan mengubah report ke class. ADT juga menyediakan server MCP, sehingga agent bisa bekerja dengan objek di sistem DEV.

Dua aturan: jangan kirim data produksi atau kredensial, dan selalu jalankan syntax check + ATC + unit test. Model AI cukup sering mengarang nama field BAPI atau API yang tidak ada.

::lat Simpan latihanmu
Pasang abapGit di sistem latihan dan push package latihanmu ke repo pribadi.
::jawab
On-premise: import report `ZABAPGIT_STANDALONE` dari situs abapGit, jalankan, buat repo online, pilih package, stage, commit. Di trial cloud, gunakan plugin abapGit untuk ADT. Pastikan kebijakan perusahaan mengizinkan sebelum mendorong kode kantor ke luar.
::end

::quiz Kenapa feature branch sulit di ABAP klasik?
- Git tidak mendukung ABAP
+ Satu objek hanya punya satu versi aktif di sistem DEV bersama
- Transport terlalu kecil
> Kecuali setiap developer punya sistem sendiri, perubahan selalu bertemu di DEV.
::end

@@ capstone | Penutup | Proyek akhir: interface jurnal pinjaman | 30 | Keduanya
Satukan semuanya. Bangun mini-sistem yang menerima jurnal dari aplikasi pinjaman, lewat dua jalur: API dan file.

## Kebutuhan

1. Microservice mengirim jurnal lewat OData Web API. Ada juga file CSV harian sebagai jalur cadangan.
2. Setiap jurnal punya `externalId` unik. Pengiriman ulang tidak boleh membuat jurnal dobel.
3. Jurnal tidak balance, akun tidak valid, atau periode tutup ditolak dengan pesan jelas.
4. Finance bisa melihat status dan memproses ulang yang gagal dari Fiori.
5. Laporan rekonsiliasi harian.

## Tahap kerja

| Tahap | Hasil | Bab terkait |
|---|---|---|
| 1. Data | Tabel header, item, log | Data Dictionary |
| 2. Model | CDS root + child, projection | CDS, RAP |
| 3. Behavior | Create by API, validasi balance, action `repost` | RAP lanjut |
| 4. Posting | `ZIF_JOURNAL_POSTER` + implementasi | GL posting |
| 5. File | Reader + parser + job | AL11, File ke jurnal, Job |
| 6. API | Service binding Web API, uji dari Spring Boot | OData |
| 7. UI | Fiori Elements list report | OData, CDS lanjutan |
| 8. Kualitas | Unit test parser dan validasi, ATC bersih | Test |
| 9. Operasi | Application log, alert, rekonsiliasi | Lock dan log, Posting aman |

## Keputusan desain yang harus kamu jawab sendiri

- Posting langsung saat create (sinkron) atau antre lalu diproses job? Apa dampaknya ke pengirim saat periode tutup?
- Siapa yang commit?
- Apa yang terjadi kalau posting sukses tapi respons ke pengirim hilang?
- Level clean core berapa hasil akhirnya?

::java
Sebagai pembanding, gambar dulu arsitekturnya seolah-olah semuanya Spring Boot. Lalu ganti satu per satu komponen dengan padanan SAP. Bagian yang tidak punya padanan langsung (LUW, enqueue, transport) itulah yang perlu kamu perhatikan.
::end

::lat Kerjakan tahap 1 sampai 4
Buat di package `$TMP` atau trial. Di trial cloud tidak ada modul FI, jadi ganti poster dengan implementasi tiruan yang mengembalikan nomor acak.
::jawab
Ini alasan interface `ZIF_JOURNAL_POSTER` penting: 90% sistem bisa dibangun dan dites tanpa FI. Saat pindah ke sistem kantor, kamu hanya menulis satu class implementasi. Kriteria selesai: kirim `externalId` sama dua kali, hasilnya nomor dokumen yang sama.
::end

::lat Uji kegagalan
Jalankan skenario: (1) kirim dobel paralel, (2) total tidak nol, (3) matikan koneksi setelah posting, (4) file dengan satu baris rusak, (5) dua job bersamaan.
::jawab
Hasil yang diharapkan: (1) satu sukses, satu mendapat nomor yang sama atau pesan terkunci. (2) ditolak sebelum menyentuh FI. (3) retry mengembalikan nomor lama. (4) hanya jurnal itu yang gagal. (5) job kedua berhenti dengan pesan jelas.
::end

::quiz Di mana commit seharusnya dilakukan pada jalur API RAP?
- Di ZCL_JOURNAL_POSTER
+ Oleh framework RAP
- Di service binding
> Di RAP, jangan commit sendiri. Pada jalur file, orkestrator atau job yang commit.
::end

@@ kamus | Penutup | Kamus Java ke ABAP dan langkah berikutnya | 10 | Konsep
## Kamus cepat

| Java / Spring | ABAP / SAP |
|---|---|
| `List`, `Map` | Internal table standard, hashed |
| `stream().map()` | `VALUE #( FOR ... )` |
| `Optional` | `OPTIONAL`, `IS INITIAL` |
| `BigDecimal` | `TYPE p`, `decfloat34` |
| `try/catch` | `TRY ... CATCH ... ENDTRY` |
| `@Entity` | Tabel DDIC + CDS |
| `@Transactional` | SAP LUW, RAP save sequence |
| `@RestController` | Service definition + binding |
| `@Scheduled` | `SM36`, application job |
| `@Async` | bgPF, aRFC |
| `@Cacheable` | Table buffering, shared memory |
| `@PreAuthorize` | `AUTHORITY-CHECK`, DCL |
| `application.yml` | `SPRO`, tabel Z, `TVARVC` |
| `messages.properties` | Message class `SE91` |
| SLF4J + Kibana | Application log `SLG1` |
| JUnit, Mockito | ABAP Unit, test double |
| SonarQube | ATC |
| Flyway | Aktivasi tabel DDIC |
| Maven | Tidak ada. Package + transport |
| Git + CI/CD | Transport request + STMS |
| Kafka | Event Mesh, IDoc, qRFC |
| Apache Camel | PI/PO, Cloud Integration |
| Redis lock | Enqueue `SM12` |
| Thread dump | `SM50` |
| Truststore | `STRUST` |

## Rencana belajar 10 minggu

Asumsi sekitar 5 jam per minggu.

| Minggu | Fokus |
|---|---|
| 1-2 | Fondasi: sintaks, DDIC, internal table, SQL |
| 3 | OOP, exception, LUW, membaca kode klasik |
| 4 | HANA, CDS |
| 5-6 | RAP, EML, OData, test |
| 7 | Akuntansi dan GL posting |
| 8 | File, IDoc, HTTP |
| 9 | PI/PO dan Integration Suite |
| 10 | Operasional dan proyek akhir |

Kalau kerjaan di kantor sudah menunggu, ubah urutan: Fondasi → Finance → File/PIPO → baru RAP.

## Sumber resmi

- [SAP Learning](https://learning.sap.com): learning journey ABAP Cloud, gratis.
- [ABAP Keyword Documentation](https://help.sap.com/doc/abapdocu_latest_index_htm/latest/en-US/index.htm): referensi bahasa.
- [ABAP Cheat Sheets](https://github.com/SAP-samples/abap-cheat-sheets): contoh siap jalan.
- [RAP Workshops](https://github.com/SAP-samples/abap-platform-rap-workshops): latihan RAP bertahap.
- [Clean ABAP](https://github.com/SAP/styleguides): gaya penulisan.
- [Cloudification Repository](https://sap.github.io/abap-atc-cr-cv-s4hc/): cari pengganti objek lama.
- [SAP Business Accelerator Hub](https://api.sap.com): katalog API dan event.

## Kalau mau sertifikasi

Cari jalur **SAP Certified - Back-End Developer - ABAP Cloud** di SAP Learning. Nama dan format ujian sering berubah, jadi cek halaman resminya sebelum mendaftar.

::lat Ujian mandiri
Tanpa membuka bab, jelaskan dalam 3 menit: perjalanan satu jurnal dari `POST` di Spring Boot sampai terlihat di `FB03`, termasuk titik commit dan tempat log-nya.
::jawab
Kerangka jawaban: REST → PI/PO atau Web API → inbound proxy/RAP → lock dan cek `external_id` → validasi → BAPI atau `I_JournalEntryTP` → tulis log → **commit** → BKPF dan ACDOCA terisi → respons nomor dokumen. Jejak: `/pimon`, `SXMB_MONI`, `SLG1`, tabel log, `FB03`. Kalau bisa menjelaskan ini dengan lancar, kamu siap memegang interface nyata.
::end

::quiz Objek mana yang jadi target untuk kode baru di S/4HANA 2022 ke atas?
- Report dengan FORM
+ CDS + RAP gaya ABAP Cloud (level A)
- Modifikasi program standar
> Cara klasik tetap perlu dibaca dan dirawat, tapi kode baru diarahkan ke clean core level A.
::end
