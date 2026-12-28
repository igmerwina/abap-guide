@@ gui-menu | Referensi | Menu penting di SAP GUI | 12 | Klasik
SAP GUI bisa dipakai lewat **menu pohon** (SAP Easy Access) atau lewat **command field** dengan mengetik T-code. Developer biasanya pakai T-code karena lebih cepat. Menu yang tampil bergantung pada versi sistem dan role, jadi kalau jalur di bawah tidak ada di layarmu, pakai T-code-nya.

## Perintah di command field

| Ketik | Hasil |
|---|---|
| `/nSE80` | Tutup transaksi sekarang, buka `SE80` |
| `/oSE80` | Buka `SE80` di jendela (session) baru |
| `/n` | Kembali ke menu awal |
| `/o` | Lihat daftar session yang terbuka |
| `/i` | Tutup session sekarang |
| `/nex` | Logoff semua tanpa konfirmasi |
| `/h` | Nyalakan debugger untuk aksi berikutnya |

::warn
`/n` dan `/nex` tidak bertanya dulu. Data yang belum disimpan hilang.
::end

## Tombol keyboard

| Tombol | Fungsi |
|---|---|
| `Enter` | Konfirmasi isian, belum menyimpan |
| `Ctrl+S` | Save |
| `F3` | Back |
| `Shift+F3` | Exit |
| `F12` | Cancel |
| `F8` | Execute |
| `F1` | Bantuan field |
| `F4` | Daftar pilihan nilai |
| `Ctrl+F2` | Cek syntax di editor |
| `Ctrl+F3` | Aktivasi objek |

Trik paling berguna: taruh kursor di field, tekan `F1`, lalu pilih **Technical Information**. Muncul nama tabel, nama field, dan program di balik layar itu.

## Menu System

Menu **System** ada di hampir semua layar.

| Menu | Gunanya |
|---|---|
| System, Status | Lihat T-code, program, dan screen yang sedang dibuka |
| System, User Profile, Own Data | Atur format tanggal, angka, dan printer default (`SU3`) |
| System, Services, Jobs | Lihat background job |
| System, List, Save, Local File | Unduh hasil report ke komputer |
| System, Utilities, Debug ABAP | Masuk debugger |
| Extras, Settings (di menu awal) | Tampilkan nama teknis (T-code) di menu pohon |

## Menu untuk developer

| T-code | Menu | Isi |
|---|---|---|
| `SE80` | Object Navigator | Semua objek dalam satu layar |
| `SE11` | ABAP Dictionary | Tabel, structure, data element, domain |
| `SE38` | ABAP Editor | Program dan report |
| `SE37` | Function Builder | Function module dan BAPI |
| `SE24` | Class Builder | Class dan interface |
| `SE16N` | Data Browser | Lihat isi tabel |
| `SE10` | Transport Organizer | Transport request |
| `SE91` | Message Maintenance | Teks pesan |
| `SE93` | Maintain Transaction | Buat dan cek T-code |
| `SE18`, `SE19` | BAdI Builder | Definisi dan implementasi BAdI |

Jalur menunya ada di **Tools, ABAP Workbench**.

## Menu untuk cek masalah

| T-code | Kebutuhan |
|---|---|
| `ST22` | Program dump |
| `SM21` | System log |
| `SM37` | Background job |
| `SLG1` | Application log |
| `SM12` | Lock |
| `SM13` | Update gagal |
| `SU53` | Cek otorisasi gagal |
| `ST05` | Trace SQL |
| `AL11` | File di server |
| `SM59` | Koneksi RFC dan HTTP |
| `WE02`, `BD87` | Monitor IDoc |
| `SP01` | Spool cetak |

## Menu Finance yang sering diminta

| T-code | Kebutuhan |
|---|---|
| `FB50` | Input jurnal GL |
| `FB03` | Lihat dokumen |
| `FB08` | Reversal dokumen |
| `FBL3N` | Line item akun GL |
| `FS00` | Master akun GL |
| `OB52` | Buka tutup periode |
| `SPRO` | Semua konfigurasi |

Di S/4HANA sebagian layar ini punya pengganti berupa aplikasi Fiori.

::lat Kenali layar yang sedang dibuka
Buka `FB03`, lalu cari tahu nama program dan nama field "Document Number" tanpa bertanya ke siapa pun.
::jawab
Program dan T-code: menu **System, Status**. Nama field: taruh kursor di Document Number, tekan `F1`, pilih **Technical Information**.
::end

::quiz Kamu sedang di `SE38` dan mau membuka `SM37` tanpa menutup editor. Ketik apa?
- /nSM37
+ /oSM37
- /iSM37
> `/o` membuka session baru. `/n` menutup transaksi yang sedang dibuka.
::end

@@ glosarium | Referensi | Glosarium SAP dan ABAP | 15 | Konsep
Daftar istilah yang sering muncul di rapat, spesifikasi, dan tiket. Tekan `Ctrl K` untuk mencari.

## Sistem dan landscape

| Istilah | Arti sederhana |
|---|---|
| ECC | SAP ERP generasi lama |
| S/4HANA | SAP ERP generasi sekarang, di atas database HANA |
| Basis | Tim atau pekerjaan administrasi sistem SAP |
| Client | Pemisah data dalam satu sistem, kolomnya `MANDT` |
| Landscape | Rangkaian sistem DEV, QAS, dan PRD |
| Transport request | Paket perubahan yang dipindahkan antar sistem |
| Package | Folder pengelompokan objek development |
| T-code | Kode pendek untuk membuka transaksi |
| Customizing | Konfigurasi perilaku SAP lewat `SPRO`, tanpa koding |
| SAP Note | Perbaikan atau petunjuk resmi dari SAP |
| Clean core | Menambah fitur tanpa mengubah kode standar SAP |

## Data dan bahasa ABAP

| Istilah | Arti sederhana |
|---|---|
| DDIC | ABAP Dictionary, tempat definisi tabel dan tipe |
| Domain | Aturan teknis nilai: tipe, panjang, pilihan |
| Data element | Tipe field beserta labelnya |
| Structure | Kumpulan field, mirip DTO |
| Internal table | Tabel di memori, mirip `List` atau `Map` |
| Work area | Satu baris data yang sedang diolah |
| Field symbol | Penunjuk ke data yang sudah ada |
| `sy-subrc` | Kode hasil perintah terakhir, 0 artinya berhasil |
| CDS view | Definisi view dengan annotation |
| AMDP | Method ABAP berisi SQLScript yang jalan di HANA |
| Dynpro | Teknologi layar klasik SAP GUI |
| ALV | Tampilan tabel standar dengan sort dan filter |
| Dump | Program berhenti karena error, dilihat di `ST22` |

## Proses dan runtime

| Istilah | Arti sederhana |
|---|---|
| Work process | Pekerja di application server yang menjalankan request |
| Dialog | Proses yang melayani user secara langsung |
| Background job | Proses terjadwal tanpa layar |
| Variant | Isian selection screen yang disimpan |
| LUW | Satu unit transaksi: semua berhasil atau semua batal |
| Enqueue | Lock logis milik SAP |
| Number range | Penghasil nomor urut dokumen |
| Spool | Antrean output cetak |
| Application log | Log buatan aplikasi, dilihat di `SLG1` |

## Extension dan integrasi

| Istilah | Arti sederhana |
|---|---|
| RICEFW | Report, Interface, Conversion, Enhancement, Form, Workflow |
| BAPI | Function module resmi untuk mengakses objek bisnis |
| BAdI | Titik sisip resmi untuk menambah logika |
| User exit | Cara enhancement lama |
| RFC | Memanggil function di sistem lain |
| IDoc | Dokumen pesan terstruktur untuk integrasi |
| ALE | Mekanisme distribusi data antar sistem lewat IDoc |
| OData | REST API dengan aturan baku |
| RAP | Framework membuat business object dan service modern |
| EML | Perintah ABAP untuk memakai business object RAP |
| Fiori | Tampilan web SAP |
| PI/PO | Middleware integrasi SAP generasi lama |
| Integration Suite | Middleware integrasi di cloud |
| BDC | Mengisi layar transaksi secara otomatis |
| ATC | Pemeriksa kualitas kode |

## Finance

| Istilah | Arti sederhana |
|---|---|
| Company code | Satu entitas hukum yang punya pembukuan |
| Chart of accounts | Daftar akun yang dipakai |
| GL account | Akun buku besar |
| Cost center | Tempat biaya dibebankan |
| Profit center | Unit yang diukur laba ruginya |
| Posting period | Periode akuntansi yang boleh diisi |
| Document type | Jenis jurnal |
| Posting key | Kode yang menentukan debit atau kredit |
| Open item | Item yang belum dilunasi atau dipasangkan |
| Reversal | Jurnal pembalik untuk membatalkan |
| `ACDOCA` | Universal Journal, tabel jurnal utama S/4HANA |
| `BKPF`, `BSEG` | Header dan item dokumen akuntansi |

::lat Terjemahkan tiket
"Jurnal gagal di QAS, posting period belum dibuka untuk company code 1000." Tulis ulang dengan bahasamu sendiri.
::jawab
Di sistem test, periode akuntansi untuk entitas hukum 1000 belum boleh diisi. Tim FI perlu membuka periodenya, biasanya lewat `OB52`. Ini bukan bug di kode.
::end

::quiz Apa beda domain dan data element?
- Tidak ada bedanya
+ Domain mengatur tipe dan nilai, data element memberi makna dan label
- Data element hanya untuk tabel standar
> Beberapa data element bisa memakai domain yang sama.
::end

@@ tabel | Referensi | Tabel penting di SAP | 20 | Keduanya
Data SAP tersimpan di ribuan tabel. Di bawah ini tabel yang paling sering muncul saat membaca report, debugging, atau membuat interface. Tidak perlu dihafal. Pakai sebagai peta.

## Cara membaca tabel

| Yang mau dilihat | Buka | Catatan |
|---|---|---|
| Isi data | `SE16N` | Hanya lihat. Butuh otorisasi |
| Struktur, key, dan relasi | `SE11` | Kolom Key menandai primary key |
| Tabel di balik sebuah field | `F1` lalu Technical Information | Cara tercepat dari layar ke tabel |
| Tabel yang dibaca program | `ST05` | Trace SQL |

Tiga hal yang selalu berlaku:

1. Hampir semua tabel bisnis punya `MANDT` (client). ABAP SQL menyaringnya otomatis, jadi jangan ditulis di `WHERE`.
2. Dokumen biasanya dipecah dua: **header** (satu baris per dokumen) dan **item** (banyak baris). Ini mirip `@OneToMany` di JPA.
3. Banyak field kode punya tabel teks terpisah, dipilih lewat kolom bahasa `SPRAS`.

## Dictionary dan objek development

| Tabel | Isinya | Key utama | Dipakai untuk |
|---|---|---|---|
| `T000` | Daftar client | `MANDT` | Cek client dan pengaturannya |
| `TADIR` | Katalog semua objek development | `PGMID`, `OBJECT`, `OBJ_NAME` | Cari objek ada di package mana (`DEVCLASS`) |
| `TRDIR` | Daftar program | `NAME` | Cari program `Z*`, pembuat, tanggal ubah |
| `TSTC` | Daftar T-code | `TCODE` | Cari program di balik T-code (`PGMNA`) |
| `DD02L` | Daftar tabel dan structure | `TABNAME` | Cek jenis tabel |
| `DD03L` | Daftar field per tabel | `TABNAME`, `FIELDNAME` | Cari tabel yang punya field tertentu |
| `E070` | Header transport request | `TRKORR` | Status dan pemilik transport |
| `E071` | Objek di dalam transport | `TRKORR`, `AS4POS` | Cek objek apa saja yang ikut pindah |

## Organisasi dan master Finance

| Tabel | Isinya | Key utama | Field yang sering dipakai |
|---|---|---|---|
| `T001` | Company code | `BUKRS` | `BUTXT` nama, `WAERS` mata uang, `KTOPL` chart of accounts |
| `SKA1` | Akun GL di level chart of accounts | `KTOPL`, `SAKNR` | Jenis akun |
| `SKB1` | Akun GL di level company code | `BUKRS`, `SAKNR` | Pengaturan per perusahaan |
| `SKAT` | Nama akun GL | `SPRAS`, `KTOPL`, `SAKNR` | `TXT20`, `TXT50` |
| `T003` | Jenis dokumen | `BLART` | Aturan per document type |
| `CSKS` | Cost center | `KOKRS`, `KOSTL`, `DATBI` | Berlaku sampai `DATBI` |
| `CEPC` | Profit center | `PRCTR`, `DATBI`, `KOKRS` | Berlaku sampai `DATBI` |

## Dokumen akuntansi

| Tabel | Isinya | Key utama | Field yang sering dipakai |
|---|---|---|---|
| `BKPF` | Header jurnal | `BUKRS`, `BELNR`, `GJAHR` | `BLART`, `BUDAT`, `BLDAT`, `XBLNR` referensi, `USNAM`, `STBLG` nomor reversal, `AWKEY` kunci dokumen asal |
| `BSEG` | Item jurnal | key `BKPF` + `BUZEI` | `HKONT` akun, `SHKZG` debit `S` atau kredit `H`, `DMBTR` nilai lokal, `WRBTR` nilai dokumen, `KOSTL`, `AUGBL` clearing |
| `ACDOCA` | Universal Journal (S/4HANA) | `RLDNR`, `RBUKRS`, `GJAHR`, `BELNR`, `DOCLN` | `RACCT` akun, `HSL` nilai lokal, `WSL` nilai transaksi, `DRCRK`, `RCNTR`, `PRCTR`, `BUDAT` |

::warn
Di `BKPF` dan `BSEG`, nilai selalu positif dan sisi debit atau kredit ada di `SHKZG`. Di `ACDOCA`, nilai kredit tersimpan negatif. Salah baca tanda adalah sumber selisih rekonsiliasi yang umum.
::end

Di S/4HANA, report baru sebaiknya membaca `ACDOCA` atau CDS view resmi di atasnya, misalnya `I_JournalEntry` dan `I_JournalEntryItem`.

Tabel indeks lama untuk item terbuka dan item lunas masih sering muncul di kode:

| Tabel | Isinya |
|---|---|
| `BSIS`, `BSAS` | Item akun GL: terbuka, sudah clearing |
| `BSID`, `BSAD` | Item customer: terbuka, sudah clearing |
| `BSIK`, `BSAK` | Item vendor: terbuka, sudah clearing |

## Customer, vendor, dan material

| Tabel | Isinya | Key utama |
|---|---|---|
| `BUT000` | Business Partner (S/4HANA) | `PARTNER` |
| `KNA1` | Customer, data umum | `KUNNR` |
| `KNB1` | Customer per company code | `KUNNR`, `BUKRS` |
| `LFA1` | Vendor, data umum | `LIFNR` |
| `LFB1` | Vendor per company code | `LIFNR`, `BUKRS` |
| `MARA` | Material, data umum | `MATNR` |
| `MAKT` | Nama material | `MATNR`, `SPRAS` |
| `MARC` | Material per plant | `MATNR`, `WERKS` |
| `MARD` | Stok per lokasi gudang | `MATNR`, `WERKS`, `LGORT` |

Di S/4HANA, customer dan vendor dibuat lewat transaksi `BP`. `KNA1` dan `LFA1` tetap terisi dan masih bisa dibaca.

## Pembelian, penjualan, dan gudang

| Tabel | Isinya | Key utama |
|---|---|---|
| `EKKO` | Header purchase order | `EBELN` |
| `EKPO` | Item purchase order | `EBELN`, `EBELP` |
| `MKPF` | Header dokumen material (ECC) | `MBLNR`, `MJAHR` |
| `MSEG` | Item dokumen material (ECC) | `MBLNR`, `MJAHR`, `ZEILE` |
| `MATDOC` | Dokumen material, header dan item (S/4HANA) | `KEY1` sampai `KEY6`, dicari lewat `MBLNR` |
| `VBAK` | Header sales order | `VBELN` |
| `VBAP` | Item sales order | `VBELN`, `POSNR` |
| `LIKP`, `LIPS` | Header dan item delivery | `VBELN`, `POSNR` |
| `VBRK`, `VBRP` | Header dan item billing | `VBELN`, `POSNR` |
| `PRCD_ELEMENTS` | Harga dan kondisi (pengganti `KONV`) | `KNUMV`, `KPOSN` |

## Integrasi, job, user, dan log

| Tabel | Isinya | Key utama | Dipakai untuk |
|---|---|---|---|
| `EDIDC` | Header IDoc | `DOCNUM` | `STATUS`, `MESTYP`, arah `DIRECT` |
| `EDID4` | Isi segment IDoc | `DOCNUM`, `SEGNUM` | Data yang dikirim |
| `EDIDS` | Riwayat status IDoc | `DOCNUM`, `LOGDAT`, `LOGTIM`, `COUNTR` | Alasan gagal |
| `TBTCO` | Status background job | `JOBNAME`, `JOBCOUNT` | `F` selesai, `A` batal, `R` jalan |
| `TBTCP` | Step di dalam job | `JOBNAME`, `JOBCOUNT`, `STEPCOUNT` | Program dan variant |
| `USR02` | Data logon user | `BNAME` | Status lock dan masa berlaku |
| `AGR_USERS` | Role per user | `AGR_NAME`, `UNAME` | Siapa punya role apa |
| `BALHDR` | Header application log | `LOGNUMBER` | `OBJECT`, `SUBOBJECT`. Baca lewat `SLG1` |

::warn
`USR02` berisi data sensitif. Akses dibatasi, jangan diekspor atau ditampilkan di report buatan sendiri.
::end

## Contoh join header dan item

Cari item jurnal satu company code di bulan berjalan:

```abap
DATA(awal_bulan) = CONV d( |{ sy-datum(6) }01| ).

SELECT h~belnr, h~budat, h~blart,
       i~buzei, i~hkont, i~shkzg, i~dmbtr
  FROM bkpf AS h
  INNER JOIN bseg AS i
    ON  i~bukrs = h~bukrs
    AND i~belnr = h~belnr
    AND i~gjahr = h~gjahr
  WHERE h~bukrs = '1000'
    AND h~budat BETWEEN @awal_bulan AND @sy-datum
  INTO TABLE @DATA(items)
  UP TO 100 ROWS.
```

::java
Ini sama dengan `JOIN FETCH` antara entity header dan item. Bedanya, key-nya gabungan tiga kolom, bukan satu `id`.
::end

::warn
Jangan `INSERT`, `UPDATE`, atau `DELETE` tabel standar SAP. Ubah data lewat BAPI, API resmi, atau transaksi, supaya validasi dan jejak perubahan tetap jalan. Di ABAP Cloud, tabel standar dibaca lewat CDS view yang sudah dirilis, bukan langsung.
::end

::lat Telusuri dari layar ke tabel
Buka satu jurnal di `FB03`. Temukan nama tabel dan field untuk nomor akun, lalu lihat baris yang sama di `SE16N`.
::jawab
Taruh kursor di akun, tekan `F1`, buka Technical Information. Di `SE16N` isi `BUKRS`, `BELNR`, dan `GJAHR`. Isi ketiganya, karena nomor dokumen saja bisa berulang antar tahun dan company code.
::end

::quiz Kenapa `SELECT` ke `BKPF` sebaiknya menyertakan `BUKRS`, `BELNR`, dan `GJAHR`?
- Supaya `MANDT` tersaring
+ Karena ketiganya membentuk identitas satu dokumen
- Karena `BELNR` bukan field di `BKPF`
> Nomor dokumen yang sama bisa dipakai lagi di tahun atau company code lain.
::end
