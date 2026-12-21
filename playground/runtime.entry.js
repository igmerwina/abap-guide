import * as runtime from '@abaplint/runtime';
import initSql from 'sql.js';
import {SQLiteDatabaseClient} from '@abaplint/database-sqlite';
import {sql as seed,files as seedFiles} from './seed.mjs';
import {installLib,schema} from './lib.run.js';
const enc=new TextEncoder(),dec=new TextDecoder();
export async function runABAP(user,cls){
  let out='';const cons={clear(){out=''},add(d){out+=d;if(out.length>200000)throw new Error('Output terlalu panjang, program dihentikan.')},get(){return out},isEmpty(){return out===''},getTrimmed(){return out}};
  const fsx={};for(const k in seedFiles)fsx[k]=enc.encode(seedFiles[k]);
  const abap=globalThis.abap=new runtime.ABAP({console:cons,dataset:new runtime.MemoryDataset(fsx)});
  const db=new SQLiteDatabaseClient();abap.context.databaseConnections.DEFAULT=db;
  await db.connect();await db.execute(schema);await db.execute(seed);
  const p=(x,l=2)=>String(x).padStart(l,'0'),d=new Date(),sy=abap.builtin.sy.get();
  const set=(f,v)=>{if(sy[f])sy[f].set(v)};
  set('uname','DEVELOPER');set('mandt','100');set('datum',`${d.getFullYear()}${p(d.getMonth()+1)}${p(d.getDate())}`);set('uzeit',p(d.getHours())+p(d.getMinutes())+p(d.getSeconds()));set('repid',cls||'ZPROG');
  const tf=abap.templateFormatting;abap.templateFormatting=(v,o)=>{if(o&&o.currency!==undefined){const c=String(o.currency.get?o.currency.get():o.currency).trim(),z=/^(IDR|JPY|KRW|VND)$/.test(c),{currency,...q}=o;const x=Number(un(v).get());return tf(new abap.types.Packed({length:16,decimals:z?0:2}).set(new abap.types.String().set(z?String(Math.round(x*100)):x.toFixed(2))),q)}return tf(v,o)};
  await installLib(abap);
  // Tabel dan structure dikirim sebagai satu baris data (diawali \x1e), lalu digambar jadi tabel oleh halaman
  const C=abap.Classes.ZCL_PG_OUT,txt=v=>{const t=grid(v,abap);return t?'\x1e'+JSON.stringify(t):fmt(v,abap)};
  C.prototype.if_oo_adt_classrun_out$write=async function(i){const n=i&&i.name?i.name.get():'';abap.statements.write(new abap.types.String().set((n?n+'\n':'')+txt(i.data)),{newLine:true});return this.me};
  abap.Classes.CL_DEMO.tampil=async i=>{abap.statements.write(new abap.types.String().set(txt(i.data)),{newLine:true})};
  // Tabel flight model besar, jadi hanya ditampilkan kalau programmu mengubahnya
  const FLT=['scarr','spfli','sflight','sbook','scustom'],isi=t=>{try{return JSON.stringify(db.sqlite.exec(`SELECT * FROM "${t}"`))}catch(e){return''}},awal={};for(const t of FLT)awal[t]=isi(t);
  let err=null;
  try{await user(abap);if(cls){const o=new abap.Classes[cls]();await o.constructor_({});const w=new C();await w.constructor_({});await o.if_oo_adt_classrun$main({out:w.me})}}
  catch(e){err=await dump(e,abap)}
  const tables={};
  for(const t of ['zloan_hdr','zloan_itm','zmock_journal','zfi_post_log',...FLT.filter(t=>isi(t)!==awal[t])]){try{const r=db.sqlite.exec(`SELECT * FROM "${t}"`);tables[t]=r[0]?{cols:r[0].columns,rows:r[0].values.slice(0,200)}:{cols:[],rows:[]}}catch(e){}}
  const files={};for(const k in fsx)files[k]=dec.decode(fsx[k]).slice(0,20000);
  return {out,err,tables,files};
}
function grid(v,abap){v=un(v);if(v==null)return null;
  if(typeof v.array==='function'){const a=v.array();if(!a.length)return null;const f=un(a[0]),g=f&&f.get();
    if(g&&typeof g==='object'&&!(g instanceof Date)){const ks=Object.keys(g);return{c:ks.map(k=>k.toUpperCase()),r:a.slice(0,500).map(r=>ks.map(k=>fmt(un(r).get()[k],abap))),n:a.length}}
    return{c:['NILAI'],r:a.slice(0,500).map(x=>[fmt(x,abap)]),n:a.length}}
  const g=v.get&&v.get();if(g&&typeof g==='object'&&!(g instanceof Date)){const ks=Object.keys(g);return{c:ks.map(k=>k.toUpperCase()),r:[ks.map(k=>fmt(g[k],abap))],n:1}}
  return null}
const un=v=>v&&v.getPointer&&!v.array?un(v.getPointer()):v;
function fmt(v,abap){v=un(v);if(v==null)return'';
  if(typeof v.array==='function'){const a=v.array();if(!a.length)return'(tabel kosong)';const f=un(a[0]);
    if(f&&typeof f.get()==='object'&&f.get()!==null){const ks=Object.keys(f.get()),rows=a.map(r=>ks.map(k=>fmt(un(r).get()[k],abap)));const w=ks.map((k,i)=>Math.max(k.length,...rows.map(r=>r[i].length)));return[ks.map((k,i)=>k.toUpperCase().padEnd(w[i])).join('  '),...rows.map(r=>r.map((c,i)=>c.padEnd(w[i])).join('  '))].join('\n')}
    return a.map(x=>fmt(x,abap)).join('\n')}
  const g=v.get&&v.get();if(g&&typeof g==='object'&&!(g instanceof Date))return Object.keys(g).map(k=>k.toUpperCase()+': '+fmt(g[k],abap)).join('\n');
  try{return String(abap.templateFormatting(v)).trimEnd()}catch(e){return String(g)}}
async function dump(e,abap){
  let name=e&&e.constructor&&e.constructor.INTERNAL_NAME,text='',line=0;
  if(name){try{text=(await e.if_message$get_text({})).get()}catch(x){}line=e.EXTRA_CX&&e.EXTRA_CX.INTERNAL_LINE||0}
  else{name='RUNTIME_ERROR';text=String(e&&e.message||e)}
  if(!line){const n=self.__ABAP_MAP||[];for(const m of String(e&&e.stack||'').matchAll(/:(\d+):\d+\)?$/gm)){let k=+m[1]-1;if(k>0&&k<=(self.__ABAP_N||0)){while(k>0&&n[k]==null)k--;line=n[k]||0;break}}}
  return {name,text:/^OpenAbap/.test(text)?'':text,line:+line||0}}
if(typeof self!=='undefined'&&self.__ABAP_USER)(async()=>{try{postMessage(await runABAP(self.__ABAP_USER,self.__ABAP_CLS))}catch(e){postMessage({out:'',err:{name:'RUNTIME_ERROR',text:String(e&&e.message||e),line:0},tables:{},files:{}})}})();
