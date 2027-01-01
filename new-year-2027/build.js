// Renders the New Year 2027 post (4:5) and story (9:16). Run: node build.js
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const font = fs.readFileSync(path.join(__dirname, 'fonts/fraunces-latin-full-normal.woff2')).toString('base64');
const NAVY='#0b2545', DEEP='#071a33', AMBER='#ffb703', GREEN='#2ec48c', CORAL='#ff6b6b', CREAM='#fff4dc', BRASS='#ffe09a';
const TAG = ['May the right doors', 'open for you this year.'];

function art(H, o) {
  const cx = 540, { fy, k } = o;                 // fy: fanlight base line, k: door scale
  const R = 215*k, dh = 540*k, dw = 2*R, floor = fy + 22*k + dh;
  const pt = (r, a) => [(cx + r*Math.cos(a)).toFixed(1), (fy - r*Math.sin(a)).toFixed(1)];
  let s = '';
  for (let y = 0; y < floor; y += 54) s += `<rect y="${y}" width="1080" height="3" fill="${DEEP}" opacity=".55"/>`;
  s += `<circle cx="${cx}" cy="${fy}" r="${620*k}" fill="url(#glow)"/>`;
  // firework rays carry on from the fanlight's glazing bars
  const n = 24, cols = [AMBER, CREAM, CORAL, AMBER, GREEN, CREAM];
  for (let i = 0; i <= n; i++) {
    const a = Math.PI*i/n, long = i%2===0, r0 = R+(long?52:62)*k, r1 = R+(long?142:104)*k, c = cols[i%6];
    const [x0,y0]=pt(r0,a),[x1,y1]=pt(r1,a),[x2,y2]=pt(r1+24*k,a);
    s += `<path d="M${x0} ${y0}L${x1} ${y1}" stroke="${c}" stroke-width="${(long?8:5)*k}" stroke-linecap="round"/>`;
    s += `<circle cx="${x2}" cy="${y2}" r="${(long?8:5)*k}" fill="${c}"/>`;
  }
  // frame
  const f = 30*k;
  s += `<path d="M${cx-R-f} ${floor}V${fy}A${R+f} ${R+f} 0 0 1 ${cx+R+f} ${fy}V${floor}Z" fill="${CREAM}"/>`;
  // fanlight
  s += `<path d="M${cx-R} ${fy}A${R} ${R} 0 0 1 ${cx+R} ${fy}Z" fill="url(#lit)"/>`;
  for (let i = 1; i < 8; i++) { const [x0,y0]=pt(62*k,Math.PI*i/8),[x,y]=pt(R,Math.PI*i/8); s += `<path d="M${x0} ${y0}L${x} ${y}" stroke="${CREAM}" stroke-width="${9*k}"/>`; }
  s += `<path d="M${cx-66*k} ${fy}A${66*k} ${66*k} 0 0 1 ${cx+66*k} ${fy}Z" fill="${CREAM}"/>`;
  // door
  const dy = fy + 22*k;
  s += `<rect x="${cx-R}" y="${dy}" width="${dw}" height="${dh}" fill="${AMBER}"/>`;
  const m=34*k, g=24*k, pw=(dw-2*m-g)/2, ph=(dh-2*m-40*k)/2;
  [...'2027'].forEach((d,i) => {
    const x=cx-R+m+(i%2)*(pw+g), y=dy+m+(i>>1)*(ph+40*k);
    s += `<rect x="${x}" y="${y}" width="${pw}" height="${ph}" fill="#f0a500"/><path d="M${x} ${y+ph}V${y}H${x+pw}" fill="none" stroke="#c98500" stroke-width="${5*k}"/><path d="M${x} ${y+ph}H${x+pw}V${y}" fill="none" stroke="${BRASS}" stroke-width="${5*k}"/>`;
    s += `<text class="num" x="${x+pw/2}" y="${y+ph/2+84*k}" font-size="${238*k}" text-anchor="middle" fill="${NAVY}">${d}</text>`;
  });
  s += `<circle cx="${cx+R-17*k}" cy="${dy+dh/2}" r="${13*k}" fill="${NAVY}"/>`;
  // steps
  s += `<rect x="${cx-R-90*k}" y="${floor}" width="${dw+180*k}" height="${38*k}" fill="#e6d5b0"/>`;
  const gy = floor+38*k;
  s += `<rect y="${gy}" width="1080" height="${H-gy}" fill="${CREAM}"/>`;
  // lower steps (story only; the feed crop ends before them)
  for (let y = gy+160; y < H; y += 150) s += `<rect y="${y}" width="1080" height="38" fill="#e6d5b0"/>`;
  // planters
  for (const sgn of [-1,1]) {
    const x = cx+sgn*(R+168*k), b = gy;
    s += `<rect x="${x-6*k}" y="${b-250*k}" width="${12*k}" height="${160*k}" fill="#6b4a2b"/>
      <circle cx="${x}" cy="${b-185*k}" r="${62*k}" fill="#1f9a6d"/><circle cx="${x}" cy="${b-290*k}" r="${44*k}" fill="#1f9a6d"/>
      <path d="M${x-62*k} ${b-104*k}H${x+62*k}L${x+46*k} ${b}H${x-46*k}Z" fill="${CORAL}"/><rect x="${x-70*k}" y="${b-116*k}" width="${140*k}" height="${26*k}" fill="#ff8585"/>`;
    [[-30,-200],[22,-168],[30,-215],[-8,-150],[-14,-305],[18,-280]].forEach(([dx,dy2])=> s+=`<circle cx="${x+dx*k}" cy="${b+dy2*k}" r="${6*k}" fill="${BRASS}"/>`);
  }
  o.head.forEach((t,i)=> s += `<text class="head" x="540" y="${o.hy+i*o.hl}" font-size="${o.hs}" text-anchor="middle" fill="${CREAM}">${t}</text>`);
  (o.tag||TAG).forEach((t,i)=> s += `<text class="tag" x="540" y="${o.ty+i*o.tl}" font-size="${o.ts}" text-anchor="middle" fill="${NAVY}">${t}</text>`);
  return `<style>@font-face{font-family:Fr;src:url(data:font/woff2;base64,${font});font-weight:100 900}body{margin:0}svg{display:block}
  .head,.num{font-family:Fr;font-feature-settings:"lnum"}.head{font-weight:650;letter-spacing:-.02em;font-variation-settings:"opsz" 144,"SOFT" 50}
  .num{font-weight:850;font-variation-settings:"opsz" 144,"SOFT" 50}.tag{font-family:Inter;font-weight:700;letter-spacing:-.015em}</style>
  <svg xmlns="http://www.w3.org/2000/svg" width="1080" height="${H}" viewBox="0 0 1080 ${H}"><defs>
  <radialGradient id="glow"><stop offset="0" stop-color="${AMBER}" stop-opacity=".38"/><stop offset="1" stop-color="${AMBER}" stop-opacity="0"/></radialGradient>
  <radialGradient id="lit" cx=".5" cy="1" r="1"><stop offset="0" stop-color="#fff0b8"/><stop offset="1" stop-color="${AMBER}"/></radialGradient></defs>
  <rect width="1080" height="${H}" fill="${NAVY}"/>${s}</svg>`;
}
(async()=>{
  const b = await chromium.launch();
  for (const [name,H,o] of [
    ['post-1080x1350',1350,{fy:590,k:1,head:['Happy New Year'],hy:150,hs:138,hl:0,ty:1282,ts:46,tl:0,tag:[TAG.join(' ')]}],
    ['story-1080x1920',1920,{fy:850,k:1,head:['Happy New Year'],hy:390,hs:138,hl:0,ty:1545,ts:46,tl:0,tag:[TAG.join(' ')]}],
  ]) {
    const p = await b.newPage({viewport:{width:1080,height:H}});
    await p.setContent(art(H,o)); await p.evaluate(()=>document.fonts.ready);
    await p.screenshot({path:path.join(__dirname,`happy-new-year-2027-${name}.png`)});
  }
  await b.close();
})();
