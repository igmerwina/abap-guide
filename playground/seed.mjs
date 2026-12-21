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

// Flight model. Data buatan sendiri, deterministik (PRNG dengan seed tetap) supaya test bisa menghitung harapan.
// Aturan konsistensi: SFLIGHT-SEATSOCC(_B/_F) = jumlah booking tidak batal per kelas, PAYMENTSUM = jumlah LOCCURAM tidak batal.
let st=20261221;const rnd=()=>{st=(st+0x6D2B79F5)|0;let t=Math.imul(st^st>>>15,1|st);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const pick=a=>a[Math.floor(rnd()*a.length)],q=s=>`'${String(s).replace(/'/g,"''")}'`;
const carr=[['AA','American Airlines','USD','https://www.aa.com'],['LH','Lufthansa','EUR','https://www.lufthansa.com'],['SQ','Singapore Airlines','SGD','https://www.singaporeair.com'],['GA','Garuda Indonesia','IDR','https://www.garuda-indonesia.com'],['JL','Japan Airlines','JPY','https://www.jal.co.jp'],['QF','Qantas','AUD','https://www.qantas.com']];
// carrid connid negara/kota/bandara asal, tujuan, menit, berangkat, tiba, jarak, satuan, tipe, hari tambahan, pesawat, harga ekonomi
const conn=[
['AA','0017','US','NEW YORK','JFK','US','SAN FRANCISCO','SFO',361,'110000','140100',2572,'MI','',0,'A321-200',420],
['AA','0064','US','SAN FRANCISCO','SFO','US','NEW YORK','JFK',321,'090000','172100',2572,'MI','',0,'A321-200',395],
['LH','0400','DE','FRANKFURT','FRA','US','NEW YORK','JFK',444,'101000','113400',6162,'KM','',0,'747-8',680],
['LH','0401','US','NEW YORK','JFK','DE','FRANKFURT','FRA',435,'183000','074500',6162,'KM','',1,'747-8',655],
['SQ','0951','SG','SINGAPORE','SIN','ID','JAKARTA','CGK',105,'090000','094500',880,'KM','',0,'A350-900',189],
['SQ','0952','ID','JAKARTA','CGK','SG','SINGAPORE','SIN',105,'110000','134500',880,'KM','',0,'A350-900',179],
['GA','0402','ID','JAKARTA','CGK','ID','DENPASAR','DPS',110,'070000','095000',983,'KM','',0,'737-800',1450000],
['GA','0403','ID','DENPASAR','DPS','ID','JAKARTA','CGK',110,'103000','112000',983,'KM','',0,'737-800',1380000],
['GA','0880','ID','JAKARTA','CGK','JP','TOKYO','NRT',435,'223000','081500',5780,'KM','',1,'A330-300',6900000],
['JL','0725','JP','TOKYO','NRT','ID','JAKARTA','CGK',455,'110000','163500',5780,'KM','',0,'787-9',98000]];
const plane={'A321-200':[40,8,0],'747-8':[60,12,4],'A350-900':[50,10,0],'737-800':[45,8,0],'A330-300':[55,10,0],'787-9':[50,10,2]};
const nama=['Budi Santoso','Sari Dewi','Rina Putri','Agus Salim','Dewi Lestari','Joko Susilo','Maya Sari','Hendra Gunawan','Lina Marlina','Fajar Nugroho','Putu Ayu','Made Wirawan','Siti Aminah','Rizky Pratama','Nadia Rahma','Yusuf Hakim','Anna Becker','Lukas Weber','Sophie Klein','Jonas Wagner','Emily Carter','James Miller','Olivia Brown','Daniel Smith','Kenji Tanaka','Yuki Sato','Haruto Suzuki','Aiko Yamada','Wei Ling Tan','Jun Hao Lim','Mei Chen','Arjun Nair','PT Sinar Logistik','PT Nusantara Data','Kantor Akuntan Wijaya','Bavaria Consulting GmbH','Pacific Trade Ltd','Tokyo Parts KK','Lion City Advisory','Bali Retreat Tours'];
const kota=[['JAKARTA','ID'],['BANDUNG','ID'],['SURABAYA','ID'],['DENPASAR','ID'],['FRANKFURT','DE'],['MUENCHEN','DE'],['NEW YORK','US'],['SAN FRANCISCO','US'],['TOKYO','JP'],['SINGAPORE','SG']];
const cust=nama.map((n,i)=>{const b=i>=32,[c,k]=i<16?pick(kota.slice(0,4)):i<20?pick(kota.slice(4,6)):i<24?pick(kota.slice(6,8)):i<28?['TOKYO','JP']:i<32?['SINGAPORE','SG']:pick(kota);
  return[String(i+1).padStart(8,'0'),n,b?'Perusahaan':pick(['Bapak','Ibu']),'Jl. Contoh No. '+(i+1),String(10000+i*137),c,k,'+00 000 '+String(1000+i),b?'B':'P',String(b?pick([10,15]):pick([0,0,5])).padStart(3,'0'),'E','pelanggan'+(i+1)+'@example.com']});
const tgl=(d,n)=>{const x=new Date(Date.UTC(+d.slice(0,4),+d.slice(4,6)-1,+d.slice(6,8)+n));return x.toISOString().slice(0,10).replace(/-/g,'')};
// IDR dan JPY tidak punya desimal. Seperti SAP asli, kolom CURR menyimpannya dibagi 100 (1.450.000 IDR tersimpan 14500.00).
const nol=c=>/^(IDR|JPY)$/.test(c),bulat=(v,c)=>nol(c)?Math.round(v)/100:Math.round(v*100)/100;
const fl=[],book=[],seq={};
conn.forEach((c,ci)=>{const cur=carr.find(x=>x[0]===c[0])[2];
  ['20260514','20261015','20270311'].forEach((d0,di)=>{const d=tgl(d0,ci),max=plane[c[15]],future=d>'20261221';
    let load=future?0.15+rnd()*0.35:0.6+rnd()*0.35;if(c[1]==='0402'&&di===2)load=0.96;if(c[1]==='0880'&&di===2)load=0.9;
    const occ=[0,0,0];let pay=0;
    [['Y',1],['C',3],['F',5]].forEach(([k,f],j)=>{const n=Math.round(max[j]*load),batal=Math.round(n*0.08);
      for(let b=0;b<n+batal;b++){const u=pick(cust),cx=b>=n,am=bulat(c[16]*f*(1-+u[9]/100),cur);seq[c[0]]=(seq[c[0]]||0)+1;
        if(!cx){occ[j]++;pay=Math.round((pay+am)*100)/100}
        book.push([c[0],c[1],d,String(seq[c[0]]).padStart(8,'0'),u[0],u[8],rnd()<0.05?'X':'',Math.round((5+rnd()*25)*10)/10,'KG',k,am,cur,am,cur,tgl(d,-(3+Math.floor(rnd()*120))),cx?'X':'','',u[8]==='B'?pick(nama.slice(0,32)):u[1]])}});
    fl.push([c[0],c[1],d,bulat(c[16],cur),cur,c[15],max[0],occ[0],pay,max[1],occ[1],max[2],occ[2]])})});
export const flight={carr,conn:conn.map(c=>c.slice(0,15)),fl,book,cust};
const ins=(t,rows)=>{for(let i=0;i<rows.length;i+=400)sql.push(`INSERT INTO "${t}" VALUES `+rows.slice(i,i+400).map(r=>'('+r.map(v=>typeof v==='number'?v:q(v)).join(',')+')').join(',')+';')};
ins('scarr',carr);ins('spfli',flight.conn);ins('sflight',fl);ins('sbook',book);ins('scustom',cust);
