import {cases,harness,solution,samples} from './cases.mjs';import fs from 'fs';
fs.writeFileSync('cases.json',JSON.stringify({cases:cases.map(c=>({id:c.id,lv:c.lv,ch:c.ch,t:c.t,story:c.story,hint:c.hint,rule:c.rule||[],code:c.code,sol:solution(c),test:harness(c)})),samples}));console.log(cases.length)
