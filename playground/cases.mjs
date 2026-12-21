import {flight} from './seed.mjs';
// Harapan soal flight model dihitung dari data contoh yang sama dengan isi database playground
const FL=flight,BESAR=c=>/^(IDR|JPY)$/.test(c);
const tampilUang=(v,c)=>BESAR(c)?String(Math.round(v*100)):v.toFixed(2);
const rute=k=>FL.conn.filter(c=>c[3]===k).sort((a,b)=>a[9]<b[9]?-1:1).map(c=>c[0]+c[1]+';').join('');
const penuh=(d,min)=>FL.fl.filter(f=>f[2]>=d).map(f=>[f[0],f[1],f[2],Math.round((f[7]+f[10]+f[12])*100/(f[6]+f[9]+f[11]))]).filter(f=>f[3]>=min).sort((a,b)=>b[3]-a[3]||(a[2]<b[2]?-1:a[2]>b[2]?1:0)||(a[0]+a[1]<b[0]+b[1]?-1:1)).map(f=>f[0]+f[1]+'/'+f[2]+'='+f[3]+';').join('');
const omzet=()=>[...FL.carr].sort((a,b)=>a[0]<b[0]?-1:1).map(c=>{const bs=FL.book.filter(b=>b[0]===c[0]&&!b[15]);const t=Math.round(bs.reduce((x,b)=>x+b[12],0)*100)/100;return c[0]+':'+tampilUang(t,c[2])+':'+bs.length+';'}).join('');
// Setiap soal: run = isi test tersembunyi. eq( n = nama act = hasil exp = harapan ).
const S=(n,a,e)=>`eq( n = \`${n}\` act = ${a} exp = ${e} ).`;
export const cases=[
{id:'alpha',lv:'Mudah',ch:'dasar',t:'GL account hilang leading zero-nya',
story:`Tim treasury mengirim CSV berisi akun \`113100\`. Semua SELECT ke tabel jurnal kosong, padahal datanya ada. Penyebabnya: di database akun tersimpan 10 digit.

**Tugas:** lengkapi \`normalisasi\`. Akun angka diisi nol di depan sampai 10 digit. Spasi di pinggir dibuang. Akun berhuruf seperti \`BANK01\` dibiarkan, dan input kosong tetap kosong.`,
hint:['Buang spasi dulu dengan `condense( )`.','`|{ lv ALPHA = IN }|` butuh variabel dengan panjang tetap. Salin dulu ke `TYPE c LENGTH 10`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES ty_akun TYPE c LENGTH 10.
    CLASS-METHODS normalisasi
      IMPORTING iv_akun        TYPE string
      RETURNING VALUE(rv_akun) TYPE ty_akun.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD normalisasi.
    " TODO: perbaiki di sini
    rv_akun = iv_akun.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>normalisasi( \` 113100 \` ).`,
fix:[['    " TODO: perbaiki di sini\n    rv_akun = iv_akun.',`    rv_akun = condense( iv_akun ).
    IF rv_akun IS INITIAL.
      RETURN.
    ENDIF.
    rv_akun = |{ rv_akun ALPHA = IN }|.`]],
run:[S('113100 jadi 10 digit','|{ lcl_solusi=>normalisasi( `113100` ) }|','`0000113100`'),S('spasi dibuang','|{ lcl_solusi=>normalisasi( ` 620100 ` ) }|','`0000620100`'),S('sudah 10 digit tidak berubah','|{ lcl_solusi=>normalisasi( `0000113100` ) }|','`0000113100`'),S('akun berhuruf dibiarkan','|{ lcl_solusi=>normalisasi( `BANK01` ) }|','`BANK01`'),S('kosong tetap kosong','|{ lcl_solusi=>normalisasi( `` ) }|','``')]},

{id:'rupiah',lv:'Mudah',ch:'debug',t:'Upload gagal karena format 1.500.000,00',
story:`Program upload dump \`CONVT_NO_NUMBER\` setiap kali user menyimpan Excel dengan format Indonesia. Finance minta satu baris rusak tidak menghentikan seluruh file.

**Tugas:** lengkapi \`parse\`. Ubah teks format Indonesia (titik ribuan, koma desimal) menjadi angka. Kalau teksnya bukan angka, isi \`ev_ok\` dengan \`abap_false\` dan jangan dump.`,
hint:['Hapus semua titik dulu, baru ubah koma jadi titik. `REPLACE ALL OCCURRENCES OF`.','Bungkus assignment dengan `TRY ... CATCH cx_sy_conversion_no_number`. Awas, teks kosong juga harus ditolak.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES ty_nilai TYPE p LENGTH 15 DECIMALS 2.
    CLASS-METHODS parse
      IMPORTING iv_teks  TYPE string
      EXPORTING ev_nilai TYPE ty_nilai
                ev_ok    TYPE abap_bool.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD parse.
    ev_nilai = iv_teks.
    ev_ok = abap_true.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  lcl_solusi=>parse( EXPORTING iv_teks  = \`1.500.000,00\`
                     IMPORTING ev_nilai = DATA(lv_nilai)
                               ev_ok    = DATA(lv_ok) ).
  WRITE: / |nilai { lv_nilai }|, / |ok { lv_ok }|.`,
fix:[[`    ev_nilai = iv_teks.
    ev_ok = abap_true.`,`    CLEAR: ev_nilai, ev_ok.
    DATA(lv_teks) = condense( iv_teks ).
    REPLACE ALL OCCURRENCES OF \`.\` IN lv_teks WITH \`\`.
    REPLACE ALL OCCURRENCES OF \`,\` IN lv_teks WITH \`.\`.
    IF lv_teks IS INITIAL.
      RETURN.
    ENDIF.
    TRY.
        ev_nilai = lv_teks.
        ev_ok = abap_true.
      CATCH cx_sy_conversion_no_number.
        ev_ok = abap_false.
    ENDTRY.`]],
decl:'DATA v TYPE lcl_solusi=>ty_nilai. DATA k TYPE abap_bool.',
run:[['1.500.000,00','1500000.00','X'],['-250.000,50','-250000.50','X'],['750','750.00','X'],['12x00','0.00',''],['','0.00','']].map(([i,v,k])=>`lcl_solusi=>parse( EXPORTING iv_teks = \`${i}\` IMPORTING ev_nilai = v ev_ok = k ). `+S(`"${i}"`,'|{ v } ok={ k }.|',`\`${v} ok=${k}.\``))},

{id:'cicilan',lv:'Mudah',ch:'dasar',t:'Total cicilan selisih satu rupiah',
story:`Rp10.000.000 dibagi 3 bulan menghasilkan 3.333.333 per bulan. Total tiga cicilan jadi 9.999.999 dan jurnal pelunasan selalu selisih 1 rupiah.

**Tugas:** lengkapi \`jadwal\`. Cicilan dibulatkan ke bawah per rupiah, dan **cicilan terakhir menampung sisanya** sehingga total persis sama dengan pokok.`,
hint:['Untuk pembulatan ke bawah pakai operator `DIV`.','Cicilan terakhir = pokok dikurangi cicilan normal dikali (tenor - 1).'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES ty_nilai TYPE p LENGTH 15 DECIMALS 0.
    TYPES: BEGIN OF ty_cicil,
             ke    TYPE i,
             nilai TYPE ty_nilai,
           END OF ty_cicil.
    TYPES tt_cicil TYPE STANDARD TABLE OF ty_cicil WITH EMPTY KEY.
    CLASS-METHODS jadwal
      IMPORTING iv_pokok         TYPE ty_nilai
                iv_tenor         TYPE i
      RETURNING VALUE(rt_cicil)  TYPE tt_cicil.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD jadwal.
    DO iv_tenor TIMES.
      APPEND VALUE #( ke = sy-index nilai = iv_pokok / iv_tenor ) TO rt_cicil.
    ENDDO.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  LOOP AT lcl_solusi=>jadwal( iv_pokok = 10000000 iv_tenor = 3 ) INTO DATA(ls).
    WRITE / |Bulan { ls-ke }: { ls-nilai }|.
  ENDLOOP.`,
fix:[[`    DO iv_tenor TIMES.
      APPEND VALUE #( ke = sy-index nilai = iv_pokok / iv_tenor ) TO rt_cicil.
    ENDDO.`,`    DATA lv_normal TYPE ty_nilai.
    DATA lv_nilai  TYPE ty_nilai.
    lv_normal = iv_pokok DIV iv_tenor.
    DO iv_tenor TIMES.
      lv_nilai = lv_normal.
      IF sy-index = iv_tenor.
        lv_nilai = iv_pokok - lv_normal * ( iv_tenor - 1 ).
      ENDIF.
      APPEND VALUE #( ke = sy-index nilai = lv_nilai ) TO rt_cicil.
    ENDDO.`]],
decl:'DATA t TYPE lcl_solusi=>tt_cicil. DATA s TYPE lcl_solusi=>ty_nilai. DATA r TYPE lcl_solusi=>ty_cicil.',
run:[[10000000,3,3333333,3333334],[12000000,12,1000000,1000000],[100,7,14,16]].map(([p,n,a,z])=>`t = lcl_solusi=>jadwal( iv_pokok = ${p} iv_tenor = ${n} ). CLEAR s. LOOP AT t INTO r. s = s + r-nilai. ENDLOOP. `+S(`${p} / ${n}: total`,'|{ s }|',`\`${p}\``)+` READ TABLE t INTO r INDEX 1. `+S(`${p} / ${n}: cicilan pertama`,'|{ r-nilai }|',`\`${a}\``)+` READ TABLE t INTO r INDEX ${n}. `+S(`${p} / ${n}: cicilan terakhir`,'|{ r-nilai }|',`\`${z}\``))},

{id:'salinan',lv:'Mudah',ch:'itab',t:'Diskon sudah dihitung tapi tidak tersimpan',
story:`Kode promo memotong bunga 10% untuk pinjaman berstatus \`A\`. Di debugger nilainya terlihat berubah, tapi hasil akhirnya sama seperti semula.

**Tugas:** temukan dan perbaiki bug di \`potong_bunga\`. Pinjaman selain status \`A\` tidak boleh berubah.`,
hint:['`INTO` membuat salinan baris.','Ganti dengan `ASSIGNING FIELD-SYMBOL(<ls>)`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_loan,
             id     TYPE string,
             status TYPE c LENGTH 1,
             bunga  TYPE i,
           END OF ty_loan.
    TYPES tt_loan TYPE STANDARD TABLE OF ty_loan WITH EMPTY KEY.
    CLASS-METHODS potong_bunga CHANGING ct_loan TYPE tt_loan.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD potong_bunga.
    LOOP AT ct_loan INTO DATA(ls_loan).
      IF ls_loan-status = 'A'.
        ls_loan-bunga = ls_loan-bunga * 90 / 100.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  DATA(lt_loan) = VALUE lcl_solusi=>tt_loan( ( id = \`1\` status = 'A' bunga = 1000 )
                                             ( id = \`2\` status = 'C' bunga = 1000 ) ).
  lcl_solusi=>potong_bunga( CHANGING ct_loan = lt_loan ).
  LOOP AT lt_loan INTO DATA(ls).
    WRITE / |{ ls-id } { ls-status } { ls-bunga }|.
  ENDLOOP.`,
fix:[['LOOP AT ct_loan INTO DATA(ls_loan).',"LOOP AT ct_loan ASSIGNING FIELD-SYMBOL(<ls_loan>) WHERE status = 'A'."],[`      IF ls_loan-status = 'A'.
        ls_loan-bunga = ls_loan-bunga * 90 / 100.
      ENDIF.`,'      <ls_loan>-bunga = <ls_loan>-bunga * 90 / 100.']],
decl:'DATA t TYPE lcl_solusi=>tt_loan. DATA r TYPE lcl_solusi=>ty_loan.',
run:["t = VALUE #( ( id = `1` status = 'A' bunga = 1000 ) ( id = `2` status = 'C' bunga = 1000 ) ( id = `3` status = 'A' bunga = 500 ) ). lcl_solusi=>potong_bunga( CHANGING ct_loan = t ).",'READ TABLE t INTO r INDEX 1. '+S('status A dipotong','|{ r-bunga }|','`900`'),'READ TABLE t INTO r INDEX 2. '+S('status C tetap','|{ r-bunga }|','`1000`'),'READ TABLE t INTO r INDEX 3. '+S('baris ketiga','|{ r-bunga }|','`450`')]},

{id:'cabang',lv:'Mudah',ch:'sql',t:'Laporan bunga tertunggak per cabang',
story:`Manajer area minta total bunga yang **belum dibayar** per cabang, untuk pinjaman berstatus \`A\` saja, diurutkan menurut kode cabang.

Tabel: \`ZLOAN_HDR\` (loan_id, status, branch, ...) dan \`ZLOAN_ITM\` (loan_id, installment_no, interest, paid, ...). Field \`paid\` berisi \`X\` kalau sudah dibayar.

**Tugas:** isi \`rekap\` dengan **satu** SELECT. Jangan hitung di LOOP.`,
hint:['`INNER JOIN` lewat loan_id, lalu `GROUP BY h~branch`.','Pakai `SUM( i~interest ) AS bunga` dan `INTO CORRESPONDING FIELDS OF TABLE @rt_rekap`.'],
rule:[['LOOP AT','Jangan pakai LOOP. Biarkan database yang menjumlahkan.']],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_rekap,
             branch TYPE zloan_hdr-branch,
             bunga  TYPE zloan_itm-interest,
           END OF ty_rekap.
    TYPES tt_rekap TYPE STANDARD TABLE OF ty_rekap WITH EMPTY KEY.
    CLASS-METHODS rekap RETURNING VALUE(rt_rekap) TYPE tt_rekap.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD rekap.
    " TODO: tulis SELECT di sini
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>rekap( ) ).`,
fix:[['    " TODO: tulis SELECT di sini',`    SELECT FROM zloan_hdr AS h
      INNER JOIN zloan_itm AS i ON i~loan_id = h~loan_id
      FIELDS h~branch, SUM( i~interest ) AS bunga
      WHERE h~status = 'A' AND i~paid = ''
      GROUP BY h~branch
      ORDER BY h~branch
      INTO CORRESPONDING FIELDS OF TABLE @rt_rekap.`]],
decl:'DATA t TYPE lcl_solusi=>tt_rekap. DATA r TYPE lcl_solusi=>ty_rekap. DATA s TYPE string.',
run:['t = lcl_solusi=>rekap( ). LOOP AT t INTO r. s = |{ s }{ r-branch }={ r-bunga };|. ENDLOOP.',S('data contoh','s','`BDG1=960000.00;JKT1=240000.00;SBY1=450000.00;`'),"UPDATE zloan_itm SET paid = 'X' WHERE loan_id = '0000000006'. t = lcl_solusi=>rekap( ). CLEAR s. LOOP AT t INTO r. s = |{ s }{ r-branch }={ r-bunga };|. ENDLOOP.",S('cabang yang lunas hilang','s','`BDG1=960000.00;JKT1=240000.00;`')]},

{id:'rute',lv:'Mudah',ch:'sql',t:'Pencarian rute kosong padahal datanya ada',
story:`Aplikasi travel kantor memanggil method ini saat user mengetik kota asal. User mengetik \`Jakarta\`, hasilnya kosong. Padahal di \`SPFLI\` ada tiga rute dari Jakarta, tersimpan dengan huruf besar: \`JAKARTA\`.

**Tugas:** perbaiki \`dari\`. Huruf besar, huruf kecil, dan spasi di pinggir input tidak boleh berpengaruh. Urutkan hasilnya menurut jam berangkat (\`DEPTIME\`).`,
hint:['Ubah input dulu: `to_upper( condense( iv_kota ) )`.','Tambahkan `ORDER BY deptime` sebelum `INTO`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_rute,
             carrid  TYPE spfli-carrid,
             connid  TYPE spfli-connid,
             cityto  TYPE spfli-cityto,
             deptime TYPE spfli-deptime,
           END OF ty_rute.
    TYPES tt_rute TYPE STANDARD TABLE OF ty_rute WITH EMPTY KEY.
    CLASS-METHODS dari
      IMPORTING iv_kota        TYPE string
      RETURNING VALUE(rt_rute) TYPE tt_rute.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD dari.
    SELECT carrid, connid, cityto, deptime
      FROM spfli
      WHERE cityfrom = @iv_kota
      INTO CORRESPONDING FIELDS OF TABLE @rt_rute.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>dari( \`Jakarta\` ) ).`,
fix:[[`    SELECT carrid, connid, cityto, deptime
      FROM spfli
      WHERE cityfrom = @iv_kota
      INTO`,`    DATA(lv_kota) = to_upper( condense( iv_kota ) ).
    SELECT carrid, connid, cityto, deptime
      FROM spfli
      WHERE cityfrom = @lv_kota
      ORDER BY deptime
      INTO`]],
decl:'DATA t TYPE lcl_solusi=>tt_rute. DATA r TYPE lcl_solusi=>ty_rute. DATA s TYPE string.',
run:['t = lcl_solusi=>dari( `Jakarta` ). LOOP AT t INTO r. s = |{ s }{ r-carrid }{ r-connid };|. ENDLOOP.',S('Jakarta, urut jam berangkat','s','`'+rute('JAKARTA')+'`'),
 'CLEAR s. t = lcl_solusi=>dari( ` new york ` ). LOOP AT t INTO r. s = |{ s }{ r-carrid }{ r-connid };|. ENDLOOP.',S('huruf kecil dan spasi','s','`'+rute('NEW YORK')+'`'),
 't = lcl_solusi=>dari( `Surabaya` ).',S('kota tanpa rute','|{ lines( t ) }|','`0`')]},

{id:'driver',lv:'Sedang',ch:'sql',t:'Job malam tiba-tiba membaca seluruh tabel',
story:`Job yang biasanya 2 menit berjalan 3 jam pada hari libur. Pada hari itu tidak ada pinjaman baru, jadi tabel driver untuk \`FOR ALL ENTRIES\` kosong.

**Tugas:** perbaiki \`ambil_item\` supaya tabel driver kosong menghasilkan tabel kosong.`,
hint:['Kalau driver kosong, kondisi WHERE diabaikan dan semua baris terbaca.','Tambahkan `IF it_loan IS INITIAL. RETURN. ENDIF.`'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES tt_loan TYPE STANDARD TABLE OF zloan_hdr WITH EMPTY KEY.
    TYPES tt_item TYPE STANDARD TABLE OF zloan_itm WITH EMPTY KEY.
    CLASS-METHODS ambil_item
      IMPORTING it_loan        TYPE tt_loan
      RETURNING VALUE(rt_item) TYPE tt_item.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD ambil_item.
    SELECT * FROM zloan_itm
      FOR ALL ENTRIES IN @it_loan
      WHERE loan_id = @it_loan-loan_id
      INTO TABLE @rt_item.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  DATA lt_kosong TYPE lcl_solusi=>tt_loan.
  WRITE / |Baris terbaca: { lines( lcl_solusi=>ambil_item( lt_kosong ) ) }|.`,
fix:[['  METHOD ambil_item.\n','  METHOD ambil_item.\n    IF it_loan IS INITIAL.\n      RETURN.\n    ENDIF.\n']],
decl:'DATA l TYPE lcl_solusi=>tt_loan. DATA i TYPE lcl_solusi=>tt_item.',
run:['i = lcl_solusi=>ambil_item( l ).',S('driver kosong','|{ lines( i ) }|','`0`'),"l = VALUE #( ( loan_id = '0000000001' ) ( loan_id = '0000000003' ) ). i = lcl_solusi=>ambil_item( l ).",S('dua pinjaman','|{ lines( i ) }|','`9`')]},

{id:'okupansi',lv:'Sedang',ch:'sql',t:'Penerbangan yang hampir penuh',
story:`Tim revenue memakai laporan ini untuk menaikkan harga penerbangan yang hampir penuh. Laporannya terasa janggal: penerbangan dengan kelas bisnis yang penuh tidak pernah muncul.

Ternyata keterisian hanya dihitung dari kelas ekonomi. \`SFLIGHT\` punya tiga pasang kolom: \`SEATSMAX\`/\`SEATSOCC\` (ekonomi), \`_B\` (bisnis), dan \`_F\` (first).

**Tugas:** perbaiki \`hampir_penuh\`. Hitung persen dari **semua kelas**: total kursi terisi × 100 / total kursi, dibulatkan ke bilangan bulat. Ambil penerbangan mulai \`iv_tanggal\`. Urutkan dari persen terbesar, lalu tanggal paling awal.`,
hint:['Jumlahkan tiga kolom terisi dan tiga kolom kapasitas. Bisa di SELECT (`seatsocc + seatsocc_b + seatsocc_f AS isi`) atau di LOOP.','Variabel bertipe `i` membulatkan hasil bagi secara komersial, sama seperti yang diminta. Terakhir: `SORT rt_hasil BY persen DESCENDING fldate ASCENDING`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_hasil,
             carrid TYPE sflight-carrid,
             connid TYPE sflight-connid,
             fldate TYPE sflight-fldate,
             persen TYPE i,
           END OF ty_hasil.
    TYPES tt_hasil TYPE STANDARD TABLE OF ty_hasil WITH EMPTY KEY.
    CLASS-METHODS hampir_penuh
      IMPORTING iv_tanggal      TYPE d
                iv_persen       TYPE i
      RETURNING VALUE(rt_hasil) TYPE tt_hasil.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD hampir_penuh.
    SELECT carrid, connid, fldate, seatsmax, seatsocc
      FROM sflight
      WHERE fldate >= @iv_tanggal
      INTO TABLE @DATA(lt_flight).

    LOOP AT lt_flight INTO DATA(ls_flight).
      DATA(lv_persen) = ls_flight-seatsocc * 100 / ls_flight-seatsmax.
      IF lv_persen >= iv_persen.
        APPEND VALUE #( carrid = ls_flight-carrid
                        connid = ls_flight-connid
                        fldate = ls_flight-fldate
                        persen = lv_persen ) TO rt_hasil.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>hampir_penuh( iv_tanggal = '20261221' iv_persen = 80 ) ).`,
fix:[[`    SELECT carrid, connid, fldate, seatsmax, seatsocc
      FROM sflight`,`    SELECT carrid, connid, fldate,
           seatsmax + seatsmax_b + seatsmax_f AS seatsmax,
           seatsocc + seatsocc_b + seatsocc_f AS seatsocc
      FROM sflight`],[`    ENDLOOP.
  ENDMETHOD.`,`    ENDLOOP.
    SORT rt_hasil BY persen DESCENDING fldate ASCENDING.
  ENDMETHOD.`]],
decl:'DATA t TYPE lcl_solusi=>tt_hasil. DATA r TYPE lcl_solusi=>ty_hasil. DATA s TYPE string.',
run:["t = lcl_solusi=>hampir_penuh( iv_tanggal = '20261221' iv_persen = 80 ). LOOP AT t INTO r. s = |{ s }{ r-carrid }{ r-connid }/{ r-fldate }={ r-persen };|. ENDLOOP.",S('belum berangkat, minimal 80%','s','`'+penuh('20261221',80)+'`'),
 "CLEAR s. t = lcl_solusi=>hampir_penuh( iv_tanggal = '20261001' iv_persen = 90 ). LOOP AT t INTO r. s = |{ s }{ r-carrid }{ r-connid }/{ r-fldate }={ r-persen };|. ENDLOOP.",S('semua kelas dihitung, minimal 90%','s','`'+penuh('20261001',90)+'`'),
 "t = lcl_solusi=>hampir_penuh( iv_tanggal = '20280101' iv_persen = 0 ).",S('tanggal tanpa penerbangan','|{ lines( t ) }|','`0`')]},

{id:'omzet',lv:'Sulit',ch:'sql',t:'Omzet per maskapai tanpa mencampur mata uang',
story:`Laporan omzet booking dipakai rapat direksi. Ada tiga keluhan:

1. Booking yang dibatalkan (\`CANCELLED = 'X'\`) ikut terhitung.
2. Maskapai yang belum punya booking, misalnya Qantas, tidak muncul sama sekali. Direksi mengira datanya hilang.
3. Nama maskapai dan mata uang tidak ada, jadi angka Rupiah dan Euro terlihat sejajar.

**Tugas:** isi \`rekap\` dengan **satu** SELECT dari \`SCARR\` dan \`SBOOK\`. Satu baris per maskapai, urut kode maskapai, berisi nama, mata uang (\`CURRCODE\`), total \`LOCCURAM\`, dan jumlah booking yang tidak batal. Maskapai tanpa booking tampil dengan total 0.`,
hint:['Mulai dari `SCARR` lalu `LEFT OUTER JOIN sbook`. Kalau mulai dari SBOOK, maskapai tanpa booking pasti hilang.','Syarat booking tidak batal ditaruh di ON, bukan WHERE: `ON b~carrid = c~carrid AND b~cancelled = @space`. Di WHERE, baris Qantas yang kolom SBOOK-nya kosong ikut terbuang.','`SUM( b~loccuram ) AS total, COUNT( b~bookid ) AS jumlah` lalu `GROUP BY c~carrid, c~carrname, c~currcode`.'],
rule:[['LOOP AT','Jangan pakai LOOP. Biarkan database yang menjumlahkan.']],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_omzet,
             carrid   TYPE scarr-carrid,
             carrname TYPE scarr-carrname,
             waers    TYPE scarr-currcode,
             total    TYPE sbook-loccuram,
             jumlah   TYPE i,
           END OF ty_omzet.
    TYPES tt_omzet TYPE STANDARD TABLE OF ty_omzet WITH EMPTY KEY.
    CLASS-METHODS rekap RETURNING VALUE(rt_omzet) TYPE tt_omzet.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD rekap.
    SELECT FROM sbook
      FIELDS carrid, SUM( loccuram ) AS total, COUNT(*) AS jumlah
      GROUP BY carrid
      INTO CORRESPONDING FIELDS OF TABLE @rt_omzet.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>rekap( ) ).`,
fix:[[`    SELECT FROM sbook
      FIELDS carrid, SUM( loccuram ) AS total, COUNT(*) AS jumlah
      GROUP BY carrid
      INTO`,`    SELECT FROM scarr AS c
      LEFT OUTER JOIN sbook AS b
        ON b~carrid = c~carrid AND b~cancelled = @space
      FIELDS c~carrid, c~carrname, c~currcode AS waers,
             SUM( b~loccuram ) AS total, COUNT( b~bookid ) AS jumlah
      GROUP BY c~carrid, c~carrname, c~currcode
      ORDER BY c~carrid
      INTO`]],
decl:'DATA t TYPE lcl_solusi=>tt_omzet. DATA r TYPE lcl_solusi=>ty_omzet. DATA s TYPE string.',
run:['t = lcl_solusi=>rekap( ). LOOP AT t INTO r. s = |{ s }{ r-carrid }:{ r-total CURRENCY = r-waers }:{ r-jumlah };|. ENDLOOP.',S('total per maskapai, batal tidak dihitung, Qantas nol','s','`'+omzet()+'`'),
 "READ TABLE t INTO r WITH KEY carrid = 'GA'.",S('nama dan mata uang ikut','|{ r-carrname }/{ r-waers }|','`Garuda Indonesia/IDR`')]},

{id:'nplus',lv:'Sedang',ch:'perf',t:'SELECT di dalam LOOP',
story:`ST05 menunjukkan ribuan SELECT identik dari satu laporan. Ini N+1 yang sama seperti di JPA.

**Tugas:** tulis ulang \`sisa_pokok\` supaya SELECT tidak berada di dalam LOOP. Hasilnya harus tetap: sisa pokok belum dibayar per pinjaman aktif, urut loan_id. Pinjaman aktif yang semua angsurannya lunas tetap muncul dengan nilai 0.`,
hint:['Ambil total per loan_id sekali saja dengan `GROUP BY`, simpan di internal table.','Pinjaman lunas tidak muncul di hasil GROUP BY. Baca dengan `READ TABLE` dan anggap 0 kalau tidak ketemu. `LEFT OUTER JOIN` juga bisa, tapi hati-hati posisi kondisi `paid`.'],
rule:[['LOOP AT(?:(?!ENDLOOP)[\\s\\S])*\\bSELECT\\b','Masih ada SELECT di dalam LOOP.']],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_sisa,
             loan_id TYPE zloan_hdr-loan_id,
             sisa    TYPE zloan_itm-principal,
           END OF ty_sisa.
    TYPES tt_sisa TYPE STANDARD TABLE OF ty_sisa WITH EMPTY KEY.
    CLASS-METHODS sisa_pokok RETURNING VALUE(rt_sisa) TYPE tt_sisa.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD sisa_pokok.
    SELECT loan_id FROM zloan_hdr
      WHERE status = 'A'
      ORDER BY loan_id
      INTO TABLE @DATA(lt_loan).

    LOOP AT lt_loan INTO DATA(ls_loan).
      SELECT SUM( principal ) FROM zloan_itm
        WHERE loan_id = @ls_loan-loan_id AND paid = ''
        INTO @DATA(lv_sisa).
      APPEND VALUE #( loan_id = ls_loan-loan_id sisa = lv_sisa ) TO rt_sisa.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>sisa_pokok( ) ).`,
fix:[[`    LOOP AT lt_loan INTO DATA(ls_loan).
      SELECT SUM( principal ) FROM zloan_itm
        WHERE loan_id = @ls_loan-loan_id AND paid = ''
        INTO @DATA(lv_sisa).
      APPEND VALUE #( loan_id = ls_loan-loan_id sisa = lv_sisa ) TO rt_sisa.
    ENDLOOP.`,`    DATA lt_total TYPE tt_sisa.
    SELECT loan_id, SUM( principal ) AS sisa FROM zloan_itm
      WHERE paid = ''
      GROUP BY loan_id
      INTO CORRESPONDING FIELDS OF TABLE @lt_total.

    LOOP AT lt_loan INTO DATA(ls_loan).
      READ TABLE lt_total INTO DATA(ls_total) WITH KEY loan_id = ls_loan-loan_id.
      IF sy-subrc <> 0.
        CLEAR ls_total.
      ENDIF.
      APPEND VALUE #( loan_id = ls_loan-loan_id sisa = ls_total-sisa ) TO rt_sisa.
    ENDLOOP.`]],
decl:'DATA t TYPE lcl_solusi=>tt_sisa. DATA r TYPE lcl_solusi=>ty_sisa. DATA s TYPE string.',
run:['t = lcl_solusi=>sisa_pokok( ). LOOP AT t INTO r. s = |{ s }{ r-loan_id+9(1) }={ r-sisa };|. ENDLOOP.',S('sisa pokok','s','`1=4000000.00;2=0.00;4=16000000.00;6=7500000.00;`')]},

{id:'umur',lv:'Sedang',ch:'modern',t:'Umur tunggakan untuk laporan kolektibilitas',
story:`Tim collection minta tunggakan dikelompokkan menurut umur: \`1-30\`, \`31-60\`, dan \`>60\` hari dari tanggal acuan. Yang jatuh tempo hari ini atau nanti tidak dihitung.

**Tugas:** lengkapi \`kelompok\`. Hasilnya selalu tiga baris dengan urutan di atas, walau jumlahnya 0.`,
hint:['Selisih tanggal di ABAP cukup dikurangkan: `iv_acuan - ls-jatuh`.','Siapkan tiga baris dulu dengan `VALUE #( )`, lalu tambahkan nilainya di LOOP. `COND` cocok untuk memilih label.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_tagih,
             jatuh TYPE d,
             nilai TYPE i,
           END OF ty_tagih.
    TYPES tt_tagih TYPE STANDARD TABLE OF ty_tagih WITH EMPTY KEY.
    TYPES: BEGIN OF ty_umur,
             label TYPE string,
             nilai TYPE i,
           END OF ty_umur.
    TYPES tt_umur TYPE STANDARD TABLE OF ty_umur WITH EMPTY KEY.
    CLASS-METHODS kelompok
      IMPORTING it_tagih       TYPE tt_tagih
                iv_acuan       TYPE d
      RETURNING VALUE(rt_umur) TYPE tt_umur.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD kelompok.
    " TODO
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>kelompok(
    iv_acuan = '20261219'
    it_tagih = VALUE #( ( jatuh = '20261210' nilai = 100 )
                        ( jatuh = '20261101' nilai = 200 )
                        ( jatuh = '20260901' nilai = 300 ) ) ) ).`,
fix:[['    " TODO',`    DATA lv_hari TYPE i.
    rt_umur = VALUE #( ( label = \`1-30\` ) ( label = \`31-60\` ) ( label = \`>60\` ) ).
    LOOP AT it_tagih INTO DATA(ls_tagih).
      lv_hari = iv_acuan - ls_tagih-jatuh.
      IF lv_hari <= 0.
        CONTINUE.
      ENDIF.
      DATA(lv_label) = COND string( WHEN lv_hari <= 30 THEN \`1-30\`
                                    WHEN lv_hari <= 60 THEN \`31-60\`
                                    ELSE \`>60\` ).
      READ TABLE rt_umur ASSIGNING FIELD-SYMBOL(<ls_umur>) WITH KEY label = lv_label.
      IF sy-subrc = 0.
        <ls_umur>-nilai = <ls_umur>-nilai + ls_tagih-nilai.
      ENDIF.
    ENDLOOP.`]],
decl:'DATA t TYPE lcl_solusi=>tt_umur. DATA r TYPE lcl_solusi=>ty_umur. DATA s TYPE string.',
run:[`t = lcl_solusi=>kelompok( iv_acuan = '20261219' it_tagih = VALUE #( ( jatuh = '20261119' nilai = 10 ) ( jatuh = '20261118' nilai = 20 ) ( jatuh = '20261020' nilai = 40 ) ( jatuh = '20261019' nilai = 80 ) ( jatuh = '20261219' nilai = 999 ) ( jatuh = '20270101' nilai = 999 ) ) ). LOOP AT t INTO r. s = |{ s }{ r-label }={ r-nilai };|. ENDLOOP.`,S('batas 30, 31, 60, 61 hari','s','`1-30=10;31-60=60;>60=80;`'),"t = lcl_solusi=>kelompok( iv_acuan = '20261219' it_tagih = VALUE #( ) ). CLEAR s. LOOP AT t INTO r. s = |{ s }{ r-label }={ r-nilai };|. ENDLOOP.",S('tanpa tagihan','s','`1-30=0;31-60=0;>60=0;`')]},

{id:'alokasi',lv:'Sedang',ch:'itab',t:'Alokasi pembayaran ke angsuran tertua',
story:`Nasabah membayar Rp2.500.000 sekaligus. Uang harus menutup angsuran tertua dulu, lalu berikutnya. Angsuran boleh terbayar sebagian.

**Tugas:** lengkapi \`alokasi\`. Isi field \`bayar\` di tiap angsuran, dan kembalikan kelebihan uang di \`ev_lebih\`. Data masuk **belum tentu urut** menurut jatuh tempo.`,
hint:['`SORT ct_angsur BY jatuh.` di awal.','Di setiap baris: bayar = nilai terkecil antara sisa uang dan tagihan. Ada fungsi bawaan `nmin( val1 = ... val2 = ... )`, atau pakai IF biasa.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_angsur,
             jatuh   TYPE d,
             tagihan TYPE i,
             bayar   TYPE i,
           END OF ty_angsur.
    TYPES tt_angsur TYPE STANDARD TABLE OF ty_angsur WITH EMPTY KEY.
    CLASS-METHODS alokasi
      IMPORTING iv_uang   TYPE i
      EXPORTING ev_lebih  TYPE i
      CHANGING  ct_angsur TYPE tt_angsur.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD alokasi.
    " TODO
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  DATA(lt_angsur) = VALUE lcl_solusi=>tt_angsur(
    ( jatuh = '20261110' tagihan = 1000000 )
    ( jatuh = '20261010' tagihan = 1000000 )
    ( jatuh = '20261210' tagihan = 1000000 ) ).
  lcl_solusi=>alokasi( EXPORTING iv_uang   = 2500000
                       IMPORTING ev_lebih  = DATA(lv_lebih)
                       CHANGING  ct_angsur = lt_angsur ).
  cl_demo=>tampil( lt_angsur ).
  WRITE / |Lebih: { lv_lebih }|.`,
fix:[['    " TODO',`    DATA(lv_sisa) = iv_uang.
    SORT ct_angsur BY jatuh.
    LOOP AT ct_angsur ASSIGNING FIELD-SYMBOL(<ls>).
      IF lv_sisa >= <ls>-tagihan.
        <ls>-bayar = <ls>-tagihan.
      ELSE.
        <ls>-bayar = lv_sisa.
      ENDIF.
      lv_sisa = lv_sisa - <ls>-bayar.
    ENDLOOP.
    ev_lebih = lv_sisa.`]],
decl:'DATA t TYPE lcl_solusi=>tt_angsur. DATA r TYPE lcl_solusi=>ty_angsur. DATA x TYPE i. DATA s TYPE string.',
run:[[2500000,'1010=1000000;1110=1000000;1210=500000; lebih=0'],[3700000,'1010=1000000;1110=1000000;1210=1000000; lebih=700000'],[0,'1010=0;1110=0;1210=0; lebih=0']].map(([u,e])=>`t = VALUE #( ( jatuh = '20261110' tagihan = 1000000 ) ( jatuh = '20261010' tagihan = 1000000 ) ( jatuh = '20261210' tagihan = 1000000 ) ). lcl_solusi=>alokasi( EXPORTING iv_uang = ${u} IMPORTING ev_lebih = x CHANGING ct_angsur = t ). CLEAR s. SORT t BY jatuh. LOOP AT t INTO r. s = |{ s }{ r-jatuh+4(4) }={ r-bayar };|. ENDLOOP. `+S('bayar '+u,'|{ s } lebih={ x }|','`'+e+'`'))},

{id:'balance',lv:'Sedang',ch:'fi',t:'Jurnal mana yang tidak balance?',
story:`Satu file berisi banyak jurnal. Debit positif, kredit negatif. Sebelum posting, kirim balik daftar \`ext_id\` yang totalnya tidak nol supaya pengirim bisa memperbaiki.

**Tugas:** lengkapi \`tidak_balance\`. Hasil berupa teks dipisah koma, urut menurut ext_id, contoh \`TX002,TX005\`. Kosong kalau semuanya balance.`,
hint:['`LOOP AT ... GROUP BY ( ext_id = ... )` lalu `LOOP AT GROUP`. Atau `COLLECT` ke tabel total.','Gabungkan `string_table` dengan `concat_lines_of( table = ... sep = `,` )`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_baris,
             ext_id TYPE string,
             nilai  TYPE p LENGTH 15 DECIMALS 2,
           END OF ty_baris.
    TYPES tt_baris TYPE STANDARD TABLE OF ty_baris WITH EMPTY KEY.
    CLASS-METHODS tidak_balance
      IMPORTING it_baris        TYPE tt_baris
      RETURNING VALUE(rv_daftar) TYPE string.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD tidak_balance.
    " TODO
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>tidak_balance( VALUE #(
    ( ext_id = \`TX001\` nilai = '100.00' ) ( ext_id = \`TX001\` nilai = '-100.00' )
    ( ext_id = \`TX002\` nilai = '100.00' ) ( ext_id = \`TX002\` nilai = '-90.00' ) ) ).`,
fix:[['    " TODO',`    DATA lt_salah TYPE string_table.
    DATA lv_total TYPE p LENGTH 15 DECIMALS 2.
    LOOP AT it_baris INTO DATA(ls_baris) GROUP BY ( ext_id = ls_baris-ext_id )
         INTO DATA(ls_grup).
      CLEAR lv_total.
      LOOP AT GROUP ls_grup INTO DATA(ls_isi).
        lv_total = lv_total + ls_isi-nilai.
      ENDLOOP.
      IF lv_total <> 0.
        APPEND ls_grup-ext_id TO lt_salah.
      ENDIF.
    ENDLOOP.
    SORT lt_salah.
    rv_daftar = concat_lines_of( table = lt_salah sep = \`,\` ).`]],
run:["eq( n = `dua yang salah, data acak` exp = `TX002,TX005` act = lcl_solusi=>tidak_balance( VALUE #( ( ext_id = `TX005` nilai = '10.01' ) ( ext_id = `TX001` nilai = '100' ) ( ext_id = `TX002` nilai = '5' ) ( ext_id = `TX005` nilai = '-10.00' ) ( ext_id = `TX001` nilai = '-100' ) ) ) ).","eq( n = `semua balance` exp = `` act = lcl_solusi=>tidak_balance( VALUE #( ( ext_id = `A` nilai = '1.10' ) ( ext_id = `A` nilai = '2.20' ) ( ext_id = `A` nilai = '-3.30' ) ) ) ).","eq( n = `file kosong` exp = `` act = lcl_solusi=>tidak_balance( VALUE #( ) ) )."]},

{id:'status',lv:'Sedang',ch:'exception',t:'Approve dobel dan lompat status',
story:`Audit menemukan pinjaman yang langsung lunas tanpa pernah disetujui, dan pinjaman yang disetujui dua kali.

Aturan: \`P\` (proses) hanya boleh ke \`A\` (aktif). \`A\` hanya boleh ke \`C\` (lunas). Selain itu ditolak.

**Tugas:** lengkapi \`ubah\` di class \`lcl_loan\`. Lempar \`lcx_loan\` dengan teks \`P ke C ditolak\` (status lama ke status baru), dan status tidak boleh berubah kalau ditolak.`,
hint:['Gabungkan status lama dan baru jadi satu teks, lalu cek dengan CASE.','`RAISE EXCEPTION TYPE lcx_loan EXPORTING iv_teks = |...|.`'],
code:`CLASS lcx_loan DEFINITION INHERITING FROM cx_static_check.
  PUBLIC SECTION.
    DATA teks TYPE string.
    METHODS constructor IMPORTING iv_teks TYPE string.
ENDCLASS.
CLASS lcx_loan IMPLEMENTATION.
  METHOD constructor.
    super->constructor( ).
    teks = iv_teks.
  ENDMETHOD.
ENDCLASS.

CLASS lcl_loan DEFINITION.
  PUBLIC SECTION.
    DATA status TYPE c LENGTH 1 VALUE 'P' READ-ONLY.
    METHODS ubah IMPORTING iv_baru TYPE c
                 RAISING   lcx_loan.
ENDCLASS.
CLASS lcl_loan IMPLEMENTATION.
  METHOD ubah.
    status = iv_baru.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  DATA(lo_loan) = NEW lcl_loan( ).
  TRY.
      lo_loan->ubah( 'C' ).
      WRITE / |Status sekarang { lo_loan->status }|.
    CATCH lcx_loan INTO DATA(lx_loan).
      WRITE / lx_loan->teks.
  ENDTRY.`,
fix:[['    status = iv_baru.',`    CASE |{ status }{ iv_baru }|.
      WHEN \`PA\` OR \`AC\`.
        status = iv_baru.
      WHEN OTHERS.
        RAISE EXCEPTION TYPE lcx_loan
          EXPORTING iv_teks = |{ status } ke { iv_baru } ditolak|.
    ENDCASE.`]],
decl:'DATA o TYPE REF TO lcl_loan. DATA x TYPE REF TO lcx_loan. DATA s TYPE string.',
run:['CREATE OBJECT o.',...[['C','P ke C ditolak P'],['A',' A'],['A','A ke A ditolak A'],['C',' C'],['P','C ke P ditolak C']].map(([b,e],i)=>`CLEAR s. TRY. o->ubah( '${b}' ). CATCH lcx_loan INTO x. s = x->teks. ENDTRY. `+S(`langkah ${i+1}: ke ${b}`,'|{ s } { o->status }|','`'+e+'`'))]},

{id:'csv',lv:'Sedang',ch:'file2',t:'Baca file jurnal dari folder AL11',
story:`File \`/interface/in/jurnal.csv\` sudah ada di server playground (lihat tab File AL11). Baris pertama header. Ada baris dengan nilai rusak di dalamnya.

**Tugas:** lengkapi \`baca\`. Kembalikan baris yang valid di \`et_baris\` dengan akun 10 digit, dan nomor baris file yang rusak di \`et_salah\`. Program tidak boleh dump. Kalau file tidak ada, kedua tabel kosong.`,
hint:['Pola: `OPEN DATASET ... FOR INPUT IN TEXT MODE ENCODING UTF-8`, cek `sy-subrc`, lalu `DO` + `READ DATASET` + `EXIT`.','`SPLIT lv_baris AT \';\' INTO TABLE lt_kolom`. Konversi nilai di dalam TRY, dan simpan nomor baris dari `sy-index` di variabel sebelum statement lain.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_baris,
             ext_id TYPE string,
             akun   TYPE c LENGTH 10,
             nilai  TYPE p LENGTH 15 DECIMALS 2,
           END OF ty_baris.
    TYPES tt_baris TYPE STANDARD TABLE OF ty_baris WITH EMPTY KEY.
    TYPES tt_nomor TYPE STANDARD TABLE OF i WITH EMPTY KEY.
    CLASS-METHODS baca
      IMPORTING iv_path  TYPE string
      EXPORTING et_baris TYPE tt_baris
                et_salah TYPE tt_nomor.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD baca.
    DATA lv_teks TYPE string.
    " TODO: OPEN DATASET, READ DATASET, SPLIT, CLOSE DATASET
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  lcl_solusi=>baca( EXPORTING iv_path  = \`/interface/in/jurnal.csv\`
                    IMPORTING et_baris = DATA(lt_baris)
                              et_salah = DATA(lt_salah) ).
  cl_demo=>tampil( lt_baris ).
  WRITE / \`Baris rusak:\`.
  cl_demo=>tampil( lt_salah ).`,
fix:[['    " TODO: OPEN DATASET, READ DATASET, SPLIT, CLOSE DATASET',`    DATA lt_kolom TYPE string_table.
    DATA ls_baris TYPE ty_baris.
    CLEAR: et_baris, et_salah.
    OPEN DATASET iv_path FOR INPUT IN TEXT MODE ENCODING UTF-8.
    IF sy-subrc <> 0.
      RETURN.
    ENDIF.
    DO.
      DATA(lv_nomor) = sy-index.
      READ DATASET iv_path INTO lv_teks.
      IF sy-subrc <> 0.
        EXIT.
      ENDIF.
      IF lv_nomor = 1 OR lv_teks IS INITIAL.
        CONTINUE.
      ENDIF.
      SPLIT lv_teks AT ';' INTO TABLE lt_kolom.
      TRY.
          CLEAR ls_baris.
          ls_baris-ext_id = lt_kolom[ 1 ].
          ls_baris-akun   = lt_kolom[ 3 ].
          ls_baris-akun   = |{ ls_baris-akun ALPHA = IN }|.
          ls_baris-nilai  = lt_kolom[ 5 ].
          APPEND ls_baris TO et_baris.
        CATCH cx_sy_conversion_no_number cx_sy_itab_line_not_found.
          APPEND lv_nomor TO et_salah.
      ENDTRY.
    ENDDO.
    CLOSE DATASET iv_path.`]],
decl:'DATA t TYPE lcl_solusi=>tt_baris. DATA r TYPE lcl_solusi=>ty_baris. DATA e TYPE lcl_solusi=>tt_nomor. DATA n TYPE i. DATA s TYPE string.',
run:['lcl_solusi=>baca( EXPORTING iv_path = `/interface/in/jurnal.csv` IMPORTING et_baris = t et_salah = e ).',S('jumlah baris valid','|{ lines( t ) }|','`8`'),'READ TABLE t INTO r INDEX 1. '+S('baris pertama','|{ r-ext_id } { r-akun } { r-nilai }|','`TX001 0000113100 10000000.00`'),'LOOP AT e INTO n. s = |{ s }{ n };|. ENDLOOP. '+S('nomor baris rusak','s','`9;`'),'lcl_solusi=>baca( EXPORTING iv_path = `/interface/in/tidak_ada.csv` IMPORTING et_baris = t et_salah = e ).',S('file tidak ada','|{ lines( t ) } { lines( e ) }|','`0 0`')]},

{id:'tulis',lv:'Sedang',ch:'al11',t:'Kirim file ke bank dengan baris kontrol',
story:`Bank menolak file tanpa baris kontrol. Format yang diminta:

\`\`\`text
H|20261219
D|0000000001|2000000
D|0000000004|4000000
T|2|6000000
\`\`\`

\`H\` berisi tanggal, \`D\` satu baris per pembayaran, \`T\` berisi jumlah baris D dan total nilai.

**Tugas:** lengkapi \`tulis\`. Kalau dijalankan dua kali, file harus ditimpa, bukan bertambah.`,
hint:['`FOR OUTPUT` menimpa, `FOR APPENDING` menambah.','`TRANSFER |...| TO iv_path.` Di dalam string template, tanda pipa ditulis `\\|`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_bayar,
             loan_id TYPE n LENGTH 10,
             nilai   TYPE i,
           END OF ty_bayar.
    TYPES tt_bayar TYPE STANDARD TABLE OF ty_bayar WITH EMPTY KEY.
    CLASS-METHODS tulis
      IMPORTING iv_path  TYPE string
                iv_tgl   TYPE d
                it_bayar TYPE tt_bayar.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD tulis.
    OPEN DATASET iv_path FOR APPENDING IN TEXT MODE ENCODING UTF-8.
    TRANSFER |H\\|{ iv_tgl }| TO iv_path.
    " TODO: baris D dan T
    CLOSE DATASET iv_path.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  lcl_solusi=>tulis( iv_path  = \`/interface/out/bank.txt\`
                     iv_tgl   = '20261219'
                     it_bayar = VALUE #( ( loan_id = '1' nilai = 2000000 )
                                         ( loan_id = '4' nilai = 4000000 ) ) ).
  WRITE / \`Buka tab File AL11 untuk melihat hasilnya.\`.`,
fix:[['FOR APPENDING','FOR OUTPUT'],['    " TODO: baris D dan T',`    DATA lv_total TYPE i.
    LOOP AT it_bayar INTO DATA(ls_bayar).
      TRANSFER |D\\|{ ls_bayar-loan_id }\\|{ ls_bayar-nilai }| TO iv_path.
      lv_total = lv_total + ls_bayar-nilai.
    ENDLOOP.
    TRANSFER |T\\|{ lines( it_bayar ) }\\|{ lv_total }| TO iv_path.`]],
decl:'DATA b TYPE lcl_solusi=>tt_bayar. DATA l TYPE string. DATA s TYPE string. DATA p TYPE string VALUE `/interface/out/test.txt`.',
run:["b = VALUE #( ( loan_id = '1' nilai = 2000000 ) ( loan_id = '4' nilai = 4000000 ) ). DO 2 TIMES. lcl_solusi=>tulis( iv_path = p iv_tgl = '20261219' it_bayar = b ). ENDDO. OPEN DATASET p FOR INPUT IN TEXT MODE ENCODING UTF-8. DO. READ DATASET p INTO l. IF sy-subrc <> 0. EXIT. ENDIF. s = s && l && `;`. ENDDO. CLOSE DATASET p.",S('isi file setelah dua kali jalan','s','`H|20261219;D|0000000001|2000000;D|0000000004|4000000;T|2|6000000;`'),"CLEAR: b, s. lcl_solusi=>tulis( iv_path = p iv_tgl = '20261220' it_bayar = b ). OPEN DATASET p FOR INPUT IN TEXT MODE ENCODING UTF-8. DO. READ DATASET p INTO l. IF sy-subrc <> 0. EXIT. ENDIF. s = s && l && `;`. ENDDO. CLOSE DATASET p.",S('tanpa pembayaran','s','`H|20261220;T|0|0;`')]},

{id:'return',lv:'Mudah',ch:'exception',t:'"Error di dokumen" saja tidak membantu',
story:`User hanya melihat pesan umum \`RW 609\` dan selalu menelepon IT. Penyebab sebenarnya ada di baris RETURN berikutnya.

**Tugas:** lengkapi \`ringkas\`. Gabungkan semua pesan tipe \`E\` dan \`A\` menjadi \`ID NOMOR: teks\`, dipisah \`; \`. Lewati RW 609. Kosong kalau tidak ada error.`,
hint:['`LOOP AT it_return INTO ... WHERE type = \'E\' OR type = \'A\'`.','`id` dan `message` bertipe panjang tetap. Di dalam string template spasi di belakang otomatis hilang.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES tt_return TYPE STANDARD TABLE OF bapiret2 WITH EMPTY KEY.
    CLASS-METHODS ringkas
      IMPORTING it_return      TYPE tt_return
      RETURNING VALUE(rv_teks) TYPE string.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD ringkas.
    " TODO
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>ringkas( VALUE #(
    ( type = 'E' id = 'RW' number = '609' message = 'Error di dokumen' )
    ( type = 'E' id = 'F5' number = '201' message = 'Periode belum dibuka' ) ) ).`,
fix:[['    " TODO',`    DATA lt_teks TYPE string_table.
    LOOP AT it_return INTO DATA(ls) WHERE type = 'E' OR type = 'A'.
      IF ls-id = 'RW' AND ls-number = '609'.
        CONTINUE.
      ENDIF.
      APPEND |{ ls-id } { ls-number }: { ls-message }| TO lt_teks.
    ENDLOOP.
    rv_teks = concat_lines_of( table = lt_teks sep = \`; \` ).`]],
run:["eq( n = `dua penyebab` exp = `F5 201: Periode belum dibuka; KI 235: Butuh objek CO` act = lcl_solusi=>ringkas( VALUE #( ( type = 'E' id = 'RW' number = '609' message = 'Error di dokumen' ) ( type = 'E' id = 'F5' number = '201' message = 'Periode belum dibuka' ) ( type = 'W' id = 'ZZ' number = '001' message = 'Peringatan' ) ( type = 'A' id = 'KI' number = '235' message = 'Butuh objek CO' ) ) ) ).","eq( n = `hanya sukses` exp = `` act = lcl_solusi=>ringkas( VALUE #( ( type = 'S' id = 'RW' number = '605' message = 'OK' ) ) ) )."]},

{id:'posting',lv:'Sedang',ch:'glbapi',t:'Posting pencairan pinjaman lewat BAPI',
story:`Saat pinjaman cair, sistem membuat jurnal: debit Piutang \`113100\` sebesar pokok, kredit Bank \`111200\` sebesar pokok dikurangi admin, kredit Pendapatan admin \`410500\` sebesar admin.

Playground menyediakan BAPI tiruan \`BAPI_ACC_DOCUMENT_POST\` dan \`BAPI_TRANSACTION_COMMIT\`. Jurnal yang tersimpan terlihat di tabel \`ZMOCK_JOURNAL\` (tab Tabel).

**Tugas:** lengkapi \`cairkan\`. Company code \`1000\`, tipe \`SA\`, mata uang \`IDR\`, reference = loan ID. Kembalikan nomor dokumen 10 digit, atau kosong kalau gagal.`,
hint:['Ingat tiga hal: leading zero di akun, kredit bernilai minus, dan COMMIT.','Nomor dokumen adalah 10 karakter pertama `obj_key`: `lv_key(10)`. Kalau RETURN berisi tipe E, panggil `BAPI_TRANSACTION_ROLLBACK`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES ty_nilai TYPE p LENGTH 12 DECIMALS 2.
    TYPES ty_belnr TYPE c LENGTH 10.
    TYPES tt_gl  TYPE STANDARD TABLE OF bapiacgl09 WITH EMPTY KEY.
    TYPES tt_cur TYPE STANDARD TABLE OF bapiaccr09 WITH EMPTY KEY.
    TYPES tt_ret TYPE STANDARD TABLE OF bapiret2 WITH EMPTY KEY.
    CLASS-METHODS cairkan
      IMPORTING iv_loan_id      TYPE string
                iv_tgl          TYPE d
                iv_pokok        TYPE ty_nilai
                iv_admin        TYPE ty_nilai
      RETURNING VALUE(rv_belnr) TYPE ty_belnr.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD cairkan.
    DATA lv_key TYPE bapiache09-obj_key.
    DATA lt_ret TYPE tt_ret.

    DATA(ls_header) = VALUE bapiache09(
      bus_act = 'RFBU' username = sy-uname comp_code = '1000' doc_type = 'SA'
      doc_date = iv_tgl pstng_date = iv_tgl ref_doc_no = iv_loan_id ).

    " TODO: lengkapi tiga baris GL dan tiga baris nilai
    DATA(lt_gl)  = VALUE tt_gl( ( itemno_acc = '1' gl_account = '0000113100' ) ).
    DATA(lt_cur) = VALUE tt_cur( ( itemno_acc = '1' currency = 'IDR' amt_doccur = iv_pokok ) ).

    CALL FUNCTION 'BAPI_ACC_DOCUMENT_POST'
      EXPORTING documentheader = ls_header
      IMPORTING obj_key        = lv_key
      TABLES    accountgl      = lt_gl
                currencyamount = lt_cur
                return         = lt_ret.

    " TODO: cek lt_ret, commit atau rollback, isi rv_belnr
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  DATA(lv_belnr) = lcl_solusi=>cairkan( iv_loan_id = \`LOAN-5\` iv_tgl = '20261219'
                                        iv_pokok = 8000000 iv_admin = 100000 ).
  WRITE / |Dokumen: { lv_belnr }|.`,
fix:[["    DATA(lt_gl)  = VALUE tt_gl( ( itemno_acc = '1' gl_account = '0000113100' ) ).\n    DATA(lt_cur) = VALUE tt_cur( ( itemno_acc = '1' currency = 'IDR' amt_doccur = iv_pokok ) ).",`    DATA(lt_gl) = VALUE tt_gl( ( itemno_acc = '1' gl_account = '0000113100' item_text = 'Piutang' )
                               ( itemno_acc = '2' gl_account = '0000111200' item_text = 'Bank' )
                               ( itemno_acc = '3' gl_account = '0000410500' item_text = 'Admin' ) ).
    DATA(lt_cur) = VALUE tt_cur( ( itemno_acc = '1' currency = 'IDR' amt_doccur = iv_pokok )
                                 ( itemno_acc = '2' currency = 'IDR' amt_doccur = ( iv_pokok - iv_admin ) * -1 )
                                 ( itemno_acc = '3' currency = 'IDR' amt_doccur = iv_admin * -1 ) ).`],['    " TODO: cek lt_ret, commit atau rollback, isi rv_belnr',`    IF line_exists( lt_ret[ type = 'E' ] ) OR line_exists( lt_ret[ type = 'A' ] ).
      CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
      RETURN.
    ENDIF.
    CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
    rv_belnr = lv_key(10).`],['    " TODO: lengkapi tiga baris GL dan tiga baris nilai\n','']],
decl:'DATA b TYPE lcl_solusi=>ty_belnr. DATA t TYPE STANDARD TABLE OF zmock_journal WITH EMPTY KEY. DATA r TYPE zmock_journal. DATA s TYPE string.',
run:["DELETE FROM zmock_journal WHERE belnr <> ''. b = lcl_solusi=>cairkan( iv_loan_id = `LOAN-9` iv_tgl = '20261219' iv_pokok = 10000000 iv_admin = 250000 ). SELECT * FROM zmock_journal WHERE belnr = @b ORDER BY buzei INTO TABLE @t. LOOP AT t INTO r. s = |{ s }{ r-hkont }={ r-dmbtr };|. ENDLOOP.",S('jurnal tersimpan di database','s','`0000113100=10000000.00;0000111200=-9750000.00;0000410500=-250000.00;`'),S('reference terisi','|{ r-xblnr }|','`LOAN-9`'),"b = lcl_solusi=>cairkan( iv_loan_id = `LOAN-9` iv_tgl = '20270105' iv_pokok = 100 iv_admin = 10 ). ",S('periode tutup mengembalikan kosong','|{ b }|','``'),"SELECT * FROM zmock_journal WHERE belnr <> '' INTO TABLE @t. ",S('tidak ada jurnal tambahan','|{ lines( t ) }|','`3`')]},

{id:'dobel',lv:'Sulit',ch:'glrobust',t:'Retry dari Spring Boot membuat jurnal dobel',
story:`Microservice timeout setelah 30 detik lalu mengirim ulang. Ternyata posting pertama sukses, jadi ada dua jurnal.

\`lcl_fi=>posting\` sudah disediakan: memposting dan mengembalikan nomor dokumen, atau kosong kalau gagal, **tanpa commit**. Tabel log: \`ZFI_POST_LOG\` (external_id, status, belnr, ...).

**Tugas:** lengkapi \`proses\`.
- External ID yang sudah sukses (status \`S\`) mengembalikan nomor lama tanpa posting lagi.
- Sukses dicatat dengan status \`S\` dan nomor dokumen. Gagal dicatat dengan status \`E\`.
- External ID yang pernah gagal boleh dicoba lagi.`,
hint:['Mulai dengan `SELECT SINGLE ... FROM zfi_post_log WHERE external_id = ... AND status = \'S\'`.','Pakai `MODIFY zfi_post_log` (upsert), karena baris error dari percobaan pertama sudah ada.','Urutan saat gagal: rollback dulu, baru tulis log E, lalu commit.'],
code:`CLASS lcl_fi DEFINITION.
  PUBLIC SECTION.
    TYPES ty_belnr TYPE c LENGTH 10.
    CLASS-METHODS posting
      IMPORTING iv_tgl          TYPE d
      RETURNING VALUE(rv_belnr) TYPE ty_belnr.
ENDCLASS.
CLASS lcl_fi IMPLEMENTATION.
  METHOD posting.
    DATA lt_gl  TYPE STANDARD TABLE OF bapiacgl09 WITH EMPTY KEY.
    DATA lt_cur TYPE STANDARD TABLE OF bapiaccr09 WITH EMPTY KEY.
    DATA lt_ret TYPE STANDARD TABLE OF bapiret2 WITH EMPTY KEY.
    DATA lv_key TYPE bapiache09-obj_key.
    DATA(ls_hdr) = VALUE bapiache09( bus_act = 'RFBU' comp_code = '1000' doc_type = 'SA' pstng_date = iv_tgl ).
    lt_gl  = VALUE #( ( itemno_acc = '1' gl_account = '0000111200' ) ( itemno_acc = '2' gl_account = '0000410100' ) ).
    lt_cur = VALUE #( ( itemno_acc = '1' currency = 'IDR' amt_doccur = 100 ) ( itemno_acc = '2' currency = 'IDR' amt_doccur = -100 ) ).
    CALL FUNCTION 'BAPI_ACC_DOCUMENT_POST'
      EXPORTING documentheader = ls_hdr
      IMPORTING obj_key        = lv_key
      TABLES    accountgl = lt_gl currencyamount = lt_cur return = lt_ret.
    IF NOT line_exists( lt_ret[ type = 'E' ] ).
      rv_belnr = lv_key(10).
    ENDIF.
  ENDMETHOD.
ENDCLASS.

CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS proses
      IMPORTING iv_external_id  TYPE string
                iv_tgl          TYPE d
      RETURNING VALUE(rv_belnr) TYPE lcl_fi=>ty_belnr.
ENDCLASS.
CLASS lcl_solusi IMPLEMENTATION.
  METHOD proses.
    " TODO: cek log, posting, tulis log, commit
    rv_belnr = lcl_fi=>posting( iv_tgl ).
    CALL FUNCTION 'BAPI_TRANSACTION_COMMIT'.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>proses( iv_external_id = \`PAY-1\` iv_tgl = '20261219' ).
  WRITE / lcl_solusi=>proses( iv_external_id = \`PAY-1\` iv_tgl = '20261219' ).`,
fix:[[`    " TODO: cek log, posting, tulis log, commit
    rv_belnr = lcl_fi=>posting( iv_tgl ).
    CALL FUNCTION 'BAPI_TRANSACTION_COMMIT'.`,`    DATA ls_log TYPE zfi_post_log.
    SELECT SINGLE * FROM zfi_post_log
      WHERE external_id = @iv_external_id AND status = 'S'
      INTO @ls_log.
    IF sy-subrc = 0.
      rv_belnr = ls_log-belnr.
      RETURN.
    ENDIF.

    rv_belnr = lcl_fi=>posting( iv_tgl ).
    CLEAR ls_log.
    ls_log-external_id  = iv_external_id.
    ls_log-company_code = '1000'.
    IF rv_belnr IS INITIAL.
      CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
      ls_log-status = 'E'.
    ELSE.
      ls_log-status = 'S'.
      ls_log-belnr  = rv_belnr.
      ls_log-gjahr  = iv_tgl(4).
    ENDIF.
    MODIFY zfi_post_log FROM @ls_log.
    CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.`]],
decl:'DATA a TYPE lcl_fi=>ty_belnr. DATA b TYPE lcl_fi=>ty_belnr. DATA n TYPE i. DATA l TYPE zfi_post_log.',
run:["DELETE FROM zmock_journal WHERE belnr <> ''. DELETE FROM zfi_post_log WHERE external_id <> ''. a = lcl_solusi=>proses( iv_external_id = `T-1` iv_tgl = '20261219' ). b = lcl_solusi=>proses( iv_external_id = `T-1` iv_tgl = '20261219' ).",S('nomor kedua sama dengan pertama','|{ b }|','|{ a }|'),"SELECT COUNT( * ) FROM zmock_journal WHERE buzei = '001' INTO @n. ",S('hanya satu jurnal','|{ n }|','`1`'),"a = lcl_solusi=>proses( iv_external_id = `T-2` iv_tgl = '20270105' ). SELECT SINGLE * FROM zfi_post_log WHERE external_id = 'T-2' INTO @l. ",S('gagal dicatat status E','|{ a }{ l-status }|','`E`'),"a = lcl_solusi=>proses( iv_external_id = `T-2` iv_tgl = '20261219' ). CLEAR l. SELECT SINGLE * FROM zfi_post_log WHERE external_id = 'T-2' INTO @l. ",S('percobaan ulang sukses','|{ l-status } { l-belnr }|','|S { a }|')]},

{id:'rekon',lv:'Sulit',ch:'glrobust',t:'Rekonsiliasi log dan jurnal',
story:`Setiap pagi Finance bertanya: "apakah semua yang tercatat sukses benar-benar ada jurnalnya?"

**Tugas:** lengkapi \`selisih\`. Kembalikan temuan sebagai teks, urut:
- \`HILANG <external_id>\`: log status \`S\` tapi dokumennya tidak ada di \`ZMOCK_JOURNAL\`.
- \`LIAR <belnr>\`: dokumen ada di jurnal tapi tidak ada di log status \`S\`.

Semua HILANG dulu (urut external_id), lalu LIAR (urut belnr). Satu dokumen punya beberapa baris, jadi jangan sampai muncul berkali-kali.`,
hint:['Ambil daftar nomor unik: `SELECT DISTINCT belnr FROM zmock_journal`.','Simpan kedua daftar di internal table, lalu cek dengan `line_exists( )`.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS selisih RETURNING VALUE(rt_temuan) TYPE string_table.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD selisih.
    " TODO
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  INSERT zfi_post_log FROM @( VALUE #( external_id = 'PAY-1' status = 'S' belnr = '0100000001' ) ).
  cl_demo=>tampil( lcl_solusi=>selisih( ) ).`,
fix:[['    " TODO',`    TYPES: BEGIN OF ty_log,
             external_id TYPE zfi_post_log-external_id,
             belnr       TYPE zfi_post_log-belnr,
           END OF ty_log.
    TYPES: BEGIN OF ty_dok,
             belnr TYPE zmock_journal-belnr,
           END OF ty_dok.
    DATA lt_log TYPE STANDARD TABLE OF ty_log WITH EMPTY KEY.
    DATA lt_dok TYPE STANDARD TABLE OF ty_dok WITH EMPTY KEY.

    SELECT external_id, belnr FROM zfi_post_log
      WHERE status = 'S' ORDER BY external_id INTO TABLE @lt_log.
    SELECT DISTINCT belnr FROM zmock_journal
      ORDER BY belnr INTO TABLE @lt_dok.

    LOOP AT lt_log INTO DATA(ls_log).
      IF NOT line_exists( lt_dok[ belnr = ls_log-belnr ] ).
        APPEND |HILANG { ls_log-external_id }| TO rt_temuan.
      ENDIF.
    ENDLOOP.
    LOOP AT lt_dok INTO DATA(ls_dok).
      IF NOT line_exists( lt_log[ belnr = ls_dok-belnr ] ).
        APPEND |LIAR { ls_dok-belnr }| TO rt_temuan.
      ENDIF.
    ENDLOOP.`]],
decl:'DATA j TYPE zmock_journal. DATA l TYPE zfi_post_log.',
run:["DELETE FROM zmock_journal WHERE belnr <> ''. DELETE FROM zfi_post_log WHERE external_id <> ''. "+[['0100000001','001'],['0100000001','002'],['0100000007','001'],['0100000007','002'],['0100000005','001']].map(([b,z])=>`j-belnr = '${b}'. j-buzei = '${z}'. INSERT zmock_journal FROM @j.`).join(' ')+' '+[['B','S','0100000009'],['A','S','0100000001'],['C','E','0100000005']].map(([x,s,b])=>`l-external_id = '${x}'. l-status = '${s}'. l-belnr = '${b}'. INSERT zfi_post_log FROM @l.`).join(' '),"eq( n = `hilang dan liar` exp = `HILANG B;LIAR 0100000005;LIAR 0100000007` act = concat_lines_of( table = lcl_solusi=>selisih( ) sep = `;` ) ).","DELETE FROM zmock_journal WHERE belnr <> '0100000001'. DELETE FROM zfi_post_log WHERE external_id <> 'A'.","eq( n = `semua cocok` exp = `` act = concat_lines_of( table = lcl_solusi=>selisih( ) sep = `;` ) )."]},

{id:'import',lv:'Sulit',ch:'capstone',t:'Mini proyek: import jurnal dari file sampai posting',
story:`Gabungkan semuanya. File \`/interface/in/jurnal.csv\` berisi empat jurnal: dua benar, satu tidak balance, satu nilainya rusak.

**Tugas:** lengkapi \`jalankan\`. Satu jurnal gagal tidak boleh menghentikan yang lain. Kembalikan satu baris per \`ext_id\` sesuai urutan file:
- \`TX001 S\` kalau terposting (dan tersimpan di database).
- \`TX003 E\` kalau gagal.

Cost center dari kolom ke-4 wajib diteruskan, kalau tidak TX002 ditolak karena akun beban.`,
hint:['Pecah jadi method kecil: baca file, kelompokkan per ext_id, posting satu jurnal.','Kalau satu baris saja rusak, seluruh ext_id itu E. Jangan posting sisanya.','COMMIT per jurnal yang sukses, ROLLBACK per jurnal yang gagal.'],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS jalankan
      IMPORTING iv_path        TYPE string
      RETURNING VALUE(rt_hasil) TYPE string_table.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD jalankan.
    " TODO: baca file, kelompokkan, posting, catat hasil
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  cl_demo=>tampil( lcl_solusi=>jalankan( \`/interface/in/jurnal.csv\` ) ).`,
fix:[[`    CLASS-METHODS jalankan
      IMPORTING iv_path        TYPE string
      RETURNING VALUE(rt_hasil) TYPE string_table.
`,`    CLASS-METHODS jalankan
      IMPORTING iv_path        TYPE string
      RETURNING VALUE(rt_hasil) TYPE string_table.
  PRIVATE SECTION.
    TYPES: BEGIN OF ty_baris,
             ext_id TYPE string,
             tgl    TYPE d,
             akun   TYPE c LENGTH 10,
             kostl  TYPE c LENGTH 10,
             nilai  TYPE p LENGTH 12 DECIMALS 2,
             rusak  TYPE abap_bool,
           END OF ty_baris.
    TYPES tt_baris TYPE STANDARD TABLE OF ty_baris WITH EMPTY KEY.
    CLASS-METHODS baca IMPORTING iv_path TYPE string RETURNING VALUE(rt_baris) TYPE tt_baris.
    CLASS-METHODS posting IMPORTING it_baris TYPE tt_baris RETURNING VALUE(rv_ok) TYPE abap_bool.
`],[`  METHOD jalankan.
    " TODO: baca file, kelompokkan, posting, catat hasil
  ENDMETHOD.`,`  METHOD jalankan.
    DATA lt_satu TYPE tt_baris.
    DATA(lt_baris) = baca( iv_path ).
    LOOP AT lt_baris INTO DATA(ls_baris) GROUP BY ( ext_id = ls_baris-ext_id )
         INTO DATA(ls_grup).
      CLEAR lt_satu.
      LOOP AT GROUP ls_grup INTO DATA(ls_isi).
        APPEND ls_isi TO lt_satu.
      ENDLOOP.
      IF posting( lt_satu ) = abap_true.
        APPEND |{ ls_grup-ext_id } S| TO rt_hasil.
      ELSE.
        APPEND |{ ls_grup-ext_id } E| TO rt_hasil.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD baca.
    DATA lv_teks  TYPE string.
    DATA lt_kolom TYPE string_table.
    DATA ls_baris TYPE ty_baris.
    OPEN DATASET iv_path FOR INPUT IN TEXT MODE ENCODING UTF-8.
    IF sy-subrc <> 0.
      RETURN.
    ENDIF.
    READ DATASET iv_path INTO lv_teks.       " header
    DO.
      READ DATASET iv_path INTO lv_teks.
      IF sy-subrc <> 0.
        EXIT.
      ENDIF.
      SPLIT lv_teks AT ';' INTO TABLE lt_kolom.
      CLEAR ls_baris.
      TRY.
          ls_baris-ext_id = lt_kolom[ 1 ].
          ls_baris-tgl    = lt_kolom[ 2 ].
          ls_baris-akun   = lt_kolom[ 3 ].
          ls_baris-akun   = |{ ls_baris-akun ALPHA = IN }|.
          ls_baris-kostl  = lt_kolom[ 4 ].
          ls_baris-nilai  = lt_kolom[ 5 ].
        CATCH cx_sy_conversion_no_number cx_sy_itab_line_not_found.
          ls_baris-rusak = abap_true.
      ENDTRY.
      APPEND ls_baris TO rt_baris.
    ENDDO.
    CLOSE DATASET iv_path.
  ENDMETHOD.

  METHOD posting.
    DATA lt_gl  TYPE STANDARD TABLE OF bapiacgl09 WITH EMPTY KEY.
    DATA lt_cur TYPE STANDARD TABLE OF bapiaccr09 WITH EMPTY KEY.
    DATA lt_ret TYPE STANDARD TABLE OF bapiret2 WITH EMPTY KEY.
    DATA lv_no  TYPE i.
    IF line_exists( it_baris[ rusak = abap_true ] ).
      RETURN.
    ENDIF.
    LOOP AT it_baris INTO DATA(ls).
      lv_no = sy-tabix.
      APPEND VALUE #( itemno_acc = lv_no gl_account = ls-akun costcenter = ls-kostl ) TO lt_gl.
      APPEND VALUE #( itemno_acc = lv_no currency = 'IDR' amt_doccur = ls-nilai ) TO lt_cur.
    ENDLOOP.
    DATA(ls_hdr) = VALUE bapiache09( bus_act = 'RFBU' comp_code = '1000' doc_type = 'SA'
                                     pstng_date = ls-tgl ref_doc_no = ls-ext_id ).
    CALL FUNCTION 'BAPI_ACC_DOCUMENT_POST'
      EXPORTING documentheader = ls_hdr
      TABLES    accountgl = lt_gl currencyamount = lt_cur return = lt_ret.
    IF line_exists( lt_ret[ type = 'E' ] ).
      CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
    ELSE.
      CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
      rv_ok = abap_true.
    ENDIF.
  ENDMETHOD.`]],
decl:'DATA t TYPE STANDARD TABLE OF zmock_journal WITH EMPTY KEY. DATA r TYPE zmock_journal. DATA s TYPE string.',
run:["DELETE FROM zmock_journal WHERE belnr <> ''.","eq( n = `status tiap jurnal` exp = `TX001 S;TX002 S;TX003 E;TX004 E` act = concat_lines_of( table = lcl_solusi=>jalankan( `/interface/in/jurnal.csv` ) sep = `;` ) ).","SELECT * FROM zmock_journal WHERE belnr <> '' ORDER BY belnr, buzei INTO TABLE @t. LOOP AT t INTO r. s = |{ s }{ r-xblnr } { r-hkont } { r-dmbtr };|. ENDLOOP.",S('isi database','s','`TX001 0000113100 10000000.00;TX001 0000111200 -9900000.00;TX001 0000410500 -100000.00;TX002 0000620100 500000.00;TX002 0000111200 -500000.00;`')]},
{id:'rata',lv:'Mudah',ch:'cc-logika',t:'Refactor: ratakan IF bertingkat',
story:`Kode ini **sudah benar**, tapi reviewer menolaknya karena IF tiga tingkat. Ini soal clean code: hasil harus tetap sama, bentuknya yang diperbaiki.

Aturan bisnis: denda 2% dari nilai kalau pinjaman aktif dan terlambat 1 sampai 30 hari, 5% kalau lebih dari 30 hari. Selain itu nol.

**Tugas:** tulis ulang \`hitung_denda\` tanpa IF di dalam IF.`,
hint:['Balik kondisinya: kalau bukan aktif atau tidak terlambat, langsung `RETURN`.','Pilihan 2% atau 5% cocok memakai `COND #( )`.'],
rule:[['\\bIF\\b(?:(?!\\bENDIF\\b)[\\s\\S])*?\\n\\s*IF\\b','Masih ada IF di dalam IF.']],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS hitung_denda
      IMPORTING status         TYPE c
                nilai          TYPE i
                hari_telat     TYPE i
      RETURNING VALUE(result)  TYPE i.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD hitung_denda.
    IF status = 'A'.
      IF hari_telat > 0.
        IF hari_telat > 30.
          result = nilai * 5 / 100.
        ELSE.
          result = nilai * 2 / 100.
        ENDIF.
      ENDIF.
    ENDIF.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>hitung_denda( status = 'A' nilai = 1000 hari_telat = 45 ).`,
fix:[[`    IF status = 'A'.
      IF hari_telat > 0.
        IF hari_telat > 30.
          result = nilai * 5 / 100.
        ELSE.
          result = nilai * 2 / 100.
        ENDIF.
      ENDIF.
    ENDIF.`,`    CONSTANTS batas_telat_ringan TYPE i VALUE 30.

    IF status <> 'A' OR hari_telat <= 0.
      RETURN.
    ENDIF.

    DATA(persen) = COND i( WHEN hari_telat > batas_telat_ringan THEN 5 ELSE 2 ).
    result = nilai * persen / 100.`]],
run:[['A',1000,45,50],['A',1000,31,50],['A',1000,30,20],['A',1000,1,20],['A',1000,0,0],['C',1000,45,0]].map(([s,n,h,e])=>S(`status ${s}, telat ${h} hari`,`|{ lcl_solusi=>hitung_denda( status = '${s}' nilai = ${n} hari_telat = ${h} ) }|`,'`'+e+'`'))},

{id:'ajaib',lv:'Mudah',ch:'cc-nama',t:'Refactor: hapus angka ajaib dan sintaks usang',
story:`Kode warisan dari 2005. Hasilnya benar, tapi tidak ada yang berani mengubahnya karena tidak jelas apa arti \`'A'\`, \`7\`, dan \`150000\`.

Arti sebenarnya: status aktif, hari pengingat sebelum jatuh tempo, dan batas minimal tagihan.

**Tugas:** tulis ulang \`perlu_diingatkan\`.
- Setiap nilai itu hanya boleh muncul di deklarasi \`CONSTANTS\`.
- Tanpa \`MOVE\`, \`COMPUTE\`, \`ADD\`, \`SUBTRACT\`, \`EQ\`, \`GE\`, \`LE\`.`,
hint:['`CONSTANTS status_aktif TYPE c LENGTH 1 VALUE \'A\'.` dan seterusnya.','Tiga kondisi bisa digabung dalam satu `xsdbool( ... AND ... AND ... )`.'],
rule:[['\\b(MOVE|COMPUTE|ADD|SUBTRACT|EQ|GE|LE)\\b','Masih ada sintaks usang.'],["^(?!.*\\b(?:VALUE|lcl_solusi=>)).*(?:'A'|\\b7\\b|\\b150000\\b)",'Masih ada nilai ajaib di luar deklarasi konstanta.'],['CONSTANTS','Belum ada konstanta bernama.','must']],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS perlu_diingatkan
      IMPORTING status         TYPE c
                tagihan        TYPE i
                hari_ini       TYPE d
                jatuh_tempo    TYPE d
      RETURNING VALUE(result)  TYPE abap_bool.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD perlu_diingatkan.
    DATA lv_x TYPE i.
    COMPUTE lv_x = jatuh_tempo - hari_ini.
    MOVE ' ' TO result.
    IF status EQ 'A'.
      IF lv_x GE 0 AND lv_x LE 7.
        IF tagihan GE 150000.
          MOVE 'X' TO result.
        ENDIF.
      ENDIF.
    ENDIF.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>perlu_diingatkan( status = 'A' tagihan = 200000
                                        hari_ini = '20261220' jatuh_tempo = '20261225' ).`,
fix:[[`    DATA lv_x TYPE i.
    COMPUTE lv_x = jatuh_tempo - hari_ini.
    MOVE ' ' TO result.
    IF status EQ 'A'.
      IF lv_x GE 0 AND lv_x LE 7.
        IF tagihan GE 150000.
          MOVE 'X' TO result.
        ENDIF.
      ENDIF.
    ENDIF.`,`    CONSTANTS status_aktif TYPE c LENGTH 1 VALUE 'A'.
    CONSTANTS hari_pengingat TYPE i VALUE 7.
    CONSTANTS tagihan_minimal TYPE i VALUE 150000.

    DATA(sisa_hari) = jatuh_tempo - hari_ini.
    result = xsdbool( status = status_aktif
                  AND sisa_hari >= 0
                  AND sisa_hari <= hari_pengingat
                  AND tagihan >= tagihan_minimal ).`]],
run:[['A',200000,'20261225','X','5 hari lagi'],['A',150000,'20261227','X','tepat di batas 7 hari dan 150.000'],['A',200000,'20261228','','8 hari lagi'],['A',149999,'20261225','','tagihan kurang dari minimal'],['A',200000,'20261219','','sudah lewat'],['C',200000,'20261225','','sudah lunas']].map(([s,n,j,e,t])=>S(t,`|{ lcl_solusi=>perlu_diingatkan( status = '${s}' tagihan = ${n} hari_ini = '20261220' jatuh_tempo = '${j}' ) }.|`,'`'+(e||'')+'.`'))},

{id:'raksasa',lv:'Sulit',ch:'cc-method',t:'Refactor: pecah method raksasa',
story:`Satu method memvalidasi, menghitung total, menentukan status, dan menyusun teks. Error dilaporkan lewat angka \`rc\` yang artinya hanya diketahui penulisnya.

**Tugas:** pecah \`ringkas\` tanpa mengubah hasilnya.
- Nama, parameter, dan isi hasil \`ringkas\` tetap.
- Minimal 3 method pendukung baru, dan tidak ada method lebih dari 15 baris.
- Kegagalan validasi memakai exception class, bukan \`rc\`. Method \`ringkas\` menangkapnya lalu mengembalikan teks errornya.`,
hint:['Mulai dari yang paling mudah dipisah: `total`, `validasi`, `label_status`.','Buat `lcx_invalid` dengan atribut `teks`. `validasi` memakai `RAISING lcx_invalid`.','Setelah dipecah, `ringkas` tinggal: TRY, panggil validasi, susun teks, CATCH, kembalikan teks error.'],
rule:[['\\brc\\b','Masih memakai kode rc.'],['INHERITING\\s+FROM\\s+cx_','Belum ada exception class sendiri.','must'],['(?:\\bCLASS-METHODS\\b|\\bMETHODS\\b(?!\\s+constructor))(?:[\\s\\S]*?(?:\\bCLASS-METHODS\\b|\\bMETHODS\\b(?!\\s+constructor))){3}','Method pendukung kurang dari tiga.','must'],[15,'Masih ada method lebih dari 15 baris.','len']],
code:`CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_item,
             nilai TYPE i,
             lunas TYPE abap_bool,
           END OF ty_item.
    TYPES tt_item TYPE STANDARD TABLE OF ty_item WITH EMPTY KEY.
    CLASS-METHODS ringkas
      IMPORTING nama           TYPE string
                items          TYPE tt_item
      RETURNING VALUE(result)  TYPE string.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD ringkas.
    DATA rc TYPE i.
    DATA a TYPE i.
    DATA b TYPE i.
    DATA s TYPE string.
    " cek
    IF nama IS INITIAL.
      rc = 1.
    ELSE.
      IF lines( items ) = 0.
        rc = 2.
      ELSE.
        LOOP AT items INTO DATA(x).
          IF x-nilai <= 0.
            rc = 3.
          ENDIF.
        ENDLOOP.
      ENDIF.
    ENDIF.
    IF rc = 1.
      result = \`Nama kosong\`.
    ELSEIF rc = 2.
      result = \`Tidak ada angsuran\`.
    ELSEIF rc = 3.
      result = \`Nilai angsuran tidak valid\`.
    ELSE.
      " hitung
      LOOP AT items INTO x.
        a = a + x-nilai.
        IF x-lunas = 'X'.
          b = b + x-nilai.
        ENDIF.
      ENDLOOP.
      " status
      IF b = a.
        s = \`Lunas\`.
      ELSEIF b > 0.
        s = \`Sebagian\`.
      ELSE.
        s = \`Belum bayar\`.
      ENDIF.
      result = |{ nama }: { b } dari { a } ({ s })|.
    ENDIF.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>ringkas( nama  = \`Budi\`
                               items = VALUE #( ( nilai = 100 lunas = 'X' ) ( nilai = 200 ) ) ).
  WRITE / lcl_solusi=>ringkas( nama = \`Sari\` items = VALUE #( ) ).`,
full:`CLASS lcx_invalid DEFINITION INHERITING FROM cx_static_check.
  PUBLIC SECTION.
    DATA teks TYPE string.
    METHODS constructor IMPORTING teks TYPE string.
ENDCLASS.
CLASS lcx_invalid IMPLEMENTATION.
  METHOD constructor.
    super->constructor( ).
    me->teks = teks.
  ENDMETHOD.
ENDCLASS.

CLASS lcl_solusi DEFINITION.
  PUBLIC SECTION.
    TYPES: BEGIN OF ty_item,
             nilai TYPE i,
             lunas TYPE abap_bool,
           END OF ty_item.
    TYPES tt_item TYPE STANDARD TABLE OF ty_item WITH EMPTY KEY.
    CLASS-METHODS ringkas
      IMPORTING nama           TYPE string
                items          TYPE tt_item
      RETURNING VALUE(result)  TYPE string.
  PRIVATE SECTION.
    CLASS-METHODS validasi
      IMPORTING nama  TYPE string
                items TYPE tt_item
      RAISING   lcx_invalid.
    CLASS-METHODS total
      IMPORTING items         TYPE tt_item
      RETURNING VALUE(result) TYPE i.
    CLASS-METHODS total_lunas
      IMPORTING items         TYPE tt_item
      RETURNING VALUE(result) TYPE i.
    CLASS-METHODS label_status
      IMPORTING lunas         TYPE i
                total         TYPE i
      RETURNING VALUE(result) TYPE string.
ENDCLASS.

CLASS lcl_solusi IMPLEMENTATION.
  METHOD ringkas.
    TRY.
        validasi( nama = nama items = items ).
        DATA(total) = total( items ).
        DATA(lunas) = total_lunas( items ).
        DATA(status) = label_status( lunas = lunas total = total ).
        result = |{ nama }: { lunas } dari { total } ({ status })|.
      CATCH lcx_invalid INTO DATA(error).
        result = error->teks.
    ENDTRY.
  ENDMETHOD.

  METHOD validasi.
    IF nama IS INITIAL.
      RAISE EXCEPTION NEW lcx_invalid( \`Nama kosong\` ).
    ENDIF.
    IF items IS INITIAL.
      RAISE EXCEPTION NEW lcx_invalid( \`Tidak ada angsuran\` ).
    ENDIF.
    LOOP AT items INTO DATA(item) WHERE nilai <= 0.
      RAISE EXCEPTION NEW lcx_invalid( \`Nilai angsuran tidak valid\` ).
    ENDLOOP.
  ENDMETHOD.

  METHOD total.
    LOOP AT items INTO DATA(item).
      result = result + item-nilai.
    ENDLOOP.
  ENDMETHOD.

  METHOD total_lunas.
    LOOP AT items INTO DATA(item) WHERE lunas = abap_true.
      result = result + item-nilai.
    ENDLOOP.
  ENDMETHOD.

  METHOD label_status.
    result = COND #( WHEN lunas = total THEN \`Lunas\`
                     WHEN lunas > 0     THEN \`Sebagian\`
                     ELSE \`Belum bayar\` ).
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / lcl_solusi=>ringkas( nama  = \`Budi\`
                               items = VALUE #( ( nilai = 100 lunas = 'X' ) ( nilai = 200 ) ) ).
  WRITE / lcl_solusi=>ringkas( nama = \`Sari\` items = VALUE #( ) ).`,
run:[['Budi',"( nilai = 100 lunas = 'X' ) ( nilai = 200 )",'Budi: 100 dari 300 (Sebagian)'],['Budi',"( nilai = 100 lunas = 'X' )",'Budi: 100 dari 100 (Lunas)'],['Budi','( nilai = 100 )','Budi: 0 dari 100 (Belum bayar)'],['','( nilai = 100 )','Nama kosong'],['Sari','','Tidak ada angsuran'],['Sari','( nilai = 100 ) ( nilai = -5 )','Nilai angsuran tidak valid']].map(([n,i,e])=>`eq( n = \`${e}\` exp = \`${e}\` act = lcl_solusi=>ringkas( nama = \`${n}\` items = VALUE #( ${i} ) ) ).`)},
];
export const harness=c=>`

CLASS lcl_cek DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS run.
    CLASS-METHODS eq IMPORTING n TYPE string act TYPE string exp TYPE string.
ENDCLASS.
CLASS lcl_cek IMPLEMENTATION.
  METHOD eq.
    IF act = exp. WRITE / |##1\\t{ n }|. ELSE. WRITE / |##0\\t{ n }\\t{ exp }\\t{ act }|. ENDIF.
  ENDMETHOD.
  METHOD run.
    ${c.decl||''}
    ${c.run.join('\n    ')}
  ENDMETHOD.
ENDCLASS.
START-OF-SELECTION.
  lcl_cek=>run( ).`;
export const solution=c=>{if(c.full)return c.full;let s=c.code;for(const[a,b]of c.fix){if(!s.includes(a))throw new Error(c.id+': '+a);s=s.replace(a,()=>b)}return s};

export const samples=[
{t:'Hello world',c:`REPORT zhello.

WRITE / |Halo { sy-uname }, hari ini { sy-datum DATE = ISO }|.

DO 3 TIMES.
  WRITE / |Baris ke-{ sy-index }|.
ENDDO.`},
{t:'Flight model: maskapai, rute, booking',c:`REPORT zflight.

" Tabel latihan: SCARR (maskapai), SPFLI (rute), SFLIGHT (penerbangan),
" SBOOK (booking), SCUSTOM (pelanggan). Datanya contoh, bukan jadwal asli.

SELECT carrid, connid, cityfrom, cityto, deptime
  FROM spfli
  WHERE carrid = 'GA'
  ORDER BY connid
  INTO TABLE @DATA(lt_rute).
cl_demo=>tampil( lt_rute ).

" Harga IDR dan JPY tersimpan dibagi 100, seperti di SAP asli.
SELECT SINGLE price, currency FROM sflight
  WHERE carrid = 'GA' AND connid = '0402'
  INTO @DATA(ls_harga).
WRITE / |Tersimpan: { ls_harga-price }|.
WRITE / |Ditampilkan: { ls_harga-price CURRENCY = ls_harga-currency } { ls_harga-currency }|.

SELECT FROM sbook AS b
  INNER JOIN scustom AS c ON c~id = b~customid
  FIELDS c~name, COUNT(*) AS booking
  WHERE b~cancelled = @space
  GROUP BY c~name
  ORDER BY booking DESCENDING
  INTO TABLE @DATA(lt_top)
  UP TO 5 ROWS.
cl_demo=>tampil( lt_top ).`},
{t:'Class console (gaya ADT)',c:`CLASS zcl_hello DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
ENDCLASS.

CLASS zcl_hello IMPLEMENTATION.
  METHOD if_oo_adt_classrun~main.
    out->write( |Halo dari class console| ).

    SELECT FROM zloan_hdr
      FIELDS loan_id, customer_name, status
      WHERE status = 'A'
      INTO TABLE @DATA(lt_loan).
    out->write( lt_loan ).
  ENDMETHOD.
ENDCLASS.`},
{t:'Internal table dan ekspresi modern',c:`REPORT zitab.

TYPES: BEGIN OF ty_loan,
         nama   TYPE string,
         status TYPE c LENGTH 1,
         nilai  TYPE i,
       END OF ty_loan.
DATA lt_loan TYPE STANDARD TABLE OF ty_loan WITH EMPTY KEY.

lt_loan = VALUE #( ( nama = \`Budi\` status = 'A' nilai = 500 )
                   ( nama = \`Sari\` status = 'C' nilai = 900 )
                   ( nama = \`Tono\` status = 'A' nilai = 700 ) ).

DATA(lv_total) = REDUCE i( INIT t = 0 FOR ls IN lt_loan NEXT t = t + ls-nilai ).
WRITE / |Total: { lv_total }|.

LOOP AT lt_loan INTO DATA(ls_loan)
     GROUP BY ( status = ls_loan-status jumlah = GROUP SIZE )
     INTO DATA(ls_grup).
  WRITE / |Status { ls_grup-status }: { ls_grup-jumlah }|.
ENDLOOP.`},
{t:'SELECT dengan JOIN dan GROUP BY',c:`REPORT zsql.

SELECT FROM zloan_hdr AS h
  INNER JOIN zloan_itm AS i ON i~loan_id = h~loan_id
  FIELDS h~loan_id, h~customer_name,
         COUNT( * ) AS jumlah, SUM( i~interest ) AS bunga
  WHERE h~status = 'A'
  GROUP BY h~loan_id, h~customer_name
  ORDER BY h~loan_id
  INTO TABLE @DATA(lt_hasil).

cl_demo=>tampil( lt_hasil ).`},
{t:'Baca dan tulis file AL11',c:`REPORT zfile.

DATA lv_baris TYPE string.
DATA(lv_in)  = \`/interface/in/mutasi_bank.csv\`.
DATA(lv_out) = \`/interface/out/salinan.csv\`.

OPEN DATASET lv_in FOR INPUT IN TEXT MODE ENCODING UTF-8.
OPEN DATASET lv_out FOR OUTPUT IN TEXT MODE ENCODING UTF-8.
DO.
  READ DATASET lv_in INTO lv_baris.
  IF sy-subrc <> 0.
    EXIT.
  ENDIF.
  WRITE / lv_baris.
  TRANSFER lv_baris TO lv_out.
ENDDO.
CLOSE DATASET lv_in.
CLOSE DATASET lv_out.`},
{t:'Dump: lihat cara ABAP gagal',c:`REPORT zdump.

DATA lt_angka TYPE STANDARD TABLE OF i WITH EMPTY KEY.
lt_angka = VALUE #( ( 10 ) ( 20 ) ).

WRITE / |Baris 1: { lt_angka[ 1 ] }|.
WRITE / |Baris 5: { lt_angka[ 5 ] }|.   " dump di sini`}
];
