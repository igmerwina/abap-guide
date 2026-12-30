# Belajar ABAP dari Java

Panduan interaktif SAP ABAP dan HANA modern berbahasa Indonesia, untuk developer yang sudah terbiasa dengan Java dan Spring Boot. Kode ABAP bisa langsung dijalankan di browser, tanpa server SAP.

![Beranda](docs/screenshots/beranda.png)

## Isi

- **Dua bahasa**: Indonesia dan Inggris, dipilih lewat tombol `ID | EN` di kanan atas. Pilihan diingat, progres dipakai bersama. Isi Inggris ada di `content/en/` dan `i18n/`.
- **61 bab dalam 10 modul**, urut dari prioritas: Fondasi, HANA dan data, ABAP modern, Finance dan GL, Integrasi, RICEFW, Clean code, Operasional, Penutup, Referensi.
- **Referensi cepat**: menu penting SAP GUI (command field, tombol, T-code), glosarium SAP/ABAP, dan tabel penting.
- **Modul RICEFW**: pengantar lalu satu bab rinci untuk Report, Interface, Conversion, Enhancement, Form, dan Workflow.
- **Progres otomatis**: bab dicentang sendiri setelah dibuka minimal 15 detik dan dibaca sampai akhir. Tersimpan di localStorage.
- **Lihat di layar**: tiap bab punya ilustrasi layar (SAP GUI, ADT, Fiori, atau alat lain) dengan nomor penanda yang menghubungkan syntax ke bagian layarnya. Didefinisikan di `screens.py`.
- **Padanan Java** di hampir semua bab, misalnya RAP dibanding Spring Boot.
- **Playground ABAP** dengan tabel contoh, folder AL11 tiruan, dan BAPI posting tiruan.
- **Editor bebas mode fokus**: layar penuh seperti compiler online, mulai dari kosong, contoh dan tabel dipilih dari menu, ada saran kata (blok, kata kunci, tabel, kolom, nama di kodemu) dengan Ctrl+Spasi. Pretty print (Shift+F1) merapikan huruf kata kunci dan indentasi. Baris panjang melipat mengikuti lebar editor. Panel hasil bisa ditarik dan dipindah ke kiri, bawah, atau kanan; ukuran dan jenis huruf kode bisa diatur.
- **Kurung otomatis**: `(`, `[`, `{` langsung tertutup dengan spasi gaya ABAP.
- **Saran kata** di editor soal dan editor bebas, termasuk singkatan penamaan (`lv_`, `lt_`, `tt_`, `iv_`, dan lainnya) beserta artinya.
- **Kurung otomatis berpasangan** di editor: `( )`, `[ ]`, `{ }`, `| |`, tanda kutip, dan `< >` untuk field-symbol.
- **Pencarian gaya Spotlight** (Ctrl K atau ⌘ K) dan tombol terminal di header untuk langsung ke editor bebas.
- **24 soal kasus nyata** yang dicek otomatis, termasuk soal refactor. Solusinya tampil di samping editor, baris yang berubah disorot dan diberi komentar singkat (`playground/penjelasan.json`).
- **Diagram di bab**: alur LUW, posting idempoten, status IDoc, perjalanan pesan PI/PO, lapisan RAP dan CDS, urutan save RAP, transport, dan lainnya. Didefinisikan di `diagrams.py`.
- **Hasil sebagai tabel**: `cl_demo=>tampil` dan `out->write` menampilkan data sebagai tabel berwarna, lengkap dengan diagram relasi tabel di halaman playground.
- **Tabel flight model** (SCARR, SPFLI, SFLIGHT, SBOOK, SCUSTOM) di playground, dengan nama dan field seperti tutorial SAP. Datanya buatan sendiri dan konsisten: kursi terisi di SFLIGHT sama dengan jumlah booking di SBOOK.
- **Bacaan lanjutan di tiap bab**: 150 tautan publik ke dokumentasi resmi SAP, ABAP cheat sheets dan Clean ABAP dari GitHub SAP, tutorial developers.sap.com, dan kursus gratis SAP Learning. Didefinisikan di `refs.py`.
- **52 latihan dan 65 kuis**, dengan progres yang tersimpan di browser.
- **Simulator** jurnal GL dan parser CSV.
- **Kolom perintah** (`Ctrl K`): ketik T-code atau topik, lalu lompat ke bagian yang cocok.
- **Pengaturan baca** (tombol `Aa`): ukuran huruf 90% sampai 140%, huruf sans atau serif, dan lebar teks sempit, normal, atau lebar. Ukuran berlaku ke seluruh isi bab, termasuk tabel dan diagram.
- **Sidebar bisa disembunyikan**: daftar bab di kiri dan daftar isi bab di kanan, masing-masing dengan tombolnya sendiri. Pilihan baca dan sidebar tersimpan di browser.
- Tema terang dan gelap, dan bisa dipakai penuh dengan keyboard.
- Animasi yang menjawab aksi: kode ABAP muncul seperti diketik, jalur jurnal terisi, notifikasi bab selesai, neraca debit dan kredit. Mati otomatis kalau perangkat meminta gerak dikurangi.

## Tampilan

### Editor bebas

![Editor bebas dengan hasil di kanan](docs/screenshots/editor.png)

![Hasil dipindah ke bawah, dengan saran kata](docs/screenshots/editor-bawah.png)

### Materi dan latihan

| Ilustrasi layar SAP | Menu penting SAP GUI |
|---|---|
| ![Ilustrasi layar report di SAP GUI](docs/screenshots/layar-sap.png) | ![Menu penting di SAP GUI](docs/screenshots/menu-sap.png) |

| Modul RICEFW | Soal dan playground |
|---|---|
| ![Pengantar RICEFW](docs/screenshots/ricefw.png) | ![Playground](docs/screenshots/playground.png) |

| Clean code | Simulator jurnal |
|---|---|
| ![Clean code](docs/screenshots/clean-code.png) | ![Simulator jurnal](docs/screenshots/simulator-jurnal.png) |

| Isi bab | Pencarian |
|---|---|
| ![Isi bab](docs/screenshots/bab.png) | ![Pencarian](docs/screenshots/cari.png) |

| Diagram alur | Pengaturan baca |
|---|---|
| ![Diagram alur status IDoc](docs/screenshots/diagram.png) | ![Pengaturan baca dengan huruf serif dan teks lebar](docs/screenshots/pengaturan-baca.png) |

### Tampilan HP

<img src="docs/screenshots/hp.png" alt="Tampilan HP" width="260">

## Menjalankan di lokal

Hasil build sudah ada di `public/`, jadi cukup jalankan web server statis:

```bash
python3 -m http.server 8000 --directory public
```

Buka <http://localhost:8000>. Jangan membuka `index.html` langsung dari folder, karena browser akan memblokir pemuatan mesin playground.

## Deploy

Situs ini statis. `vercel.json` sudah mengarahkan Vercel ke folder `public/` tanpa proses build.

## Struktur

| Lokasi | Isi |
|---|---|
| `content/*.md` | Materi bab, latihan, dan kuis |
| `playground/cases.mjs` | Soal, solusi, dan test tersembunyi |
| `playground/lib.mjs` | Definisi tabel contoh dan BAPI tiruan |
| `playground/seed.mjs` | Isi tabel contoh, termasuk generator data flight model |
| `template.html` | Tampilan dan logika halaman |
| `DESIGN.md` | Arah desain dan alasan tiap keputusan tampilan |
| `fonts/` | Font Atkinson Hyperlegible dan lisensinya |
| `diagrams.py` | Isi diagram alur dan lapisan di bab |
| `screens.py` | Isi mockup layar per bab |
| `refs.py` | Daftar bacaan lanjutan per bab |
| `build.py` | Menggabungkan semuanya jadi `public/index.html` |
| `tests/` | Uji soal dan halaman di Chromium |
| `public/` | Hasil build yang di-deploy |

## Mengubah isi

Butuh Python 3, Node.js, dan Git.

```bash
pip install markdown
./playground/build.sh   # mesin playground dan soal
python3 build.py        # halaman
```

`playground/build.sh` wajib dijalankan minimal sekali setelah clone, dan setiap kali isi `playground/` berubah. Kalau hanya mengubah materi, cukup `python3 build.py`.

Menjalankan test:

```bash
pip install playwright && playwright install chromium
python3 tests/test_cases.py
python3 tests/test_page.py
python3 tests/test_klik.py
```

### Format materi

Satu bab dimulai dengan baris `@@ id | modul | judul | menit | jenis`. Di dalamnya ada blok khusus yang ditutup dengan `::end`:

| Blok | Fungsi |
|---|---|
| `::java` | Padanan di Java |
| `::warn` | Peringatan |
| `::pair Judul` + `::bad` + `::good` | Contoh hindari dan lebih baik |
| `::lat Judul` + `::jawab` | Latihan dan jawaban |
| `::quiz Pertanyaan` | Kuis. `+` jawaban benar, `-` salah, `>` penjelasan |

## Batasan

- Playground memakai compiler open source, **bukan sistem SAP asli**. CDS, RAP, AMDP, Dynpro, dan ALV tidak bisa dijalankan.
- BAPI posting hanya tiruan dengan aturan sederhana. Cek kode di sistem DEV sebelum dipakai.
- Contoh kode di materi belum dijalankan di sistem SAP asli, dan nama field bisa berbeda antar rilis.
- Semua nama nasabah, nomor akun, dan nilai adalah data fiktif.

## Kredit

Playground dibangun dengan [abaplint](https://github.com/abaplint), [open-abap](https://github.com/open-abap/open-abap-core), dan [sql.js](https://github.com/sql-js/sql.js). Font memakai [Atkinson Hyperlegible](https://www.brailleinstitute.org/freefont/) dari Braille Institute. Teks lisensinya ada di [THIRD_PARTY_NOTICES.txt](public/THIRD_PARTY_NOTICES.txt). Bab clean code mengacu ke [Clean ABAP](https://github.com/SAP/styleguides) dari SAP.

Proyek ini tidak berafiliasi dengan SAP. SAP, ABAP, dan HANA adalah merek dagang SAP SE.
