import {cases,harness,solution,samples} from './cases.mjs';import {sql} from './seed.mjs';
const db={};for(const q of sql){const m=/INSERT INTO "(\w+)" VALUES (.*);$/s.exec(q);db[m[1]]=(db[m[1]]||0)+m[2].split('),(').length}import fs from 'fs';
fs.writeFileSync('cases.json',JSON.stringify({cases:cases.map(c=>({id:c.id,lv:c.lv,ch:c.ch,t:c.t,story:c.story,hint:c.hint,rule:c.rule||[],code:c.code,sol:solution(c),test:harness(c)})),samples,db}));console.log(cases.length)
