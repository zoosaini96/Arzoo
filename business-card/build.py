import base64, pathlib
b64=lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
logo=f"data:image/png;base64,{b64('logo.png')}"
photo=f"data:image/png;base64,{b64('headshot.png')}"
tpl=r'''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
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
.f .in{padding:.2in .22in}
.name{font-size:18.5pt;font-weight:700;letter-spacing:-.2pt;line-height:1}
.title{font-size:6.3pt;font-weight:600;letter-spacing:2.2pt;color:var(--blue);margin-top:.07in}
.rule{width:.42in;height:1.4pt;background:var(--blue);margin:.11in 0 .12in}
.row{display:flex;align-items:center;gap:.08in;font-size:6.8pt;font-weight:500;margin-bottom:.06in}
.ic{width:.15in;height:.15in;border-radius:50%;background:var(--navy);display:grid;place-items:center;flex:none}
.ic svg{width:.08in;height:.08in;fill:#fff}
.svc{margin-top:.1in;font-size:4.6pt;font-weight:600;letter-spacing:.7pt;color:var(--gray)}
.svc b{color:var(--blue);margin:0 .03in}
.flogo{position:absolute;left:.22in;bottom:.2in;height:.4in}
/* BACK */
.bk .in{display:flex;flex-direction:column;align-items:center;justify-content:center}
.blogo{height:.78in;margin-top:-.18in}
.tag{margin-top:.12in;font-size:7pt;font-weight:700;letter-spacing:2.4pt;display:flex;align-items:center;gap:.08in}
.tag:before,.tag:after{content:"";width:.28in;height:1pt;background:var(--blue)}
.sub{font-size:5pt;letter-spacing:1.6pt;color:var(--gray);margin-top:.03in;font-weight:500}
.band{position:absolute;left:0;right:0;bottom:0;height:calc(.24in + var(--b));background:var(--navy);color:#fff;font-size:6.4pt;font-weight:500;letter-spacing:.6pt;display:flex;align-items:flex-start;justify-content:center;gap:.16in;padding-top:.07in}
.band i{color:var(--blue);font-style:normal}
.top{position:absolute;left:0;right:0;top:0;height:calc(.05in + var(--b));background:var(--blue)}
</style></head><body>
<div class="card f"><div class="photo"><img src="PHOTO"></div><div class="edge"></div><div class="in">
 <div class="name">Arju Saini</div>
 <div class="title">MORTGAGE ASSOCIATE</div>
 <div class="rule"></div>
 <div class="row"><span class="ic"><svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg></span>587-966-4725</div>
 <div class="row"><span class="ic"><svg viewBox="0 0 24 24"><path d="M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zm0 4-8 5-8-5V6l8 5 8-5z"/></svg></span>mortgageswithsaini@gmail.com</div>
 <img class="flogo" src="LOGO">
</div></div>
<div class="card bk"><div class="top"></div><div class="in">
 <img class="blogo" src="LOGO">
 <div class="tag">STRONGER TOGETHER</div>
 <div class="sub">FOR YOUR FINANCIAL FUTURE</div>
 <div class="svc">PURCHASE<b>·</b>REFINANCE<b>·</b>HOME EQUITY<b>·</b>INVESTMENT PROPERTIES</div>
</div><div class="band"><span><i>T</i>&nbsp; 587-966-4725</span><span><i>E</i>&nbsp; mortgageswithsaini@gmail.com</span></div></div>
</body></html>'''
def make(bleed,bodybg,mock):
    return tpl.replace('BLEED',bleed).replace('BODYBG',bodybg).replace('MOCK',mock).replace('PHOTO',photo).replace('LOGO',logo)
pathlib.Path('card-print.html').write_text(make('0.125in','#fff',''))
pathlib.Path('card-preview.html').write_text(make('0in','#d9dde2;padding:.4in;display:flex;flex-direction:column;gap:.35in;width:max-content','border-radius:.12in;box-shadow:0 .08in .25in rgba(0,0,0,.25)'))
