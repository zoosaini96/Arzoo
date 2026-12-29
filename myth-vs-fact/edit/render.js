// usage: node render.js FRAMES.json OUTDIR [only,frames]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const F=JSON.parse(fs.readFileSync(process.argv[2])),o=process.argv[3];fs.mkdirSync(o,{recursive:true});
const ids=process.argv[4]?process.argv[4].split(',').map(Number):F.map((_,i)=>i);const b=await chromium.launch();
await Promise.all([0,1,2,3].map(async k=>{const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve(__dirname,'character.html'));await p.evaluate(()=>document.fonts.ready);
for(let i=k;i<ids.length;i+=4){await p.evaluate(f=>render(f),F[ids[i]]);await p.screenshot({path:`${o}/${String(ids[i]).padStart(5,'0')}.jpg`,type:'jpeg',quality:96})}}));
await b.close()})()
