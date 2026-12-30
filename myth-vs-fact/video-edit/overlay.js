// usage: node overlay.js WORK/m [comma separated times]  -> ov/NNNNN.png (transparent)
// VERSION=2 renders only the frames that differ, into ov2/
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const w=process.argv[2],D=JSON.parse(fs.readFileSync(w+'/timeline.json')),V=+process.env.VERSION||1,o=w+(V==2?'/ov2':'/ov');D.version=V;fs.mkdirSync(o,{recursive:true});
const sv=http.createServer((q,s)=>{const f=q.url=='/'?__dirname+'/overlay.html':q.url.endsWith('.ttf')?path.join(__dirname,q.url):path.join(w,q.url);fs.readFile(f,(e,b)=>{s.writeHead(e?404:200,{'Content-Type':f.endsWith('html')?'text/html':'image/jpeg','Cache-Control':'max-age=999'});s.end(b)})}).listen(0);
const ids=process.argv[3]?process.argv[3].split(',').map(x=>Math.round(x*30)):[...Array(Math.round(D.T*30)).keys()].filter(f=>V==1||D.Q.some(q=>q.i>=2&&f/30>=q.h0-.01&&f/30<q.a0));let k=0;const b=await chromium.launch();
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${sv.address().port}/`);await p.evaluate(async d=>{D=d;await document.fonts.load('60px Abril')},D);
while(k<ids.length){const f=ids[k++];await p.evaluate(t=>draw(t),f/30);await p.screenshot({path:`${o}/${String(f).padStart(5,'0')}.png`,omitBackground:true})}}));await b.close();sv.close()})()
