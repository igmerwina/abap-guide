"""Menerjemahkan data soal ke Inggris. Teks di dalam kode diganti sama persis di kode awal, solusi, dan test."""
from i18n.cases_teks import TEKS

LV = {'Mudah': 'Easy', 'Sedang': 'Medium', 'Sulit': 'Hard'}
SAMPEL = ['Hello world', 'Flight model: airlines, routes, bookings', 'Console class (ADT style)', 'Internal tables and modern expressions',
          'SELECT with JOIN and GROUP BY', 'Read and write AL11 files', 'Dump: see how ABAP fails']
KODE = """
" TODO: perbaiki di sini=" TODO: fix this
" TODO: tulis SELECT di sini=" TODO: write the SELECT here
" TODO: baris D dan T=" TODO: the D and T lines
" TODO: lengkapi tiga baris GL dan tiga baris nilai=" TODO: complete the three GL lines and three amount lines
" TODO: cek lt_ret, commit atau rollback, isi rv_belnr=" TODO: check lt_ret, commit or rollback, fill rv_belnr
" TODO: cek log, posting, tulis log, commit=" TODO: check the log, post, write the log, commit
" TODO: baca file, kelompokkan, posting, catat hasil=" TODO: read the file, group, post, record the result
" cek=" check
" hitung=" calculate
`113100 jadi 10 digit`=`113100 becomes 10 digits`
`spasi dibuang`=`spaces removed`
`sudah 10 digit tidak berubah`=`already 10 digits, unchanged`
`akun berhuruf dibiarkan`=`account with letters left alone`
`kosong tetap kosong`=`empty stays empty`
|nilai { lv_nilai }|=|value { lv_nilai }|
|Bulan { ls-ke }: { ls-nilai }|=|Month { ls-ke }: { ls-nilai }|
`10000000 / 3: cicilan pertama`=`10000000 / 3: first instalment`
`10000000 / 3: cicilan terakhir`=`10000000 / 3: last instalment`
`12000000 / 12: cicilan pertama`=`12000000 / 12: first instalment`
`12000000 / 12: cicilan terakhir`=`12000000 / 12: last instalment`
`100 / 7: cicilan pertama`=`100 / 7: first instalment`
`100 / 7: cicilan terakhir`=`100 / 7: last instalment`
`status A dipotong`=`status A discounted`
`status C tetap`=`status C unchanged`
`baris ketiga`=`third row`
`data contoh`=`sample data`
`cabang yang lunas hilang`=`fully paid branch disappears`
`Jakarta, urut jam berangkat`=`Jakarta, ordered by departure time`
`huruf kecil dan spasi`=`lower case and spaces`
`kota tanpa rute`=`city without routes`
|Baris terbaca: =|Rows read: 
`driver kosong`=`empty driver`
`dua pinjaman`=`two loans`
`belum berangkat, minimal 80%`=`not yet departed, at least 80%`
`semua kelas dihitung, minimal 90%`=`all classes counted, at least 90%`
`tanggal tanpa penerbangan`=`date without flights`
`total per maskapai, batal tidak dihitung, Qantas nol`=`total per airline, cancelled excluded, Qantas zero`
`nama dan mata uang ikut`=`name and currency included`
`sisa pokok`=`remaining principal`
`batas 30, 31, 60, 61 hari`=`boundaries 30, 31, 60, 61 days`
`tanpa tagihan`=`no bills`
|Lebih: { lv_lebih }|=|Excess: { lv_lebih }|
|{ s } lebih={ x }|=|{ s } excess={ x }|
lebih=0`=excess=0`
lebih=700000`=excess=700000`
`bayar 2500000`=`pay 2500000`
`bayar 3700000`=`pay 3700000`
`bayar 0`=`pay 0`
`dua yang salah, data acak`=`two wrong ones, shuffled data`
`semua balance`=`all balanced`
`file kosong`=`empty file`
|Status sekarang { lo_loan->status }|=|Current status { lo_loan->status }|
|{ status } ke { iv_baru } ditolak|=|{ status } to { iv_baru } rejected|
`langkah 1: ke C`=`step 1: to C`
`P ke C ditolak P`=`P to C rejected P`
`langkah 2: ke A`=`step 2: to A`
`langkah 3: ke A`=`step 3: to A`
`A ke A ditolak A`=`A to A rejected A`
`langkah 4: ke C`=`step 4: to C`
`langkah 5: ke P`=`step 5: to P`
`C ke P ditolak C`=`C to P rejected C`
`Baris rusak:`=`Broken lines:`
`jumlah baris valid`=`number of valid lines`
`baris pertama`=`first line`
`nomor baris rusak`=`broken line numbers`
`file tidak ada`=`file does not exist`
`Buka tab File AL11 untuk melihat hasilnya.`=`Open the AL11 files tab to see the result.`
`isi file setelah dua kali jalan`=`file content after two runs`
`tanpa pembayaran`=`no payments`
'Error di dokumen'='Error in document'
'Periode belum dibuka'='Period not open'
`dua penyebab`=`two causes`
Periode belum dibuka; KI 235: Butuh objek CO`=Period not open; KI 235: CO object required`
'Peringatan'='Warning'
'Butuh objek CO'='CO object required'
`hanya sukses`=`success only`
|Dokumen: { lv_belnr }|=|Document: { lv_belnr }|
'Piutang'='Receivable'
`jurnal tersimpan di database`=`journal saved in the database`
`reference terisi`=`reference filled`
`periode tutup mengembalikan kosong`=`closed period returns empty`
`tidak ada jurnal tambahan`=`no extra journal`
`nomor kedua sama dengan pertama`=`second number equals the first`
`hanya satu jurnal`=`only one journal`
`gagal dicatat status E`=`failure logged as status E`
`percobaan ulang sukses`=`retry succeeds`
|HILANG { ls_log-external_id }|=|MISSING { ls_log-external_id }|
|LIAR { ls_dok-belnr }|=|ORPHAN { ls_dok-belnr }|
`hilang dan liar`=`missing and orphan`
`HILANG B;LIAR 0100000005;LIAR 0100000007`=`MISSING B;ORPHAN 0100000005;ORPHAN 0100000007`
`semua cocok`=`all match`
`status tiap jurnal`=`status of each journal`
`isi database`=`database content`
`status A, telat 45 hari`=`status A, 45 days late`
`status A, telat 31 hari`=`status A, 31 days late`
`status A, telat 30 hari`=`status A, 30 days late`
`status A, telat 1 hari`=`status A, 1 day late`
`status A, telat 0 hari`=`status A, 0 days late`
`status C, telat 45 hari`=`status C, 45 days late`
`5 hari lagi`=`5 days to go`
`tepat di batas 7 hari dan 150.000`=`exactly at the 7 day and 150,000 limit`
`8 hari lagi`=`8 days to go`
`tagihan kurang dari minimal`=`bill below the minimum`
`sudah lewat`=`already past`
`sudah lunas`=`already paid off`
`Nama kosong`=`Name is empty`
`Tidak ada angsuran`=`No instalments`
`Nilai angsuran tidak valid`=`Invalid instalment amount`
`Lunas`=`Paid off`
`Sebagian`=`Partial`
`Belum bayar`=`Unpaid`
|{ nama }: { b } dari { a } ({ s })|=|{ nama }: { b } of { a } ({ s })|
|{ nama }: { lunas } dari { total } ({ status })|=|{ nama }: { lunas } of { total } ({ status })|
`Budi: 100 dari 300 (Sebagian)`=`Budi: 100 of 300 (Partial)`
`Budi: 100 dari 100 (Lunas)`=`Budi: 100 of 100 (Paid off)`
`Budi: 0 dari 100 (Belum bayar)`=`Budi: 0 of 100 (Unpaid)`
|Halo { sy-uname }, hari ini { sy-datum DATE = ISO }|=|Hello { sy-uname }, today is { sy-datum DATE = ISO }|
|Baris ke-{ sy-index }|=|Line { sy-index }|
|Halo dari class console|=|Hello from the class console|
|Tersimpan: { ls_harga-price }|=|Stored: { ls_harga-price }|
|Ditampilkan: =|Displayed: 
|Baris 1: =|Row 1: 
|Baris 5: =|Row 5: 
" dump di sini=" dumps here
" Tabel latihan: SCARR (maskapai), SPFLI (rute), SFLIGHT (penerbangan),=" Practice tables: SCARR (airlines), SPFLI (routes), SFLIGHT (flights),
" SBOOK (booking), SCUSTOM (pelanggan). Datanya contoh, bukan jadwal asli.=" SBOOK (bookings), SCUSTOM (customers). Sample data, not a real schedule.
" Harga IDR dan JPY tersimpan dibagi 100, seperti di SAP asli.=" IDR and JPY prices are stored divided by 100, as in real SAP.
"""


def _pasangan():
    out = []
    for baris in KODE.strip('\n').split('\n'):
        # pemisah adalah '=' yang membagi dua sisi dengan pembuka yang sama
        for i, c in enumerate(baris):
            if c == '=' and baris[i + 1:i + 2] == baris[:1]:
                out.append((baris[:i], baris[i + 1:]))
                break
        else:
            i = next(i for i, c in enumerate(baris) if c == '=' and baris[i + 1:][-1:] == baris[:i][-1:])
            out.append((baris[:i], baris[i + 1:]))
    return sorted(out, key=lambda p: -len(p[0]))


PASANGAN = _pasangan()


def kode(s):
    for a, b in PASANGAN:
        s = s.replace(a, b)
    return s


def terjemah(cs):
    for c in cs['cases']:
        judul, cerita, petunjuk, aturan = TEKS[c['id']]
        assert len(petunjuk) == len(c['hint']) and len(aturan) == len(c['rule']), c['id']
        c['t'], c['story'], c['hint'] = judul, cerita, petunjuk
        for r, pesan in zip(c['rule'], aturan):
            r[1] = pesan
        c['lv'] = LV[c['lv']]
        for f in ('code', 'sol', 'test'):
            c[f] = kode(c[f])
    assert len(SAMPEL) == len(cs['samples'])
    for s, t in zip(cs['samples'], SAMPEL):
        s['t'], s['c'] = t, kode(s['c'])
