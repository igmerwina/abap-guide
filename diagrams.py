"""Diagram alur dan lapisan untuk bab. Dipanggil dari build.py lewat penanda {{D:nama}} di content/*.md.

Jenis:
- alur(langkah, cap, arah): langkah berurutan. arah 'h' mendatar (maksimal 4 langkah pendek), 'v' menurun.
  Tiap langkah: dict t (judul), d (penjelasan), nada ('' / 'kunci' / 'ok'), chip (daftar teks pendek),
  cabang (daftar (judul, penjelasan, nada)) untuk jalur lain dari langkah itu. nada cabang: 'ok' atau 'gagal'.
- lapis(baris, cap, kepala): tumpukan lapisan dari atas ke bawah, tiap baris (nama, isi, padanan Java).
"""
import html

E = html.escape


def _cabang(cs):
    if not cs:
        return ''
    return '<ul class="cbg">' + ''.join(f'<li class="{n}"><b>{t}</b> {d}</li>' for t, d, n in cs) + '</ul>'


def alur(langkah, cap, arah='v', label=''):
    li = []
    for i, s in enumerate(langkah):
        chip = ''.join(f'<code>{E(c)}</code>' for c in s.get('chip', []))
        li.append(f'<li class="{s.get("nada", "")}" style="--i:{i}"><b>{s["t"]}</b><span>{s.get("d", "")}</span>'
                  + (f'<span class="chp">{chip}</span>' if chip else '') + _cabang(s.get('cabang')) + '</li>')
    return (f'<figure class="dg"><ol class="lk {arah}" aria-label="{E(label or "Urutan langkah")}">' + ''.join(li)
            + f'</ol><figcaption>{cap}</figcaption></figure>')


def lapis(baris, cap, kepala=('Lapisan', 'Isi', 'Padanan Java')):
    rows = ''.join(f'<li style="--i:{i}"><b>{a}</b><span>{b}</span><em>{c}</em></li>' for i, (a, b, c) in enumerate(baris))
    k = ''.join(f'<span>{x}</span>' for x in kepala)
    return f'<figure class="dg"><div class="lps"><div class="lps-k" aria-hidden="true">{k}</div><ol>{rows}</ol></div><figcaption>{cap}</figcaption></figure>'


S = lambda t, d='', **k: dict(t=t, d=d, **k)

D = {}

D['landscape'] = alur([
    S('DEV', 'Tempat developer menulis kode dan mengubah konfigurasi.', chip=['client 100', 'client 110']),
    S('QAS', 'Uji integrasi dan UAT oleh user, dengan data mirip produksi.', chip=['client 300']),
    S('PRD', 'Dipakai bisnis setiap hari. Tidak ada pengembangan langsung di sini.', nada='kunci', chip=['client 100']),
], 'Perubahan bergerak ke kanan lewat transport request. Nomor client hanya contoh, tiap perusahaan berbeda. '
   'Data bisnis terpisah per client, tapi kode ABAP sama untuk semua client di satu sistem.', 'h', 'Landscape sistem SAP')

D['transport'] = alur([
    S('Ubah objek di DEV', 'Objek dicatat ke task milikmu di dalam transport request, misalnya <code>DEVK900123</code>.'),
    S('Release task', 'Menandai bagianmu selesai. Setara commit.'),
    S('Release request', 'Versi objek saat itu dibekukan dan diekspor. Setara merge dan build.', nada='kunci', chip=['SE10']),
    S('Import ke QAS', 'Tim Basis mengimpor, lalu user menguji.', chip=['STMS'],
      cabang=[('Gagal diuji?', 'Perbaiki di DEV dengan transport request baru. Yang lama tidak bisa diubah lagi.', 'gagal')]),
    S('Import ke PRD', 'Sesuai jadwal rilis, dengan urutan yang sama seperti di QAS.', nada='ok', chip=['STMS']),
], 'Tidak ada rollback otomatis. Kembali ke versi lama berarti membuat transport request baru yang berisi versi lama.',
   'v', 'Perjalanan transport request')

D['ddic'] = lapis([
    ('Field', '<code>STATUS</code> di tabel <code>ZLOAN_HDR</code>, atau di structure', '<code>@Column</code>'),
    ('Data element', '<code>ZE_LOAN_STATUS</code>: arti bisnis dan label "Status Pinjaman"', 'value object dengan label i18n'),
    ('Domain', '<code>ZD_STATUS</code>: CHAR 1, nilai yang boleh A, P, C', '<code>enum</code> dan <code>@Size</code>'),
], 'Field memakai data element, data element memakai domain. Satu domain bisa dipakai banyak data element. Ubah domain, semua field yang memakainya ikut berubah.')

D['luw'] = alur([
    S('Panggil BAPI posting', 'Dokumen disiapkan. Penulisan ke database didaftarkan ke update task, belum terjadi.'),
    S('Cek tabel RETURN', 'Cari pesan bertipe E atau A.',
      cabang=[('Ada error:', 'panggil <code>BAPI_TRANSACTION_ROLLBACK</code>. Semua yang didaftarkan dibuang.', 'gagal')]),
    S('Insert tabel Z', 'Misalnya log posting. Masih di LUW yang sama.'),
    S('BAPI_TRANSACTION_COMMIT', '<code>COMMIT WORK</code>. Update task menulis semuanya sekaligus. <code>wait = abap_true</code> menunggu sampai selesai.', nada='kunci'),
    S('Panggil sistem luar', 'Setelah commit. Kalau gagal, data di SAP tetap konsisten dan panggilan bisa diulang.', nada='ok'),
], 'Lupa langkah 4: BAPI tetap mengembalikan nomor dokumen, tapi dokumennya tidak pernah tersimpan. '
   'Memanggil RFC atau HTTP di antara langkah 1 dan 4 bisa memicu implicit commit.', 'v', 'Satu LUW dari BAPI sampai commit')

D['rekon'] = alur([
    S('Baris vendor', 'Invoice diposting dengan baris <code>ACCOUNTPAYABLE</code> untuk vendor 100045.'),
    S('Sub-ledger vendor', 'Saldo tercatat per vendor. Di sinilah kamu melihat hutang ke vendor 100045.'),
    S('Akun rekonsiliasi', 'GL 211000 Hutang vendor terisi otomatis dengan total semua vendor.', nada='kunci',
      cabang=[('Ditolak:', 'posting langsung ke 211000 lewat baris GL.', 'gagal')]),
], 'Sub-ledger dan GL selalu cocok karena GL diisi otomatis dari baris vendor atau customer.', 'h', 'Alur akun rekonsiliasi')

D['idempotency'] = alur([
    S('Request dari Spring Boot', 'Membawa <code>external_id</code> unik, misalnya ID transaksi di sistem Java.'),
    S('Kunci external_id', 'Lock object, supaya dua request yang sama tidak diproses bersamaan.'),
    S('Baca ZFI_POST_LOG', 'Apakah ID ini sudah pernah diposting?',
      cabang=[('Sudah, status S:', 'kembalikan nomor dokumen lama. Berhenti di sini, tidak posting lagi.', 'ok')]),
    S('Posting jurnal', 'Lewat BAPI atau <code>I_JournalEntryTP</code>.'),
    S('Tulis log S', 'Beserta company code, nomor dokumen, dan tahun.'),
    S('COMMIT sekali', 'Posting dan log berhasil atau gagal bersama.', nada='kunci'),
], 'Retry karena timeout jadi aman: request kedua berhenti di langkah 3 dan mendapat nomor dokumen yang sama.',
   'v', 'Alur posting idempoten')

D['idoc_in'] = alur([
    S('64 Siap diproses', 'IDoc masuk dan menunggu.', cabang=[('56:', 'partner profile belum benar. Cek <code>WE20</code>.', 'gagal')]),
    S('Function module inbound', 'Membaca segmen dan memanggil logika aplikasi, misalnya posting.',
      cabang=[('51 Gagal di aplikasi:', 'baca pesan di <code>WE02</code>, perbaiki data, proses ulang dengan <code>BD87</code>.', 'gagal')]),
    S('53 Berhasil', 'Dokumen aplikasi sudah dibuat.', nada='ok'),
], 'Status inbound. Angka di depan adalah kode status yang tampil di WE02.', 'h', 'Status IDoc inbound')

D['idoc_out'] = alur([
    S('Dokumen dibuat', 'Lewat message control atau program yang membuat IDoc.'),
    S('03 Dikirim ke port', 'IDoc diserahkan ke port tujuan.',
      cabang=[('02 Gagal kirim:', 'cek port di <code>WE21</code> dan RFC destination di <code>SM59</code>.', 'gagal')]),
    S('12 Dispatch OK', 'Diterima di sisi pengiriman.', nada='ok'),
], 'Status outbound.', 'h', 'Status IDoc outbound')

D['rap'] = lapis([
    ('Service binding', '<code>ZUI_LOAN_O4</code>: protokol dan URL, misalnya OData V4', 'versi dan path API'),
    ('Service definition', '<code>ZUI_LOAN</code>: entity mana yang dibuka', '<code>@RestController</code>'),
    ('Projection', '<code>ZC_Loan</code> dan projection behavior: bentuk data untuk satu pemakai', 'DTO response'),
    ('Behavior implementation', '<code>ZBP_R_LOAN</code>: kode validasi, determination, action', 'implementasi <code>@Service</code>'),
    ('Behavior definition', 'BDEF <code>ZR_Loan</code>: operasi yang boleh dan aturannya', 'kontrak <code>@Service</code>'),
    ('CDS root view', '<code>ZR_Loan</code>: model data bisnis', '<code>@Entity</code>'),
    ('Tabel database', '<code>zloan</code>', 'tabel di database'),
], 'Request dari Fiori atau Spring Boot masuk dari atas, data tersimpan di lapisan paling bawah.')

D['rap_save'] = alur([
    S('Interaction phase', 'Create, update, action, dan determination on modify. Perubahan masih di transactional buffer.'),
    S('finalize', 'Determination on save menghitung nilai terakhir.'),
    S('check_before_save', 'Validation on save berjalan di sini, setelah semua determination selesai.',
      cabang=[('Ada validation gagal:', 'seluruh simpanan ditolak, user melihat pesannya, data tetap di buffer untuk diperbaiki.', 'gagal')]),
    S('Point of no return', 'Setelah titik ini tidak boleh ada yang gagal.', nada='kunci'),
    S('adjust_numbers', 'Nomor final dibagikan, untuk late numbering.'),
    S('save', 'Data ditulis. Framework yang melakukan commit.', nada='ok'),
], 'Karena itu tidak boleh ada <code>COMMIT WORK</code> di kode behavior. Framework yang memegang transaksi.', 'v', 'Urutan save di RAP')

D['draft'] = alur([
    S('Edit', 'Data aktif disalin ke tabel draft.', chip=['zloan_d']),
    S('User mengubah', 'Setiap perubahan tersimpan ke draft. Bisa ditinggal dan dilanjutkan besok.', chip=['Resume']),
    S('Prepare', 'Validation yang didaftarkan di <code>draft determine action Prepare</code> berjalan.'),
    S('Activate', 'Draft ditulis ke tabel aktif, lalu draft dihapus.', nada='ok', cabang=[('Discard:', 'draft dibuang, data aktif tidak berubah.', 'gagal')]),
], 'Siklus draft.', 'h', 'Siklus draft')

D['vdm'] = lapis([
    ('Consumption', '<code>ZC_</code>: projection untuk satu aplikasi atau API', 'DTO response'),
    ('Root view', '<code>ZR_</code>: induk business object RAP', 'aggregate root'),
    ('Interface', '<code>ZI_</code>, atau view standar <code>I_JournalEntry</code>: model dasar yang dipakai ulang', 'domain model'),
    ('Tabel', 'tabel Z atau tabel standar SAP', 'tabel di database'),
], 'Lapisan atas hanya membaca dari lapisan di bawahnya. Cari view <code>I_</code> dari SAP sebelum SELECT ke tabel aslinya.')

D['pipo'] = alur([
    S('Spring Boot mengirim', 'Lewat REST, SOAP, JMS, atau file.'),
    S('Sender adapter', 'Menerima pesan, memberi message ID, menyimpannya.',
      cabang=[('Pesan tidak muncul?', 'cek status channel di Communication Channel Monitor.', 'gagal')]),
    S('Receiver determination', 'Menentukan pesan dikirim ke sistem mana.'),
    S('Interface determination', 'Menentukan interface dan mapping yang dipakai.'),
    S('Mapping', 'Mengubah format pengirim ke format penerima.',
      cabang=[('Error mapping:', 'lihat payload dan log di Message Monitor.', 'gagal')]),
    S('Receiver adapter', 'Mengirim ke SAP lewat proxy, IDoc, RFC, atau file.', nada='kunci',
      cabang=[('Tujuan tidak bisa dihubungi:', 'pesan menunggu dan dicoba ulang sesuai Quality of Service.', 'gagal')]),
    S('Status disimpan', 'Bisa dilacak dari message ID.', nada='ok'),
], 'Saat menelusuri masalah, mulai dari message ID lalu cari di langkah mana pesannya berhenti.', 'v', 'Perjalanan satu pesan di PI/PO')

D['file2'] = alur([
    S('File di folder AL11', 'Pengirim menaruh file di <code>/interface/in</code>.'),
    S('ZCL_FILE_READER', 'Membaca file menjadi daftar baris.'),
    S('ZCL_JOURNAL_PARSER', 'Mengubah teks menjadi struktur jurnal.',
      cabang=[('Baris rusak:', 'masuk daftar error beserta nomor barisnya. Baris lain tetap diproses.', 'gagal')]),
    S('ZCL_POST_LOG', 'Cek idempotency per jurnal.', cabang=[('Sudah diposting:', 'dilewati.', 'ok')]),
    S('ZCL_JOURNAL_POSTER', 'Posting lewat BAPI atau business object RAP.', nada='kunci'),
    S('Hasil', 'Log diperbarui, file dipindah ke <code>/archive</code> atau <code>/error</code>.', nada='ok'),
], 'Semua langkah diatur oleh <code>ZCL_JOURNAL_IMPORT</code>. Report <code>ZFI_JOURNAL_IMPORT</code> hanya memanggilnya.',
   'v', 'Alur import file jurnal')

D['capstone'] = alur([
    S('Sumber', 'Spring Boot lewat Web API, atau file AL11 lewat job.', chip=['OData', 'AL11', 'Job']),
    S('Business object jurnal', 'CDS root dan child, validasi balance, action <code>repost</code>.', chip=['CDS', 'RAP']),
    S('Poster', '<code>ZIF_JOURNAL_POSTER</code> memanggil BAPI atau <code>I_JournalEntryTP</code>.', nada='kunci', chip=['GL posting']),
    S('Dokumen FI', 'Tersimpan di ACDOCA. Log, alert, dan rekonsiliasi harian menjaga semuanya tetap cocok.', nada='ok', chip=['Lock dan log']),
], 'Fiori Elements dipakai untuk melihat dan memperbaiki jurnal yang gagal.', 'h', 'Arsitektur proyek akhir')

D['support'] = alur([
    S('Kumpulkan fakta', 'Siapa, kapan, transaksi apa, pesan apa. Minta ID dan nomor pesan.'),
    S('Pesan jelas', 'Cari artinya. Sering masalah data atau konfigurasi.', chip=['SE91']),
    S('Ada dump', 'Baca baris dan variabelnya.', chip=['ST22']),
    S('Tidak ada jejak', 'Cari di log aplikasi, log sistem, dan update yang gagal.', chip=['SLG1', 'SM21', 'SM13']),
    S('Interface', 'Buka monitor sesuai jalurnya.', chip=['WE02', 'SM58', 'SXMB_MONI']),
    S('Bisa diulang di QAS?', 'Kalau bisa, debug di sana.', nada='kunci'),
    S('Apa yang berubah?', 'Transport terakhir, sertifikat, periode akuntansi.', nada='ok', chip=['STMS']),
], 'Langkah 2 sampai 5 dipilih sesuai gejala. Langkah 7 sering menemukan penyebabnya paling cepat.', 'v', 'Alur saat ada laporan error')

D['ricefw'] = alur([
    S('Fit-gap', 'Bandingkan kebutuhan dengan fitur standar SAP.'),
    S('Functional Spec', 'Apa yang diminta dan aturan bisnisnya.'),
    S('Technical Spec', 'Objek apa yang dibuat dan bagaimana caranya.'),
    S('Build dan unit test', 'Di sistem DEV.', nada='kunci'),
    S('SIT dan UAT', 'Di QAS, bersama sistem lain dan user.',
      cabang=[('Gagal diuji:', 'perbaiki di DEV, transport ulang.', 'gagal')]),
    S('Go-live', 'Transport ke PRD, lalu hypercare.', nada='ok'),
], 'Semua jenis objek RICEFW melewati alur yang sama.', 'v', 'Siklus satu objek RICEFW')

D['report'] = alur([
    S('Layar pilihan', 'User mengisi filter.'),
    S('Ambil data', 'SELECT atau CDS, sekalian cek otorisasi.', nada='kunci'),
    S('Tampilkan', 'ALV atau Fiori.', nada='ok'),
], 'Kerangka hampir semua report.', 'h', 'Alur report')

D['interface'] = alur([
    S('Terima', 'Simpan pesan mentah dan ID pengirim.'),
    S('Cek duplikat', 'Berdasarkan ID unik.', cabang=[('Sudah sukses:', 'kembalikan hasil lama.', 'ok')]),
    S('Validasi dan mapping', 'Kode luar diubah ke kode SAP.', cabang=[('Tidak valid:', 'catat semua error, jangan proses.', 'gagal')]),
    S('Proses', 'Lewat BAPI atau business object.', nada='kunci'),
    S('Catat dan balas', 'Nomor dokumen atau pesan error.', nada='ok'),
], 'Pola interface inbound yang bisa diulang dengan aman.', 'v', 'Alur interface inbound')

D['conversion'] = alur([
    S('Extract', 'Ambil data dari sistem lama.'),
    S('Cleanse', 'Buang duplikat, lengkapi yang kosong.'),
    S('Map', 'Ubah kode dan format ke bentuk SAP.'),
    S('Load', 'Mode test dulu, baru muat.', nada='kunci', cabang=[('Ditolak:', 'perbaiki sumber atau mapping, muat ulang.', 'gagal')]),
    S('Rekonsiliasi', 'Cocokkan jumlah record dan nilai.', nada='ok'),
], 'Diulang beberapa kali sebagai mock load sebelum cutover.', 'v', 'Tahapan migrasi data')

D['enhancement'] = alur([
    S('Konfigurasi', 'Field status, validation, substitution.'),
    S('Key user extensibility', 'Field dan logika lewat Fiori.'),
    S('Released BAdI', 'Titik resmi dan stabil.', nada='kunci'),
    S('BAdI klasik atau exit', 'Kalau belum ada yang released.'),
    S('Implicit enhancement', 'Hindari, butuh alasan kuat.'),
    S('Modification', 'Pilihan paling akhir.'),
], 'Berhenti di langkah pertama yang bisa memenuhi kebutuhan.', 'v', 'Urutan memilih teknik enhancement')

D['form'] = alur([
    S('Program pengambil data', 'SELECT dan hitungan.'),
    S('Template form', 'Tata letak, logo, tabel.', nada='kunci'),
    S('Output', 'Printer, PDF, atau email.', nada='ok'),
], 'Data dan tampilan dipisah.', 'h', 'Bagian sebuah form')

D['workflow'] = alur([
    S('Event', 'Pengajuan dibuat.'),
    S('Cari agent', 'Berdasarkan cabang dan nominal.', cabang=[('Tidak ketemu:', 'work item tidak sampai ke siapa pun.', 'gagal')]),
    S('Work item di inbox', 'Approver membuka dan memutuskan.', nada='kunci',
      cabang=[('Ditolak:', 'kembali ke pemohon dengan alasan.', 'gagal'), ('Lewat deadline:', 'eskalasi ke atasan.', 'gagal')]),
    S('Tindak lanjut', 'Ubah status, posting, kirim notifikasi.', nada='ok'),
], 'Alur approval sederhana.', 'v', 'Alur approval workflow')
