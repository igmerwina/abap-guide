"""Mockup layar per bab: ilustrasi sederhana SAP GUI, ADT, Fiori, atau alat lain, dengan nomor penanda
yang menghubungkan syntax ke bagian layarnya. Bukan tangkapan layar asli.

Tulisan yang diakhiri §n diberi penanda nomor n. Nomor dijelaskan di daftar peta di bawah layar.
"""
import html, re

E = html.escape
JENIS = {'gui': 'SAP GUI', 'adt': 'Eclipse ADT', 'fiori': 'Fiori', 'web': 'Aplikasi web', 'eks': 'Alat di luar SAP'}


def m(s):
    """Teks biasa, dengan penanda kalau diakhiri §n."""
    x = re.match(r'^(.*?)\s*§(\d)$', s, re.S)
    if not x:
        return E(s)
    return f'<span class="pt" data-n="{x[2]}">{E(x[1]) or "&nbsp;"}<b aria-label="penanda {x[2]}">{x[2]}</b></span>'


# blok isi layar
def F(*baris):  # field: (label, isi)
    return '<dl class="sf">' + ''.join(f'<div><dt>{m(a)}</dt><dd>{m(b)}</dd></div>' for a, b in baris) + '</dl>'


def T(kepala, *baris):
    return ('<div class="sscr" tabindex="0" role="region" aria-label="Tabel pada layar, bisa digeser"><table class="st"><thead><tr>' + ''.join(f'<th>{m(k)}</th>' for k in kepala) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{m(c)}</td>' for c in r) + '</tr>' for r in baris) + '</tbody></table></div>')


def C(teks):  # editor kode
    return '<ol class="sc" tabindex="0" aria-label="Contoh kode, bisa digeser">' + ''.join(f'<li><code>{m(l) if l else "&nbsp;"}</code></li>' for l in teks.strip('\n').split('\n')) + '</ol>'


def B(*tombol):
    return '<p class="sb">' + ''.join(f'<span>{m(t)}</span>' for t in tombol) + '</p>'


def K(*tab):  # tab, yang pertama aktif
    return '<p class="sk">' + ''.join(f'<span{" class=on" if i == 0 else ""}>{m(t)}</span>' for i, t in enumerate(tab)) + '</p>'


def R(*item):  # pohon; awali spasi dua untuk anak
    return '<ul class="sr">' + ''.join(f'<li style="--l:{(len(t) - len(t.lstrip())) // 2}">{m(t.lstrip())}</li>' for t in item) + '</ul>'


def S(teks, nada='ok'):  # status bar
    return f'<p class="ss {nada}">{m(teks)}</p>'


def H(teks):
    return f'<p class="sh">{m(teks)}</p>'


def P(kiri, *kanan):  # dua panel
    return f'<div class="sp"><div>{kiri}</div><div>{"".join(kanan)}</div></div>'


def L(*layar, peta, jenis='gui', judul='', buka=''):
    return dict(jenis=jenis, judul=judul, buka=buka, isi=''.join(layar), peta=peta)


def ik(d, warna):  # ikon toolbar, hiasan saja
    return f'<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="{warna}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="{d}"/></svg>'


def gui_atas(buka):  # baris menu dan toolbar sistem seperti SAP GUI
    cmd = buka if buka.startswith('/n') else ''
    menu = ''.join(f'<span>{t}</span>' for t in ('Menu', 'Edit', 'Goto', 'Utilities', 'System', 'Help'))
    simpan = ik('M5 4h11l3 3v13H5zM8 4v5h7V4M8 20v-6h8v6', '#0854a0')
    return (f'<div class="gm" aria-hidden="true">{menu}</div><div class="gt" aria-hidden="true">{ik("M5 13l4 4L19 7", "#188918")}'
            f'<span class="gc">{E(cmd)}</span>{simpan}<i></i>{ik("M11 6l-6 6 6 6M5 12h14", "#188918")}{ik("M6 11l6-6 6 6M12 5v14", "#b07800")}{ik("M6 6l12 12M18 6L6 18", "#bb0000")}'
            f'<i></i>{ik("M7 8V4h10v4M7 17H4v-7h16v7h-3M8 14h8v6H8z", "#515559")}{ik("M10 4a6 6 0 1 0 0 12 6 6 0 0 0 0-12zM15 15l5 5", "#515559")}{ik("M9 9a3 3 0 1 1 4 3c-1 .5-1 1-1 2M12 18h.01", "#0854a0")}</div>')


def render(s):
    nomor = set(re.findall(r'data-n="(\d)"', s['isi']))
    assert nomor == {str(i + 1) for i in range(len(s['peta']))}, (s['judul'], nomor, len(s['peta']))
    peta = ''.join(f'<li><button type="button" data-n="{i}" aria-pressed="false"><b>{i}</b><code>{E(a)}</code><span>{E(b)}</span></button></li>'
                   for i, (a, b) in enumerate(s['peta'], 1))
    gui = s['jenis'] == 'gui'
    atas = gui_atas(s['buka']) if gui else ''
    bawah = '<div class="gs" aria-hidden="true"><span>SAP</span><span>DEV (1) 100</span><span>INS</span></div>' if gui else ''
    return (f'<h2>Lihat di layar</h2><figure class="ly {s["jenis"]}"><div class="lyw">{atas}'
            f'<div class="lyh"><span class="lyt">{E(s["judul"])}</span><span class="lyj">{JENIS[s["jenis"]]}</span></div>'
            f'<p class="lyb">Cara membuka: <code>{E(s["buka"])}</code></p><div class="lyi">{s["isi"]}</div>{bawah}</div>'
            f'<figcaption>Ilustrasi sederhana, bukan tangkapan layar. Tata letak di sistemmu bisa berbeda. Klik nomor di layar atau di daftar untuk lompat ke pasangannya.</figcaption>'
            f'<ul class="lyp">{peta}</ul></figure>')


W = {}

# ---------- Fondasi ----------
W['peta'] = L(F(('Command field', '/nSE80 §1'), ('System / client', 'DEV / 100 §2'), ('User', 'ERWIN')),
    R('SAP Menu §3', '  Accounting', '    Financial Accounting', '  Logistics', '    Sales and Distribution', '  Tools', '    ABAP Workbench'),
    judul='SAP Easy Access', buka='layar pertama setelah login', peta=[
    ('/nSE80', 'Command field: ketik T-code. /n pindah layar, /o buka jendela baru.'),
    ('sy-sysid, sy-mandt', 'Nama sistem dan client, bisa dibaca dari kode.'),
    ('T-code per modul', 'Pohon menu dikelompokkan per modul bisnis: FI, SD, MM, dan seterusnya.')])
W['setup'] = L(P(R('ZLN_LEARN §1', '  Source Code Library', '    Classes', '      ZCL_HELLO §2'),
    C('CLASS zcl_hello DEFINITION PUBLIC.\n  PUBLIC SECTION.\n    INTERFACES if_oo_adt_classrun. §3\nENDCLASS.\nCLASS zcl_hello IMPLEMENTATION.\n  METHOD if_oo_adt_classrun~main.\n    out->write( \'Halo\' ). §4\n  ENDMETHOD.\nENDCLASS.')),
    H('Console'), C('Halo'), jenis='adt', judul='ABAP Development Tools', buka='Eclipse, New ABAP Class, lalu F9', peta=[
    ('package', 'Project Explorer: objek dikelompokkan per package.'),
    ('CLASS zcl_hello', 'Satu class global satu objek di pohon.'),
    ('if_oo_adt_classrun', 'Interface ini membuat class bisa dijalankan dengan F9.'),
    ('out->write( )', 'Hasilnya muncul di view Console.')])
W['transport'] = L(F(('User', 'ERWIN'), ('Request type', 'Workbench §1')),
    R('DEVK900123  Tambah validasi jurnal §2', '  DEVK900124  Task milik ERWIN §3', '    CLAS ZCL_LOAN_POSTING §4', '    DDLS ZC_Loan'), B('Release (F9)'),
    judul='Transport Organizer', buka='/nSE10', peta=[
    ('Workbench vs customizing', 'Kode masuk request workbench, konfigurasi masuk customizing.'),
    ('transport request', 'Unit yang dipindahkan ke QAS dan PRD.'),
    ('task', 'Bagian tiap developer. Release task dulu, baru request.'),
    ('CLAS, DDLS', 'Objek yang berubah tercatat otomatis saat disimpan.')])
W['dasar'] = L(C("DATA lv_total TYPE p LENGTH 13 DECIMALS 2. §1\nlv_total = 150000.\nIF lv_total > 0. §2\n  out->write( |Total { lv_total }| ). §3\nENDIF."),
    H('Debugger, tab Variables'), T(['Nama', 'Nilai', 'Tipe'], ['LV_TOTAL', '150000.00 §4', 'P(13,2)'], ['SY-SUBRC', '0', 'I']),
    jenis='adt', judul='Editor dan debugger', buka='Eclipse: buka class, klik kiri nomor baris untuk breakpoint', peta=[
    ('DATA ... TYPE', 'Deklarasi variabel beserta tipenya.'),
    ('IF ... ENDIF', 'Blok selalu ditutup dengan END...'),
    ('| { } |', 'String template, hasilnya tampil di Console.'),
    ('breakpoint', 'Nilai variabel dilihat di tab Variables.')])
W['ddic'] = L(F(('Transparent Table', 'ZLOAN_HDR §1'), ('Delivery class', 'A')), K('Fields §2', 'Technical Settings', 'Indexes'),
    T(['Field', 'Key', 'Data element', 'Type', 'Length'], ['MANDT', 'X', 'MANDT', 'CLNT', '3'], ['LOAN_ID', 'X §3', 'ZE_LOAN_ID', 'CHAR', '10'], ['STATUS', '', 'ZE_LOAN_STATUS §4', 'CHAR', '1']),
    judul='ABAP Dictionary: Display Table', buka='/nSE11', peta=[
    ('define table zloan_hdr', 'Nama tabel. Di ADT ditulis sebagai source, di SE11 tampil sebagai form.'),
    ('field : type;', 'Tiap baris source menjadi satu baris di tab Fields.'),
    ('key', 'Kolom Key menandai primary key.'),
    ('data element', 'Menentukan tipe, panjang, dan label kolom.')])
W['itab'] = L(C("LOOP AT lt_loan INTO DATA(ls_loan) §1\n     WHERE status = 'A'.\n  ...\nENDLOOP."),
    H('Debugger, tampilan tabel LT_LOAN'), T(['Baris', 'LOAN_ID', 'STATUS', 'PRINCIPAL'], ['1 §2', 'L001', 'A §3', '5000000'], ['2', 'L002', 'C', '2500000'], ['3', 'L003', 'A', '7500000']),
    S('SY-TABIX 1   SY-SUBRC 0 §4'), jenis='adt', judul='Debugger: internal table', buka='klik dua kali nama tabel saat debug', peta=[
    ('LOOP AT lt_loan', 'Berjalan per baris tabel di memori.'),
    ('lt_loan[ 1 ]', 'Nomor baris mulai dari 1, bukan 0.'),
    ("WHERE status = 'A'", 'Hanya baris yang cocok yang diproses.'),
    ('sy-tabix, sy-subrc', 'Nomor baris aktif dan tanda berhasil atau tidak.')])
W['modern'] = L(P(C("DATA(lt_out) = VALUE ty_out( §1\n  FOR ls IN lt_loan\n  WHERE ( status = 'A' ) §2\n  ( id = ls-loan_id\n    label = COND #( WHEN ls-principal > 5000000\n                    THEN 'BESAR' ELSE 'KECIL' ) ) ). §3"),
    H('LT_OUT'), T(['ID', 'LABEL'], ['L001', 'KECIL §4'], ['L003', 'BESAR'])), jenis='adt', judul='Ekspresi dan hasilnya', buka='Eclipse, jalankan dengan F9', peta=[
    ('VALUE', 'Membentuk tabel baru dalam satu ekspresi.'),
    ('FOR ... WHERE', 'Perulangan sekaligus filter.'),
    ('COND #( )', 'Nilai kolom ditentukan oleh kondisi.'),
    ('hasil', 'Setiap iterasi menjadi satu baris.')])
W['sql'] = L(C("SELECT carrid, connid, price §1\n  FROM sflight §2\n  WHERE carrid = 'GA' §3\n  INTO TABLE @DATA(lt)."),
    H('SQL Console'), T(['CARRID', 'CONNID', 'PRICE §4'], ['GA', '0100', '1500000'], ['GA', '0200', '2100000']),
    jenis='adt', judul='Data Preview dan SQL Console', buka='klik kanan tabel, Open With, Data Preview (F8)', peta=[
    ('SELECT kolom', 'Menentukan kolom yang tampil.'),
    ('FROM', 'Tabel atau CDS view sumber.'),
    ('WHERE', 'Filter dikerjakan di database.'),
    ('hasil', 'Di program hasil ini masuk ke internal table.')])
W['oop'] = L(P(R('ZCL_LOAN_SERVICE §1', '  Attributes', '    mo_calc §2', '  Methods', '    constructor §3', '    get_total §4'),
    C("METHODS constructor\n  IMPORTING io_calc TYPE REF TO\n    zif_interest_calc.\nMETHODS get_total\n  RETURNING VALUE(rv_total) TYPE ty_amt.")), jenis='adt', judul='Outline class', buka='Eclipse, view Outline', peta=[
    ('CLASS ... DEFINITION', 'Class dan isinya tampil sebagai pohon.'),
    ('PRIVATE SECTION. DATA', 'Atribut: ketergantungan disimpan di sini.'),
    ('constructor', 'Tempat dependency disuntikkan.'),
    ('RETURNING VALUE( )', 'Method publik dengan satu hasil.')])
W['exception'] = L(H('Runtime error'), F(('Kategori', 'ABAP programming error'), ('Exception', 'CX_SY_ZERODIVIDE §1'), ('Program', 'ZCL_LOAN_SERVICE===CP')),
    H('Source Code Extract'), C("  lv_rate = lv_total / lv_count. §2"), H('Pesan yang benar di layar'), S('Jumlah angsuran harus lebih dari nol §3', 'bad'),
    judul='ABAP Runtime Errors', buka='/nST22', peta=[
    ('cx_sy_zerodivide', 'Exception yang tidak ditangkap menjadi dump.'),
    ('baris penyebab', 'ST22 menunjuk baris kode tempat error.'),
    ("MESSAGE e001(zln)", 'Kalau ditangkap, user hanya melihat pesan yang jelas.')])
W['modular'] = L(F(('Function Module', 'BAPI_ACC_DOCUMENT_POST §1')), K('Import', 'Export', 'Tables', 'Source code'),
    T(['Parameter', 'Typing', 'Isi'], ['DOCUMENTHEADER §2', 'BAPIACHE09', 'header'], ['ACCOUNTGL', 'BAPIACGL09', 'baris akun'], ['RETURN §3', 'BAPIRET2', 'pesan']),
    B('Test/Execute (F8) §4'), judul='Function Builder', buka='/nSE37', peta=[
    ('CALL FUNCTION', 'Nama function module yang dipanggil.'),
    ('EXPORTING', 'Yang kamu kirim masuk ke parameter Import milik FM.'),
    ('TABLES return', 'Pesan sukses atau error. Selalu diperiksa.'),
    ('uji tanpa kode', 'FM bisa dicoba langsung. BAPI perlu commit terpisah.')])
W['classic'] = L(H('Layar pilihan'), F(('Company code §1', '1000'), ('Posting date §2', '01.12.2026  to  31.12.2026')), B('Execute (F8) §3'),
    H('Hasil ALV'), T(['CoCode', 'Document', 'Amount §4'], ['1000', '100000045', '10.000.000']), judul='Report klasik', buka='/nSE38 lalu F8, atau T-code report', peta=[
    ('PARAMETERS p_bukrs', 'Satu kotak isian.'),
    ('SELECT-OPTIONS s_budat', 'Kotak dari-sampai.'),
    ('START-OF-SELECTION', 'Kode yang jalan setelah Execute.'),
    ('cl_salv_table', 'Menampilkan internal table sebagai grid.')])
W['debug'] = L(P(C("  lv_total = 0.\n  LOOP AT lt_item INTO DATA(ls). §1\n    lv_total += ls-amount. §2\n  ENDLOOP."),
    H('Variables'), T(['Nama', 'Nilai'], ['LV_TOTAL', '750000 §3']), H('Call Stack'), R('ZCL_SUM->TOTAL §4', '  ZCL_REPORT->RUN')),
    B('F5 Step Into', 'F6 Step Over', 'F8 Resume'), jenis='adt', judul='Debug perspective', buka='pasang breakpoint lalu jalankan', peta=[
    ('breakpoint', 'Program berhenti di baris ini.'),
    ('F5 / F6', 'Masuk ke method atau lewati.'),
    ('watch', 'Nilai variabel saat ini.'),
    ('NEW ... ->run( )', 'Call stack: siapa memanggil siapa.')])

# ---------- Clean code ----------
def atc(judul, kode, temuan, peta):
    return L(C(kode), H('ATC Problems'), T(['Prioritas', 'Temuan'], *temuan), jenis='adt', judul=judul, buka='klik kanan objek, Run As, ABAP Test Cockpit', peta=peta)

W['cc'] = atc('Editor dan hasil ATC', "SELECT * FROM zloan_hdr §1\n  INTO TABLE @DATA(lt).\nLOOP AT lt INTO DATA(x). §2\nENDLOOP.\nB(ctrl) = 'X'.",
    [['2 §3', 'SELECT * padahal hanya butuh dua kolom']], [('SELECT *', 'Pilih kolom yang dipakai saja.'), ('x', 'Nama satu huruf tidak menjelaskan apa-apa.'), ('ATC', 'Pelanggaran muncul sebagai daftar temuan.')])
W['cc-nama'] = L(C("CONSTANTS status_active TYPE c LENGTH 1 VALUE 'A'. §1\nIF loan-status = status_active. §2\n  overdue_loans = count_overdue( loan ). §3\nENDIF."),
    H('Refactor'), R('Rename (Alt+Shift+R) §4', 'Extract Constant', 'Extract Method'), jenis='adt', judul='Quick fix di editor', buka='taruh kursor di nama, Ctrl+1', peta=[
    ('CONSTANTS', 'Angka atau huruf ajaib diberi nama.'), ('status_active', 'Kondisi terbaca seperti kalimat.'), ('count_overdue( )', 'Nama method menjelaskan maksud.'), ('Rename', 'ADT mengganti semua pemakaian sekaligus.')])
W['cc-method'] = L(C("METHOD process. §1\n  validate( ). §2\n  calculate( ).\n  save( ).\nENDMETHOD."), H('Outline'),
    R('process §3', '  validate', '  calculate', '  save'), H('Quick fix'), R('Extract Method (Alt+Shift+M) §4'), jenis='adt', judul='Memecah method', buka='blok kode, lalu Alt+Shift+M', peta=[
    ('METHOD', 'Method utama pendek, isinya daftar langkah.'), ('validate( )', 'Tiap langkah satu method.'), ('struktur class', 'Outline menunjukkan pembagian tugas.'), ('Extract Method', 'Blok yang dipilih jadi method baru.')])
W['cc-logika'] = atc('Kondisi dan alur', "IF loan IS INITIAL. §1\n  RETURN.\nENDIF.\nCASE loan-status. §2\n  WHEN 'A'.\n  WHEN OTHERS.\nENDCASE.",
    [['3 §3', 'IF bersarang lebih dari tiga tingkat']], [('IF ... RETURN', 'Kasus gagal keluar lebih dulu.'), ('CASE', 'Satu nilai, banyak pilihan.'), ('ATC', 'Sarang yang terlalu dalam bisa dilaporkan.')])
W['cc-tabel'] = L(C("DATA loans TYPE SORTED TABLE OF ty_loan §1\n  WITH UNIQUE KEY loan_id.\nIF line_exists( loans[ loan_id = id ] ). §2\nENDIF."),
    H('SQL Trace'), T(['Statement', 'Executions', 'Records'], ['SELECT ZLOAN_HDR', '1 §3', '500'], ['SELECT ZLOAN_ITM', '500 §4', '6000']), judul='Akses tabel dan jejaknya', buka='/nST05, Activate Trace, jalankan, Display', peta=[
    ('SORTED TABLE', 'Pilih jenis tabel sesuai cara mencari.'), ('line_exists( )', 'Cek keberadaan tanpa membaca isi.'), ('satu SELECT', 'Sehat: sekali jalan untuk banyak baris.'), ('SELECT dalam LOOP', 'Jumlah eksekusi besar adalah tandanya.')])
W['cc-error'] = L(C("TRY.\n    service->post( loan ). §1\n  CATCH zcx_loan_error INTO DATA(error). §2\n    log->add( error->get_text( ) ). §3\nENDTRY."),
    H('ABAP Unit'), R('ltc_post  2 runs, 1 failure §4', '  rejects_empty_amount', '  posts_valid_loan'), jenis='adt', judul='Error handling dan test', buka='Ctrl+Shift+F10 untuk unit test', peta=[
    ('RAISING', 'Method melempar exception, bukan kode angka.'), ('CATCH', 'Tangkap yang spesifik.'), ('get_text( )', 'Jangan ditelan: catat pesannya.'), ('FOR TESTING', 'Hasil test tampil di view ABAP Unit.')])

# ---------- HANA dan data ----------
W['hana'] = L(T(['Layer', 'Dikerjakan', 'Waktu'], ['ABAP §1', 'menjumlah di LOOP', '820 ms'], ['HANA §2', 'SUM di SQL', '12 ms']), H('Plan Visualizer'),
    R('Column Search §3', '  Aggregation', '  Table SFLIGHT'), jenis='adt', judul='Perbandingan eksekusi', buka='SQL Console, Run With, ABAP SQL trace atau PlanViz', peta=[
    ('LOOP + +=', 'Data ditarik dulu ke aplikasi.'), ('SUM( ) GROUP BY', 'Hitungan didorong ke database.'), ('execution plan', 'Menunjukkan apa yang dikerjakan HANA.')])
W['cds'] = L(P(C("define view entity ZI_Loan §1\n  as select from zloan_hdr\n  association [0..*] to ZI_LoanItem §2\n{\n  key loan_id as LoanId, §3\n      principal as Principal\n}"),
    H('Data Preview'), T(['LoanId', 'Principal'], ['L001 §4', '5000000'])), jenis='adt', judul='Data Definition', buka='New, Other, Data Definition; F8 untuk preview', peta=[
    ('define view entity', 'Objek CDS, di transport bertipe DDLS.'), ('association', 'Relasi yang baru dijoin kalau dipakai.'), ('key ... as', 'Alias menjadi nama kolom di preview.'), ('F8', 'Melihat isi view langsung.')])
W['cds2'] = L(C("@UI.selectionField: [{ position: 10 }] §1\n@UI.lineItem: [{ position: 10 }] §2\n@Search.defaultSearchElement: true\nCompanyCode,"),
    H('Hasil di Fiori Elements'), F(('Company Code §1', '1000')), T(['Company Code §2', 'Amount'], ['1000', '10.000.000']), H('Role DCL'), S('Baris perusahaan lain tidak tampil §3'),
    jenis='fiori', judul='Annotation menjadi layar', buka='Service Binding, Preview', peta=[
    ('@UI.selectionField', 'Menjadi filter di atas tabel.'), ('@UI.lineItem', 'Menjadi kolom tabel.'), ('define role (DCL)', 'Menyaring baris sesuai otorisasi user.')])
W['amdp'] = L(C("CLASS zcl_amdp DEFINITION.\n  INTERFACES if_amdp_marker_hdb. §1\n...\nMETHOD totals BY DATABASE PROCEDURE §2\n  FOR HDB LANGUAGE SQLSCRIPT\n  USING sflight. §3\n  et_total = SELECT carrid, SUM( price ) AS total\n               FROM sflight GROUP BY carrid;\nENDMETHOD."),
    H('Hasil'), T(['CARRID', 'TOTAL §4'], ['GA', '3600000']), jenis='adt', judul='AMDP class', buka='class ABAP biasa di ADT', peta=[
    ('if_amdp_marker_hdb', 'Penanda bahwa class berisi prosedur database.'), ('BY DATABASE PROCEDURE', 'Isi method adalah SQLScript, bukan ABAP.'), ('USING', 'Tabel yang dipakai harus didaftarkan.'), ('et_total', 'Variabel SQLScript kembali ke ABAP.')])
W['perf'] = L(F(('Trace', 'SQL Trace ON §1')), T(['Duration µs', 'Object', 'Records', 'Statement'], ['182.000 §2', 'BSEG', '50.000', 'SELECT * ...'], ['900', 'T001', '1 §3', 'SELECT SINGLE ...']),
    S('Identical selects: 500 §4', 'bad'), judul='Performance Trace', buka='/nST05', peta=[
    ('Activate Trace', 'Rekam, jalankan program, matikan, lalu lihat.'), ('WHERE, kolom', 'Baris terlama adalah target pertama.'), ('UP TO 1 ROWS', 'Jumlah baris yang benar-benar diambil.'), ('SELECT dalam LOOP', 'Query identik berulang.')])

# ---------- ABAP modern ----------
W['clean'] = L(C("SELECT * FROM mara §1\n  INTO TABLE @DATA(lt)."), S('MARA tidak released. Pakai I_Product §2', 'bad'), H('Released Objects'),
    R('Core Data Services', '  I_Product  (C1 released) §3', 'Classes', '  CL_ABAP_CONTEXT_INFO'), jenis='adt', judul='Cek released API', buka='Project Explorer, Released Objects', peta=[
    ('FROM mara', 'Akses langsung tabel SAP ditolak di ABAP Cloud.'), ('syntax check', 'Pesan menyebutkan penggantinya.'), ('FROM i_product', 'Objek resmi yang boleh dipakai.')])
W['rap1'] = L(P(R('ZLN_LOAN', '  ZR_Loan (DDLS) §1', '  ZR_Loan (BDEF) §2', '  ZBP_R_Loan (CLAS)', '  ZUI_Loan (SRVD) §3', '  ZUI_Loan_O4 (SRVB)'),
    C("managed implementation in class zbp_r_loan unique;\nstrict ( 2 );\ndefine behavior for ZR_Loan alias Loan\n{ create; update; delete; } §4")), jenis='adt', judul='Objek satu business object', buka='klik kanan tabel, Generate ABAP Repository Objects', peta=[
    ('define root view entity', 'Model data.'), ('define behavior for', 'Operasi yang diizinkan.'), ('define service', 'Entity yang diekspos.'), ('create; update; delete;', 'Operasi CRUD yang disediakan framework.')])
W['rap2'] = L(T(['Loan', 'Status', 'Principal'], ['L001 §1', 'Draft §2', '5.000.000']), B('Edit', 'Approve §3', 'Save'), S('Principal harus lebih dari nol §4', 'bad'),
    jenis='fiori', judul='Object page dengan draft', buka='Service Binding, Preview', peta=[
    ('define behavior', 'Satu instance business object.'), ('with draft', 'Perubahan tersimpan sementara.'), ('action approve', 'Menjadi tombol.'), ('validation', 'Pesan error muncul saat simpan.')])
W['eml'] = L(C("MODIFY ENTITIES OF zr_loan §1\n  ENTITY Loan\n  UPDATE FIELDS ( status ) §2\n  WITH VALUE #( ( %tky = key status = 'A' ) )\n  FAILED DATA(failed) §3\n  REPORTED DATA(reported).\nCOMMIT ENTITIES. §4"),
    H('Debugger'), T(['Variabel', 'Isi'], ['FAILED-LOAN', '0 baris'], ['REPORTED-LOAN', '0 baris']), jenis='adt', judul='EML di editor', buka='class ABAP, jalankan dengan F9', peta=[
    ('MODIFY ENTITIES', 'Memanggil business object, bukan UPDATE tabel.'), ('UPDATE FIELDS', 'Hanya field yang disebut yang berubah.'), ('FAILED, REPORTED', 'Daftar gagal dan pesan. Selalu dicek.'), ('COMMIT ENTITIES', 'Menyimpan permanen.')])
W['odata'] = L(F(('Service Definition', 'ZUI_LOAN §1'), ('Binding Type', 'OData V4 - UI §2'), ('Local Endpoint', 'Published §3')),
    T(['Entity Set', 'Aksi'], ['Loan', 'Preview... §4']), jenis='adt', judul='Service Binding', buka='New Service Binding, lalu Publish', peta=[
    ('expose ZC_Loan as Loan;', 'Isi service definition.'), ('protokol', 'Dipilih saat membuat binding.'), ('Publish', 'Membuat URL aktif.'), ('entity set', 'Preview membuka aplikasi Fiori Elements.')])
W['enhance'] = L(F(('BAdI name', 'BADI_ACC_DOCUMENT §1'), ('Implementation', 'ZLN_ACC_CHECK §2')), K('Interface', 'Filter'),
    T(['Method', 'Implementasi'], ['CHANGE §3', 'ZCL_IM_ACC_CHECK']), S('Implementation is called: Active §4'), judul='BAdI Builder', buka='/nSE18 untuk definisi, /nSE19 untuk implementasi', peta=[
    ('GET BADI', 'Definisi BAdI milik SAP.'), ('implementasi', 'Wadah buatanmu, masuk transport.'), ('METHOD if_ex_...~change', 'Method yang kamu isi.'), ('activate', 'Tanpa diaktifkan kodemu tidak dipanggil.')])
W['auth'] = L(C("AUTHORITY-CHECK OBJECT 'F_BKPF_BUK' §1\n  ID 'BUKRS' FIELD '1000' §2\n  ID 'ACTVT' FIELD '03'. §3"), H('SU53'),
    T(['Object', 'Field', 'Nilai yang diminta', 'Status'], ['F_BKPF_BUK', 'BUKRS', '1000', 'Ditolak §4']), judul='Cek otorisasi yang gagal', buka='/nSU53 tepat setelah error', peta=[
    ('OBJECT', 'Objek otorisasi yang diperiksa.'), ('ID BUKRS', 'Batas data: company code.'), ('ACTVT', '01 buat, 02 ubah, 03 lihat.'), ('sy-subrc <> 0', 'SU53 menunjukkan apa yang kurang.')])
W['test'] = L(C("CLASS ltc_calc DEFINITION FOR TESTING §1\n  RISK LEVEL HARMLESS DURATION SHORT.\n...\n  METHOD total_of_two_items. §2\n    cl_abap_unit_assert=>assert_equals( §3\n      act = cut->total( items ) exp = 300 ).\n  ENDMETHOD."),
    H('ABAP Unit'), R('ltc_calc  1 run, 0 failure §4', '  total_of_two_items'), jenis='adt', judul='Test class', buka='Ctrl+Shift+F10', peta=[
    ('FOR TESTING', 'Class khusus test.'), ('METHOD ... FOR TESTING', 'Satu skenario satu method.'), ('assert_equals', 'Membandingkan hasil dengan harapan.'), ('hijau atau merah', 'Ringkasan hasil di view ABAP Unit.')])

# ---------- Finance ----------
W['fi'] = L(F(('Document Date §1', '22.12.2026'), ('Company Code §2', '1000'), ('Currency', 'IDR')),
    T(['G/L Account', 'D/C', 'Amount', 'Cost Center'], ['113100 §3', 'Debit', '10.000.000', ''], ['111200', 'Credit', '10.000.000', '']), S('Saldo: 0,00 IDR §4'),
    judul='Enter G/L Account Document', buka='/nFB50', peta=[
    ('BLDAT, BUDAT', 'Tanggal dokumen dan tanggal posting.'), ('BUKRS', 'Company code pemilik jurnal.'), ('HKONT, SHKZG', 'Akun dan sisi debit (S) atau kredit (H).'), ('debit = kredit', 'Tidak bisa disimpan kalau selisih.')])
W['glbapi'] = L(H('Import: DOCUMENTHEADER'), F(('COMP_CODE §1', '1000'), ('PSTNG_DATE', '20261222')),
    H('Tables: ACCOUNTGL dan CURRENCYAMOUNT'), T(['ITEMNO_ACC', 'GL_ACCOUNT', 'AMT_DOCCUR'], ['0000000001 §2', '0000113100', '10000000 §3'], ['0000000002', '0000111200', '-10000000']),
    H('Tables: RETURN'), S('S RW 605 Document posted successfully §4'), judul='Test BAPI_ACC_DOCUMENT_POST', buka='/nSE37, F8', peta=[
    ('documentheader-comp_code', 'Struktur header.'), ('itemno_acc', 'Penghubung baris akun dengan nilainya.'), ('amt_doccur', 'Positif debit, negatif kredit.'), ('return', 'Cek tipe E atau A, lalu commit.')])
W['glrap'] = L(C("MODIFY ENTITIES OF i_journalentrytp §1\n  ENTITY JournalEntry\n  EXECUTE Post FROM lt_entry §2\n  FAILED DATA(failed) REPORTED DATA(reported).\nCOMMIT ENTITIES RESPONSES §3\n  OF i_journalentrytp COMMITTED DATA(done)."),
    H('Hasil di FB03'), F(('Document Number', '100000046 §4'), ('Fiscal Year', '2026')), jenis='adt', judul='Posting lewat EML', buka='class di ADT, hasil dilihat di /nFB03', peta=[
    ('i_journalentrytp', 'Business object standar untuk jurnal.'), ('EXECUTE Post', 'Action yang melakukan posting.'), ('COMMIT ENTITIES', 'Nomor dokumen final keluar di sini.'), ('done-journalentry', 'Nomor yang sama terlihat di FB03.')])
W['glrobust'] = L(H('Tabel log'), T(['EXTERNAL_ID', 'STATUS', 'BELNR', 'MESSAGE'], ['TX001 §1', 'S §2', '100000046', ''], ['TX002', 'E', '', 'Periode tertutup §3']),
    H('Reversal'), F(('Document Number', '100000046'), ('Reversal Reason', '01 §4')), judul='Log posting dan reversal', buka='/nSE16N untuk log, /nFB08 untuk reversal', peta=[
    ('WHERE external_id =', 'Kunci anti duplikat dari pengirim.'), ("status = 'S'", 'Sudah sukses: jangan posting lagi.'), ('error->get_text( )', 'Alasan gagal disimpan untuk diproses ulang.'), ('BAPI_ACC_DOCUMENT_REV_POST', 'Koreksi dengan membalik, bukan menghapus.')])

# ---------- Integrasi ----------
W['al11'] = L(F(('Directory parameter', 'DIR_HOME'), ('Directory', '/interface/loan/in §1')),
    T(['Name', 'Size', 'Owner', 'Changed'], ['jurnal_20261222.csv §2', '2.048', 'dscadm §3', '22.12.2026']), H('Isi file'), C("TX001;20261222;113100;;10000000;Piutang §4"),
    judul='SAP Directories', buka='/nAL11', peta=[
    ('OPEN DATASET path', 'Folder di application server, bukan di laptop.'), ('nama file', 'Yang kamu tulis di path setelah folder.'), ('user server', 'File dibuat oleh user sistem.'), ('READ DATASET INTO line', 'Dibaca satu baris per panggilan.')])
W['file2'] = L(F(('File path §1', '/interface/loan/in/jurnal.csv'), ('Test run §2', 'X')), B('Execute (F8)'),
    T(['Baris', 'External ID', 'Status', 'Pesan'], ['2', 'TX001', 'OK §3', 'Siap diposting'], ['6', 'TX003', 'Error', 'Tanggal tidak valid §4']), judul='Program import jurnal', buka='T-code report Z milikmu', peta=[
    ('PARAMETERS p_file', 'Lokasi file.'), ('PARAMETERS p_test', 'Default hidup: tidak menulis data.'), ('SPLIT ... AT \';\'', 'Baris dipecah lalu divalidasi.'), ('add_log( )', 'Error ditampilkan per baris.')])
W['idoc'] = L(P(R('IDoc 0000000123456 §1', '  Control record', '  Data records', '    E1BPACHE09 §2', '    E1BPACGL09', '  Status records', '    51 Error §3'),
    F(('Basic type', 'ACC_DOCUMENT03'), ('Partner', 'LS / LOANAPP §4'), ('Direction', '2 Inbound'))), judul='IDoc Display', buka='/nWE02', peta=[
    ('DOCNUM', 'Nomor IDoc.'), ('segment', 'Struktur data, dibaca di function inbound.'), ('status 51', 'Gagal di aplikasi, proses ulang lewat BD87.'), ('partner profile', 'Diatur di WE20.')])
W['http'] = L(F(('RFC Destination', 'ZLOAN_API §1'), ('Connection Type', 'G'), ('Target Host', 'api.example.com §2'), ('Path Prefix', '/v1/loans §3'), ('SSL', 'Active')),
    B('Connection Test §4'), judul='RFC Destination', buka='/nSM59', peta=[
    ("create_by_destination( 'ZLOAN_API' )", 'Kode hanya menyebut nama destination.'), ('host', 'Alamat server, beda per sistem.'), ('set_uri', 'Path tambahan.'), ('get_status( )', 'Uji koneksi dan sertifikat di sini dulu.')])
W['pipo1'] = L(P(R('Integration Directory', '  Sender channel  REST §1', '  Receiver determination §2', '  Interface determination', '  Receiver channel  Proxy §3'),
    T(['Message ID', 'Status'], ['a1b2...', 'Successful §4'])), jenis='web', judul='PI/PO: konfigurasi dan monitor', buka='Java stack PI, halaman /dir/start', peta=[
    ('POST dari Spring Boot', 'Masuk lewat sender adapter.'), ('tujuan', 'Ditentukan dari konfigurasi, bukan kode.'), ('proxy class', 'Sisi SAP menerima sebagai method ABAP.'), ('message ID', 'Kunci untuk menelusuri.')])
W['pipo2'] = L(P(R('Service Interface  SI_Loan_Out §1', 'Message Type  MT_Loan', 'Message Mapping  MM_Loan §2', 'Operation Mapping  OM_Loan'),
    T(['Source', 'Target'], ['loanId', 'LoanID §3'], ['amount', 'AMT_DOCCUR'], ['date', 'PSTNG_DATE §4'])), jenis='web', judul='ESR: message mapping', buka='Enterprise Services Builder', peta=[
    ('interface', 'Kontrak pesan, mirip OpenAPI.'), ('mapping', 'Objek terpisah antara dua struktur.'), ('payload field', 'Tarik garis dari sumber ke target.'), ('fungsi', 'Konversi format di dalam mapping.')])
W['pipo3'] = L(F(('Message ID §1', 'a1b2c3d4'), ('Interface', 'SI_Loan_In §2'), ('Status', 'Error in application §3')), H('Error'), S('Cost center CC999 tidak ada §4', 'bad'),
    judul='Monitor for Processed XML Messages', buka='/nSXMB_MONI', peta=[
    ('message ID', 'Dicari dari sisi pengirim.'), ('CLASS zcl_..._in', 'Proxy class yang menerima.'), ('RAISE EXCEPTION', 'Fault dari proxy membuat status error.'), ('get_text( )', 'Pesan yang kamu tulis muncul di sini.')])
W['cpi'] = L(R('Sender HTTPS §1', '  Content Modifier', '  Groovy Script §2', '  Message Mapping §3', 'Receiver OData §4'), H('Monitor'), S('MPL: Completed'),
    jenis='web', judul='Integration Flow', buka='SAP Integration Suite, Design, Integrations', peta=[
    ('HTTP POST', 'Titik masuk dari aplikasi.'), ('processData(message)', 'Kode Groovy di tengah alur.'), ('mapping', 'Ubah struktur pesan.'), ('adapter', 'Kirim ke S/4HANA.')])
W['event'] = L(C("define behavior for ZR_Loan\n{\n  event Approved parameter ZA_LoanApproved; §1\n}\n...\nRAISE ENTITY EVENT zr_loan~Approved §2\n  FROM events."),
    H('Event binding'), F(('Namespace', 'zloan'), ('Topic', 'zloan/loan/approved/v1 §3'), ('Konsumen', 'Kafka lewat event broker §4')), jenis='adt', judul='Event di RAP', buka='New, Event Binding', peta=[
    ('event', 'Didaftarkan di behavior definition.'), ('RAISE ENTITY EVENT', 'Dipanggil saat save.'), ('event binding', 'Nama topic yang keluar.'), ('subscriber', 'Aplikasi Java menerima pesannya.')])

# ---------- RICEFW ----------
W['ricefw'] = L(T(['ID', 'Jenis', 'Nama', 'Status'], ['LN-R-001 §1', 'Report', 'Angsuran jatuh tempo', 'Build'], ['LN-I-002', 'Interface', 'Jurnal pencairan', 'SIT §2']),
    H('Objek milik LN-R-001'), R('Package ZLN_REPORT', '  ZCL_DUE_REPORT §3', '  ZLN_DUE_REPORT', '  ZLNDUE (T-code) §4'), jenis='eks', judul='Daftar objek RICEFW proyek', buka='spreadsheet atau Jira proyek', peta=[
    ('ID objek', 'Dipakai juga di komentar transport.'), ('status', 'Posisi di siklus FS sampai go-live.'), ('CLASS, REPORT', 'Kode yang dibuat untuk objek itu.'), ('SE93', 'T-code yang dibuka user.')])
W['rice-r'] = L(H('Layar pilihan'), F(('Airline §1', 'GA  to'), ('Tanggal §2', '22.12.2026')), H('ALV'), B('Sort', 'Filter', 'Export §3'),
    T(['Airline', 'Flight', 'Date', 'Seats §4'], ['GA', '0100', '20.12.2026', '150'], ['', '', 'Subtotal', '150']), judul='Report ZLN_DUE_REPORT', buka='T-code report atau /nSE38 lalu F8', peta=[
    ('SELECT-OPTIONS s_carr', 'Kotak dari-sampai dengan banyak pilihan.'), ('PARAMETERS p_date', 'Satu nilai.'), ('set_all( abap_true )', 'Mengaktifkan tombol standar ALV.'), ('add_aggregation', 'Total dan subtotal kolom.')])
W['rice-i'] = L(F(('Endpoint §1', 'POST /journals'), ('Idempotency-Key §2', 'TX001')), H('Monitor di SAP'),
    T(['External ID', 'Arah', 'Status', 'Dokumen'], ['TX001', 'Inbound', 'Sukses §3', '100000046'], ['TX002', 'Inbound', 'Error §4', '']), B('Proses ulang'), judul='Monitor interface', buka='aplikasi monitor Z, atau /nWE02, /nSXMB_MONI', peta=[
    ('cl_http_client, proxy, OData', 'Titik masuk atau keluar.'), ('external_id', 'Kunci dari pengirim.'), ('rv_belnr', 'Hasil yang dikembalikan.'), ('CATCH', 'Error tersimpan dan bisa diproses ulang.')])
W['rice-c'] = L(F(('Project', 'LOAN_MIGRATION'), ('Migration object', 'G/L balance §1')), K('Upload File §2', 'Prepare', 'Simulate', 'Migrate'),
    T(['Instance', 'Simulasi', 'Pesan'], ['1000', 'OK §3', ''], ['1002', 'Error', 'Akun tidak ditemukan §4']), jenis='fiori', judul='Migrate Your Data', buka='Fiori Launchpad, Migrate Your Data', peta=[
    ('objek migrasi', 'Setara program upload siap pakai.'), ('template file', 'File diisi lalu diunggah.'), ("p_test = 'X'", 'Simulasi memvalidasi tanpa menyimpan.'), ('add_log( )', 'Error per data diperbaiki lalu diulang.')])
W['rice-e'] = L(C("FUNCTION-POOL ... (program standar SAP)\n  GET BADI lo_badi. §1\n  CALL BADI lo_badi->check §2\n    CHANGING ct_messages = lt_msg."), H('Implementasimu'),
    R('ZLN_ENH_IMPL §3', '  ZCL_IM_LOAN_CHECK', '    CHECK §4'), jenis='adt', judul='Dari program standar ke kodemu', buka='Ctrl+Shift+A, cari nama BAdI', peta=[
    ('GET BADI', 'SAP mencari implementasi yang aktif.'), ('CALL BADI', 'Titik SAP memanggilmu.'), ('enhancement implementation', 'Objek milikmu, ikut transport.'), ('METHOD', 'Logika tambahan ditulis di sini.')])
W['rice-f'] = L(P(R('ZSF_LOAN_LETTER', '  Global Settings', '    Form Interface §1', '  Pages and Windows', '    HEADER §2', '    MAIN', '      Table IT_ITEMS §3'),
    H('Print preview'), F(('Surat Persetujuan', 'No. L001'), ('Nama', 'Budi §4')), T(['Ke', 'Jatuh tempo', 'Jumlah'], ['1', '22.01.2027', '500.000'])), judul='SAP Smart Forms: Form Builder', buka='/nSMARTFORMS', peta=[
    ('EXPORTING is_header', 'Parameter di Form Interface.'), ('window', 'Area di halaman.'), ('TABLES it_items', 'Tabel diulang per baris di MAIN.'), ('nama = ls_header-name', 'Nilai data muncul di hasil cetak.')])
W['rice-w'] = L(H('My Inbox'), T(['Task', 'Dari', 'Deadline'], ['Approve pinjaman L001 §1', 'Sari', '24.12.2026 §2']), F(('Jumlah', '75.000.000'), ('Cabang', 'Jakarta')), B('Approve §3', 'Reject'),
    H('Log'), S('Event APPROVAL_REQUESTED diterima §4'), jenis='fiori', judul='My Inbox', buka='Fiori My Inbox, atau /nSBWP', peta=[
    ('task TS...', 'Work item untuk approver.'), ('deadline', 'Lewat batas akan dieskalasi.'), ('keputusan', 'Hasilnya menentukan cabang alur.'), ('cl_swf_evt_event=>raise', 'Pemicu, terlihat di SWEL.')])

# ---------- Operasional dan penutup ----------
W['job'] = L(F(('Job name', 'ZLN_DAILY §1'), ('Job class', 'C')), T(['Step', 'Program', 'Variant'], ['1', 'ZLN_DUE_REPORT §2', 'HARIAN']), F(('Start', 'Daily 01:00 §3'), ('Status', 'Finished §4')),
    judul='Define Background Job', buka='/nSM36 untuk membuat, /nSM37 untuk memantau', peta=[
    ("JOB_OPEN jobname", 'Nama job.'), ('SUBMIT ... VIA JOB', 'Program dan variant yang dijalankan.'), ('JOB_CLOSE', 'Jadwal mulai dan periode.'), ('sy-batch', 'Hasil dan log dilihat di SM37.')])
W['lock'] = L(H('Lock entries'), T(['User', 'Table', 'Argument'], ['ERWIN §1', 'ZLOAN_HDR', '100L001 §2']), H('Application log'),
    F(('Object', 'ZLOAN §3'), ('Subobject', 'POSTING')), S('Error: periode tertutup §4', 'bad'), judul='Lock dan log', buka='/nSM12 untuk lock, /nSLG1 untuk log', peta=[
    ('ENQUEUE_EZ_...', 'Lock milik user mana.'), ('loan_id', 'Nilai kunci yang dikunci.'), ('cl_bali_log / BAL_LOG_CREATE', 'Object dan subobject log (SLG0).'), ('add_item', 'Pesan yang bisa dibaca support.')])
W['tcode'] = L(F(('Command field', '/nST22 §1')), T(['Gejala', 'Buka'], ['Dump', 'ST22'], ['Lock nyangkut', 'SM12 §2'], ['Job gagal', 'SM37'], ['IDoc error', 'WE02 §3'], ['Otorisasi', 'SU53 §4']),
    judul='Peta layar untuk support', buka='command field di layar mana pun', peta=[
    ('/n, /o', 'Awalan untuk pindah atau buka jendela baru.'), ('ENQUEUE', 'Lock dari program terlihat di sini.'), ('IDoc', 'Monitor interface sesuai jalurnya.'), ('AUTHORITY-CHECK', 'Penyebab pesan tidak berwenang.')])
W['devops'] = L(F(('Repository', 'github.com/org/zloan §1'), ('Branch', 'main §2'), ('Package', 'ZLN_LOAN')),
    T(['Objek', 'Status'], ['ZCL_LOAN_SERVICE', 'Modified §3'], ['ZR_LOAN', 'Sama']), B('Pull', 'Stage', 'Push §4'), judul='abapGit', buka='/nZABAPGIT atau plugin abapGit di ADT', peta=[
    ('package', 'Satu package dipetakan ke satu repo.'), ('git branch', 'Cabang yang aktif di sistem.'), ('diff', 'Objek yang berbeda dari repo.'), ('git commit, push', 'Kirim perubahan sebagai file teks.')])
W['capstone'] = L(F(('Filter status', 'Gagal §1')), T(['External ID', 'Cabang', 'Status', 'Pesan'], ['TX002 §2', 'Jakarta', 'E', 'Periode tertutup']), B('Repost §3'), S('1 jurnal diposting: 100000047 §4'),
    jenis='fiori', judul='Monitor Jurnal Pinjaman', buka='Preview service binding proyekmu', peta=[
    ('@UI.selectionField', 'Filter status.'), ('define view entity', 'Baris dari CDS root.'), ('action repost', 'Tombol proses ulang.'), ('ZIF_JOURNAL_POSTER', 'Posting lewat poster yang sama.')])
W['kamus'] = L(T(['Di IntelliJ', 'Di ADT', 'Di SAP GUI'], ['Ctrl+N cari class', 'Ctrl+Shift+A §1', 'SE24'], ['Run', 'F9 §2', 'F8'], ['Debug', 'Breakpoint §3', '/h'], ['Log', 'Console', 'SLG1 §4']),
    jenis='eks', judul='Padanan cepat', buka='simpan sebagai contekan', peta=[
    ('Open Development Object', 'Cari objek apa pun.'), ('if_oo_adt_classrun', 'Menjalankan class.'), ('BREAK-POINT', 'Berhenti di debugger.'), ('logger', 'Log aplikasi untuk support.')])

W['gui-menu'] = L(F(('Command field', '/nSE80 §1')), P(R('SAP menu §2', '  Office', '  Accounting', '  Tools', '    ABAP Workbench §3'), B('Save', 'Back §4', 'Exit', 'Cancel'), H('System, Status, Utilities, Help')),
    judul='SAP Easy Access', buka='layar pertama setelah login', peta=[
    ('/n, /o', 'Ketik T-code di sini.'), ('SAP menu', 'Menu pohon sesuai modul.'), ('SE80, SE11, SE38', 'Menu developer ada di bawah Tools.'), ('F3', 'Kembali satu layar.')])
W['glosarium'] = L(F(('Field', 'Company Code §1'), ('Technical name', 'BUKRS §2'), ('Data element', 'BUKRS §3'), ('Table', 'BKPF §4')),
    judul='Technical Information', buka='F1 pada field, lalu Technical Information', peta=[
    ('istilah bisnis', 'Label yang dibaca user.'), ('nama field', 'Nama yang dipakai di kode.'), ('data element', 'Tipe dan label dari DDIC.'), ('SELECT FROM', 'Tabel tempat datanya.')])

W['tabel'] = L(F(('Table', 'BKPF §1'), ('BUKRS', '1000 §2'), ('GJAHR', '2026')), T(['BUKRS', 'BELNR §3', 'GJAHR', 'BUDAT §4'], ['1000', '100000045', '2026', '22.12.2026']),
    judul='General Table Display', buka='/nSE16N', peta=[
    ('FROM bkpf', 'Nama tabel yang dibaca.'), ('WHERE', 'Isian di atas menjadi kondisi.'), ('key', 'Kolom kunci dokumen.'), ('SELECT field', 'Kolom hasil.')])
