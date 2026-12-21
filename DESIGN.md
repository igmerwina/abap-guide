# Arah desain

Dibaca sebagai: situs belajar berisi banyak bacaan dan kode, untuk developer Java yang baru masuk SAP, dengan gaya tenang yang meminjam kebiasaan SAP GUI.

Dial: ENERGY 2 / RHYTHM 2 / MOTION 3

## Alasan tiap keputusan

| Keputusan | Alasan |
|---|---|
| Hijau petrol `#0b5d63` | Warna inti untuk tautan, tombol, dan keyword. Cukup gelap untuk teks putih di atasnya. |
| Kuning `#ffe999` | Satu-satunya aksen. Meniru field aktif SAP GUI, jadi hanya untuk posisi sekarang, fokus input, pilihan aktif, dan hasil pencarian. |
| Merah `#a3271c` | Hanya untuk error, jawaban salah, dan contoh kode yang dihindari. Selalu disertai teks. |
| Atkinson Hyperlegible Next dan Mono | Dibuat supaya huruf mirip mudah dibedakan (`0` dan `O`, `l` dan `1`). Penting untuk kode dan nomor akun. Font ditanam di halaman. |
| Kolom perintah di atas | Pengguna SAP pindah layar dengan mengetik T-code. Pencarian di sini bekerja dengan cara yang sama. |
| Jalur jurnal (Spring Boot sampai HANA) | Motif identitas. Muncul di beranda dan di bab yang terkait, menunjukkan letak materi di alur nyata. |
| Java dan ABAP berdampingan | Inti isi situs: menerjemahkan yang sudah dikenal. Karena itu jadi titik fokus beranda. |
| Daftar, bukan kartu | Bab dan soal dibaca berurutan, jadi garis pemisah cukup. |
| Radius 5 sampai 8px | 8px untuk wadah, 6px untuk kontrol, 5px untuk baris di dalam wadah. Lingkaran hanya untuk penanda progres. |
| Bayangan | Hanya di daftar hasil pencarian, karena hanya itu yang melayang di atas halaman. |
| Tema terang dan gelap | Mengikuti perangkat, bisa diganti pengguna. |

## Batas

- Teks minimal 4,5:1. Garis tepi kontrol minimal 3:1.
- Target sentuh minimal 44px di HP, kecuali tautan di dalam kalimat.
- Teks UI tanpa em dash, emoji, atau kata promosi. Panah di materi hanya untuk menunjukkan alur data.
- Angka di halaman (jumlah bab, soal) dihitung dari isi saat build. Data jurnal dan pinjaman adalah contoh dan diberi keterangan.

## Gerak

Setiap gerak menjawab aksi pembaca atau menunjukkan apa yang berubah. Tidak ada animasi hiasan yang berulang sendiri. Semua gerak mati kalau perangkat meminta gerak dikurangi.

| Gerak | Kapan | Gunanya |
|---|---|---|
| Kode ABAP muncul baris demi baris | Ganti contoh di beranda | Kesan menerjemahkan Java ke ABAP |
| Garis jalur terisi, stasiun berdenyut | Beranda dibuka, stasiun diklik, bab terkait dibuka | Menunjukkan posisi di alur data |
| Transisi halaman | Pindah bab | Menandai isi sudah berganti |
| Tema menyebar dari tombol | Ganti tema | Menunjukkan sumber perubahan |
| Notifikasi dan centang | Tandai bab selesai | Konfirmasi, karena halaman langsung pindah ke bab berikutnya |
| Geleng dan tekan | Jawab kuis salah atau benar | Umpan balik tanpa harus membaca dulu |
| Neraca debit dan kredit | Ubah angka di simulator | Selisih terlihat sebelum dibaca |
| Bar progres baca | Scroll di bab | Sisa bacaan |
| Buka tutup halus | Daftar isi, jawaban, modul | Isi tidak melompat |

Durasi 0,14 sampai 1 detik dengan easing `cubic-bezier(.2,.7,.2,1)`. Gerak hanya pada `transform`, `opacity`, `clip-path`, dan lebar bar.
