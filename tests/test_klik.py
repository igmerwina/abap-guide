"""Klik tiap jenis kontrol dan pastikan aksinya benar-benar terjadi. Juga cek ukuran sentuh dan semua lebar layar."""
import sys,threading,functools,http.server
from playwright.sync_api import sync_playwright
class Srv(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Srv,directory='public'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/index.html';gagal=[]
def cek(n,ok):
    print('PASS' if ok else 'FAIL',n)
    if not ok:gagal.append(n)
KECIL="""()=>[...document.querySelectorAll('a,button,summary,select,input')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&!e.matches('.body p a,.body li a:not(.cases a),td a,.skip,.ket a,label>input,#wstory a')&&(r.height<43.5||r.width<43.5)}).map(e=>e.tagName+'.'+e.className+' '+e.textContent.slice(0,20))"""
KURSOR="""()=>[...document.querySelectorAll('a[href],button:enabled,summary,label,select,input[type=checkbox]')].filter(e=>e.offsetWidth&&getComputedStyle(e).cursor!='pointer').map(e=>e.tagName+'.'+e.className)"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1440,'height':900});c.grant_permissions(['clipboard-read','clipboard-write'])
    g=c.new_page();er=[];luar=[]
    g.on('pageerror',lambda e:er.append(str(e)));g.on('console',lambda m:er.append(m.text) if m.type=='error' else 0)
    g.on('request',lambda r:luar.append(r.url) if r.url.startswith('http') and '127.0.0.1' not in r.url else 0)
    H=lambda:g.evaluate('location.hash');buka=lambda h:(g.goto(U+'#'+h),g.wait_for_timeout(120))
    buka('mulai')
    cek('font tertanam terpakai',g.evaluate("document.fonts.ready.then(()=>[...document.fonts].filter(f=>f.status=='loaded').length)")>=3)
    seen=set()
    for x in g.locator('#pilih button').all():x.click();seen.add(g.inner_text('#dua'))
    cek('pilihan Java dan ABAP mengganti contoh',len(seen)==5)
    seen=set()
    for x in g.locator('#path button').all():x.click();seen.add(g.inner_text('#stasiun'))
    cek('jalur jurnal mengganti penjelasan',len(seen)==6)
    m=g.locator('.mod').first;m.locator('summary').click();cek('modul beranda terbuka',m.evaluate('e=>e.open'))
    t=g.evaluate("getComputedStyle(document.body).backgroundColor");g.click('#tema');g.wait_for_timeout(700);cek('tombol tema',t!=g.evaluate("getComputedStyle(document.body).backgroundColor"));g.click('#tema');g.wait_for_timeout(700)
    g.click('#resume');cek('mulai bab pertama',H()=='#peta')
    buka('glbapi');g.click('[data-set=sewa]');cek('simulator menolak tanpa cost center','Isi cost center' in g.inner_text('#glout'))
    g.locator('#glrows .row').first.locator('input').first.fill('CC100');cek('simulator menerima cost center','Lolos' in g.inner_text('#glout'))
    g.locator('#glrows input.num').first.fill('600000');cek('simulator menolak saldo timpang','saldo tidak nol' in g.inner_text('#glout'))
    n=g.locator('#glrows .row').count();g.click('#gladd');g.locator('#glrows .x').first.click();cek('tambah dan hapus baris',g.locator('#glrows .row').count()==n)
    g.select_option('#glper','0');cek('periode tertutup','OB52' in g.inner_text('#glout'))
    v=g.locator('#v-glbapi');q=v.locator('.quiz').first;q.locator('button:not([data-ok])').first.click();cek('kuis salah berupa teks','Belum tepat' in q.inner_text());q.locator('[data-ok]').click();cek('kuis benar berupa teks','Benar' in q.inner_text())
    s=v.locator('.cbh button').first;s.click();g.wait_for_timeout(100);cek('salin kode',s.inner_text()=='Tersalin' and len(g.evaluate('navigator.clipboard.readText()'))>10)
    v.locator('.lat summary').first.click();cek('jawaban latihan terbuka',v.locator('.lat details').first.evaluate('e=>e.open'))
    v.locator('.lat input').first.check();v.locator('.fin').click();cek('tandai selesai',H()=='#glrap' and '1 dari' in g.inner_text('#pct'))
    cek('notifikasi bab selesai',g.is_visible('#toast') and 'selesai' in g.inner_text('#toast'))
    g.reload();cek('progres bertahan setelah muat ulang','1 dari' in g.inner_text('#pct'))
    buka('glbapi');cek('neraca debit kredit',g.locator('#glout .neraca').count()==1)
    r=b.new_page(reduced_motion='reduce');r.goto(U+'#al11');r.wait_for_timeout(100)
    cek('gerak mati bila diminta',r.evaluate("getComputedStyle(document.querySelector('#v-al11 .strip li[aria-current]'),'::after').animationName")=='none');r.close()
    buka('file2');g.fill('#csv','');cek('CSV kosong punya keterangan','Belum ada baris' in g.inner_text('#csvout'))
    g.keyboard.press('Control+k');g.keyboard.type('zzzqq');g.wait_for_timeout(80);cek('pencarian kosong punya keterangan',len(g.inner_text('#hasil'))>10);g.keyboard.press('Escape')
    buka('bebas');cek('tab hasil kosong punya petunjuk','Klik Jalankan' in g.inner_text('#pane'))
    w0=g.locator('#pane').bounding_box()['width'];g.focus('#batas');g.keyboard.press('ArrowLeft');cek('panel hasil bisa diperlebar',g.locator('#pane').bounding_box()['width']>w0)
    g.click('[data-letak=bawah]');cek('panel hasil pindah ke bawah',g.locator('#pane').bounding_box()['y']>g.locator('#ed').bounding_box()['y']+100);g.click('[data-letak=kanan]')
    cek('tombol huruf dan tema ada di editor',g.is_visible('#ide #aa') and g.is_visible('#ide #tema'))
    cek('editor bebas mulai kosong',g.input_value('#src')=='');cek('mode fokus tanpa header dan daftar bab',not g.is_visible('.top') and not g.is_visible('#nav'))
    g.click('#src');g.keyboard.type('loo');g.wait_for_timeout(80);g.keyboard.press('Enter');cek('saran blok LOOP','ENDLOOP.' in g.input_value('#src'));g.click('#bersih')
    g.click('#src');g.keyboard.type('wri');g.keyboard.press('Tab');cek('saran kata kunci',g.input_value('#src')=='WRITE')
    g.keyboard.type(' sfl');g.keyboard.press('Escape');cek('Esc menutup saran',not g.is_visible('#saran'));g.click('#bersih')
    g.click('#ide summary >> nth=0');g.click('#m-contoh button >> nth=0');cek('contoh mengisi editor','REPORT' in g.input_value('#src'));g.click('#bersih')
    g.fill('#src',"WRITE 'halo'");g.click('#run');g.wait_for_selector('#pane .res,#pane .e',timeout=60000);cek('error compile menyebut baris','Baris' in g.inner_text('#pane'))
    g.fill('#src',"WRITE 'halo'.");g.click('#run');g.wait_for_function("document.querySelector('#pane').innerText.includes('halo')",timeout=60000);cek('program jalan',True)
    g.click('#t1');a=g.inner_text('#pane');g.click('#t2');cek('tab Tabel dan File',a!=g.inner_text('#pane'))
    cek('tanpa permintaan ke server lain',not luar);cek('tanpa error konsol',not er)
    print(luar[:3],er[:3])
    h=b.new_page(viewport={'width':375,'height':800},has_touch=True);h.goto(U);semua=h.evaluate("[...document.querySelectorAll('.view')].map(e=>e.id.slice(2))")
    k=set();z=set()
    for x in semua+['bebas','soal-alpha']:h.goto(U+'#'+x);h.wait_for_timeout(30);k|=set(h.evaluate(KECIL));z|=set(h.evaluate(KURSOR))
    h.click('#menu');k|=set(h.evaluate(KECIL));cek('menu HP terbuka',h.is_visible('#nav'));h.keyboard.press('Escape');cek('menu HP tertutup dengan Esc',not h.is_visible('#nav'))
    cek('target sentuh 44px',not k);cek('kursor pointer',not z);print(sorted(k)[:8],sorted(z)[:8])
    w=[]
    for l in range(320,1500,60):
        h.set_viewport_size({'width':l,'height':800})
        for x in('mulai','al11','glbapi','file2','cc-logika','playground','soal-alpha'):
            h.goto(U+'#'+x);h.wait_for_timeout(30)
            if h.evaluate('document.documentElement.scrollWidth')>l:w.append((l,x))
            if x=='glbapi' and h.evaluate("[...document.querySelectorAll('#glrows input')].some(e=>e.scrollWidth>e.clientWidth+1)"):w.append((l,'angka terpotong'))
    cek('tidak melebar di 320 sampai 1460px',not w);print(w[:6]);b.close()
print('gagal:',gagal);sys.exit(bool(gagal))
