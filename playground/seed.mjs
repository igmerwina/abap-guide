// Data contoh untuk playground
const h=[['1','Budi Santoso','A',12000000,'20260110','JKT1'],['2','Sari Dewi','A',5000000,'20260315','JKT1'],['3','Tono Wijaya','C',3000000,'20250601','BDG1'],['4','Rina Putri','A',24000000,'20260505','BDG1'],['5','Agus Salim','P',8000000,'20261201','SBY1'],['6','Dewi Lestari','A',9000000,'20260720','SBY1'],['7','Joko Susilo','C',6000000,'20251011','JKT1'],['8','Maya Sari','P',15000000,'20261210','BDG1']];
const n=(x,l)=>String(x).padStart(l,'0');
export const sql=h.map(r=>`INSERT INTO "zloan_hdr" VALUES ('${n(r[0],10)}','${r[1]}','${r[2]}',${r[3]},'IDR','${r[4]}','${r[5]}');`);
for(const r of h){if(r[2]==='P')continue;const k=r[2]==='C'?3:6,y=+r[4].slice(0,4),m=+r[4].slice(4,6);
  for(let i=1;i<=k;i++){const mm=(m+i-1)%12+1,yy=y+Math.floor((m+i-1)/12),due=`${yy}${n(mm,2)}${r[4].slice(6)}`;
    const paid=r[2]==='C'||i<=({1:4,2:6,4:2,6:1}[r[0]]);
    sql.push(`INSERT INTO "zloan_itm" VALUES ('${n(r[0],10)}','${n(i,3)}','${due}',${r[3]/k},${r[3]/100},'${paid?'X':''}');`)}}
export const files={'/interface/in/jurnal.csv':`ext_id;tgl;akun;cost_center;nilai;teks
TX001;20261219;113100;;10000000;Piutang
TX001;20261219;111200;;-9900000;Bank
TX001;20261219;410500;;-100000;Admin
TX002;20261219;620100;CC100;500000;Beban sewa
TX002;20261219;111200;;-500000;Bank
TX003;20261219;111200;;750000;Salah total
TX003;20261219;113100;;-700000;Piutang
TX004;20261219;111200;;12x00;Nilai rusak
TX004;20261219;113100;;-1200;Piutang
`,'/interface/in/mutasi_bank.csv':`tgl;ref;nilai
20261218;PAY-0000000001;2120000
20261218;PAY-0000000004;4240000
20261219;PAY-0000000099;150000
`};
