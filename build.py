"""Menggabungkan content/*.md, template.html, dan soal playground menjadi public/index.html."""
import re,html,markdown,glob
NL='\n'
SIM_GL='''<div class="sim"><h3>Simulator jurnal</h3><p class="hd">Akun contoh, company code 1000, mata uang IDR. Ini tiruan di browser, tidak terhubung ke SAP.</p>
<div class="acts"><button type="button" class="btn alt" data-set="cair">Pencairan pinjaman</button><button type="button" class="btn alt" data-set="angs">Latihan angsuran</button><button type="button" class="btn alt" data-set="sewa">Beban sewa</button></div>
<div class="row hd" aria-hidden="true"><span>Akun</span><span>Cost center</span><span>Debit</span><span>Kredit</span></div><div id="glrows"></div>
<div class="acts"><button type="button" class="btn" id="gladd">Tambah baris</button><label class="in1">Periode <select id="glper"><option value="1">Terbuka</option><option value="0">Tertutup</option></select></label></div>
<ul id="glout" aria-live="polite"></ul><p class="hd">Isi tabel BAPI yang dihasilkan</p><pre id="glpay"></pre></div>'''
SIM_CSV='''<div class="sim"><h3>Simulator parser CSV</h3><p class="hd">Memakai aturan akun yang sama dengan simulator jurnal. Tidak terhubung ke SAP.</p>
<textarea id="csv" aria-label="Isi file CSV" spellcheck="false">ext_id;tgl;akun;cost_center;nilai;teks
TX001;20261219;113100;;10000000;Piutang
TX001;20261219;111200;;-9900000;Bank
TX001;20261219;410500;;-100000;Admin
TX002;20261219;620100;CC100;500000;Beban sewa
TX002;20261219;111200;;-500000;Bank
TX003;20261319;111200;;750.000;Salah format
TX003;20261219;113100;;-750000;Piutang</textarea><ul id="csvout" aria-live="polite"></ul></div>'''
def md(t):
    h=markdown.markdown(t,extensions=['fenced_code','tables','sane_lists'])
    h=h.replace('<table>','<div class="scroll tb"><table>').replace('</table>','</table></div>')
    h=re.sub(r'<pre>(.*?)</pre>',lambda m:'<div class="cb"><pre>'+m[1]+'</pre></div>',h,flags=re.S)
    return h
import json,os
CS=json.load(open('playground/cases.json'))
for c in CS['cases']:
    c['story']=md(c['story']);c['hint']=[re.sub('^<p>|</p>$','',md(h)) for h in c['hint']]
chs=[];PAIRS=[]
for f in sorted(glob.glob('content/*.md')):
    for part in re.split(r'^@@ ',open(f).read(),flags=re.M)[1:]:
        head,body=part.split(NL,1);chs.append([x.strip() for x in head.split('|')]+[body])
def chapter(i,c):
    cid,mod,title,mins,kind,body=c;n={'l':0,'q':0}
    main=[];lat=[];quiz=[]
    for seg in re.split(r'(^::(?:java|warn|lat|quiz|pair)[^\n]*\n.*?^::end\n?)',body,flags=re.S|re.M):
        m=re.match(r'::(java|warn|lat|quiz|pair) ?([^\n]*)\n(.*?)^::end',seg,flags=re.S|re.M)
        if not m:
            assert '::end' not in seg,(cid,seg[:80]); main.append(md(seg));continue
        k,arg,t=m.groups()
        if k=='java':main.append('<div class="box"><b>Kalau di Java</b>'+md(t)+'</div>')
        elif k=='warn':main.append('<div class="box warn"><b>Hati-hati</b>'+md(t)+'</div>')
        elif k=='pair':
            pre,x=t.split('::bad\n');bd,gd=x.split('::good\n');PAIRS.append((cid,arg,bd,gd))
            f=lambda c,l,s:f'<div class="{c}"><p class="lab {"e" if c=="bad" else "g"}">{l}</p>{md("```abap"+NL+s+"```")}</div>'
            main.append(f'<div class="pair"><h3>{md(arg)[3:-4]}</h3>{md(pre)}<div class="two">{f("bad","Hindari",bd)}{f("good","Lebih baik",gd)}</div></div>')
        elif k=='lat':
            q,a=t.split('::jawab\n');key=f"l:{cid}:{n['l']}";n['l']+=1
            lat.append(f'<div class="lat"><h3>{html.escape(arg)}</h3>{md(q)}<details><summary>Lihat jawaban</summary>{md(a)}</details><label><input type="checkbox" id="{key.replace(":","-")}" data-k="{key}">Sudah saya kerjakan</label></div>')
        else:
            key=f"q:{cid}:{n['q']}";n['q']+=1;inl=lambda s:re.sub('^<p>|</p>$','',md(s))
            op=re.findall(r'^([-+]) (.*)$',t,flags=re.M);why=re.search(r'^> (.*)$',t,flags=re.M)[1]
            assert sum(o[0]=='+' for o in op)==1,(cid,arg)
            quiz.append(f'<div class="quiz" data-k="{key}"><p>{inl(arg)}</p>'+NL.join(f'<button type="button"{" data-ok" if o[0]=="+" else ""}>{inl(o[1])}</button>' for o in op)+f'<p class="why" hidden><b></b><span>{inl(why)}</span></p></div>')
    h=''.join(main).replace('<p>{{SIM_GL}}</p>',SIM_GL).replace('<p>{{SIM_CSV}}</p>',SIM_CSV)
    kd={'Konsep':'Konsep','Klasik':'ABAP klasik','Modern':'ABAP modern','Keduanya':'Klasik dan modern'}[kind]
    prev=f'<a class="btn alt" href="#{chs[i-1][0]}">Bab sebelumnya</a>' if i else ''
    rc=[c for c in CS['cases'] if c['ch']==cid]
    rel='<h3>Soal kode di playground</h3><ul class="cases">'+''.join(f'<li><a href="#soal-{c["id"]}" data-case="{c["id"]}"><span class="tick sq"></span><span>{html.escape(c["t"])}</span><small>{c["lv"]}</small></a></li>' for c in rc)+'</ul>' if rc else ''
    return f'''<article class="view ch" id="v-{cid}" hidden>
<p class="meta">Bab {i+1}, {mod}. {kd}. Sekitar {mins} menit.</p><h1>{html.escape(title)}</h1>
{h}
<h2>Latihan</h2>
{NL.join(lat)}
{rel}<h2>Kuis</h2>
{NL.join(quiz)}
<div class="foot"><button type="button" class="btn fin" data-id="{cid}">Tandai selesai dan lanjut</button>{prev}</div>
</article>'''
mods=[]
for c in chs:
    if c[1] not in mods:mods.append(c[1])
nav=''.join(f'<div data-m><b>{m}</b>'+''.join(f'<a href="#{c[0]}" data-ch="{c[0]}"><span class="tick"></span><span>{html.escape(c[2])}</span></a>' for c in chs if c[1]==m)+'</div>\n' for m in mods)
ml=''.join(f'<section><h2>{m}</h2>'+''.join(f'<a href="#{c[0]}" data-ch="{c[0]}"><span class="tick"></span><span>{html.escape(c[2])}</span><small>{c[3]} mnt</small></a>' for c in chs if c[1]==m)+'</section>\n' for m in mods)
cl=''.join(f'<h2>{lv}</h2><ul class="cases">'+''.join(f'<li><a href="#soal-{c["id"]}" data-case="{c["id"]}"><span class="tick sq"></span><span>{html.escape(c["t"])}</span></a></li>' for c in CS['cases'] if c['lv']==lv)+'</ul>' for lv in('Mudah','Sedang','Sulit'))
MB=str(round((os.path.getsize('public/abap-compiler.js')+os.path.getsize('public/abap-runtime.js'))/1048576,1)).replace('.',',')
t=open('template.html').read()
for k,v in dict(N=str(len(chs)),NC=str(len(CS['cases'])),CASELIST=cl,CASES=json.dumps(CS,ensure_ascii=False).replace('<','\\u003c'),MB=MB,NAV=nav,MODS=ml,BODY=NL.join(chapter(i,c) for i,c in enumerate(chs))).items():t=t.replace('{{'+k+'}}',v)
json.dump(PAIRS,open('playground/pairs.json','w'))
import os;os.makedirs('public',exist_ok=True);open('public/index.html','w').write(t)
ids={c[0] for c in chs}|{'mulai','playground','bebas'}|{'soal-'+c['id'] for c in CS['cases']}
bad=[x for x in re.findall(r'href="#([^"$]+)"',t) if x not in ids]
assert not bad,('link rusak',bad)
assert not re.findall(r'\{\{[A-Z_]+\}\}',t)
print('bab:',len(chs),'soal:',len(CS['cases']),'latihan:',t.count('class="lat"'),'kuis:',t.count('class="quiz"'),'contoh clean code:',len(PAIRS))
