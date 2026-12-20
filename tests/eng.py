import json,sys,functools,http.server,threading
from playwright.sync_api import sync_playwright
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=ROOT
JS='''async()=>{const T=async u=>(await fetch(u)).text();const B=s=>URL.createObjectURL(new Blob([s],{type:'text/javascript'}));
const [c,r]=await Promise.all([T('/public/abap-compiler.js'),T('/public/abap-runtime.js')]);const cw=new Worker(B(c));let id=0;const ru=c=>c;
window.compile=src=>new Promise(ok=>{const i=++id;const f=e=>{if(e.data.id===i){cw.removeEventListener('message',f);ok(e.data)}};cw.addEventListener('message',f);cw.postMessage({id:i,src})});
window.runA=async src=>{const t=performance.now(),o=await compile(src);if(!o.ok)return o;const t2=performance.now();const w=new Worker(B('self.__ABAP_CLS='+JSON.stringify(o.cls)+';self.__ABAP_MAP='+JSON.stringify(o.map)+';self.__ABAP_N='+(o.js.split('\\n').length+1)+';self.__ABAP_USER=async abap=>{'+o.pre+'\\n'+o.js+'\\n};\\n'+r));
return new Promise(ok=>{const k=setTimeout(()=>{w.terminate();ok({err:{name:'TIME_OUT'}})},5000);w.onerror=e=>{clearTimeout(k);ok({fatal:e.message})};w.onmessage=e=>{clearTimeout(k);w.terminate();ok({...e.data,ms:[t2-t|0,performance.now()-t2|0]})}})}}'''
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(Q,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
def session():
    p=sync_playwright().start();b=p.chromium.launch();g=b.new_page();g.goto('http://127.0.0.1:8123/tests/h.html');g.evaluate(JS);return p,b,g
