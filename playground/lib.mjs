import fs from 'fs';import path from 'path';
const C='vendor/open-abap-core/src';const all=fs.readdirSync(C,{recursive:true}).filter(f=>fs.statSync(path.join(C,f)).isFile()&&!/testclasses/.test(f));
const want=new Set('cl_abap_char_utilities if_oo_adt_classrun if_oo_adt_classrun_out if_message if_t100_message if_t100_dyn_msg if_serializable_object string_table stringtab bapiret2 bapirettab bapi_mtype symsgid symsgno symsgty bapi_msg balognr balmnr symsgv scx_t100key scx_attrname sotr_conc abap_bool string_hashed_table t000 mandt abap_encod'.split(' '));
const files=[];const add=(filename,contents)=>files.push({filename,contents});
for(const f of all){const b=path.basename(f),n=b.split('.')[0];
  if((/exceptions\/cx_(root|static_check|dynamic_check|no_check|sy_(itab|arith|zero|conversion|range|ref_is|move_cast|assign|open_sql|file|sql|native|dynamic_osql|matcher|regex|invalid_regex|dyn_call_(ill|param|err)|no_handler|message_ill|arg|data_access|duplicate|strg).*)\.clas/.test(f))||want.has(n))add(b,fs.readFileSync(path.join(C,f),'utf8').replace(/^\uFEFF/,''))}
const xml=(ser,v)=>`<?xml version="1.0" encoding="utf-8"?>\n<abapGit version="v1.0.0" serializer="LCL_OBJECT_${ser}" serializer_version="v1.0.0">\n<asx:abap xmlns:asx="http://www.sap.com/abapxml" version="1.0"><asx:values>${v}</asx:values></asx:abap></abapGit>`;
const tabl=(n,cls,fs)=>add(n+'.tabl.xml',xml('TABL',`<DD02V><TABNAME>${n.toUpperCase()}</TABNAME><DDLANGUAGE>E</DDLANGUAGE><TABCLASS>${cls}</TABCLASS><DDTEXT>${n}</DDTEXT><CONTFLAG>A</CONTFLAG><EXCLASS>1</EXCLASS></DD02V>${cls==='TRANSP'?`<DD09L><TABNAME>${n.toUpperCase()}</TABNAME><AS4LOCAL>A</AS4LOCAL><TABKAT>0</TABKAT><TABART>APPL0</TABART><BUFALLOW>N</BUFALLOW></DD09L>`:''}<DD03P_TABLE>`+fs.trim().split(/\s*\n\s*/).map((l,i)=>{const [k,f,t,len,dec]=l[0]==='*'?[1,...l.slice(1).trim().split(/\s+/)]:[0,...l.split(/\s+/)];
 return `<DD03P><FIELDNAME>${f.toUpperCase()}</FIELDNAME><POSITION>${String(i+1).padStart(4,'0')}</POSITION>${k?'<KEYFLAG>X</KEYFLAG><NOTNULL>X</NOTNULL>':''}<DATATYPE>${t}</DATATYPE><LENG>${String(len).padStart(6,'0')}</LENG>${dec?`<DECIMALS>${String(dec).padStart(6,'0')}</DECIMALS>`:''}</DD03P>`}).join('')+'</DD03P_TABLE>'));
tabl('zloan_hdr','TRANSP',`*loan_id NUMC 10
customer_name CHAR 40
status CHAR 1
principal DEC 15 2
currency CHAR 5
start_date DATS 8
branch CHAR 4`);
tabl('zloan_itm','TRANSP',`*loan_id NUMC 10
*installment_no NUMC 3
due_date DATS 8
principal DEC 15 2
interest DEC 15 2
paid CHAR 1`);
tabl('zfi_post_log','TRANSP',`*external_id CHAR 40
status CHAR 1
company_code CHAR 4
belnr CHAR 10
gjahr NUMC 4
message CHAR 220`);
tabl('zmock_journal','TRANSP',`*belnr CHAR 10
*buzei NUMC 3
bukrs CHAR 4
gjahr NUMC 4
budat DATS 8
xblnr CHAR 16
hkont CHAR 10
kostl CHAR 10
dmbtr DEC 15 2
waers CHAR 5
sgtxt CHAR 50`);
// Flight model: nama tabel dan field mengikuti tutorial SAP, tanpa kolom MANDT. Isinya data buatan sendiri (seed.mjs).
tabl('scarr','TRANSP',`*carrid CHAR 3
carrname CHAR 20
currcode CUKY 5
url CHAR 255`);
tabl('spfli','TRANSP',`*carrid CHAR 3
*connid NUMC 4
countryfr CHAR 3
cityfrom CHAR 20
airpfrom CHAR 3
countryto CHAR 3
cityto CHAR 20
airpto CHAR 3
fltime INT4 10
deptime TIMS 6
arrtime TIMS 6
distance QUAN 9 4
distid UNIT 3
fltype CHAR 1
period INT1 3`);
tabl('sflight','TRANSP',`*carrid CHAR 3
*connid NUMC 4
*fldate DATS 8
price CURR 15 2
currency CUKY 5
planetype CHAR 10
seatsmax INT4 10
seatsocc INT4 10
paymentsum CURR 17 2
seatsmax_b INT4 10
seatsocc_b INT4 10
seatsmax_f INT4 10
seatsocc_f INT4 10`);
tabl('sbook','TRANSP',`*carrid CHAR 3
*connid NUMC 4
*fldate DATS 8
*bookid NUMC 8
customid NUMC 8
custtype CHAR 1
smoker CHAR 1
luggweight QUAN 8 4
wunit UNIT 3
class CHAR 1
forcuram CURR 15 2
forcurkey CUKY 5
loccuram CURR 15 2
loccurkey CUKY 5
order_date DATS 8
cancelled CHAR 1
reserved CHAR 1
passname CHAR 25`);
tabl('scustom','TRANSP',`*id NUMC 8
name CHAR 25
form CHAR 15
street CHAR 30
postcode CHAR 10
city CHAR 25
country CHAR 3
telephone CHAR 30
custtype CHAR 1
discount NUMC 3
langu CHAR 1
email CHAR 40`);
tabl('bapiache09','INTTAB',`obj_type CHAR 5
obj_key CHAR 20
obj_sys CHAR 10
bus_act CHAR 4
username CHAR 12
header_txt CHAR 25
comp_code CHAR 4
doc_date DATS 8
pstng_date DATS 8
fisc_year NUMC 4
fis_period NUMC 2
doc_type CHAR 2
ref_doc_no CHAR 16`);
tabl('bapiacgl09','INTTAB',`itemno_acc NUMC 10
gl_account CHAR 10
item_text CHAR 50
costcenter CHAR 10
profit_ctr CHAR 10`);
tabl('bapiaccr09','INTTAB',`itemno_acc NUMC 10
curr_type CHAR 2
currency CHAR 5
amt_doccur DEC 23 4`);
const par=(tag,it,ps)=>ps.length?`<${tag}>`+ps.map(([p,t])=>`<${it}><PARAMETER>${p}</PARAMETER>${tag==='TABLES'?`<DBSTRUCT>${t}</DBSTRUCT><OPTIONAL>X</OPTIONAL>`:`<REFERENCE>X</REFERENCE><OPTIONAL>X</OPTIONAL><TYP>${t}</TYP>`}</${it}>`).join('')+`</${tag}>`:'';
const T=[['ACCOUNTGL','BAPIACGL09'],['CURRENCYAMOUNT','BAPIACCR09'],['RETURN','BAPIRET2']];
const fm=(n,i,e,t)=>`<item><FUNCNAME>${n}</FUNCNAME><SHORT_TEXT>mock</SHORT_TEXT>${par('IMPORT','RSIMP',i)}${par('EXPORT','RSEXP',e)}${par('TABLES','RSTBL',t)}</item>`;
add('zmock.fugr.xml',xml('FUGR',`<AREAT>mock</AREAT><INCLUDES><SOBJ_NAME>LZMOCKTOP</SOBJ_NAME><SOBJ_NAME>SAPLZMOCK</SOBJ_NAME></INCLUDES><FUNCTIONS>`+
 fm('BAPI_ACC_DOCUMENT_CHECK',[['DOCUMENTHEADER','BAPIACHE09']],[],T)+fm('BAPI_ACC_DOCUMENT_POST',[['DOCUMENTHEADER','BAPIACHE09']],[['OBJ_KEY','BAPIACHE09-OBJ_KEY']],T)+
 fm('BAPI_TRANSACTION_COMMIT',[['WAIT','ABAP_BOOL']],[],[])+fm('BAPI_TRANSACTION_ROLLBACK',[],[],[])+'</FUNCTIONS>'));
const inc=(n,s)=>add(`zmock.fugr.${n}.abap`,s);
const prg=n=>add(`zmock.fugr.${n}.xml`,xml('FUGR',`<PROGDIR><NAME>${n.toUpperCase()}</NAME><SUBC>I</SUBC><UCCHECK>X</UCCHECK></PROGDIR>`));
inc('lzmocktop','FUNCTION-POOL zmock.\n');prg('lzmocktop');inc('saplzmock','INCLUDE lzmocktop.\nINCLUDE lzmockuxx.\n');prg('saplzmock');
inc('bapi_acc_document_check',`FUNCTION bapi_acc_document_check.
  zcl_mock_fi=>check( EXPORTING is_header = documentheader it_gl = accountgl[] it_cur = currencyamount[] CHANGING ct_return = return[] ).
ENDFUNCTION.`);
inc('bapi_acc_document_post',`FUNCTION bapi_acc_document_post.
  zcl_mock_fi=>post( EXPORTING is_header = documentheader it_gl = accountgl[] it_cur = currencyamount[] IMPORTING ev_key = obj_key CHANGING ct_return = return[] ).
ENDFUNCTION.`);
inc('bapi_transaction_commit','FUNCTION bapi_transaction_commit.\n  zcl_mock_fi=>commit( ).\nENDFUNCTION.');
inc('bapi_transaction_rollback','FUNCTION bapi_transaction_rollback.\n  zcl_mock_fi=>rollback( ).\nENDFUNCTION.');
add('zcl_mock_fi.clas.abap',`CLASS zcl_mock_fi DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    TYPES tt_gl TYPE STANDARD TABLE OF bapiacgl09 WITH DEFAULT KEY.
    TYPES tt_cur TYPE STANDARD TABLE OF bapiaccr09 WITH DEFAULT KEY.
    TYPES tt_ret TYPE STANDARD TABLE OF bapiret2 WITH DEFAULT KEY.
    TYPES tt_jrn TYPE STANDARD TABLE OF zmock_journal WITH DEFAULT KEY.
    CLASS-METHODS check IMPORTING is_header TYPE bapiache09 it_gl TYPE tt_gl it_cur TYPE tt_cur CHANGING ct_return TYPE tt_ret.
    CLASS-METHODS post IMPORTING is_header TYPE bapiache09 it_gl TYPE tt_gl it_cur TYPE tt_cur EXPORTING ev_key TYPE bapiache09-obj_key CHANGING ct_return TYPE tt_ret.
    CLASS-METHODS commit.
    CLASS-METHODS rollback.
  PRIVATE SECTION.
    CLASS-DATA gt_pending TYPE tt_jrn.
    CLASS-DATA gv_number TYPE i VALUE 100000000.
    CLASS-METHODS msg IMPORTING iv_type TYPE c iv_id TYPE string iv_no TYPE string iv_text TYPE string CHANGING ct_return TYPE tt_ret.
ENDCLASS.
CLASS zcl_mock_fi IMPLEMENTATION.
  METHOD msg.
    DATA ls TYPE bapiret2.
    ls-type = iv_type. ls-id = iv_id. ls-number = iv_no. ls-message = iv_text.
    APPEND ls TO ct_return.
  ENDMETHOD.
  METHOD check.
    DATA lt_err TYPE tt_ret.
    DATA lv_sum TYPE p LENGTH 12 DECIMALS 4.
    DATA lv_acc TYPE c LENGTH 10.
    IF is_header-comp_code <> '1000'.
      msg( EXPORTING iv_type = 'E' iv_id = 'F5' iv_no = '165' iv_text = |Company code { is_header-comp_code } tidak ada| CHANGING ct_return = lt_err ).
    ENDIF.
    IF is_header-pstng_date(4) <> '2026'.
      msg( EXPORTING iv_type = 'E' iv_id = 'F5' iv_no = '201' iv_text = |Periode { is_header-pstng_date+4(2) } { is_header-pstng_date(4) } belum dibuka| CHANGING ct_return = lt_err ).
    ENDIF.
    LOOP AT it_gl INTO DATA(gl).
      READ TABLE it_cur INTO DATA(cur) WITH KEY itemno_acc = gl-itemno_acc.
      IF sy-subrc <> 0.
        msg( EXPORTING iv_type = 'E' iv_id = 'RW' iv_no = '602' iv_text = |Nilai untuk item { gl-itemno_acc } tidak ada| CHANGING ct_return = lt_err ).
      ENDIF.
      lv_acc = gl-gl_account.
      CASE lv_acc.
        WHEN '0000113100' OR '0000111200' OR '0000410500' OR '0000410100'.
        WHEN '0000620100'.
          IF gl-costcenter IS INITIAL.
            msg( EXPORTING iv_type = 'E' iv_id = 'KI' iv_no = '235' iv_text = |Akun 620100 butuh objek CO| CHANGING ct_return = lt_err ).
          ENDIF.
        WHEN OTHERS.
          msg( EXPORTING iv_type = 'E' iv_id = 'F5' iv_no = '507' iv_text = |Akun { lv_acc } tidak ada di company code 1000| CHANGING ct_return = lt_err ).
      ENDCASE.
    ENDLOOP.
    LOOP AT it_cur INTO cur.
      lv_sum = lv_sum + cur-amt_doccur.
    ENDLOOP.
    IF lv_sum <> 0.
      msg( EXPORTING iv_type = 'E' iv_id = 'F5' iv_no = '702' iv_text = |Saldo tidak nol: { lv_sum DECIMALS = 2 }| CHANGING ct_return = lt_err ).
    ENDIF.
    IF lt_err IS INITIAL.
      msg( EXPORTING iv_type = 'S' iv_id = 'RW' iv_no = '614' iv_text = |Dokumen lolos pengecekan| CHANGING ct_return = ct_return ).
    ELSE.
      msg( EXPORTING iv_type = 'E' iv_id = 'RW' iv_no = '609' iv_text = |Error di dokumen| CHANGING ct_return = ct_return ).
      APPEND LINES OF lt_err TO ct_return.
    ENDIF.
  ENDMETHOD.
  METHOD post.
    DATA lt_ret TYPE tt_ret.
    DATA ls_jrn TYPE zmock_journal.
    CLEAR ev_key.
    check( EXPORTING is_header = is_header it_gl = it_gl it_cur = it_cur CHANGING ct_return = lt_ret ).
    READ TABLE lt_ret TRANSPORTING NO FIELDS WITH KEY type = 'E'.
    IF sy-subrc = 0.
      APPEND LINES OF lt_ret TO ct_return.
      ev_key = '$'.
      RETURN.
    ENDIF.
    gv_number = gv_number + 1.
    ls_jrn-belnr = |{ gv_number WIDTH = 10 ALIGN = RIGHT PAD = '0' }|.
    LOOP AT it_gl INTO DATA(gl).
      READ TABLE it_cur INTO DATA(cur) WITH KEY itemno_acc = gl-itemno_acc.
      ls_jrn-buzei = sy-tabix.
      ls_jrn-buzei = gl-itemno_acc.
      ls_jrn-bukrs = is_header-comp_code.
      ls_jrn-gjahr = is_header-pstng_date(4).
      ls_jrn-budat = is_header-pstng_date.
      ls_jrn-xblnr = is_header-ref_doc_no.
      ls_jrn-hkont = gl-gl_account.
      ls_jrn-kostl = gl-costcenter.
      ls_jrn-dmbtr = cur-amt_doccur.
      ls_jrn-waers = cur-currency.
      ls_jrn-sgtxt = gl-item_text.
      APPEND ls_jrn TO gt_pending.
    ENDLOOP.
    ev_key = |{ ls_jrn-belnr }{ ls_jrn-bukrs }{ ls_jrn-gjahr }|.
    msg( EXPORTING iv_type = 'S' iv_id = 'RW' iv_no = '605' iv_text = |Dokumen berhasil diposting: { ev_key }| CHANGING ct_return = ct_return ).
  ENDMETHOD.
  METHOD commit.
    LOOP AT gt_pending INTO DATA(ls).
      INSERT zmock_journal FROM ls.
    ENDLOOP.
    CLEAR gt_pending.
    COMMIT WORK.
  ENDMETHOD.
  METHOD rollback.
    CLEAR gt_pending.
    ROLLBACK WORK.
  ENDMETHOD.
ENDCLASS.`);

add('abap.type.abap',`TYPE-POOL abap.
TYPES abap_bool TYPE c LENGTH 1.
CONSTANTS abap_true TYPE abap_bool VALUE 'X'.
CONSTANTS abap_false TYPE abap_bool VALUE ' '.
TYPES abap_char1 TYPE c LENGTH 1.
TYPES abap_cr_lf TYPE c LENGTH 2.
TYPES abap_endian TYPE c LENGTH 1.
CONSTANTS abap_undefined TYPE abap_bool VALUE '-'.`);
add('cl_abap_context_info.clas.abap',`CLASS cl_abap_context_info DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    CLASS-METHODS get_system_date RETURNING VALUE(rv_date) TYPE d.
    CLASS-METHODS get_system_time RETURNING VALUE(rv_time) TYPE t.
    CLASS-METHODS get_user_technical_name RETURNING VALUE(rv_name) TYPE string.
ENDCLASS.
CLASS cl_abap_context_info IMPLEMENTATION.
  METHOD get_system_date. rv_date = sy-datum. ENDMETHOD.
  METHOD get_system_time. rv_time = sy-uzeit. ENDMETHOD.
  METHOD get_user_technical_name. rv_name = sy-uname. ENDMETHOD.
ENDCLASS.`);
add('zcl_pg_out.clas.abap',`CLASS zcl_pg_out DEFINITION PUBLIC CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun_out.
ENDCLASS.
CLASS zcl_pg_out IMPLEMENTATION.
  METHOD if_oo_adt_classrun_out~write. output = me. ENDMETHOD.
  METHOD if_oo_adt_classrun_out~get. ENDMETHOD.
ENDCLASS.`);
add('cl_demo.clas.abap',`CLASS cl_demo DEFINITION PUBLIC CREATE PUBLIC.
  PUBLIC SECTION.
    CLASS-METHODS tampil IMPORTING data TYPE any.
ENDCLASS.
CLASS cl_demo IMPLEMENTATION.
  METHOD tampil. ENDMETHOD.
ENDCLASS.`);
import {Transpiler} from '@abaplint/transpiler';
for(let r=0;r<9;r++){try{await new Transpiler({addCommonJS:false}).runRaw(files);console.log('ok round',r);break}catch(e){
  const names=new Set([...e.message.matchAll(/([A-Za-z0-9_\/]+) (?:not found|unknown)|resolve (\w+)|"(\w+)" not found/g)].map(m=>(m[1]||m[2]||m[3]).toLowerCase()));let n=0;
  for(const f of all){const b=path.basename(f);if(names.has(b.split('.')[0])&&!files.some(x=>x.filename===b)){add(b,fs.readFileSync(path.join(C,f),'utf8').replace(/^\uFEFF/,''));n++;process.stdout.write(b+' ')}}
  console.log(r,n);if(!n){console.log(e.message.slice(0,3000));break}}}
fs.writeFileSync('lib.json',JSON.stringify(files));console.log(files.length,JSON.stringify(files).length);

const o=await new Transpiler({addCommonJS:false,addFilenames:true}).runRaw(files);
const rank=x=>/\.(dtel|tabl|ttyp|type|view)\./.test(x.filename)?0:/\.intf\./.test(x.filename)?1:/\.clas\./.test(x.filename)?2:3;
const cls=o.objects.filter(x=>rank(x)===2),done=new Set(),ord=[];
const visit=x=>{if(done.has(x))return;done.add(x);const m=/class \w+ extends (\w+)/.exec(x.chunk.raw);if(m){const p=cls.find(c=>c.object.name.toLowerCase()===m[1]);if(p)visit(p)}ord.push(x)};cls.forEach(visit);
const by=r=>o.objects.filter(x=>rank(x)===r);
fs.writeFileSync('lib.run.js','export const schema='+JSON.stringify(o.databaseSetup.schemas.sqlite)+';\nexport async function installLib(abap){\n'+[...by(0),...by(1),...ord,...by(3)].map(x=>x.chunk.raw).join('\n')+'\n}\n');
