"""Solusi tiap soal harus lolos, kode awal harus gagal."""
from eng import *
import re,sys
p,b,g=session();d=json.load(open(ROOT+'/playground/cases.json'))
if '--en' in sys.argv:
    sys.path.insert(0,ROOT);from i18n.cases_en import terjemah;terjemah(d)
bad=0
def brk(rs,s):
    s=re.sub(r'^\*.*$|"[^\n]*$','',s,flags=re.M);o=[]
    for r in rs:
        if len(r)>2 and r[2]=='len':f=any(len([l for l in m.split('\n') if l.strip()])>r[0] for m in re.findall(r'^\s*METHOD\s[^\n]*\n(.*?)^\s*ENDMETHOD',s,re.I|re.M|re.S))
        else:f=bool(re.search(r[0],s,re.I|re.M))==(len(r)<3)
        if f:o.append(r[1])
    return o
def parse(o):return [l.split('\t') for l in (o.get('out')or'').split('\n') if l.startswith('##')]
for c in d['cases']:
    for k in('sol','code'):
        o=g.evaluate('s=>runA(s)',c[k]+c['test']);r=parse(o);ok=o.get('err') is None and o.get('ok') is not False and r and all(x[0]=='##1' for x in r) and not brk(c['rule'],c[k])
        if (k=='sol')!=bool(ok):
            bad+=1;print('!!',c['id'],k,brk(c['rule'],c[k]),json.dumps({x:o.get(x) for x in('err','issues','fatal')},ensure_ascii=False)[:500],[x for x in r if x[0]!='##1'][:4])
        o=g.evaluate('s=>runA(s)',c[k])
        if o.get('ok') is False or o.get('fatal') or (k=='sol' and o.get('err')):print('  demo',c['id'],k,json.dumps(o,ensure_ascii=False)[:300])
        elif k=='sol':print(c['id'],repr(o['out'][:110]))
for s in d['samples']:
    o=g.evaluate('s=>runA(s)',s['c']);print(s['t'],o.get('issues'),o.get('err'),repr((o.get('out')or'')[:90]))
print('soal:',len(d['cases']),'gagal:',bad);b.close();p.stop();sys.exit(bad>0)
