"""Menggabungkan content/*.md, template.html, dan soal playground menjadi public/index.html."""
import re,html,markdown,glob,os,sys,subprocess
# Bahasa halaman: 'id' (asli) atau 'en'. Versi Inggris memakai content/en/ dan kamus di i18n/en.py
BHS=os.environ.get('BHS','id')
if BHS=='en':
    from i18n.en import UI,GEN
else:UI,GEN=[],{}
T=lambda s:GEN[s] if BHS=='en' else s
L=lambda i,e:e if BHS=='en' else i  # teks pendek: Indonesia, Inggris
NL='\n'
import base64
# Font ditanam di halaman: tidak ada permintaan ke server lain dan teks tidak berganti bentuk setelah dimuat
FONTS=''.join(f'@font-face{{font-family:"Atkinson Hyperlegible {f.title()}";font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode(open(f"fonts/{f}-{w}.woff2","rb").read()).decode()}) format("woff2")}}' for f,w in[('next',400),('next',600),('next',700),('mono',400),('mono',600)])
SIM_GL='''<div class="sim"><h3>Simulator jurnal</h3><p class="hd">Akun contoh, company code 1000, mata uang IDR. Ini tiruan di browser, tidak terhubung ke SAP.</p>
<div class="acts"><button type="button" class="btn alt" data-set="cair">Pencairan pinjaman</button><button type="button" class="btn alt" data-set="angs">Latihan angsuran</button><button type="button" class="btn alt" data-set="sewa">Beban sewa</button></div>
<div class="row hd" aria-hidden="true"><span>Akun</span><span>Cost center</span><span>Debit</span><span>Kredit</span></div><div id="glrows"></div>
<div class="acts"><button type="button" class="btn" id="gladd">Tambah baris</button><label class="in1">Periode <select id="glper"><option value="1">Terbuka</option><option value="0">Tertutup</option></select></label></div>
<ul id="glout" aria-live="polite"></ul><p class="hd">Isi tabel BAPI yang dihasilkan</p><pre id="glpay"></pre></div>'''
SIM_CSV='''<div class="sim"><h3>Simulator parser CSV</h3><p class="hd">Memakai aturan akun yang sama dengan simulator jurnal. Tidak terhubung ke SAP.</p>
<label class="lbl" for="csv">Isi file CSV</label><textarea id="csv" spellcheck="false">ext_id;tgl;akun;cost_center;nilai;teks
TX001;20261219;113100;;10000000;Piutang
TX001;20261219;111200;;-9900000;Bank
TX001;20261219;410500;;-100000;Admin
TX002;20261219;620100;CC100;500000;Beban sewa
TX002;20261219;111200;;-500000;Bank
TX003;20261319;111200;;750.000;Salah format
TX003;20261219;113100;;-750000;Piutang</textarea><ul id="csvout" aria-live="polite"></ul></div>'''
if BHS=='en':
    from i18n.en_sim import ganti
    SIM_GL,SIM_CSV=ganti(SIM_GL),ganti(SIM_CSV)
def label(lang,code):
    if lang=='abap':
        if re.search(r'^(managed|unmanaged|define behavior)|^\s*(draft|internal)? ?(action|determination|validation|event) ',code,flags=re.M):return 'Behavior definition'
        if re.search(r'^(define |extend view|annotate |@)',code,flags=re.M):return 'CDS'
        return 'ABAP'
    return {'java':'Java','groovy':'Groovy','http':'HTTP','text':T('Isi file'),'bash':'Terminal'}.get(lang,T('Contoh'))
def slug(s):
    s=re.sub('<[^>]+>','',s);return re.sub('[^a-z0-9]+','-',html.unescape(s).lower()).strip('-')
def md(t):
    h=markdown.markdown(t,extensions=['fenced_code','tables','sane_lists'])
    h=h.replace('<table>','<div class="scroll tb"><table>').replace('</table>','</table></div>')
    h=re.sub(r'<pre>(<code(?: class="language-(\w+)")?>(.*?)</code>)</pre>',lambda m:f'<div class="cb"><div class="cbh"><span>{label(m[2],m[3])}</span></div><pre>{m[1]}</pre></div>',h,flags=re.S)
    return h
import json,os
CS=json.load(open('playground/cases.json'))
if BHS=='en':
    from i18n.cases_en import terjemah
    terjemah(CS)
# Solusi beranotasi: komentar singkat di atas baris penting, dan nomor baris yang berbeda dari kode awal
import difflib
PJ=json.load(open('playground/penjelasan.json' if BHS=='id' else 'i18n/penjelasan_en.json'))
for c in CS['cases']:
    baris=c['sol'].split('\n');awal=[x.strip() for x in c['code'].split('\n')]
    baru=set()
    for op,_,_,a,z in difflib.SequenceMatcher(None,awal,[x.strip() for x in baris],autojunk=False).get_opcodes():
        if op!='equal':baru|=set(range(a,z))
    catat={}
    for kunci,teks in PJ[c['id']]:
        i=next((i for i,x in enumerate(baris) if x.strip().startswith(kunci) and i in baru and i not in catat),None)
        if i is None:i=next((i for i,x in enumerate(baris) if x.strip().startswith(kunci) and i not in catat),None)
        assert i is not None,f"penjelasan {c['id']}: baris '{kunci}' tidak ada"
        catat[i]=teks
    hasil=[];tandai=[]
    for i,x in enumerate(baris):
        if i in catat:
            tandai.append(len(hasil));hasil.append(x[:len(x)-len(x.lstrip())]+'" '+catat[i])
        if i in baru and x.strip():tandai.append(len(hasil))
        hasil.append(x)
    c['solk']='\n'.join(hasil);c['tandai']=tandai
for c in CS['cases']:
    c['story']=md(c['story']);c['hint']=[re.sub('^<p>|</p>$','',md(h)) for h in c['hint']]
# Diagram relasi tabel. Kunci ditulis dengan * di depan. Jumlah baris diambil dari data playground.
def er(ents,rels,cap):
    o='<figure class="er"><div class="er-in">'
    for i,(n,d,fs) in enumerate(ents):
        if i:
            a,b,k=rels[i-1];o+=f'<div class="rel" aria-hidden="true"><span class="kar"><b>{a}</b><i></i><b>{b}</b></span><small>{k}</small></div>'
        jml=CS['db'].get(n.lower());ket=f'{d}, '+(f'{jml:,}'.replace(',',L('.',','))+' '+T('baris') if jml else T('awalnya kosong')) if n.lower() in CS['db'] else d
        o+=f'<div class="ent" style="--i:{i}"><b>{n}</b><small>{ket}</small><ul>'+''.join(f'<li class="k">{f[1:]}</li>' if f[0]=='*' else f'<li>{f}</li>' for f in fs)+'</ul></div>'
    return o+f'</div><figcaption>{cap}</figcaption></figure>'
FLIGHT_ER=lambda:er([('SCARR',T('Maskapai'),['*CARRID','CARRNAME','CURRCODE']),('SPFLI',T('Rute'),['*CARRID','*CONNID','CITYFROM','CITYTO','DEPTIME']),('SFLIGHT',T('Penerbangan'),['*CARRID','*CONNID','*FLDATE','PRICE','SEATSOCC']),('SBOOK','Booking',['*CARRID','*CONNID','*FLDATE','*BOOKID','CUSTOMID','LOCCURAM','CANCELLED']),('SCUSTOM',T('Pelanggan'),['*ID','NAME','CITY','DISCOUNT'])],
  [('1','n','CARRID'),('1','n','CARRID, CONNID'),('1','n','+ FLDATE'),('n','1','CUSTOMID = ID')],
  L('Satu maskapai punya banyak rute, satu rute terbang di banyak tanggal, satu penerbangan punya banyak booking, dan tiap booking milik satu pelanggan. Field tebal adalah kunci. Hubungkan tabel lewat kunci yang sama: <code>CARRID</code>, lalu <code>CONNID</code>, lalu <code>FLDATE</code>. SBOOK ke SCUSTOM lewat <code>CUSTOMID = ID</code>.','One airline has many routes, one route flies on many dates, one flight has many bookings, and each booking belongs to one customer. Bold fields are keys. Join tables on the shared keys: <code>CARRID</code>, then <code>CONNID</code>, then <code>FLDATE</code>. SBOOK joins SCUSTOM on <code>CUSTOMID = ID</code>.'))
LOAN_ER=lambda:er([('ZLOAN_HDR',T('Pinjaman'),['*LOAN_ID','CUSTOMER_NAME','STATUS','PRINCIPAL','BRANCH']),('ZLOAN_ITM',T('Angsuran'),['*LOAN_ID','*INSTALLMENT_NO','DUE_DATE','INTEREST','PAID'])],[('1','n','LOAN_ID')],
  L('Satu pinjaman punya banyak angsuran, dihubungkan lewat <code>LOAN_ID</code>. Tabel <code>ZMOCK_JOURNAL</code> dan <code>ZFI_POST_LOG</code> awalnya kosong dan terisi saat kamu memanggil BAPI posting tiruan.','One loan has many instalments, linked by <code>LOAN_ID</code>. The tables <code>ZMOCK_JOURNAL</code> and <code>ZFI_POST_LOG</code> start empty and are filled when you call the mock posting BAPI.'))
# Untuk versi Inggris, teks di modul data diganti lewat kamus i18n/<modul>.json sebelum modul dijalankan
import ast,types
def modul(nama):
    pohon=ast.parse(open(nama+'.py').read())
    if BHS=='en':
        kamus=json.load(open(f'i18n/{nama}.json'))
        for n in ast.walk(pohon):
            if isinstance(n,ast.Constant) and isinstance(n.value,str):n.value=kamus.get(n.value,n.value)
    m=types.ModuleType(nama);exec(compile(pohon,nama+'.py','exec'),m.__dict__);return m
D=modul('diagrams').D;REFS=modul('refs').REFS;_s=modul('screens');W,render=_s.W,_s.render
from urllib.parse import urlparse
D['dokumen']=er([('BKPF',L('Header dokumen','Document header'),['*BUKRS','*BELNR','*GJAHR','BLDAT','BUDAT','BLART','XBLNR']),('ACDOCA',L('Baris jurnal (Universal Journal)','Journal lines (Universal Journal)'),['*RLDNR','*RBUKRS','*GJAHR','*BELNR','*DOCLN','RACCT','KOSTL','HSL'])],[('1','n','BUKRS, BELNR, GJAHR')],
  L('Satu dokumen punya satu header dan minimal dua baris. Dokumen dikenali dari company code, nomor, dan tahun fiskal bersama-sama. Di ACDOCA namanya <code>RBUKRS</code>, <code>BELNR</code>, <code>GJAHR</code>, dan tiap ledger (<code>RLDNR</code>) punya barisnya sendiri. Jumlah <code>HSL</code> semua baris satu dokumen selalu nol.','One document has one header and at least two lines. A document is identified by company code, number and fiscal year together. In ACDOCA they are named <code>RBUKRS</code>, <code>BELNR</code>, <code>GJAHR</code>, and each ledger (<code>RLDNR</code>) has its own lines. The <code>HSL</code> total of all lines of one document is always zero.'))
chs=[];PAIRS=[]
for f in sorted(glob.glob('content/*.md')):
    if BHS=='en':f='content/en/'+os.path.basename(f)
    for part in re.split(r'^@@ ',open(f).read(),flags=re.M)[1:]:
        head,body=part.split(NL,1);chs.append([x.strip() for x in head.split('|')]+[body])
URUT=['Fondasi','HANA dan data','ABAP modern','Finance dan GL','Integrasi','RICEFW','Clean code','Operasional','Penutup','Referensi']
chs.sort(key=lambda c:URUT.index(c[1]))
STASIUN=['Spring Boot','PI/PO','AL11','Kode ABAP','GL posting','HANA']
JALUR={c:i for i,s in enumerate(['http','idoc pipo1 pipo2 pipo3 cpi event','al11 file2','modular clean rap1 rap2 eml odata','fi glbapi glrap glrobust','hana cds cds2 amdp perf']) for c in s.split()}
KET={'Fondasi':'Sintaks, tabel, SQL, OOP, dan cara membaca kode lama','Clean code':'Aturan menulis ABAP yang rapi, dengan contoh buruk dan baik','HANA dan data':'CDS view, SQLScript, dan performa','ABAP modern':'RAP, OData, enhancement, otorisasi, dan test','Finance dan GL':'Dasar akuntansi sampai posting jurnal yang aman','Integrasi':'File, IDoc, REST, PI/PO, dan event','RICEFW':'Report, interface, conversion, enhancement, form, dan workflow','Operasional':'Job, lock, log, support harian, dan Git','Penutup':'Proyek akhir dan kamus Java ke ABAP','Referensi':'Menu SAP GUI dan glosarium istilah'}
def chapter(i,c):
    cid,mod,title,mins,kind,body=c;n={'l':0,'q':0}
    main=[];lat=[];quiz=[]
    for seg in re.split(r'(^::(?:java|warn|lat|quiz|pair)[^\n]*\n.*?^::end\n?)',body,flags=re.S|re.M):
        m=re.match(r'::(java|warn|lat|quiz|pair) ?([^\n]*)\n(.*?)^::end',seg,flags=re.S|re.M)
        if not m:
            assert '::end' not in seg,(cid,seg[:80]); main.append(md(seg));continue
        k,arg,t=m.groups()
        if k=='java':main.append('<div class="box"><b>'+T('Kalau di Java')+'</b>'+md(t)+'</div>')
        elif k=='warn':main.append('<div class="box warn"><b>'+T('Hati-hati')+'</b>'+md(t)+'</div>')
        elif k=='pair':
            pre,x=t.split('::bad\n');bd,gd=x.split('::good\n');PAIRS.append((cid,arg,bd,gd))
            f=lambda c,l,s:f'<div class="{c}">'+re.sub('(class="cbh"><span>)[^<]*',lambda m:m[1]+l,md("```abap"+NL+s+"```"))+'</div>'
            sbs=' sbs' if max(map(len,(bd+gd).split(NL)))<=36 else ''
            main.append(f'<div class="pair{sbs}"><h3>{md(arg)[3:-4]}</h3>{md(pre)}<div class="two">{f("bad",T("Hindari"),bd)}{f("good",T("Lebih baik"),gd)}</div></div>')
        elif k=='lat':
            q,a=t.split('::jawab\n');key=f"l:{cid}:{n['l']}";n['l']+=1
            lat.append(f'<div class="lat"><h3>{html.escape(arg)}</h3>{md(q)}<details><summary>{T("Lihat jawaban")}</summary>{md(a)}</details><label><input type="checkbox" id="{key.replace(":","-")}" data-k="{key}">{T("Sudah saya kerjakan")}</label></div>')
        else:
            key=f"q:{cid}:{n['q']}";n['q']+=1;inl=lambda s:re.sub('^<p>|</p>$','',md(s))
            op=re.findall(r'^([-+]) (.*)$',t,flags=re.M);why=re.search(r'^> (.*)$',t,flags=re.M)[1]
            assert sum(o[0]=='+' for o in op)==1,(cid,arg)
            quiz.append(f'<div class="quiz" data-k="{key}"><p>{inl(arg)}</p>'+NL.join(f'<button type="button"{" data-ok" if o[0]=="+" else ""}>{inl(o[1])}</button>' for o in op)+f'<p class="why" hidden><b></b><span>{inl(why)}</span></p></div>')
    h=''.join(main).replace('<p>{{SIM_GL}}</p>',SIM_GL).replace('<p>{{SIM_CSV}}</p>',SIM_CSV).replace('<p>{{ER_FLIGHT}}</p>',FLIGHT_ER());h=re.sub(r'<p>\{\{D:(\w+)\}\}</p>',lambda m:D[m[1]],h)
    scr=render(W[cid]);h=h.replace('<h2>',scr+'<h2>',1) if '<h2>' in h else h+scr
    kd=T({'Konsep':'Konsep','Klasik':'ABAP klasik','Modern':'ABAP modern','Keduanya':'Klasik dan modern'}[kind])
    prev=f'<a class="btn alt prev" href="#{chs[i-1][0]}">{T("Bab sebelumnya")}</a>' if i else ''
    nxt=f'<a class="btn alt nxt" href="#{chs[i+1][0]}">{T("Bab berikutnya")}</a>' if i+1<len(chs) else ''
    rc=[c for c in CS['cases'] if c['ch']==cid]
    rel='<h2>'+T('Soal kode')+'</h2><ul class="cases">'+''.join(f'<li><a href="#soal-{c["id"]}" data-case="{c["id"]}"><span class="tick"></span><span>{html.escape(c["t"])}</span><small>{c["lv"]}</small></a></li>' for c in rc)+'</ul>' if rc else ''
    EXT='<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'
    refs='<section class="ext"><h2>'+T('Bacaan lanjutan')+'</h2><p class="refket">'+T('Situs luar, bukan bagian dari materi ini. Semua terbuka di tab baru.')+'</p><ul class="refs">'+''.join(f'<li style="--i:{j}"><a href="{html.escape(u)}" target="_blank" rel="noopener"><span class="rt">{html.escape(t)}</span>{EXT}<span class="vh">{T(" (tab baru)")}</span></a><small>{urlparse(u).netloc.replace("www.","")}</small><p>{html.escape(d)}</p></li>' for j,(t,u,d) in enumerate(REFS[cid]))+'</ul></section>'
    body=h+'<h2>'+T('Latihan')+'</h2>'+NL.join(lat)+rel+'<h2>'+T('Kuis')+'</h2>'+NL.join(quiz)+refs
    toc=[];seen=set()
    def hid(m):
        s=cid+'--'+slug(m[1]);k=s;n=2
        while k in seen:k=f'{s}-{n}';n+=1
        seen.add(k);toc.append((k,m[1]));t=re.sub('<[^>]+>','',m[1])
        return f'<h2 id="{k}">{m[1]}<a class="anc" href="#{k}" aria-label="{T("Link ke bagian")} {t}">#</a></h2>'
    body=re.sub(r'<h2>(.*?)</h2>',hid,body)
    st=JALUR.get(cid);strip='' if st is None else '<ol class="strip" aria-label="'+T("Posisi di perjalanan jurnal")+'">'+''.join(f'<li{" aria-current=\"step\"" if k==st else ""}>{s}</li>' for k,s in enumerate(STASIUN))+'</ol>'
    return f'''<article class="view ch" id="v-{cid}" hidden>
<header><p class="meta">{L("Bab","Chapter")} {i+1}, {T(mod)}. {kd}. {L("Sekitar","About")} {mins} {L("menit","minutes")}.</p><h1>{html.escape(title)}</h1>{strip}</header>
<details class="toc"><summary><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/></svg>{T("Daftar isi")}</summary><ol>{''.join(f'<li style="--i:{j}"><a href="#{k}"><span>{t}</span></a></li>' for j,(k,t) in enumerate(toc))}<i class="ind" aria-hidden="true"></i></ol></details>
<div class="body">{body}
<div class="foot"><button type="button" class="btn fin" data-id="{cid}">{T("Tandai selesai dan lanjut")}</button>{prev}{nxt}</div></div>
</article>'''
mods=[]
for c in chs:
    if c[1] not in mods:mods.append(c[1])
link=lambda c,x='':f'<a href="#{c[0]}" data-ch="{c[0]}"><span class="tick"></span><span>{html.escape(c[2])}<span class="vh"></span></span>{x}</a>'
nav=''.join(f'<details data-m><summary><span>{T(m)}</span><small></small></summary>'+''.join(link(c) for c in chs if c[1]==m)+'</details>\n' for m in mods)
ml=''.join(f'<details class="mod" data-m><summary><b>{T(m)}</b><span>{T(KET[m])}</span><div class="bar" aria-hidden="true"><i></i></div><small></small></summary><div class="isi">'+''.join(link(c,f'<small>{c[3]} {T("mnt")}</small>') for c in chs if c[1]==m)+'</div></details>\n' for m in mods)
cl=''.join(f'<h3>{lv} <small>{sum(c["lv"]==lv for c in CS["cases"])} {T("soal")}</small></h3><ul class="cases">'+''.join(f'<li><a href="#soal-{c["id"]}" data-case="{c["id"]}"><span class="tick"></span><span>{html.escape(c["t"])}</span></a></li>' for c in CS['cases'] if c['lv']==lv)+'</ul>' for lv in(T('Mudah'),T('Sedang'),T('Sulit')))
MB=str(round((os.path.getsize('public/abap-compiler.js')+os.path.getsize('public/abap-runtime.js'))/1048576,1)).replace('.',L(',','.'))
t=open('template.html').read()
# Teks antarmuka diganti sebelum placeholder diisi. Setiap potongan asli wajib ada, supaya terjemahan tidak diam-diam tertinggal
for asal,jadi in UI:
    assert asal in t,('teks UI tidak ditemukan',asal);t=t.replace(asal,jadi)
for k,v in dict(ER_FLIGHT=FLIGHT_ER(),ER_LOAN=LOAN_ER(),FONTS=FONTS,N=str(len(chs)),NC=str(len(CS['cases'])),CASELIST=cl,CASES=json.dumps(CS,ensure_ascii=False).replace('<','\\u003c'),MB=MB,NAV=nav,MODS=ml,BODY=NL.join(chapter(i,c) for i,c in enumerate(chs))).items():t=t.replace('{{'+k+'}}',v)
json.dump(PAIRS,open('playground/pairs.json','w'))
def luar(m):
    a,isi=m[1],m[2]
    if 'target=' in a or '<svg' in isi:return m[0]
    cls=' class="luar"' if 'class=' not in a else ''
    return f'<a{a} target="_blank" rel="noopener"{cls}>{isi}<span class="vh">{T(" (tab baru)")}</span></a>'
t=re.sub(r'<a( [^<>]*href="https?://[^"$]*"[^<>]*)>(.*?)</a>',luar,t,flags=re.S)
import os;os.makedirs('public',exist_ok=True);open('public/index.html' if BHS=='id' else 'public/en.html','w').write(t)
ids={c[0] for c in chs}|{'mulai','playground','bebas'}|{'soal-'+c['id'] for c in CS['cases']}|{'isi'}|set(re.findall(r'<h2 id="([^"]+)"',t))
bad=[x for x in re.findall(r'href="#([^"$]+)"',t.split('<script>{')[0]) if x not in ids]
assert not bad,('link rusak',bad)
assert not re.findall(r'\{\{[A-Z_]+\}\}',t)
print('bab:',len(chs),'soal:',len(CS['cases']),'latihan:',t.count('class="lat"'),'kuis:',t.count('class="quiz"'),'contoh clean code:',len(PAIRS))
if BHS=='id' and os.path.exists('i18n/en.py'):subprocess.run([sys.executable,'build.py'],env={**os.environ,'BHS':'en'},check=True)
