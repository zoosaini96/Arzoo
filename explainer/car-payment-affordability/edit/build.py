"""Car-payment vs mortgage affordability reel. Usage: build.py [still t1 t2 ...]"""
import subprocess, sys, os, json
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=f"{S}/out"
W,H,FPS=1080,1920,30
def B(s): return ImageFont.truetype(f"{S}/Poppins-ExtraBold.ttf",s)
def I(w,s): return ImageFont.truetype(f"{S}/Poppins-{w if w!='ExtraBold' else 'Bold'}.ttf",s)
BLUE,YEL,RED,WHITE,NAVY=(236,205,164),(190,201,148),(226,125,96),(255,250,242),(44,29,23)   # sand, sage, terracotta, warm white, coffee
ROWS=[(60,255,174),(75,330,250),(100,455,400),(120,560,510),(150,710,680)]
money=lambda k:f"${k},000"
dur=lambda f:float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))

# ---------- timeline ----------
C1,C2=5.60,5.50                       # her two clips, played in full
SHOTS=[("her","b",0,C1),("her","c",C1,C1+C2)]
REV={}                                # (row,col)->time
REV[0,0],REV[0,1],REV[0,2]=0.62,3.95,C1+3.45
CAPS=[(0,2.35,"If you make *$60,000* a year"),(2.5,3.70,"you can get approved"),(3.70,C1,"for *$255,000*"),
      (C1,C1+2.0,"But with an #$800 car payment#"),(C1+2.0,C1+3.35,"you might only get approved"),(C1+3.35,C1+C2,"for #$174,000#")]
LOSS=[(C1+4.2,C1+C2,81)]
# Scenarios 2-5: her takes repeat. While she says the original figures the picture is blurred behind the
# new figure on screen, and the matched recording of that figure plays (out/num*.wav from match.py).
FOCUS=[(.68,1.70,0,0),(3.74,C1,0,1),(C1+3.70,C1+C2,0,2)]
for a,_,r,c in FOCUS: REV[r,c]=a+.08
CAPS=[(0,.62,"If you make"),(1.78,2.45,"a year"),(2.45,3.68,"you can get approved for"),(C1+.12,C1+2.0,"But with an #$800 car payment#"),(C1+2.0,C1+3.64,"you might only get approved for")]
LOSS=[(C1+4.6,C1+C2,81)]
AUD=[("b",0,C1,0),("c",0,C2,C1)]; NUMS=[]; t=C1+C2
nd=[dur(f"{S}/out/num{i}.wav") for i in range(12)]; fr=lambda x:round(x*FPS)/FPS
def hold(src,z,d):
    global t
    if d>0: SHOTS.append(("hold",(*src,z),t,t+d)); t+=d
for r in range(1,5):
    k=(r-1)*3; I1,A0,R0=1.70,3.74,3.70
    b0=t; SHOTS.append(("her","b",t,t+I1,0)); t+=I1
    hold(("b",1.68),1.165,fr(max(0,.69+nd[k]-.03-I1))); u=t-I1            # source time s of clip b now sits at u+s
    SHOTS.append(("her","b",t,u+C1,I1)); t=u+C1
    hold(("b",5.56),1.2,fr(max(0,A0+.02+nd[k+1]+.10-C1))); c0=t
    SHOTS.append(("her","c",t,t+C2,0)); t+=C2
    hold(("c",5.45),1.26,fr(max(0,R0+.02+nd[k+2]+.35-C2)))
    AUD+=[("b",0,.68,b0),("b",I1,A0,u+I1),("c",0,R0,c0)]
    NUMS+=[(k,u+I1+.03-nd[k]),(k+1,u+A0+.02),(k+2,c0+R0+.02)]
    CAPS+=[(b0+.12,b0+.62,"If you make"),(u+1.78,u+2.45,"a year"),(u+2.45,u+3.68,"you can get approved for"),
           (c0+.12,c0+2.0,"But with an #$800 car payment#"),(c0+2.0,c0+3.64,"you might only get approved for")]
    for c,(a,b) in enumerate(((b0+.68,u+I1),(u+A0,c0),(c0+R0,t))): FOCUS.append((a,b,r,c)); REV[r,c]=a+.08
    LOSS.append((c0+4.6,t,ROWS[r][1]-ROWS[r][2]))
CTA=t; CM=CTA+.15; TOTAL=CTA+3.8
SHOTS.append(("hold",("c",5.4333,1.20),t,TOTAL))
N=int(TOTAL*FPS)
json.dump(dict(AUD=AUD,NUMS=NUMS,TOTAL=TOTAL,CTA=CTA,CM=CM,C1=C1,C2=C2,REV=[[*k,v] for k,v in REV.items()],SHOTS=[s[2] for s in SHOTS],LOSS=[l[0] for l in LOSS]),open(f"{OUT}/tl.json","w"))

# ---------- helpers ----------
cl=lambda x:min(max(x,0),1)
eo=lambda x:1-(1-cl(x))**3
def back(x):
    x=cl(x); return 1+2.70158*(x-1)**3+1.70158*(x-1)**2
def shadow(im,blur=14,dy=6,alpha=150):
    p=blur*3; o=Image.new("RGBA",(im.width+2*p,im.height+2*p)); k=Image.new("RGBA",im.size,(0,0,0,255))
    k.putalpha(im.split()[3].point(lambda v:v*alpha//255)); o.paste(k,(p,p+dy),k); o=o.filter(ImageFilter.GaussianBlur(blur)); o.alpha_composite(im,(p,p)); return o
def put(L,im,cx,cy,s=1,a=1):
    if s<=.02 or a<=.01: return
    if abs(s-1)>.002: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BICUBIC)
    if a<1: im=im.copy(); im.putalpha(im.split()[3].point(lambda v:int(v*a)))
    tmp=Image.new("RGBA",L.size); tmp.paste(im,(int(cx-im.width/2),int(cy-im.height/2))); L.alpha_composite(tmp)
def caption(txt):
    f=I("ExtraBold",54); runs=[]; col=WHITE; cur=""
    for ch in txt:
        if ch in "*#":
            if cur: runs.append((cur,col))
            cur=""; col=WHITE if col!=WHITE else (YEL if ch=="*" else RED)
        else: cur+=ch
    if cur: runs.append((cur,col))
    w=sum(f.getlength(r[0]) for r in runs); im=Image.new("RGBA",(int(w)+30,96)); d=ImageDraw.Draw(im); x=15
    for r,c in runs: d.text((x,48),r,font=f,fill=c,anchor="lm",stroke_width=5,stroke_fill=NAVY); x+=f.getlength(r)
    return shadow(im,8,4)
def header():
    im=Image.new("RGBA",(960,170)); d=ImageDraw.Draw(im)
    d.text((480,44),"How much home can you afford?",font=B(53),fill=WHITE,anchor="mm",stroke_width=5,stroke_fill=NAVY)
    d.rounded_rectangle([170,94,790,158],32,fill=RED); d.text((480,126),"With vs without a car payment",font=B(34),fill=WHITE,anchor="mm")
    return shadow(im,10,4)
def losschip(k):
    f=B(42); s=f"{money(k)} less buying power"; w=int(f.getlength(s)); im=Image.new("RGBA",(w+130,92)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w+129,91],46,fill=RED,outline=WHITE,width=5)
    d.polygon([(38,32),(78,32),(58,64)],fill=WHITE); d.text((92,47),s,font=f,fill=WHITE,anchor="lm"); return shadow(im,12,6)
def comment():
    f=B(84); im=Image.new("RGBA",(900,150)); d=ImageDraw.Draw(im); a,b="Comment ","READY"; w=f.getlength(a+b); x=450-w/2
    d.text((x,78),a,font=f,fill=WHITE,anchor="lm",stroke_width=7,stroke_fill=NAVY); d.text((x+f.getlength(a),78),b,font=f,fill=YEL,anchor="lm",stroke_width=7,stroke_fill=NAVY); return shadow(im,12,6)
def note():
    im=Image.new("RGBA",(960,80)); d=ImageDraw.Draw(im); f=I("SemiBold",27)
    d.text((480,22),"Estimates only. Actual approval depends on your credit,",font=f,fill=WHITE,anchor="mm",stroke_width=3,stroke_fill=NAVY)
    d.text((480,58),"debts, down payment, rate and lender.",font=f,fill=WHITE,anchor="mm",stroke_width=3,stroke_fill=NAVY); return im
# ---------- table ----------
TX,TY,TW,HH,RH=60,1130,960,126,76
CX=[TX+160,TX+480,TX+800]; COLS=[BLUE,YEL,RED]
def table_base():
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([TX,TY,TX+TW,TY+HH+RH*5+14],34,fill=NAVY+(205,),outline=(255,255,255,70),width=2)
    for x in (TX+320,TX+640): d.rounded_rectangle([x-3,TY+22,x+3,TY+HH+RH*5],3,fill=WHITE)
    d.text((CX[0],TY+68),"Income",font=B(50),fill=BLUE,anchor="mm"); d.text((CX[1],TY+68),"Afford",font=B(50),fill=YEL,anchor="mm")
    d.text((CX[2],TY+48),"Car payment",font=B(38),fill=RED,anchor="mm"); d.text((CX[2],TY+97),"$800/month",font=B(29),fill=WHITE,anchor="mm")
    return im
def table(L,t,A):
    L.alpha_composite(A["base"]); ov=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(ov)
    act=max([r for r in range(5) if t>=REV[r,0]-.1],default=0)
    if t<CTA:
        y=TY+HH+act*RH; d.rounded_rectangle([TX+10,y+3,TX+TW-10,y+RH-3],16,fill=(255,255,255,38),outline=YEL+(230,),width=4)
    for r in range(5):
        for c in range(3):
            y=TY+HH+r*RH+RH/2; p=(t-REV[r,c])/.28
            if p>0:
                s=1+.35*(1-eo((t-REV[r,c])/.4)); f=B(int(44*s))
                col=WHITE if c<2 else (246,178,155)
                if t-REV[r,c]<.7: col=COLS[c]
                d.text((CX[c],y+1),money(ROWS[r][c]),font=f,fill=col,anchor="mm",stroke_width=2,stroke_fill=NAVY)
            if p<1:                      # cover bar peels away to the right
                q=eo(p); x0=CX[c]-132; x1=CX[c]+132
                if q<1: d.rounded_rectangle([x0+(x1-x0-8)*q,y-30,x1,y+30],8,fill=COLS[c])
    L.alpha_composite(ov)
def assets():
    g=np.linspace(0,1,150)[:,None]*np.ones((1,W)); m=Image.fromarray((255*(1-g**1.3)).astype(np.uint8))
    vg=Image.new("RGBA",(W,H),NAVY+(255,)); a=np.zeros((H,W),np.uint8); a[:320]=(np.linspace(150,0,320)[:,None]).astype(np.uint8); a[1450:1700]=np.linspace(0,235,250)[:,None].astype(np.uint8); a[1700:]=235; vg.putalpha(Image.fromarray(a))
    return dict(base=table_base(),caps=[caption(c[2]) for c in CAPS],head=header(),loss=[losschip(l[2]) for l in LOSS],com=comment(),note=note(),fade=m,vg=vg)
TOPH=700; TOPY=265
def frames(src,ss,n):
    if src in ("b","c"):
        vf="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0:peak=5,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.80:contrast=1.03,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4"
        f,w,h=f"{S}/src/{src}.mov",1080,1920
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{ss:.3f}","-i",f,"-vf",vf,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE); last=None
    for _ in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3: last=Image.frombuffer("RGB",(w,h),b)
        yield last
    p.stdout.close(); p.wait()
def shot_at(n):
    t=n/FPS; return max(i for i,s in enumerate(SHOTS) if t>=s[2]-1e-6 or i==0)
def bigcard(r,c):
    im=Image.new("RGBA",(1000,430)); d=ImageDraw.Draw(im); lab=("Income","You can afford","With $800 car payment")[c]
    d.text((500,70),lab,font=B(60),fill=WHITE,anchor="mm",stroke_width=4,stroke_fill=NAVY)
    d.text((500,270),money(ROWS[r][c]),font=B(186),fill=COLS[c],anchor="mm",stroke_width=8,stroke_fill=NAVY); return shadow(im,18,8)
def compose(im,k,t,A):
    kind,src,t0,t1=SHOTS[k][:4]; off=SHOTS[k][4] if len(SHOTS[k])>4 else 0
    u=(t-t0+off)/(C1 if src=="b" else C2) if kind=="her" else (t-t0)/(t1-t0)
    if kind=="her":
        z=1.16+.05*u if src=="b" else 1.22+.05*u; fx,fy=(468,770) if src=="b" else (462,735)   # face centre in source
        w,h=W/z,H/z; x=min(max(fx-540/z,0),W-w); y=min(max(fy-575/z,0),H-h)
        L=im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h)).convert("RGBA"); L.alpha_composite(A["vg"])
    elif kind=="hold":
        z=src[2]+.06*eo(u); fx,fy=(468,770) if src[0]=="b" else (462,735)
        w,h=W/z,H/z; x=min(max(fx-540/z,0),W-w); y=min(max(fy-575/z,0),H-h)
        L=im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h)).convert("RGBA"); L.alpha_composite(A["vg"])
    for a,b,r_,c_ in FOCUS:
        f=min((t-a+.10)/.22,(b+.14-t)/.24)
        if f>0:
            f=cl(f); f=f*f*(3-2*f)
            bl=Image.blend(L.convert("RGB").resize((54,96),Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W,H),Image.BICUBIC),Image.new("RGB",(W,H),NAVY),.55).convert("RGBA")
            L=Image.blend(L,bl,f); key=(r_,c_)
            if key not in A: A[key]=bigcard(r_,c_)
            put(L,A[key],540,610,.94+.06*f,f)
    put(L,A["head"],540,170,.9+.1*back(t/.35),1)
    table(L,t,A)
    for i,(a,b,_) in enumerate(CAPS):
        if a<=t<b: put(L,A["caps"][i],540,1066,.96+.04*eo((t-a)/.2),min(eo((t-a)/.15),cl((b-t)/.08)))
    for i,(a,b,_) in enumerate(LOSS):
        if a<=t<b: put(L,A["loss"][i],540,925,.9+.1*eo((t-a)/.3),min(eo((t-a)/.25),cl((b+.02-t)/.15)))
    if t>=CM: put(L,A["com"],540,1045,back((t-CM)/.35)*(1+.02*np.sin((t-CM)*7)))
    elif t>=CTA: 
        put(L,A.setdefault("q",caption("Want to know *your number?*")),540,1066,.85+.15*back((t-CTA)/.18))
    if t>=CTA: put(L,A["note"],540,1700)
    d=ImageDraw.Draw(L); d.rectangle([0,0,int(W*t/TOTAL),10],fill=YEL)
    return L.convert("RGB")
def seg(j):
    k,n0,n1=j; A=assets(); kind,src,t0=SHOTS[k][:3]; ss=(SHOTS[k][4] if len(SHOTS[k])>4 else 0) if isinstance(src,str) else src[1]; nm=src if isinstance(src,str) else src[0]
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-threads","2","-crf","17","-preset","medium","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{OUT}/seg{k:02d}.mp4"],stdin=subprocess.PIPE)
    import itertools
    it=itertools.repeat(next(frames(nm,ss,1))) if kind!="her" else frames(nm,ss,n1-n0)
    for n,im in zip(range(n0,n1),it): e.stdin.write(compose(im,k,n/FPS,A).tobytes())
    e.stdin.close(); assert e.wait()==0; return k
def main():
    b={}
    for n in range(N): b.setdefault(shot_at(n),[n,n])[1]=n+1
    jobs=sorted([(k,*v) for k,v in b.items()],key=lambda j:j[1]-j[2])
    with Pool(4) as p:
        for k in p.imap_unordered(seg,jobs,1): print("seg",k,flush=True)
    open(f"{OUT}/l.txt","w").write("".join(f"file 'seg{k:02d}.mp4'\n" for k in sorted(b)))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",f"{OUT}/l.txt","-c","copy",f"{OUT}/video.mp4"],check=True)
if __name__=="__main__":
    print("TOTAL",round(TOTAL,2))
    if len(sys.argv)>1:
        A=assets()
        for t in map(float,sys.argv[2:]):
            k=shot_at(int(t*FPS)); A.pop("bg",None); kind,src,t0=SHOTS[k][:3]; ss=t-t0+(SHOTS[k][4] if len(SHOTS[k])>4 else 0) if isinstance(src,str) else src[1]; nm=src if isinstance(src,str) else src[0]
            compose(next(frames(nm,ss,1)),k,t,A).resize((540,960)).save(f"{OUT}/still_{t:05.1f}.png")
    else: main()
