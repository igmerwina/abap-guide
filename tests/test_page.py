"""Uji halaman di Chromium: semua soal lewat UI, lebar HP, dan error konsol."""
import functools,http.server,json,os,sys,threading
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8124),functools.partial(Q,directory=ROOT+'/public'))
threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8124/';D=json.load(open(ROOT+'/playground/cases.json'));err=[];fail=0
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1280,'height':900})
    g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:err.append(m.text) if m.type=='error' else None)
    for c in D['cases']:
        g.goto(U+'#soal-'+c['id']);g.click('#sol');g.click('#pakai');g.click('#cek');g.wait_for_selector('#run:not([disabled])')
        if 'Semua test lolos' not in g.inner_text('#pane'):fail+=1;print('GAGAL',c['id'])
    g.set_viewport_size({'width':375,'height':780})
    for i in g.eval_on_selector_all('.view','e=>e.map(x=>x.id.slice(2))'):
        g.goto(U+'#'+i);g.wait_for_timeout(20)
        if g.evaluate('document.documentElement.scrollWidth')>375:fail+=1;print('terlalu lebar',i)
    g.set_viewport_size({'width':1440,'height':900});g.goto(U+'#peta');g.wait_for_timeout(150);g.keyboard.press('Control+k');g.keyboard.type('AL11');g.keyboard.press('Enter');g.wait_for_timeout(100)
    if not g.url.split('#')[1].startswith('al11'):fail+=1;print('pencarian salah',g.url)
    g.goto(U+'#sql--join-dan-agregasi');g.wait_for_timeout(150);y=g.evaluate("document.getElementById('sql--join-dan-agregasi').getBoundingClientRect().top")
    if not 0<y<200 or 'ABAP SQL' not in g.title():fail+=1;print('link bagian salah',y,g.title())
    c=b.new_context(color_scheme='dark',viewport={'width':375,'height':780});g=c.new_page();g.goto(U)
    bg=lambda:g.evaluate('getComputedStyle(document.body).backgroundColor')
    awal=bg();g.click('#tema');g.wait_for_timeout(700);terang=bg();g.reload();lagi=bg()
    if not(awal!='rgb(255, 255, 255)' and terang==lagi=='rgb(255, 255, 255)'):fail+=1;print('tema salah',awal,terang,lagi)
    b.close()
print('soal:',len(D['cases']),'gagal:',fail,'error konsol:',err);sys.exit(bool(fail or err))
