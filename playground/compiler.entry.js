import {Transpiler} from '@abaplint/transpiler';
import {Registry,MemoryFile,PrettyPrinter} from '@abaplint/core';
import lib from './lib.json';
import {Select} from '@abaplint/core/build/src/abap/5_syntax/expressions/select';
import * as X from '@abaplint/core/build/src/abap/2_statements/expressions';
import {IntegerType,PackedType,StringType,CharacterType} from '@abaplint/core/build/src/abap/types/basic';
import {InlineDeclarations} from '@abaplint/transpiler/build/src/inline';
// Tambalan 1: tebak tipe hasil COUNT, SUM, MIN, MAX, AVG, CASE, dan hitungan untuk @DATA( )
const ff=Select.findFunctionColumn,it=Select.inferFunctionType;
Select.findFunctionColumn=function(f,req=true){const r=ff.call(this,f,req);if(r||(req&&!f.as))return r;
  if(f.expression.get() instanceof X.SQLAggregation)return f.expression;
  const t=f.code.toUpperCase();
  if(/^(COUNT|SUM|MIN|MAX|AVG)\s*\(/.test(t)||/^CASE\b/.test(t)||/ [-+*] /.test(t))return f.expression;return undefined};
Select.inferFunctionType=function(n,look){const r=it.call(this,n,look);if(r)return r;
  let t=n.concatTokens().toUpperCase().replace(/ AS \w+$/,'');
  if(/^COUNT\s*\(/.test(t))return IntegerType.get();
  let m=/^(SUM|MIN|MAX|AVG)\s*\(\s*(?:DISTINCT )?([\w~]+)\s*(?:AS .*)?\)/.exec(t);
  if(m){const c=look(m[2]);if(m[1]==='MIN'||m[1]==='MAX')return c;return c instanceof PackedType?new PackedType(16,m[1]==='AVG'?6:c.getDecimals()):m[1]==='SUM'&&c?c:new PackedType(16,6)}
  if(/^CASE\b/.test(t)){m=/THEN\s+(\S+)/.exec(t);return m&&!/^['`]/.test(m[1])?(look(m[1])||(/^\d+$/.test(m[1])?IntegerType.get():StringType.get())):new CharacterType(40)}
  if(/ [-+*] /.test(t))return new PackedType(16,2);
  return undefined};
// Tambalan 2: DATA inline di SELECT FOR ALL ENTRIES pada level program
const pl=InlineDeclarations.isProgramLevelScope;
InlineDeclarations.isProgramLevelScope=s=>{while(s&&String(s.getIdentifier().stype)==='open_sql')s=s.getParent();return pl(s)};
export async function compile(src){
  const cls=/^\s*CLASS\s+(z\w+)\s+DEFINITION[^.]*\bPUBLIC\b/im.exec(src.replace(/^\s*["*].*$/gm,''));
  const isProg=/^\s*(REPORT|PROGRAM)\b/im.test(src);
  const name=cls&&!isProg?cls[1].toLowerCase():'zprog';
  const file=cls&&!isProg?name+'.clas.abap':'zprog.prog.abap';
  let off=0;if(file==='zprog.prog.abap'&&!isProg){src='REPORT zprog.\n'+src;off=1}
  try{
    const o=await new Transpiler({addCommonJS:false,addFilenames:true}).runRaw([...lib,{filename:file,contents:src}]);
    const main=o.objects.find(x=>x.filename.startsWith(name+'.'));
    const map=[];for(const m of main.chunk.mappings||[])if(map[m.generated.line]===undefined)map[m.generated.line]=m.original.line-off;
    const raw=main.chunk.raw,sup=new Set([...raw.matchAll(/class \w+ extends (\w+)/g)].map(m=>m[1]).filter(x=>!new RegExp('class '+x+'\\b').test(raw)));
    const pre=[...sup].map(x=>`const ${x}=abap.Classes[${JSON.stringify(x.toUpperCase())}];`).join('');
    return {ok:true,js:raw,pre,map,cls:file.endsWith('.clas.abap')?name.toUpperCase():'',off};
  }catch(e){
    const seen=new Set(),issues=[];
    for(const l of String(e.message||e).split('\n')){const m=/^(\w+), (.*), (\S+?):(\d+)$/.exec(l);
      const i=m?{line:+m[4]-off,text:m[2],rule:m[1],file:m[3]}:{line:0,text:l,rule:''};
      const k=i.line+i.text;if(!seen.has(k)){seen.add(k);issues.push(i)}}
    return {ok:false,issues:issues.sort((a,b)=>a.line-b.line)};
  }
}
// Pretty print: kata kunci jadi huruf besar dan indentasi mengikuti struktur blok
export function rapikan(src){
  try{
    const reg=new Registry().addFile(new MemoryFile('zprog.prog.abap',src)).parse(),file=reg.getFirstObject().getABAPFiles()[0];
    const lama=src.split('\n'),baru=new PrettyPrinter(file,reg.getConfig()).run().split('\n');
    const masuk=l=>/^ */.exec(l)[0].length,akhir=new Map();let asing=0;
    for(const st of file.getStatements()){const a=st.getFirstToken().getRow()-1,z=st.getLastToken().getRow()-1;akhir.set(a,Math.max(z,akhir.get(a)||a));if(st.get().constructor.name==='Unknown')asing++}
    // Baris lanjutan ikut bergeser bersama baris pertama statement-nya
    for(const [a,z] of akhir)for(let i=a+1;i<=z;i++){if(!baru[i].trim()||baru[i][0]==='*')continue;baru[i]=' '.repeat(masuk(baru[a])+Math.max(2,masuk(lama[i])-masuk(lama[a])))+baru[i].trimStart()}
    return {ok:true,teks:baru.map(l=>l.trimEnd()).join('\n'),asing};
  }catch(e){return {ok:false,teks:src,asing:0}}
}
if(typeof self!=='undefined'&&typeof postMessage==='function')self.onmessage=async e=>postMessage({id:e.data.id,...(e.data.rapi?rapikan(e.data.src):await compile(e.data.src))});
