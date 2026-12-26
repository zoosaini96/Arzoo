"""Mortgage default insurance explainer: every graphic is timed in clip-local seconds,
so segments render in parallel and can be joined in any order.
usage: build.py WORKSPACE render SEGMENT | still SEGMENT t [t...] | list"""
import subprocess, sys, os, functools
import numpy as np, cv2
cv2.setNumThreads(1)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = sys.argv[1]; SRC, BR, OUT = f"{S}/src", f"{S}/dl/broll", f"{S}/out"
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
NAVY=(12,54,134); AMBER=(255,196,0); GREEN=(16,190,118); WHITE=(255,255,255); CORAL=(246,72,78); GREY=(150,162,180); PALE=(232,236,242)
F = functools.lru_cache(None)(lambda w, s: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s))
NAME, ROLE, PHONE = "Arju Saini", "Mortgage Advisor", "587-966-4725"

# clip: file, native size, face centre x and top of head (in 1080x1920 space)
CLIPS = {"c1": ("c1.mp4", 720, 552, 405), "c2": ("c2.mov", 1080, 500, 390), "c3": ("c3.mov", 1080, 555, 442), "c4": ("c4.mp4", 720, 565, 455)}
# segment: clip, local in, local out, flags
SEG = {"c1a_hook": ("c1", 0.0, 5.0, "hook"), "c1a": ("c1", 0.0, 5.0, ""), "c1b": ("c1", 5.0, 17.3, ""), "c1c": ("c1", 17.3, 32.9, ""),
       "c2": ("c2", 0.3, 5.0, ""), "c3": ("c3", 0.4, 2.1, ""), "c4": ("c4", 0.4, 16.7, ""), "end": ("c4", 16.7, 22.2, "")}

CAPS = {
 "c1": [(0,2.05,"*Mortgage default insurance*"),(2.05,2.75,"protects the *lender*"),(2.75,4.7,"against potential *financial losses*,"),
        (4.94,6.42,"mainly in cases where a borrower"),(6.42,7.95,"*misses* their mortgage payments"),(7.95,10.5,"or is *unable to repay* their mortgage."),
        (10.95,12.9,"This insurance protects the *lender*,"),(12.9,15.05,"but the *borrower* is responsible"),(15.05,16.75,"for *paying the insurance premium.*"),
        (17.6,20.5,"So when you make a *5% or 10%* down payment,"),(20.7,22.5,"you *generally* have to pay"),(22.5,24.5,"*mortgage default insurance.*"),
        (24.75,26.2,"But on the other hand,"),(26.2,28.75,"when you make a *20% down payment*,"),(28.9,30.75,"you *don't need* to pay any"),(30.75,32.9,"*mortgage default insurance.*")],
 "c2": [(0.42,1.15,"Hi everyone! 👋"),(1.15,2.75,"In today's video, we'll talk about"),(2.75,4.95,"*mortgage default insurance.*")],
 "c3": [(0.5,2.1,"But here's something *interesting...*")],
 "c4": [(0.42,1.65,"On *insured mortgages*,"),(1.65,4.1,"lenders often offer a *lower interest rate*"),(4.1,6.3,"compared to *uninsured mortgages*."),
        (6.75,8.9,"So remember: a *bigger down payment*"),(8.9,11.3,"doesn't always mean a *lower interest rate*."),
        (11.55,14.0,"Always compare your *overall mortgage cost*"),(14.0,15.6,"before making *any decision*."),(15.8,16.7,"*Thank you!*")]}
CHAP = {"c1": [(0,17.3,"WHAT IS IT?"),(17.3,99,"DO YOU NEED IT?")], "c2": [(0,99,"TODAY'S TOPIC")], "c3": [(0,99,"DID YOU KNOW?")], "c4": [(0,6.6,"DID YOU KNOW?"),(6.6,99,"MY ADVICE")]}
# zoom keyframes (time, zoom): eased moves between them
ZOOM = {"c1": [(0,1.16),(4.6,1.22),(4.94,1.34),(10.6,1.38),(10.95,1.16),(17.2,1.22),(17.5,1.34),(24.5,1.38),(24.8,1.16),(32.9,1.26)],
        "c2": [(0.3,1.18),(5.0,1.28)], "c3": [(0.4,1.22),(2.1,1.42)],
        "c4": [(0.4,1.16),(6.4,1.22),(6.75,1.36),(11.3,1.40),(11.6,1.18),(16.7,1.3)]}
# full-screen B-roll: file, source start, local in/out, crop centre
BROLL = {"c2": [("24945",0.5,2.75,5.0,0.8)], "c1": [("17051",2.2,14.1,16.9,0.66)], "c4": [("24945",5.0,12.2,15.6,0.25)]}

def clamp(x): return min(max(x,0),1)
def eo(x): return 1-(1-clamp(x))**3
def eio(x): x=clamp(x); return x*x*(3-2*x)
def back(x): x=clamp(x); return 1+2.70158*(x-1)**3+1.70158*(x-1)**2
def fade(t,a,b,i=.3,o=.22): return min(eo((t-a)/i), eio((b-t)/o))

def shadowed(im, blur=18, off=10, alpha=110):
    p=blur*3; sh=Image.new("RGBA",(im.width+2*p,im.height+2*p),(0,0,0,0))
    blk=Image.new("RGBA",im.size,(0,0,0,255)); blk.putalpha(im.getchannel("A").point(lambda v:v*alpha//255))
    sh.paste(blk,(p,p+off),blk); sh=sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im,(p,p)); return sh
def paste(L, im, cx, cy, s=1., a=1., rot=0):
    if s<=.01 or a<=.01: return
    if abs(s-1)>.002: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BICUBIC)
    if rot: im=im.rotate(rot,Image.BICUBIC,expand=True)
    if a<1: im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*a)))
    x,y=int(cx-im.width/2),int(cy-im.height/2)
    sx,sy=max(0,-x),max(0,-y)
    im=im.crop((sx,sy,min(im.width,W-x),min(im.height,H-y)))
    L.alpha_composite(im,(x+sx,y+sy))
def rr(d,box,r,**k): d.rounded_rectangle(box,r,**k)
def new(w,h): im=Image.new("RGBA",(w,h),(0,0,0,0)); return im,ImageDraw.Draw(im)
def line(d,pts,col,w):
    d.line(pts,fill=col,width=w,joint="curve")
    for x,y in (pts[0],pts[-1]): d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=col)
def tick(d,cx,cy,r,bg=GREEN):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=bg); line(d,[(cx-r*.42,cy+r*.04),(cx-r*.1,cy+r*.36),(cx+r*.45,cy-r*.32)],WHITE,max(4,int(r/4.5)))
def cross(d,cx,cy,r,bg=CORAL):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=bg); k=r*.36
    line(d,[(cx-k,cy-k),(cx+k,cy+k)],WHITE,max(4,int(r/4.5))); line(d,[(cx-k,cy+k),(cx+k,cy-k)],WHITE,max(4,int(r/4.5)))
def house(d,cx,cy,s,col,door=NAVY):
    d.polygon([(cx,cy-s),(cx-s,cy-s*.05),(cx+s,cy-s*.05)],fill=col); d.rectangle([cx-s*.7,cy-s*.1,cx+s*.7,cy+s*.8],fill=col); d.rectangle([cx-s*.18,cy+s*.3,cx+s*.18,cy+s*.8],fill=door)
def bank(d,cx,cy,s,col):
    d.polygon([(cx,cy-s),(cx-s,cy-s*.4),(cx+s,cy-s*.4)],fill=col)
    for k in (-.65,0,.65): d.rectangle([cx+k*s-s*.13,cy-s*.28,cx+k*s+s*.13,cy+s*.5],fill=col)
    d.rectangle([cx-s,cy+s*.6,cx+s,cy+s*.85],fill=col)
def person(d,cx,cy,s,col):
    d.ellipse([cx-s*.42,cy-s,cx+s*.42,cy-s*.16],fill=col); d.pieslice([cx-s*.85,cy,cx+s*.85,cy+s*1.7],180,360,fill=col)
def shield(d,cx,cy,s,col):
    d.polygon([(cx,cy-s),(cx+s*.82,cy-s*.68),(cx+s*.78,cy+s*.1),(cx+s*.45,cy+s*.65),(cx,cy+s),(cx-s*.45,cy+s*.65),(cx-s*.78,cy+s*.1),(cx-s*.82,cy-s*.68)],fill=col)
def phone(d,cx,cy,s,col):
    line(d,[(cx-s*.62,cy-s*.55),(cx-s*.5,cy+.05*s),(cx-s*.02,cy+.52*s),(cx+s*.58,cy+s*.62)],col,int(s*.3))
    for x,y in ((-.55,-.55),(.55,.58)): d.ellipse([cx+x*s-s*.28,cy+y*s-s*.28,cx+x*s+s*.28,cy+y*s+s*.28],fill=col)

@functools.lru_cache(None)
def caption(text):
    text=text.replace(" 👋",""); f=F("ExtraBold",64); parts=[]; hl=False
    for tok in text.replace("*"," * ").split():
        if tok=="*": hl=not hl; continue
        if parts and all(c in ".,?!:" for c in tok): parts[-1]=(parts[-1][0]+tok,parts[-1][1]); continue
        parts.append((tok,hl))
    tw=lambda ps:f.getlength(" ".join(p[0] for p in ps))
    lines=[parts]
    if tw(parts)>900:  # balanced two-line wrap
        k=min(range(1,len(parts)),key=lambda k:max(tw(parts[:k]),tw(parts[k:]))); lines=[parts[:k],parts[k:]]
    im,d=new(W,82*len(lines)+40)
    for i,ln in enumerate(lines):
        x=(W-tw(ln))/2
        for w,h in ln: d.text((x,18+i*82),w,font=f,fill=AMBER if h else WHITE,stroke_width=7,stroke_fill=(8,14,26)); x+=f.getlength(w+" ")
    return shadowed(im,10,4,130)

def panel(title,ph,pw=920):
    im,d=new(pw,ph); rr(d,[0,0,pw-1,ph-1],40,fill=WHITE+(245,)); rr(d,[0,0,pw-1,100],40,fill=NAVY); d.rectangle([0,60,pw-1,100],fill=NAVY)
    d.text((pw/2,51),title,font=F("ExtraBold",44),fill=WHITE,anchor="mm"); return im,d
def pop(im,x,y,p,fn,r):
    s=back(p)
    if p>0: fn(ImageDraw.Draw(im),x,y,max(2,r*s))
def pilltext(im,cx,cy,txt,col,p,size=46):
    if p<=0: return
    f=F("Black",size); w=int(f.getlength(txt))+70; c,d=new(w,int(size*1.8)); rr(d,[0,0,w-1,c.height-1],c.height//2,fill=col)
    d.text((w/2,c.height/2),txt,font=f,fill=WHITE,anchor="mm"); paste_on(im,c,cx,cy,back(p))
def paste_on(im,c,cx,cy,s):
    c=c.resize((max(1,int(c.width*s)),max(1,int(c.height*s))),Image.BICUBIC); im.alpha_composite(c,(max(0,int(cx-c.width/2)),max(0,int(cy-c.height/2))))

def title_card(kicker,l1,l2):
    im,d=new(960,360); rr(d,[0,0,959,359],44,fill=NAVY+(248,)); d.text((480,62),kicker,font=F("Bold",38),fill=(200,212,230),anchor="mm")
    d.text((480,148),l1,font=F("Black",82),fill=WHITE,anchor="mm"); rr(d,[50,212,910,322],22,fill=AMBER); d.text((480,268),l2,font=F("Black",66),fill=NAVY,anchor="mm"); return im
def protect(t):   # shield covers the lender from losses
    im,d=new(920,400); rr(d,[0,0,919,399],40,fill=WHITE+(245,)); s=back((t-2.35)/.4)
    if s>.05: shield(d,235,195,150*s,GREEN); bank(d,235,185,74*s,WHITE)
    d.text((440,120),"PROTECTS",font=F("Bold",42),fill=GREY,anchor="lm"); d.text((440,190),"THE LENDER",font=F("Black",68),fill=NAVY,anchor="lm")
    p=eo((t-3.0)/.4)
    if p>0:
        lab,ld=new(440,80); rr(ld,[0,0,439,79],40,fill=CORAL); ld.text((220,40),"from financial loss",font=F("Bold",40),fill=WHITE,anchor="mm"); paste_on(im,lab,660,290,back(p))
    return im
def rows(title,items,t,icon):
    im,d=panel(title,130+104*len(items)+14)
    for i,(txt,ti) in enumerate(items):
        y=168+i*104; on=t>=ti
        if not on: d.ellipse([56,y-32,120,y+32],outline=(205,211,222),width=5)
        d.text((156,y),txt,font=F("Bold",48),fill=NAVY if on else (196,203,215),anchor="lm")
        pop(im,88,y,(t-ti)/.3,icon,36)
    return im
def who(t):
    im,d=new(960,440)
    for i,(ti,q,a,ic,col) in enumerate(((12.2,"WHO'S PROTECTED?","LENDER",bank,GREEN),(13.46,"WHO PAYS?","BORROWER",person,CORAL))):
        x=i*490; on=t>=ti; rr(d,[x,0,x+469,439],40,fill=WHITE+(245,)); rr(d,[x,0,x+469,90],40,fill=NAVY); d.rectangle([x,50,x+469,90],fill=NAVY)
        d.text((x+235,46),q,font=F("ExtraBold",38),fill=WHITE,anchor="mm"); s=.8+.2*back((t-ti)/.35) if on else .8
        ic(d,x+235,205,72*s,col if on else (205,211,222)); d.text((x+235,340),a if on else "?",font=F("Black",60),fill=NAVY if on else (196,203,215),anchor="mm")
        if on and i==1: d.text((x+235,398),"pays the premium",font=F("SemiBold",32),fill=(90,104,128),anchor="mm")
        if on and i==0: d.text((x+235,398),"covered from losses",font=F("SemiBold",32),fill=(90,104,128),anchor="mm")
    return im
def meter(t):     # down payment meter with 20% threshold
    im,d=panel("YOUR DOWN PAYMENT",470)
    if t<24.6: v=5*eo((t-18.1)/.45)+5*eo((t-19.0)/.45)
    else: v=10+10*eo((t-26.4)/.8)
    ok=v>=19.9; col=GREEN if ok else (AMBER if v>0 else GREY)
    d.text((60,182),f"{v:.0f}%",font=F("Black",120),fill=NAVY,anchor="lm"); house(d,800,188,70,col)
    x0,x1=60,860; X=lambda q:x0+(x1-x0)*q/25; rr(d,[x0,270,x1,316],23,fill=PALE)
    if v>1.5: rr(d,[x0,270,X(v),316],23,fill=col)
    d.line([(X(20),252),(X(20),334)],fill=NAVY,width=6); d.text((X(20)-14,238),"20%",font=F("ExtraBold",32),fill=NAVY,anchor="rm")
    if 22.0<=t<26.4: pilltext(im,460,400,"INSURANCE: GENERALLY REQUIRED",CORAL,(t-22.0)/.35 if t<25 else 1-(t-26.1)/.3,40)
    if t>=29.0: pilltext(im,460,400,"INSURANCE: NOT REQUIRED",GREEN,(t-29.0)/.35,44)
    return im
def rates(t):
    im,d=panel("INTEREST RATE",440)
    for i,(lab,fr,col,ti,tag) in enumerate((("Insured mortgage",.55,GREEN,.9,"often lower"),("Uninsured mortgage",.88,CORAL,4.5,"often higher"))):
        y=128+i*132; p=eo((t-ti)/.7); d.text((60,y+22),lab,font=F("Bold",44),fill=NAVY,anchor="lm"); rr(d,[60,y+56,860,y+100],22,fill=PALE)
        if p>.08: rr(d,[60,y+56,60+800*fr*p,y+100],22,fill=col)
        tt=2.4 if i==0 else ti+.4
        if t>=tt: d.text((860,y+22),tag,font=F("ExtraBold",40),fill=col,anchor="rm")
    d.text((460,408),"Illustration only. Actual rates vary.",font=F("Medium",28),fill=(110,122,142),anchor="mm"); return im
def noteq(t):
    im,d=new(940,400); s=[back((t-a)/.35) for a in (7.6,9.3,9.9)]
    for i,(x,a,b,col) in enumerate(((0,"BIGGER","down payment",GREEN),(520,"LOWER","interest rate",AMBER))):
        if s[i*2]>.05:
            c,cd=new(420,330); rr(cd,[0,0,419,329],40,fill=WHITE+(247,)); up=i==0; m=210; y=85
            cd.polygon([(m,y-50),(m-52,y+8),(m+52,y+8)] if up else [(m,y+50),(m-52,y-8),(m+52,y-8)],fill=col); cd.rectangle([m-20,y,m+20,y+48] if up else [m-20,y-48,m+20,y],fill=col)
            cd.text((210,200),a,font=F("Black",66),fill=NAVY,anchor="mm"); cd.text((210,268),b,font=F("Bold",42),fill=(80,94,118),anchor="mm"); paste_on(im,c,x+210,170,s[i*2])
    if s[1]>.05:
        c,cd=new(170,170); cd.ellipse([4,4,166,166],fill=CORAL,outline=WHITE,width=8); 
        for yy in (68,102): line(cd,[(50,yy),(120,yy)],WHITE,13)
        line(cd,[(108,44),(62,126)],WHITE,13); paste_on(im,c,470,170,s[1])
    pilltext(im,470,352,"NOT ALWAYS!",CORAL,(t-9.5)/.35,46); return im
def lower_third(t,a):
    im,d=new(760,190); w=int(760*eo((t-a)/.45))
    if w>60: rr(d,[0,0,w-1,189],30,fill=NAVY+(248,)); d.rectangle([0,30,14,160],fill=AMBER)
    if t>a+.2:
        c,cd=new(760,190); cd.text((52,72),NAME,font=F("Black",72),fill=WHITE,anchor="lm"); cd.text((54,142),ROLE,font=F("SemiBold",44),fill=AMBER,anchor="lm")
        c.putalpha(c.getchannel("A").point(lambda v:int(v*eo((t-a-.2)/.3)))); im.alpha_composite(c)
    return im
def didyou():
    im,d=new(760,240); rr(d,[0,20,759,219],100,fill=AMBER); d.ellipse([30,30,210,210],fill=NAVY)
    d.ellipse([82,62,158,138],fill=AMBER); d.rectangle([104,130,136,150],fill=AMBER); rr(d,[100,156,140,166],5,fill=WHITE); rr(d,[106,172,134,182],5,fill=WHITE)
    d.text((236,120),"DID YOU KNOW?",font=F("Black",58),fill=NAVY,anchor="lm"); return im
@functools.lru_cache(None)
def pill(text,dot=True,fs=32):
    f=F("ExtraBold",fs); w=int(f.getlength(text)); im,d=new(w+(74 if dot else 52),62); rr(d,[0,0,im.width-1,61],31,fill=NAVY+(225,))
    if dot: d.ellipse([24,23,40,39],fill=AMBER)
    d.text((54 if dot else 26,31),text,font=f,fill=WHITE,anchor="lm"); return im

# element list: clip -> (in, out, centre y, builder, dynamic?)
C1T=title_card("EXPLAINED IN 60 SECONDS","MORTGAGE","DEFAULT INSURANCE?"); C2T=title_card("TODAY'S TOPIC","MORTGAGE","DEFAULT INSURANCE"); DYK=didyou()
def elements(clip,flags):
    if clip=="c1":
        return ([(0.0,2.2,1140,lambda t:C1T)] if flags=="hook" else [])+[(2.25,4.85,1150,protect),
          (11.0,16.95,1150,who),(17.7,32.9,1140,meter)]
    if clip=="c2": return [(0.55,2.7,1170,lambda t:lower_third(t,.55)),(2.8,5.0,1060,lambda t:C2T)]
    if clip=="c3": return [(0.6,2.1,1150,lambda t:DYK)]
    return [(0.6,6.5,1150,rates),(7.55,11.4,1150,noteq),(11.7,15.65,1140,lambda t:rows("COMPARE THE OVERALL COST",[("Interest rate",12.56),("Insurance premium",13.08),("Down payment",13.52)],t,tick))]

def reader(path,ss,n,w,h,vf):
    p=subprocess.Popen(["ffmpeg","-v","error","-threads","2","-ss",f"{ss:.4f}","-i",path,"-vf",vf,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    last=None
    for _ in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3: last=np.frombuffer(b,np.uint8).reshape(h,w,3)
        yield last
    p.stdout.close(); p.wait()
def zoom(clip,t):
    k=ZOOM[clip]
    for (a,x),(b,y) in zip(k,k[1:]):
        if a<=t<=b: q=(t-a)/(b-a); return x+(y-x)*(eio(q) if b-a<.5 else q)
    return k[-1][1]

YY,XX=np.mgrid[0:H//4,0:W//4].astype(np.float32)*4
def beauty(L):
    """White soft-box light, highlight bloom and a gentle skin glow (lighting only, features untouched)."""
    a=np.asarray(L.convert("RGB"))
    sm=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA)
    y,cr,cb=[c.astype(np.float32) for c in cv2.split(cv2.cvtColor(sm,cv2.COLOR_RGB2YCrCb))]
    m=np.clip((cr-139)/8,0,1)*np.clip((178-cr)/8,0,1)*np.clip((124-cb)/8,0,1)*np.clip((y-70)/30,0,1)
    m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3))),(0,0),3)
    M=cv2.resize(m,(W,H))[...,None]
    f=a.astype(np.float32)/255
    soft=cv2.resize(cv2.bilateralFilter(cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA),7,26,7),(W,H)).astype(np.float32)/255
    f=f*(1-.45*M)+soft*.45*M                                  # soften texture on skin
    # light is applied as a luminance gain, so blacks stay black and skin keeps its own hue
    hi=np.clip((y/255-.50)/.30,0,1)*m; hi=cv2.resize(cv2.GaussianBlur(hi,(0,0),1.5),(W,H))
    key=cv2.resize(.42*np.exp(-(((XX-540)/560)**2+((YY-560)/640)**2))+.12,(W,H))
    Y=np.clip(f@np.array([.299,.587,.114],np.float32),1e-3,1)
    sh=np.clip(Y/.22,0,1); sh=sh*sh*(3-2*sh)                  # protect hair and dark detail
    g=1+(key+.10*M[...,0]+.42*hi)*sh; Y2=1-(1-Y)**g
    f=f*(Y2/Y)[...,None]; Y2=Y2[...,None]
    f=Y2+(f-Y2)*(1+.10*M)                                     # keep skin warm under white light
    bl=cv2.GaussianBlur(np.clip(sm.astype(np.float32)/255-.78,0,1),(0,0),8); f=f+(1-np.clip(f,0,1))*.25*cv2.resize(bl,(W,H))*sh[...,None]
    return Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8)).convert("RGBA")
FULL={"c1":(4.86,10.86)}   # full-screen graphic, presenter hidden
@functools.lru_cache(None)
def fullbg():
    q=np.clip(YY/H*.8+XX/W*.2,0,1)[...,None]; c=np.array([64,150,255],np.float32)*(1-q)+np.array([14,74,190],np.float32)*q
    g=np.exp(-(((XX-540)/560)**2+((YY-430)/560)**2))[...,None]*.6; c=c*(1-g)+255*g
    return Image.fromarray(cv2.resize(c.clip(0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC)).convert("RGBA")
def calendar(d,cx,cy,s,col):
    rr(d,[cx-s,cy-s*.8,cx+s,cy+s],int(s*.2),fill=col); rr(d,[cx-s*.84,cy-s*.3,cx+s*.84,cy+s*.84],int(s*.1),fill=WHITE)
    for x in (-.5,.5): rr(d,[cx+x*s-s*.1,cy-s*1.05,cx+x*s+s*.1,cy-s*.55],int(s*.1),fill=col)
    for i in range(3):
        for j in range(2): d.rectangle([cx+(i-1)*s*.5-s*.13,cy+j*s*.5-s*.12,cx+(i-1)*s*.5+s*.13,cy+j*s*.5+s*.14],fill=(190,204,228))
def fullscreen(t):
    L=fullbg().copy(); o,od=new(W,H)
    for k in range(12):
        an=k*np.pi/6+t*.1; od.polygon([(540,430),(540+1700*np.cos(an),430+1700*np.sin(an)),(540+1700*np.cos(an+.2),430+1700*np.sin(an+.2))],fill=(255,255,255,26))
    L.alpha_composite(o)
    c,cd=new(320,320); cd.ellipse([0,0,319,319],fill=AMBER,outline=WHITE,width=14); person(cd,160,168,92,NAVY); paste(L,shadowed(c,22,12,90),540,430,.5+.5*back((t-4.95)/.45),1)
    im,dd=new(W,130); dd.text((540,65),"WHEN A BORROWER...",font=F("Black",82),fill=WHITE,stroke_width=5,stroke_fill=NAVY,anchor="mm"); q=eo((t-5.15)/.35); paste(L,im,540,680+40*(1-q),1,q)
    for ti,y,ic,big,small in ((6.35,895,calendar,"MISSES","mortgage payments"),(8.3,1185,house,"CAN'T REPAY","the mortgage")):
        if t<ti: continue
        c,cd=new(940,250); rr(cd,[0,0,939,249],44,fill=WHITE); ic(cd,150,128,78,NAVY,*((WHITE,) if ic is house else ()))
        cd.text((290,92),big,font=F("Black",88),fill=CORAL,anchor="lm"); cd.text((293,180),small,font=F("Bold",54),fill=NAVY,anchor="lm")
        pop(c,225,195,(t-ti-.25)/.3,cross,40)
        e=back((t-ti)/.45); paste(L,shadowed(c,22,12,100),540+700*(1-e)*(1 if ic is house else -1),y,1,eo((t-ti)/.2))
    return L
def endbg():
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); q=np.clip((yy/H*.8+xx/W*.2),0,1)[...,None]
    c=np.array([255,214,64],np.float32)*(1-q)+np.array([255,170,0],np.float32)*q
    glow=np.exp(-(((xx-540)/620)**2+((yy-620)/620)**2))[...,None]*.75; c=c*(1-glow)+255*glow
    return Image.fromarray(np.dstack([c,np.full((H,W,1),255)]).clip(0,255).astype(np.uint8))
def endcard(t,bg):   # t from 0
    L=bg.copy(); o=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(o)
    for k in range(12):   # slow light rays behind the house
        an=k*np.pi/6+t*.12; od.polygon([(540,520),(540+1500*np.cos(an),520+1500*np.sin(an)),(540+1500*np.cos(an+.22),520+1500*np.sin(an+.22))],fill=(255,255,255,60))
    L.alpha_composite(o)
    c,cd=new(400,400); cd.ellipse([0,0,399,399],fill=NAVY,outline=WHITE,width=16); house(cd,200,200,112,AMBER)
    paste(L,shadowed(c,24,12,90),540,520,.6+.4*back(t/.5),eo(t/.3))
    def tx(y,s,f,c,a):
        im,dd=new(W,int(f.size*1.6)); dd.text((540,im.height/2),s,font=f,fill=c,anchor="mm"); p=(t-a)/.4; paste(L,im,540,y+40*(1-eo(p)),1,eo(p))
    tx(840,NAME.upper(),F("Black",124),NAVY,.35); tx(955,ROLE,F("ExtraBold",64),NAVY,.5); tx(1090,"CONTACT ME",F("Black",50),(196,24,40),.65)
    if t>.75:
        c,cd=new(900,184); rr(cd,[0,0,899,183],92,fill=NAVY,outline=WHITE,width=8); cd.ellipse([22,22,162,162],fill=GREEN); phone(cd,92,92,44,WHITE); cd.text((520,93),PHONE,font=F("Black",88),fill=WHITE,anchor="mm")
        paste(L,shadowed(c,22,12,110),540,1220,back((t-.75)/.45)*(1+.018*np.sin(max(0,t-1.5)*5)),1)
    tx(1390,"Questions about your mortgage? Call me today.",F("Bold",40),NAVY,1.1); return L

def frames(seg,only=None):
    clip,a,b,flags=SEG[seg]; n=round((b-a)*FPS); f,nw,fx,ht=CLIPS[clip]; nh=nw*16//9
    if seg=="end":
        bg=endbg()
        for i in range(n):
            if only is None or i in only: yield i,endcard(i/FPS,bg)
        return
    src=reader(f"{SRC}/{f}",a,n,nw,nh,GRADE); els=elements(clip,flags); br={}; cache={}
    for i in range(n):
        t=a+i/FPS; arr=next(src); bro=None
        for spec in BROLL.get(clip,[]):
            if spec[2]<=t<spec[3]:
                if spec not in br:
                    fn=f"{BR}/{spec[0]}.mp4"; br[spec]=reader(fn,spec[1]+max(0,a-spec[2]),round((spec[3]-max(a,spec[2]))*FPS)+2,608,1080,f"fps=30,scale=1920:1080:flags=lanczos,crop=608:1080:{int(spec[4]*1920-304)}:0,eq=saturation=1.2:contrast=1.05:gamma=1.42")
                bro=(spec,next(br[spec]))
        if only is not None and i not in only: continue
        z=zoom(clip,t); k=nw/W; x0=min(max(fx-540/z,0),W-W/z); y0=min(max(ht-290/z,0),H-H/z)
        L=Image.fromarray(arr).resize((W,H),Image.BICUBIC,box=(x0*k,y0*k,(x0+W/z)*k,(y0+H/z)*k)); L=beauty(L)
        if bro:
            sp,fr=bro; q=(t-sp[2])/(sp[3]-sp[2]); zz=1.0+.08*q; w2,h2=608/zz,1080/zz
            B=Image.fromarray(fr).resize((W,H),Image.BICUBIC,box=((608-w2)/2,(1080-h2)/2,(608+w2)/2,(1080+h2)/2)).convert("RGBA"); B.alpha_composite(Image.new("RGBA",(W,H),NAVY+(12,)))
            out=1 if sp[3]>=b-.01 else eio((sp[3]-t)/.2); L=Image.blend(L,B,min(eo((t-sp[2])/.25),out))
        L.alpha_composite(GRAD)
        if clip in FULL and FULL[clip][0]<=t<FULL[clip][1]:
            u,v=FULL[clip]; L=Image.blend(L,fullscreen(t),min(eo((t-u)/.12),eio((v-t)/.22)))
        for e0,e1,cy,fn in els:
            if e0<=t<e1:
                hard=e1>=b-.01 and seg!="c4"; al=eo((t-e0)/.3) if hard else fade(t,e0,e1)
                if e0==0: al=1
                im=fn(t); sh=shadowed(im,20,12,120); p=1 if e0==0 else (t-e0)/.4
                paste(L,sh,540,cy+70*(1-eo(p)),.9+.1*back(p),al)
        for c0,c1,txt in CAPS[clip]:
            if c0<=t<c1: p=(t-c0)/.14; paste(L,caption(txt),540,1500,.9+.1*eo(p),1 if c0==0 else eo(p*1.4))
        for c0,c1,txt in CHAP[clip]:
            if c0<=t<c1: im=pill(txt); paste(L,im,44+im.width/2,150)
        im=pill(f"{NAME}  |  {ROLE}",False,30); paste(L,im,W-44-im.width/2,150)
        yield i,L
GRADE="fps=30,hqdn3d=1.5:1.5:4:4,colorbalance=rm=-.01:bm=.03:rh=-.025:bh=.055,eq=contrast=1.08:saturation=1.22:brightness=.025:gamma=1.32,unsharp=5:5:.7"
g=np.zeros((H,W,4),np.uint8); g[...,:3]=(6,14,30); y=np.arange(H); g[...,3]=(np.clip((y-1300)/620,0,1)*35)[:,None]; GRAD=Image.fromarray(g)

if __name__=="__main__":
    mode=sys.argv[2]; 
    if mode=="render":
        seg=sys.argv[3]
        enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-threads","2","-crf","18","-preset","fast","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-video_track_timescale","15360",f"{OUT}/{seg}.mp4"],stdin=subprocess.PIPE)
        for i,L in frames(seg): enc.stdin.write(L.convert("RGB").tobytes())
        enc.stdin.close(); sys.exit(enc.wait())
    if mode=="still":
        seg=sys.argv[3]; a=0 if seg=="end" else SEG[seg][1]
        for i,L in frames(seg,{round((float(x)-a)*FPS) for x in sys.argv[4:]}): L.convert("RGB").resize((540,960),Image.LANCZOS).save(f"{OUT}/still_{seg}_{i:04d}.png")
