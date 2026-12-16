import base64, pathlib, re
b64=lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
QR=f"data:image/svg+xml;base64,{b64('qr.svg')}"
LOGO=f"data:image/png;base64,{b64('logo.png')}"
LOGOW=f"data:image/png;base64,{b64('logo-white.png')}"
LOGOC=f"data:image/png;base64,{b64('logo-cream.png')}"
TEX=f"data:image/png;base64,{b64('cream-texture.png')}"
LOGON=f"data:image/png;base64,{b64('logo-navy.png')}"
LOGOP=f"data:image/png;base64,{b64('logo-plum.png')}"
PHOTO=f"data:image/png;base64,{b64('headshot-square.png')}"
PHOTOR=f"data:image/png;base64,{b64('headshot.png')}"
src=open('build.py').read()
PHONE=re.search(r'<svg viewBox="0 0 24 24"><path d="M6\.6.*?</svg>',src).group(0)
MAIL=re.search(r'<svg viewBox="0 0 24 24"><path d="M20 4H4.*?</svg>',src).group(0)
SVCS=re.search(r'<div class="svcs">.*?</div></div>(?=\n</div></div>)',src,re.S).group(0)

HEAD='''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Sacramento&display=swap" rel="stylesheet">
<style>
:root{--b:BLEED;--blue:#3F8BBF;--navy:#1E3448;--gray:#6D6E71;--soft:#EAF3F9;--sky:#8EC3E6}
*{margin:0;padding:0;box-sizing:border-box}
@page{size:calc(3.5in + 2*var(--b)) calc(2in + 2*var(--b));margin:0}
body{font-family:Montserrat,sans-serif;background:BODYBG;color:var(--navy)}
.card{width:calc(3.5in + 2*var(--b));height:calc(2in + 2*var(--b));position:relative;overflow:hidden;background:#fff;page-break-after:always;MOCK}
.in{position:absolute;inset:var(--b)}
.circ{position:absolute;border-radius:50%;overflow:hidden;background:var(--soft)}
.circ img{width:100%;height:100%;object-fit:cover;display:block}
.name{font-family:'Sacramento',cursive;font-weight:400;line-height:1}
.title{font-weight:600;letter-spacing:2pt;color:var(--blue)}
.row{display:flex;align-items:center;gap:.07in;font-weight:500}
.ic{width:.15in;height:.15in;border-radius:50%;display:grid;place-items:center;flex:none}
.ic svg{width:.08in;height:.08in}
.svcs{display:flex}
.s{width:.43in;display:flex;flex-direction:column;align-items:center;text-align:center;border-left:.6pt solid #cfd8e0}
.s:first-child{border-left:0}
.s svg{width:.16in;height:.16in}
.s span{margin-top:.03in;font-size:3.7pt;line-height:1.2;font-weight:700;letter-spacing:.2pt;min-height:.1in}
.qr{display:flex;flex-direction:column;align-items:center}
.qr img{display:block}
.qr span{font-size:3.2pt;font-weight:700;letter-spacing:.5pt;margin-top:.025in}
.bk .in{display:flex;flex-direction:column;align-items:center;justify-content:center}
.blogo{height:.9in}
.tag{margin-top:.12in;font-size:7pt;font-weight:700;letter-spacing:2.4pt;display:flex;align-items:center;gap:.08in}
.tag:before,.tag:after{content:"";width:.28in;height:1pt;background:var(--blue)}
.sub{font-size:5pt;letter-spacing:1.6pt;margin-top:.03in;font-weight:500}
STYLE
</style></head><body>'''
CONTACT=f'<div class="row"><span class="ic">{PHONE}</span>587-966-4725</div><div class="row"><span class="ic">{MAIL}</span>mortgageswithsaini@gmail.com</div>'
BACK='<div class="card bk">EXTRA<div class="in"><img class="blogo" src="BLOGO"><div class="tag">STRONGER TOGETHER</div><div class="sub">FOR YOUR FINANCIAL FUTURE</div></div></div>'

styles={
# Style 2: Navy Elegant
'navy':dict(css='''
.f{background:var(--navy)!important;color:#fff}
.f .glow{position:absolute;right:-.5in;top:-.6in;width:2.4in;height:2.4in;border-radius:50%;background:radial-gradient(circle,rgba(63,139,191,.35),rgba(63,139,191,0) 70%)}
.f .ring{position:absolute;right:calc(.26in + var(--b));top:calc(.17in + var(--b));width:1.16in;height:1.16in;border-radius:50%;border:1.5pt solid var(--blue)}
.f .circ{right:calc(.31in + var(--b));top:calc(.22in + var(--b));width:1.06in;height:1.06in}
.f .lg{position:absolute;left:.2in;top:.16in;height:.27in}
.f .name{position:absolute;left:.18in;top:.47in;font-size:23pt;color:#fff}
.f .title{position:absolute;left:.2in;top:.82in;font-size:5.8pt;color:var(--sky)}
.f .rule{position:absolute;left:.2in;top:.97in;width:.4in;height:1.2pt;background:var(--blue)}
.f .ct{position:absolute;left:.2in;top:1.07in;font-size:6.5pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--blue)}.f .ic svg{fill:#fff}
.f .svcs{position:absolute;left:.13in;bottom:.1in}
.f .s{border-color:rgba(255,255,255,.25)}.f .s svg{fill:var(--sky)}.f .s span{color:#dfe8ef}
.f .qr{position:absolute;right:.38in;bottom:.09in;background:#fff;border-radius:.04in;padding:.055in .055in .03in}
.f .qr img{width:.38in;height:.38in}.f .qr span{color:var(--navy);font-size:2.9pt}
.bk{background:var(--navy)!important;color:#fff}
.bk .sub{color:#c9d6e0}.bk .tag:before,.bk .tag:after{background:var(--sky)}
.bk .glow{position:absolute;left:50%;top:50%;width:2.6in;height:2.6in;transform:translate(-50%,-55%);border-radius:50%;background:radial-gradient(circle,rgba(63,139,191,.3),rgba(63,139,191,0) 70%)}
''',front=f'''<div class="card f"><div class="glow"></div><div class="ring"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGOW"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div>
<div class="ct">{CONTACT}</div>{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="glow"></div>',blogo='LOGOW'),
# Style 3: Soft Modern
'modern':dict(css='''
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:var(--soft)!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'white-blue':dict(css='''
:root{--blue:#3F8BBF;--navy:#1E3448;--soft:#EAF3F9}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}.f .title{color:var(--navy)}.f .rule{background:var(--navy)!important}.f .s svg{fill:var(--navy)!important}.bk .tag:before,.bk .tag:after{background:var(--navy)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:var(--navy)!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));background:#DCEDF8;border-radius:.07in}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'white-black-gold':dict(css='''
:root{--blue:#B08D4A;--navy:#141414;--soft:#F6F2E9}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}.f .title{color:var(--blue)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:#fff!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'white-burgundy':dict(css='''
:root{--blue:#8E2C48;--navy:#3B1220;--soft:#F8EEF1}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}.f .title{color:var(--blue)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:#fff!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'white-emerald':dict(css='''
:root{--blue:#1F7A5C;--navy:#12352A;--soft:#EAF4EF}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}.f .title{color:var(--blue)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:#fff!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'white-rose-gold':dict(css='''
:root{--blue:#B76E79;--navy:#2B2B2B;--soft:#F9F0F0}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}.f .title{color:var(--blue)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:#fff!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'white-royal-purple':dict(css='''
:root{--blue:#5B3A8C;--navy:#2A1B45;--soft:#F1ECF7}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #fff;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--navy)}.f .ic svg{fill:#fff}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:var(--soft);border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in}.f .s svg{fill:var(--blue)}.f .s span{color:var(--navy)}.f .title{color:var(--blue)}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:var(--navy)}
.bk{background:#fff!important}
.bk .sub{color:var(--gray)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGO"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGO'),
'modern-black':dict(css='''
.f{background:#0E0E0E!important;color:#fff}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #0E0E0E;box-shadow:0 0 0 1.2pt var(--blue)}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in;color:#bdbdbd}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{border:.8pt solid #777}.f .ic svg{fill:#fff}.f .ct{color:#eee}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:#1A1A1A;border-top:1.2pt solid var(--blue)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in;border-color:#3a3a3a}.f .s svg{fill:#fff}.f .s span{color:#bdbdbd}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:#bdbdbd}
.bk{background:#0E0E0E!important;color:#fff}
.bk .sub{color:#bdbdbd}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid var(--blue);border-radius:.06in;opacity:.7}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGOW"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGOW'),
'navy-modern':dict(css='''
.f .rule{background:#fff!important}.bk .tag:before,.bk .tag:after{background:#fff!important}.f .qr img{background:#fff}
.f{background:#1E3448!important;color:#fff}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #1E3448;box-shadow:0 0 0 1.2pt #fff}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in;color:#D3DCE5}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{border:.8pt solid #C9D4DE}.f .ic svg{fill:#fff}.f .ct{color:#eee}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:#172A3B;border-top:1.2pt solid rgba(255,255,255,.55)}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in;border-color:#3E5670}.f .s svg{fill:#fff}.f .s span{color:#D3DCE5}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:#D3DCE5}
.bk{background:#1E3448!important;color:#fff}
.bk .sub{color:#D3DCE5}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid #fff;border-radius:.06in;opacity:.5}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGOW"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGOW'),
'cream-modern':dict(css='''
.f .rule{background:#1E3448!important}.bk .tag:before,.bk .tag:after{background:#1E3448!important}.f .qr img{background:#fff}
.f{background:#F8EEDF!important;color:#1E3448}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #F8EEDF;box-shadow:0 0 0 1.2pt #1E3448}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in;color:#4A5A6B}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{border:.8pt solid #1E3448}.f .ic svg{fill:#1E3448}.f .ct{color:#1E3448}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:#EFDFC6;border-top:1.2pt solid #1E3448}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in;border-color:#CDB896}.f .s svg{fill:#1E3448}.f .s span{color:#1E3448}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:#1E3448}
.bk{background:#F8EEDF!important;color:#1E3448}
.bk .sub{color:#4A5A6B}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid #1E3448;border-radius:.06in;opacity:.6}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGON"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGON'),
'maroon-cream':dict(css='''
.f .rule{background:#6B3A45!important}.bk .tag:before,.bk .tag:after{background:#D9A877!important}.f .qr img{background:#fff}
.f{background:#F7E6CF!important;color:#6B3A45}
.f .circ{left:calc(.2in + var(--b));top:calc(.18in + var(--b));width:.95in;height:.95in;border:2.5pt solid #F7E6CF;box-shadow:0 0 0 1.2pt #6B3A45}
.f .tx{position:absolute;left:1.3in;top:.22in}
.f .name{font-size:23pt;margin-top:-.06in}
.f .title{font-size:5.6pt;margin-top:.06in;color:#8A5A62}
.f .rule{width:.4in;height:1.2pt;background:var(--blue);margin:.08in 0 .08in}
.f .ct{font-size:6.4pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{border:.8pt solid #6B3A45}.f .ic svg{fill:#6B3A45}.f .ct{color:#6B3A45}
.f .lg{position:absolute;right:.18in;top:.16in;height:.26in}
.f .band{position:absolute;left:0;right:0;bottom:0;height:calc(.6in + var(--b));background:#F0D9BC;border-top:1.2pt solid #6B3A45}
.f .svcs{position:absolute;left:.22in;bottom:.12in}
.f .s{width:.5in;border-color:#D9B994}.f .s svg{fill:#6B3A45}.f .s span{color:#6B3A45}
.f .qr{position:absolute;right:.2in;bottom:.07in}
.f .qr img{width:.38in;height:.38in;background:#fff;padding:.02in;box-sizing:content-box;border-radius:.03in}
.f .qr span{color:#6B3A45}
.bk{background:#6B3A45!important;color:#F7E6CF}
.bk .sub{color:#E9CFB4}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.8pt solid #F7E6CF;border-radius:.06in;opacity:.45}
''',front=f'''<div class="card f"><div class="band"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGOP"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGOC'),
'plum-cream':dict(css='''
:root{--plum:#6B3A45;--deep:#45222B;--cream:#F7E6CF;--terra:#C8784A;--tan:#D9A877}
.f{background:var(--cream)!important;color:var(--deep)}
.f .strip{position:absolute;left:0;top:0;bottom:0;width:calc(1.22in + var(--b));background:#F1D8BA;border-right:1.2pt solid var(--plum)}
.f .strip .tex{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.f .circ{left:calc(.155in + var(--b));top:calc(.14in + var(--b));width:.9in;height:.9in;border:2.5pt solid var(--cream);box-shadow:0 0 0 1.2pt var(--plum)}
.f .qr{position:absolute;left:.345in;top:1.18in;background:#fff;border:1pt solid var(--plum);border-radius:.04in;padding:.06in .06in .03in}
.f .qr img{width:.38in;height:.38in}.f .qr span{color:var(--plum);font-size:2.8pt}
.f .tx{position:absolute;left:1.42in;top:.2in}
.f .name{font-size:24pt;color:var(--plum)}
.f .title{font-size:5.4pt;margin-top:.04in;color:var(--terra);letter-spacing:2.2pt}
.f .rule{width:.36in;height:1.2pt;background:var(--plum);margin:.08in 0 .08in}
.f .ct{font-size:6.1pt;display:flex;flex-direction:column;gap:.045in}
.f .ic{background:var(--plum)}.f .ic svg{fill:var(--cream)}
.f .lg{position:absolute;right:.18in;top:.15in;height:.25in}
.f .svcs{position:absolute;left:1.36in;bottom:.13in}
.f .s{width:.43in;border-color:var(--tan)}.f .s svg{fill:var(--plum)}.f .s span{color:var(--deep)}
.bk{background:var(--plum)!important;color:var(--cream)}
.bk .sub{color:#E9CFB4}.bk .tag:before,.bk .tag:after{background:var(--tan)}
''',front=f'''<div class="card f"><div class="strip"><img class="tex" src="TEXIMG"></div><div class="circ"><img src="PHOTO"></div><div class="in">
<img class="lg" src="LOGOP"><div class="tx"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div><div class="ct">{CONTACT}</div></div>
{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='',blogo='LOGOC'),
'black':dict(css='''
.f{background:#0E0E0E!important;color:#fff}
.f .pp{position:absolute;top:0;bottom:0;right:0;width:calc(1.25in + var(--b));overflow:hidden;background:#222}
.f .pp img{position:absolute;height:125%;left:50%;top:-2%;transform:translateX(-47%);filter:saturate(.9)}
.f .vl{position:absolute;top:0;bottom:0;right:calc(1.25in + var(--b) + .06in);width:1pt;background:var(--blue)}
.f .lg{position:absolute;left:.2in;top:.15in;height:.25in}
.f .name{position:absolute;left:.18in;top:.5in;font-size:21pt;color:#fff}
.f .title{position:absolute;left:.2in;top:.84in;font-size:5.6pt;color:#bdbdbd;letter-spacing:2.4pt}
.f .rule{position:absolute;left:.2in;top:.98in;width:.4in;height:1pt;background:var(--blue)}
.f .ct{position:absolute;left:.2in;top:1.07in;font-size:6.4pt;display:flex;flex-direction:column;gap:.045in;color:#eee}
.f .ic{border:.8pt solid #777}.f .ic svg{fill:#fff}
.f .svcs{position:absolute;left:.12in;bottom:.1in}
.f .s{border-color:#3a3a3a;width:.42in}.f .s svg{fill:#fff}.f .s span{color:#bdbdbd}
.f .qr{position:absolute;left:1.56in;top:.13in;background:#fff;border-radius:.03in;padding:.06in .06in .03in}
.f .qr img{width:.38in;height:.38in}.f .qr span{color:#111;font-size:2.8pt}
.bk{background:#0E0E0E!important;color:#fff}
.bk .sub{color:#bdbdbd}.bk .tag:before,.bk .tag:after{background:var(--blue)}
.bk .frame{position:absolute;inset:calc(.12in + var(--b));border:.6pt solid #3a3a3a}
''',front=f'''<div class="card f"><div class="pp"><img src="PHOTOR"></div><div class="vl"></div><div class="in">
<img class="lg" src="LOGOW"><div class="name">Arju Saini</div><div class="title">MORTGAGE ASSOCIATE</div><div class="rule"></div>
<div class="ct">{CONTACT}</div>{SVCS}<div class="qr"><img src="QRSRC"><span>SCAN TO SAVE</span></div></div></div>''',
extra='<div class="frame"></div>',blogo='LOGOW'),
}
for k,s in styles.items():
    def make(bleed,bodybg,mock):
        h=HEAD.replace('STYLE',s['css'])+s['front']+BACK.replace('EXTRA',s['extra']).replace('BLOGO',s['blogo'])+'</body></html>'
        m={'LOGON':LOGON,'TEXIMG':TEX,'LOGOC':LOGOC,'LOGOP':LOGOP,'BLEED':bleed,'BODYBG':bodybg,'MOCK':mock,'PHOTOR':PHOTOR,'PHOTO':PHOTO,'LOGOW':LOGOW,'LOGO':LOGO,'QRSRC':QR}
        h=re.sub(r'\b(LOGON|TEXIMG|LOGOC|LOGOP|BLEED|BODYBG|MOCK|PHOTOR|PHOTO|LOGOW|LOGO|QRSRC)\b',lambda x:m[x.group(1)],h)
        return h
    d=pathlib.Path('styles',k);d.mkdir(parents=True,exist_ok=True)
    (d/'card-print.html').write_text(make('0.125in','#fff',''))
    (d/'card-preview.html').write_text(make('0in','#d9dde2;padding:.4in;display:flex;flex-direction:column;gap:.35in;width:max-content','border-radius:.12in;box-shadow:0 .08in .25in rgba(0,0,0,.25)'))
