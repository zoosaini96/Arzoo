import base64, pathlib
b64=lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
qr=f"data:image/svg+xml;base64,{b64('qr.svg')}"
logo=f"data:image/png;base64,{b64('logo.png')}"
photo=f"data:image/png;base64,{b64('headshot.png')}"
tpl=r'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Sacramento&display=swap" rel="stylesheet">
<style>
:root{--b:BLEED;--blue:#3F8BBF;--navy:#1E3448;--gray:#6D6E71;--soft:#EAF3F9}
*{margin:0;padding:0;box-sizing:border-box}
@page{size:calc(3.5in + 2*var(--b)) calc(2in + 2*var(--b));margin:0}
body{font-family:Montserrat,sans-serif;background:BODYBG;color:var(--navy)}
.card{width:calc(3.5in + 2*var(--b));height:calc(2in + 2*var(--b));position:relative;overflow:hidden;background:#fff;page-break-after:always;MOCK}
.in{position:absolute;inset:var(--b)}
/* FRONT */
.photo{position:absolute;top:0;bottom:0;right:0;width:calc(1.32in + var(--b));background:var(--soft);clip-path:polygon(18% 0,100% 0,100% 100%,0 100%)}
.photo img{position:absolute;height:125%;left:50%;top:-2%;transform:translateX(-47%)}
.edge{position:absolute;top:0;bottom:0;right:calc(1.32in + var(--b) - .05in);width:.25in;background:var(--blue);clip-path:polygon(72% 0,100% 0,28% 100%,0 100%)}
.f .in{padding:.12in .22in}
.name{font-family:'Sacramento',cursive;font-size:22pt;font-weight:400;line-height:1;margin-top:-.02in}
.title{font-size:6.3pt;font-weight:600;letter-spacing:2.2pt;color:var(--blue);margin-top:.03in}
.rule{width:.42in;height:1.4pt;background:var(--blue);margin:.08in 0 .09in}
.row{display:flex;align-items:center;gap:.08in;font-size:6.8pt;font-weight:500;margin-bottom:.045in}
.ic{width:.15in;height:.15in;border-radius:50%;background:var(--navy);display:grid;place-items:center;flex:none}
.ic svg{width:.08in;height:.08in;fill:#fff}
.svc{margin-top:.1in;font-size:4.6pt;font-weight:600;letter-spacing:.7pt;color:var(--gray)}
.svc b{color:var(--blue);margin:0 .03in}
.svcs{position:absolute;left:.15in;bottom:.11in;display:flex}
.s{width:.43in;display:flex;flex-direction:column;align-items:center;text-align:center;border-left:.6pt solid #cfd8e0}
.s:first-child{border-left:0}
.s svg{width:.17in;height:.17in;fill:var(--navy)}
.s span{margin-top:.03in;font-size:3.7pt;line-height:1.2;font-weight:700;letter-spacing:.2pt;color:var(--gray);min-height:.1in}
.flogo{position:absolute;left:.22in;bottom:.2in;height:.4in}
/* BACK */
.bk .in{display:flex;align-items:center;justify-content:center;gap:.32in}
.bmain{display:flex;flex-direction:column;align-items:center}
.qr{display:flex;flex-direction:column;align-items:center}
.fqr{position:absolute;right:calc(.1in + var(--b));bottom:calc(.1in + var(--b));background:#fff;border-radius:.05in;padding:.04in .04in .025in;display:flex;flex-direction:column;align-items:center;box-shadow:0 .01in .04in rgba(0,0,0,.25)}
.lqr{position:absolute;left:1.6in;top:.12in;display:flex;flex-direction:column;align-items:center}
.lqr img{width:.44in;height:.44in;display:block}
.lqr span{font-size:3.2pt;font-weight:700;letter-spacing:.5pt;color:var(--navy);margin-top:.025in}
.tlogo{height:.27in;display:block;margin-bottom:.07in}
.flg{position:absolute;right:calc(.1in + var(--b));top:calc(.1in + var(--b));background:rgba(255,255,255,.92);border-radius:.05in;padding:.035in .04in;box-shadow:0 .01in .04in rgba(0,0,0,.2)}
.flg img{height:.3in;display:block}
.fqr img{width:.5in;height:.5in;display:block}
.fqr span{font-size:3.2pt;font-weight:700;letter-spacing:.5pt;color:var(--navy);margin-top:.02in}
.qr img{width:.8in;height:.8in;padding:.04in;border:1pt solid var(--blue);border-radius:.05in;box-sizing:content-box}
.qr span{font-size:4.3pt;font-weight:600;letter-spacing:1pt;color:var(--gray);margin-top:.05in}
.blogo{height:.9in}
.tag{margin-top:.12in;font-size:7pt;font-weight:700;letter-spacing:2.4pt;display:flex;align-items:center;gap:.08in}
.tag:before,.tag:after{content:"";width:.28in;height:1pt;background:var(--blue)}
.sub{font-size:5pt;letter-spacing:1.6pt;color:var(--gray);margin-top:.03in;font-weight:500}
.band{position:absolute;left:0;right:0;bottom:0;height:calc(.24in + var(--b));background:var(--navy);color:#fff;font-size:6.4pt;font-weight:500;letter-spacing:.6pt;display:flex;align-items:flex-start;justify-content:center;gap:.16in;padding-top:.07in}
.band i{color:var(--blue);font-style:normal}
.bot{position:absolute;left:0;right:0;bottom:0;height:calc(.05in + var(--b));background:var(--blue)}
.top{position:absolute;left:0;right:0;top:0;height:calc(.05in + var(--b));background:var(--blue)}
</style></head><body>
<div class="card f"><div class="photo"><img src="PHOTO"></div><div class="edge"></div><div class="in">
 <img class="tlogo" src="LOGO">
 <div class="lqr"><img src="QRSRC"><span>SCAN TO SAVE</span></div>
 <div class="name">Arju Saini</div>
 <div class="title">MORTGAGE ASSOCIATE</div>
 <div class="rule"></div>
 <div class="row"><span class="ic"><svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg></span>587-966-4725</div>
 <div class="row"><span class="ic"><svg viewBox="0 0 24 24"><path d="M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 4-8 5-8-5V6l8 5 8-5z"/></svg></span>mortgageswithsaini@gmail.com</div>
 <div class="svcs"><div class="s"><svg viewBox="0 0 24 24"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg><span>PURCHASE</span></div><div class="s"><svg viewBox="0 0 24 24"><path d="M12 4V1L8 5l4 4V6c3.31 0 6 2.69 6 6 0 1.01-.25 1.97-.7 2.8l1.46 1.46A7.93 7.93 0 0 0 20 12c0-4.42-3.58-8-8-8zm0 14c-3.31 0-6-2.69-6-6 0-1.01.25-1.97.7-2.8L5.24 7.74A7.93 7.93 0 0 0 4 12c0 4.42 3.58 8 8 8v3l4-4-4-4v3z"/></svg><span>REFINANCE</span></div><div class="s"><svg viewBox="0 0 24 24"><path d="M16 6l2.29 2.29-4.88 4.88-4-4L2 16.59 3.41 18l6-6 4 4 6.3-6.29L22 12V6z"/></svg><span>HOME<br>EQUITY</span></div><div class="s"><svg viewBox="0 0 24 24"><path d="M17 11V3H7v4H3v14h8v-4h2v4h8V11h-4zM7 19H5v-2h2v2zm0-4H5v-2h2v2zm0-4H5V9h2v2zm4 4H9v-2h2v2zm0-4H9V9h2v2zm0-4H9V5h2v2zm4 8h-2v-2h2v2zm0-4h-2V9h2v2zm0-4h-2V5h2v2zm4 12h-2v-2h2v2zm0-4h-2v-2h2v2z"/></svg><span>INVESTMENT<br>PROPERTIES</span></div></div>
</div></div>
<div class="card bk"><div class="top"></div><div class="bot"></div><div class="in">
 <div class="bmain"><img class="blogo" src="LOGO">
 <div class="tag">STRONGER TOGETHER</div>
 <div class="sub">FOR YOUR FINANCIAL FUTURE</div></div>
</div></div>
</body></html>'''
def make(bleed,bodybg,mock):
    import re;m={'BLEED':bleed,'BODYBG':bodybg,'MOCK':mock,'PHOTO':photo,'LOGO':logo,'QRSRC':qr}
    return re.sub(r'\b(BLEED|BODYBG|MOCK|PHOTO|LOGO|QRSRC)\b',lambda x:m[x.group(1)],tpl)
pathlib.Path('card-print.html').write_text(make('0.125in','#fff',''))
pathlib.Path('card-preview.html').write_text(make('0in','#d9dde2;padding:.4in;display:flex;flex-direction:column;gap:.35in;width:max-content','border-radius:.12in;box-shadow:0 .08in .25in rgba(0,0,0,.25)'))
