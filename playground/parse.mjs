// Cek sintaks semua potongan contoh dengan parser abaplint
import {createRequire} from 'module';import fs from 'fs';const A=createRequire(import.meta.url)('@abaplint/core');
for(const [c,t,b,g] of JSON.parse(fs.readFileSync('pairs.json')))for(const [k,s] of [['bad',b],['good',g]]){
  const reg=new A.Registry(A.Config.getDefault(A.Version.v758));const f=new A.MemoryFile('zx.prog.abap','REPORT zx.\n'+s);reg.addFile(f);reg.parse();
  for(const st of reg.getFirstObject().getABAPFiles()[0].getStatements())if(st.get().constructor.name==='Unknown')console.log(c,'|',t,'|',k,'|',st.concatTokens().slice(0,140))}
