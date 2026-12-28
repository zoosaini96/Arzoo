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
NAVY=(11,37,69); YEL=(255,203,56); WHITE=(255,255,255); PALE=(236,228,219); CREAM=(252,248,242); SUB=(74,94,124)
F = functools.lru_cache(None)(lambda w, s: ImageFont.truetype(f"{S}/dl/fonts/DMSerifDisplay-Regular.ttf" if w=="Serif" else f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s))
NAME, ROLE, PHONE = "Arju Saini", "Mortgage Advisor", "587-966-4725"

# clip: file, native size, face centre x and top of head (in 1080x1920 space)
CLIPS = {"c1": ("c1.mp4", 720, 552, 405), "c2": ("c2.mov", 1080, 500, 390), "c3": ("c3.mov", 1080, 555, 442), "c4": ("c4.mp4", 720, 565, 455)}
# segment: clip, local in, local out, flags
SEG = {"c1a_hook": ("c1", 0.0, 5.0, "hook"), "c1a": ("c1", 0.0, 5.0, ""), "c1b": ("c1", 5.0, 17.0, ""), "c1c": ("c1", 17.3, 32.9, ""),
       "c2": ("c2", 0.3, 5.0, ""), "c3": ("c3", 0.4, 2.1, ""), "c4": ("c4", 0.4, 6.4, ""),
       "c5": (None, 0.1, 3.8, ""), "c6": (None, 0.3, 8.5, ""), "end": (None, 0.0, 6.0, "")}

CAPS = {
 "c1": [(0,2.05,"*Mortgage default insurance*"),(2.05,2.75,"protects the *lender*"),(2.75,4.7,"against potential *financial losses*,"),
        (4.94,6.42,"mainly in cases where a borrower"),(6.42,7.95,"*misses* their mortgage payments"),(7.95,10.5,"or is *unable to repay* their mortgage."),
        (10.95,12.9,"This insurance protects the *lender*,"),(12.9,15.05,"but the *borrower* is responsible"),(15.05,16.75,"for *paying the insurance premium.*"),
        (17.6,20.5,"So when you make a *5% or 10%* down payment,"),(20.7,22.5,"you *generally* have to pay"),(22.5,24.75,"*mortgage default insurance.*"),
        (24.75,26.2,"But on the other hand,"),(26.2,28.75,"when you make a *20% down payment*,"),(28.9,30.75,"you *don't need* to pay any"),(30.75,32.9,"*mortgage default insurance.*")],
 "c2": [(0.42,1.15,"Hi everyone! 👋"),(1.15,2.75,"In today's video, we'll talk about"),(2.75,4.95,"*mortgage default insurance.*")],
 "c3": [(0.5,2.1,"But here's something *interesting...*")],
 "c4": [(0.42,1.65,"On *insured mortgages*,"),(1.65,4.1,"lenders often offer a *lower interest rate*"),(4.1,6.5,"compared to *uninsured mortgages*."),
        (6.75,8.9,"So remember: a *bigger down payment*"),(8.9,11.3,"doesn't always mean a *lower interest rate*."),
        (11.55,14.0,"Always compare your *overall mortgage cost*"),(14.0,15.6,"before making *any decision*."),(15.8,16.7,"*Thank you!*")]}
CHAP = {"c1": [(0,17.3,"WHAT IS IT?"),(17.3,99,"DO YOU NEED IT?")], "c2": [(0,99,"TODAY'S TOPIC")], "c3": [(0,99,"DID YOU KNOW?")], "c4": [(0,6.6,"DID YOU KNOW?"),(6.6,99,"MY ADVICE")]}
# zoom keyframes (time, zoom): eased moves between them
ZOOM = {"c1": [(0,1.16),(4.6,1.22),(4.94,1.34),(10.6,1.38),(10.95,1.16),(17.2,1.22),(17.5,1.34),(24.299,1.38),(24.3,1.16),(32.9,1.26)],
        "c2": [(0.3,1.18),(5.0,1.28)], "c3": [(0.4,1.22),(2.1,1.42)],
        "c4": [(0.4,1.16),(6.4,1.22),(6.75,1.36),(11.3,1.40),(11.6,1.18),(16.7,1.3)]}
# full-screen B-roll: file, source start, local in/out, crop centre
BROLL = {"c2": [("24945",0.5,2.75,5.0,0.8)]}

def clamp(x): return min(max(x,0),1)
def eo(x): return 1-(1-clamp(x))**3
def eio(x): x=clamp(x); return x*x*(3-2*x)
def back(x): return eo(x)   # calm ease, no bounce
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
def house(d,cx,cy,s,col,door=CREAM):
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
    text=text.replace(" 👋",""); f=F("SemiBold",56); parts=[]; hl=False
    for tok in text.replace("*"," * ").split():
        if tok=="*": hl=not hl; continue
        if parts and all(c in ".,?!:" for c in tok): parts[-1]=(parts[-1][0]+tok,parts[-1][1]); continue
        parts.append((tok,hl))
    tw=lambda ps:f.getlength(" ".join(p[0] for p in ps))
    lines=[parts]
    if tw(parts)>820:  # balanced two-line wrap
        k=min(range(1,len(parts)),key=lambda k:max(tw(parts[:k]),tw(parts[k:]))); lines=[parts[:k],parts[k:]]
    bw=int(max(tw(l) for l in lines))+88; im,d=new(bw,76*len(lines)+44); rr(d,[0,0,bw-1,im.height-1],30,fill=CREAM+(238,))
    for i,ln in enumerate(lines):
        x=(bw-tw(ln))/2
        for k,(w,h) in enumerate(ln):
            if h: d.rectangle([x-3,62+i*76,x+f.getlength(w+" " if k+1<len(ln) and ln[k+1][1] else w)+3,86+i*76],fill=YEL)
            d.text((x,60+i*76),w,font=f,fill=NAVY,anchor="lm"); x+=f.getlength(w+" ")
    return shadowed(im,14,5,45)

def panel(title,ph,pw=920):
    im,d=new(pw,ph); rr(d,[0,0,pw-1,ph-1],44,fill=CREAM+(246,)); d.text((pw/2,64),title,font=F("Serif",56),fill=NAVY,anchor="mm"); return im,d
def pop(im,x,y,p,fn,r):
    s=back(p)
    if p>0: fn(ImageDraw.Draw(im),x,y,max(2,r*s))
def pilltext(im,cx,cy,txt,col,p,size=46):
    if p<=0: return
    f=F("SemiBold",size); w=int(f.getlength(txt))+70; c,d=new(w,int(size*1.8)); rr(d,[0,0,w-1,c.height-1],c.height//2,fill=col)
    d.text((w/2,c.height/2),txt,font=f,fill=YEL if col==NAVY else NAVY,anchor="mm"); paste_on(im,c,cx,cy,back(p))
def paste_on(im,c,cx,cy,s):
    c=c.resize((max(1,int(c.width*s)),max(1,int(c.height*s))),Image.BICUBIC); im.alpha_composite(c,(max(0,int(cx-c.width/2)),max(0,int(cy-c.height/2))))

def title_card(kicker,l1,l2):
    im,d=new(900,330); rr(d,[0,0,899,329],44,fill=CREAM+(246,)); d.text((450,66),kicker,font=F("Medium",34),fill=SUB,anchor="mm")
    d.text((450,150),l1,font=F("Serif",88),fill=NAVY,anchor="mm"); q=F("Serif",88).getlength(l2)/2+10; d.rectangle([450-q,254,450+q,288],fill=YEL); d.text((450,248),l2,font=F("Serif",88),fill=NAVY,anchor="mm"); return im
def protect(t):
    im,d=new(900,340); rr(d,[0,0,899,339],44,fill=CREAM+(246,)); s=eo((t-2.35)/.4)
    if s>.05: shield(d,200,170,112*s,NAVY); bank(d,200,162,54*s,YEL)
    d.text((370,130),"Protects the lender",font=F("Serif",54),fill=NAVY,anchor="lm"); d.text((372,212),"from financial loss",font=F("Medium",44),fill=NAVY,anchor="lm"); return im
def rows(title,items,t,icon):
    im,d=panel(title,130+104*len(items)+14)
    for i,(txt,ti) in enumerate(items):
        y=168+i*104; on=t>=ti
        if not on: d.ellipse([56,y-32,120,y+32],outline=PALE,width=5)
        d.text((156,y),txt,font=F("Medium",46),fill=NAVY if on else (176,192,214),anchor="lm")
        pop(im,88,y,(t-ti)/.3,icon,36)
    return im
def meter(t):     # down payment meter with 20% threshold
    im,d=panel("Your down payment",470)
    if t<24.6: v=5*eo((t-18.1)/.45)+5*eo((t-19.0)/.45)
    else: v=10+10*eo((t-26.4)/.8)
    ok=v>=19.9; col=NAVY if ok else YEL
    d.text((60,182),f"{v:.0f}%",font=F("Serif",124),fill=NAVY,anchor="lm"); house(d,800,188,70,col)
    x0,x1=60,860; X=lambda q:x0+(x1-x0)*q/25; rr(d,[x0,270,x1,316],23,fill=PALE)
    if v>1.5: rr(d,[x0,270,X(v),316],23,fill=col)
    d.line([(X(20),252),(X(20),334)],fill=NAVY,width=6); d.text((X(20)-14,238),"20%",font=F("ExtraBold",32),fill=NAVY,anchor="rm")
    if 22.0<=t<26.4: pilltext(im,460,400,"Insurance generally required",YEL,(t-22.0)/.35 if t<25 else 1-(t-26.1)/.3,40)
    if t>=29.0: pilltext(im,460,400,"Insurance not required",NAVY,(t-29.0)/.35,44)
    return im
def rates(t):
    im,d=panel("Interest rate",440)
    for i,(lab,fr,col,ti,tag) in enumerate((("Insured mortgage",.55,NAVY,.9,"often lower"),("Uninsured mortgage",.88,YEL,4.5,"often higher"))):
        y=128+i*132; p=eo((t-ti)/.7); d.text((60,y+22),lab,font=F("Medium",42),fill=NAVY,anchor="lm"); rr(d,[60,y+56,860,y+100],22,fill=PALE)
        if p>.08: rr(d,[60,y+56,60+800*fr*p,y+100],22,fill=col)
        tt=2.4 if i==0 else ti+.4
        if t>=tt: d.text((860,y+22),tag,font=F("SemiBold",38),fill=NAVY,anchor="rm")
    d.text((460,408),"Illustration only. Actual rates vary.",font=F("Medium",28),fill=SUB,anchor="mm"); return im
def lower_third(t,a):
    im,d=new(620,190); rr(d,[0,0,619,189],40,fill=NAVY); d.text((310,78),NAME,font=F("Serif",78),fill=YEL,anchor="mm"); d.text((310,143),ROLE,font=F("Medium",38),fill=CREAM,anchor="mm"); return im
def didyou():
    im,d=new(660,150); rr(d,[0,0,659,149],75,fill=CREAM+(246,)); d.rectangle([105,82,555,110],fill=YEL); d.text((330,74),"Did you know?",font=F("Serif",72),fill=NAVY,anchor="mm"); return im
@functools.lru_cache(None)
def pill(text,dot=True,fs=30):
    f=F("Medium",fs); w=int(f.getlength(text)); im,d=new(w+56,60); rr(d,[0,0,im.width-1,59],30,fill=NAVY); d.text((28,30),text,font=f,fill=YEL,anchor="lm"); return im
# element list: clip -> (in, out, centre y, builder, dynamic?)
C1T=title_card("Explained in 60 seconds","Mortgage","Default Insurance"); C2T=title_card("Today's topic","Mortgage","Default Insurance"); DYK=didyou()
def elements(clip,flags):
    if clip=="c1":
        return ([(0.0,2.2,1140,lambda t:C1T)] if flags=="hook" else [])+[(2.25,4.85,1150,protect),
          (17.7,32.9,1140,meter)]
    if clip=="c2": return [(0.55,2.7,1170,lambda t:lower_third(t,.55)),(2.8,5.0,1060,lambda t:C2T)]
    if clip=="c3": return [(0.6,2.1,1150,lambda t:DYK)]
    return [(0.6,4.12,1150,rates)]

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
FULL={"c1":(4.86,17.3),"c4":(4.08,9.0)}   # full-screen graphic, presenter hidden
@functools.lru_cache(None)
def fullbg():
    q=np.clip(YY/H,0,1)[...,None]; c=np.array([253,250,245],np.float32)*(1-q)+np.array([243,233,223],np.float32)*q
    return Image.fromarray(cv2.resize(c.astype(np.uint8),(W,H))).convert("RGBA")
def calendar(d,cx,cy,s,col):
    rr(d,[cx-s,cy-s*.8,cx+s,cy+s],int(s*.2),fill=col); rr(d,[cx-s*.84,cy-s*.3,cx+s*.84,cy+s*.84],int(s*.1),fill=WHITE)
    for x in (-.5,.5): rr(d,[cx+x*s-s*.1,cy-s*1.05,cx+x*s+s*.1,cy-s*.55],int(s*.1),fill=col)
    for i in range(3):
        for j in range(2): d.rectangle([cx+(i-1)*s*.5-s*.13,cy+j*s*.5-s*.12,cx+(i-1)*s*.5+s*.13,cy+j*s*.5+s*.14],fill=(190,204,228))
def ptext(L,y,s,f,a,t,mark=False,out=1,c=NAVY):
    """centred line that fades up; key phrases get a yellow marker that draws in"""
    q=eo((t-a)/.5)
    if q<=0: return
    im,d=new(W,int(f.size*1.7)); m=im.height/2; w=f.getlength(s)
    if mark: x=540-w/2-12; d.rectangle([x,m+f.size*.08,x+(w+24)*eo((t-a-.1)/.5),m+f.size*.42],fill=YEL)
    d.text((540,m),s,font=f,fill=c,anchor="mm"); paste(L,im,540,y+24*(1-q),1,q*out)
def rule(L,y,a,t,out=1):
    q=eo((t-a)/.5)
    if q>.02: im,d=new(int(140*q)+2,7); d.rectangle([0,0,im.width,7],fill=YEL); paste(L,im,540,y,1,out)
def fullscreen(t):
    L=fullbg().copy(); page2=t>=10.86; out=1 if page2 else eio((10.86-t)/.22); big=F("Serif",124); med=F("Medium",54)
    def icon(f,y,s,c,a):
        im,d=new(260,260); f(d,130,130 if f is bank else 112,s,c); q=eo((t-a)/.5); paste(L,im,540,y+24*(1-q),1,q)
    if not page2:
        ptext(L,520,"When a borrower",F("Serif",104),4.95,t,out=out); rule(L,630,5.2,t,out)
        for ti,y,b,sm in ((6.35,790,"misses","their mortgage payments"),(8.3,1080,"can't repay","their mortgage")):
            ptext(L,y,b,big,ti,t,True,out); ptext(L,y+115,sm,F("Medium",50),ti+.15,t,out=out)
    else:
        ptext(L,370,"This insurance protects",med,10.95,t); icon(bank,540,88,NAVY,12.1); ptext(L,735,"the lender",big,12.2,t,True); rule(L,865,13.0,t)
        icon(person,1055,84,NAVY,13.2); ptext(L,1240,"the borrower",big,13.3,t,True); ptext(L,1360,"pays the insurance premium",med,15.0,t)
    return L
def ratepage(t):
    L=fullbg().copy(); med=F("Medium",60); big=F("Serif",124)
    ptext(L,560,"Insured mortgages",med,3.9,t); ptext(L,690,"lower rate",big,4.0,t,True); rule(L,840,4.5,t)
    ptext(L,980,"compared to uninsured mortgages",F("Medium",54),4.6,t); ptext(L,1110,"higher rate",big,5.0,t,True)
    ptext(L,1290,"Often the case. Actual rates vary.",F("Medium",36),5.0,t,c=SUB); return L
# spoken-word pages: each line is (y, size, marked, [(word, time)...])
WORDS={"c5":[(700,100,False,[("Now,",.2),("let's",.6),("understand",1.05)]),(860,100,False,[("when",1.6),("this",1.92),("insurance",2.15)]),(1035,132,True,[("actually",2.55),("applies.",3.0)])],
 "c6":[(500,84,False,[("So",.45),("knowing",.95),("how",1.35)]),(630,78,True,[("mortgage",1.62),("default",2.02),("insurance",2.5)]),(760,84,False,[("works",2.9)]),
       (900,84,False,[("can",3.55),("help",3.88),("you",4.16),("better",4.34)]),(1030,84,False,[("understand",4.64),("and",5.2),("make",5.48)]),(1165,96,True,[("more",5.72),("confident",5.98)]),(1300,96,True,[("decisions",6.5)]),(1440,84,False,[("when",6.98),("buying",7.3),("a",7.62),("home.",7.86)])]}
def words(clip,t):
    L=fullbg().copy()
    for y,sz,mark,ws in WORDS[clip]:
        f=F("Serif",sz); x=540-f.getlength(" ".join(w for w,_ in ws))/2
        for i,(w,a) in enumerate(ws):
            wd=f.getlength(w); adv=f.getlength(w+" "); q=eo((t-a)/.28)
            if q>0:
                im,d=new(int(adv)+40,int(sz*1.7)); m=im.height/2
                if mark: d.rectangle([20-(8 if i==0 else 0),m+sz*.08,20+(adv if i+1<len(ws) else wd+8),m+sz*.42],fill=YEL)
                d.text((20,m),w,font=f,fill=NAVY,anchor="lm"); paste(L,im,x-20+im.width/2,y+16*(1-q),1,q)
            x+=adv
    return L
def endbg(): return fullbg()
def endcard(t,bg):
    L=bg.copy(); ptext(L,520,"Thank you",F("Serif",188),.1,t,True); q=eo((t-.7)/.5)
    im,d=new(760,300); rr(d,[0,0,759,299],50,fill=NAVY); d.text((380,122),NAME,font=F("Serif",128),fill=YEL,anchor="mm"); d.text((380,229),ROLE,font=F("Medium",54),fill=CREAM,anchor="mm"); paste(L,im,540,880+24*(1-q),1,q)
    ptext(L,1140,"Contact me",F("Medium",46),1.1,t,c=SUB); ptext(L,1235,PHONE,F("SemiBold",96),1.25,t); return L
def frames(seg,only=None):
    clip,a,b,flags=SEG[seg]; n=round((b-a)*FPS)
    if seg in WORDS:
        for i in range(n):
            if only is None or i in only:
                L=words(seg,a+i/FPS); paste(L,pill(f"{NAME}  ·  {ROLE}",False,30),540,150); yield i,L
        return
    if seg=="end":
        bg=endbg()
        for i in range(n):
            if only is None or i in only: yield i,endcard(i/FPS,bg)
        return
    f,nw,fx,ht=CLIPS[clip]; nh=nw*16//9
    src=reader(f"{SRC}/{f}",a,n,nw,nh,GRADE); els=elements(clip,flags); br={}; cache={}
    for i in range(n):
        t=a+i/FPS; arr=next(src); bro=None
        for spec in BROLL.get(clip,[]):
            if spec[2]<=t<spec[3]:
                if spec not in br:
                    fn=f"{BR}/{spec[0]}.mp4"; br[spec]=reader(fn,spec[1]+max(0,a-spec[2]),round((spec[3]-max(a,spec[2]))*FPS)+2,608,1080,f"fps=30,scale=1920:1080:flags=lanczos,crop=608:1080:{int(spec[4]*1920-304)}:0,eq=saturation=1.2:contrast=1.05:gamma=1.42")
                bro=(spec,next(br[spec]))
        if seg=="c1c" and 24.299<=t<24.499: continue   # drawn-out 'hai' tightened
        if only is not None and i not in only: continue
        z=zoom(clip,t); k=nw/W; x0=min(max(fx-540/z,0),W-W/z); y0=min(max(ht-290/z,0),H-H/z)
        L=Image.fromarray(arr).resize((W,H),Image.BICUBIC,box=(x0*k,y0*k,(x0+W/z)*k,(y0+H/z)*k)); L=beauty(L)
        if bro:
            sp,fr=bro; q=(t-sp[2])/(sp[3]-sp[2]); zz=1.0+.08*q; w2,h2=608/zz,1080/zz
            B=Image.fromarray(fr).resize((W,H),Image.BICUBIC,box=((608-w2)/2,(1080-h2)/2,(608+w2)/2,(1080+h2)/2)).convert("RGBA"); B.alpha_composite(Image.new("RGBA",(W,H),NAVY+(12,)))
            out=1 if sp[3]>=b-.01 else eio((sp[3]-t)/.2); L=Image.blend(L,B,min(eo((t-sp[2])/.25),out))
        L.alpha_composite(GRAD)
        if clip in FULL and FULL[clip][0]<=t<FULL[clip][1]:
            u,v=FULL[clip]; L=Image.blend(L,(ratepage if clip=="c4" else fullscreen)(t),eo((t-u)/.12))
        for e0,e1,cy,fn in els:
            if e0<=t<e1:
                hard=e1>=b-.01; al=eo((t-e0)/.3) if hard else fade(t,e0,e1)
                if e0==0: al=1
                im=fn(t); sh=shadowed(im,22,8,50); p=1 if e0==0 else (t-e0)/.4
                paste(L,sh,540,cy+70*(1-eo(p)),.9+.1*back(p),al)
        for c0,c1,txt in CAPS[clip]:
            if c0<=t<c1 and not (clip in FULL and FULL[clip][0]<=t<FULL[clip][1]): p=(t-c0)/.14; paste(L,caption(txt),540,1500,.9+.1*eo(p),1 if c0==0 else eo(p*1.4))
        im=pill(f"{NAME}  ·  {ROLE}",False,30); paste(L,im,540,150)
        yield i,L
GRADE="fps=30,hqdn3d=1.5:1.5:4:4,colorbalance=rm=-.01:bm=.03:rh=-.025:bh=.055,eq=contrast=1.08:saturation=1.22:brightness=.025:gamma=1.32,unsharp=5:5:.7"
g=np.zeros((H,W,4),np.uint8); g[...,:3]=(6,14,30); y=np.arange(H); g[...,3]=(np.clip((y-1300)/620,0,1)*0)[:,None]; GRAD=Image.fromarray(g)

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
