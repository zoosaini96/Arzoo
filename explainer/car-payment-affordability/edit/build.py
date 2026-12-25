"""Car-payment vs mortgage affordability reel. Usage: build.py [still t1 t2 ...]"""
import subprocess, sys, os, json
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=f"{S}/out"
W,H,FPS=1080,1920,30
def B(s): return ImageFont.truetype(f"{S}/BebasNeue.ttf",s)
def I(w,s): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf",s)
BLUE,YEL,RED,WHITE,NAVY=(116,178,244),(255,221,74),(255,84,84),(255,255,255),(9,18,36)
ROWS=[(60,255,174),(75,330,250),(100,455,400),(120,560,510),(150,710,680)]
money=lambda k:f"${k},000"
words=json.load(open(f"{S}/tts/w.json"))
dur=lambda f:float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))

# ---------- timeline ----------
C1,C2=5.60,5.50                       # her two clips, played in full
SHOTS=[("her","b",0,C1),("her","c",C1,C1+C2)]
REV={}                                # (row,col)->time
REV[0,0],REV[0,1],REV[0,2]=0.62,3.95,C1+3.45
CAPS=[(0,2.35,"If you make *$60,000* a year"),(2.5,3.70,"you can get approved"),(3.70,C1,"for *$255,000*"),
      (C1,C1+2.0,"But with an #$800 car payment#"),(C1+2.0,C1+3.35,"you might only get approved"),(C1+3.35,C1+C2,"for #$174,000#")]
LOSS=[(C1+4.2,C1+C2,81)]
BR={1:("24945",0.5,"72",0.5),2:("6021",0.8,"52427",0.3),3:("6518",0.5,"35540",0.3),4:("33357",0.8,"74",0.5)}
VO=[]; t=C1+C2+0.15
for r in range(1,5):
    a,b=f"s{r+1}a",f"s{r+1}b"; da,db=dur(f"{S}/tts/{a}.wav"),dur(f"{S}/tts/{b}.wav")
    ta=t; tb=ta+da+0.12; end=tb+db+0.75
    wa=words[a]; wb=words[b]
    inc=[w for w in wa if "$" in w[0]]; amt=inc[1][1]; you=[w[1] for w in wa if w[0].strip()=="you"][1]
    red=[w for w in wb if "$" in w[0]][0][1]; only=[w[1] for w in wb if "only" in w[0].lower()][0]
    REV[r,0]=ta+inc[0][1]+.1; REV[r,1]=ta+amt+.1; REV[r,2]=tb+red+.05
    CAPS+=[(ta,ta+you,f"If you make *{money(ROWS[r][0])}* a year"),(ta+you,ta+amt,"you can get approved"),(ta+amt,tb,f"for *{money(ROWS[r][1])}*"),
           (tb,tb+only,"With the #car payment?#"),(tb+only,end,f"Only #{money(ROWS[r][2])}#")]
    LOSS.append((tb+red+.75,end,ROWS[r][1]-ROWS[r][2]))
    s0=ta-0.15 if r==1 else ta
    SHOTS+=[("br",(BR[r][0],BR[r][1]),s0,tb-.05),("br",(BR[r][2],BR[r][3]),tb-.05,end)]
    VO+=[(a,ta),(b,tb)]; t=end
CTA=t+.1; VO.append(("cta",CTA)); TOTAL=CTA+5.0
cw=words["cta"]; CM=CTA+[w[1] for w in cw if "omment" in w[0]][0]
SHOTS.append(("br",("36136",0.3),t,TOTAL))
N=int(TOTAL*FPS)
json.dump(dict(TOTAL=TOTAL,CTA=CTA,CM=CM,C1=C1,C2=C2,VO=VO,REV=[[*k,v] for k,v in REV.items()],SHOTS=[s[2] for s in SHOTS],LOSS=[l[0] for l in LOSS]),open(f"{OUT}/tl.json","w"))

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
    f=I("ExtraBold",58); runs=[]; col=WHITE; cur=""
    for ch in txt:
        if ch in "*#":
            if cur: runs.append((cur,col))
            cur=""; col=WHITE if col!=WHITE else (YEL if ch=="*" else RED)
        else: cur+=ch
    if cur: runs.append((cur,col))
    w=sum(f.getlength(r[0]) for r in runs); im=Image.new("RGBA",(int(w)+30,96)); d=ImageDraw.Draw(im); x=15
    for r,c in runs: d.text((x,48),r,font=f,fill=c,anchor="lm",stroke_width=6,stroke_fill=(0,0,0)); x+=f.getlength(r)
    return shadow(im,8,4)
def header():
    im=Image.new("RGBA",(960,170)); d=ImageDraw.Draw(im)
    d.text((480,44),"HOW MUCH HOME CAN YOU AFFORD?",font=B(84),fill=WHITE,anchor="mm",stroke_width=5,stroke_fill=NAVY)
    d.rounded_rectangle([195,94,765,158],14,fill=RED); d.text((480,128),"WITH vs WITHOUT A CAR PAYMENT",font=B(46),fill=WHITE,anchor="mm")
    return shadow(im,10,4)
def losschip(k):
    f=B(62); s=f"{money(k)} LESS BUYING POWER"; w=int(f.getlength(s)); im=Image.new("RGBA",(w+130,92)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,w+129,91],46,fill=RED,outline=WHITE,width=5)
    d.polygon([(38,32),(78,32),(58,64)],fill=WHITE); d.text((92,49),s,font=f,fill=WHITE,anchor="lm"); return shadow(im,12,6)
def comment():
    f=B(128); im=Image.new("RGBA",(900,150)); d=ImageDraw.Draw(im); a,b="COMMENT ","READY"; w=f.getlength(a+b); x=450-w/2
    d.text((x,78),a,font=f,fill=WHITE,anchor="lm",stroke_width=7,stroke_fill=(0,0,0)); d.text((x+f.getlength(a),78),b,font=f,fill=YEL,anchor="lm",stroke_width=7,stroke_fill=(0,0,0)); return shadow(im,12,6)
def note():
    im=Image.new("RGBA",(960,80)); d=ImageDraw.Draw(im); f=I("SemiBold",27)
    d.text((480,22),"Estimates only. Actual approval depends on your credit,",font=f,fill=WHITE,anchor="mm",stroke_width=3,stroke_fill=(0,0,0))
    d.text((480,58),"debts, down payment, rate and lender.",font=f,fill=WHITE,anchor="mm",stroke_width=3,stroke_fill=(0,0,0)); return im
# ---------- table ----------
TX,TY,TW,HH,RH=60,930,960,138,86
CX=[TX+160,TX+480,TX+800]; COLS=[BLUE,YEL,RED]
def table_base():
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([TX,TY,TX+TW,TY+HH+RH*5+18],34,fill=NAVY+(205,),outline=(255,255,255,70),width=2)
    for x in (TX+320,TX+640): d.rounded_rectangle([x-3,TY+22,x+3,TY+HH+RH*5],3,fill=WHITE)
    d.text((CX[0],TY+72),"INCOME",font=B(80),fill=BLUE,anchor="mm"); d.text((CX[1],TY+72),"AFFORD",font=B(80),fill=YEL,anchor="mm")
    d.text((CX[2],TY+52),"CAR PAYMENT",font=B(60),fill=RED,anchor="mm"); d.text((CX[2],TY+103),"$800/MONTH",font=B(44),fill=WHITE,anchor="mm")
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
                s=1+.35*(1-eo((t-REV[r,c])/.4)); f=B(int(66*s))
                col=WHITE if c<2 else (255,150,150)
                if t-REV[r,c]<.7: col=COLS[c]
                d.text((CX[c],y+4),money(ROWS[r][c]),font=f,fill=col,anchor="mm",stroke_width=2,stroke_fill=(0,0,0))
            if p<1:                      # cover bar peels away to the right
                q=eo(p); x0=CX[c]-132; x1=CX[c]+132
                if q<1: d.rounded_rectangle([x0+(x1-x0-8)*q,y-34,x1,y+34],8,fill=COLS[c] if c<2 else (196,22,34))
    L.alpha_composite(ov)
def assets():
    g=np.linspace(0,1,150)[:,None]*np.ones((1,W)); m=Image.fromarray((255*(1-g**1.3)).astype(np.uint8))
    vg=Image.new("RGBA",(W,H),NAVY+(255,)); a=np.zeros((H,W),np.uint8); a[:320]=(np.linspace(150,0,320)[:,None]).astype(np.uint8); a[1250:1560]=np.linspace(0,235,310)[:,None].astype(np.uint8); a[1560:]=235; vg.putalpha(Image.fromarray(a))
    return dict(base=table_base(),caps=[caption(c[2]) for c in CAPS],head=header(),loss=[losschip(l[2]) for l in LOSS],com=comment(),note=note(),fade=m,vg=vg)
TOPH=700; TOPY=265
def frames(src,ss,n):
    if src in "bc":
        vf="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.4:desat=0:peak=5,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=0.80:contrast=1.03,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4"
        f,w,h=f"{S}/src/{src}.mov",1080,1920
    else: vf=f"fps=30,scale=-2:{TOPH}:flags=lanczos,crop=1080:{TOPH},eq=contrast=1.05:saturation=1.1:gamma={1.5 if src=="74" else 1.1},unsharp=5:5:0.5"; f,w,h=f"{S}/dl/broll/{src}.mp4",1080,TOPH
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{ss:.3f}","-i",f,"-vf",vf,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE); last=None
    for _ in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3: last=Image.frombuffer("RGB",(w,h),b)
        yield last
    p.stdout.close(); p.wait()
def shot_at(n):
    t=n/FPS; return max(i for i,s in enumerate(SHOTS) if t>=s[2]-1e-6 or i==0)
def compose(im,k,t,A):
    kind,src,t0,t1=SHOTS[k]; u=(t-t0)/(t1-t0)
    if kind=="her":
        z=1.25+.05*u if src=="b" else 1.32+.05*u; fx,fy=(468,770) if src=="b" else (462,735)   # face centre in source
        w,h=W/z,H/z; x=min(max(fx-540/z,0),W-w); y=min(max(fy-575/z,0),H-h)
        L=im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h)).convert("RGBA"); L.alpha_composite(A["vg"])
    else:
        z=1+.06*u; w,h=W/z,TOPH/z; im2=im.resize((W,TOPH),Image.BICUBIC,box=((W-w)/2,(TOPH-h)/2,(W+w)/2,(TOPH+h)/2))
        bg=im.resize((27,48)).filter(ImageFilter.GaussianBlur(3)).resize((W,H),Image.BICUBIC); bg=Image.blend(bg,Image.new("RGB",(W,H),NAVY),.72)
        m=Image.new("L",(W,TOPH),255); m.paste(A["fade"],(0,TOPH-150)); m.paste(A["fade"].transpose(Image.FLIP_TOP_BOTTOM).resize((W,60)),(0,0)); bg.paste(im2,(0,TOPY),m); L=bg.convert("RGBA")
        if k>=2:
            f=max(0,1-(t-t0)/.13)      # quick flash on the cut
            if f>0: L=Image.blend(L,Image.new("RGBA",(W,H),(255,255,255,255)),f*.35)
    put(L,A["head"],540,170,.9+.1*back(t/.35),1)
    table(L,t,A)
    for i,(a,b,_) in enumerate(CAPS):
        if a<=t<b: put(L,A["caps"][i],540,862,.85+.15*back((t-a)/.18),eo((t-a)/.08))
    for i,(a,b,_) in enumerate(LOSS):
        if a<=t<b: put(L,A["loss"][i],540,1594,back((t-a)/.3))
    if t>=CM: put(L,A["com"],540,845,back((t-CM)/.35)*(1+.02*np.sin((t-CM)*7)))
    elif t>=CTA: 
        put(L,A.setdefault("q",caption("Want to know *your number?*")),540,862,.85+.15*back((t-CTA)/.18))
    if t>=CTA: put(L,A["note"],540,1594)
    d=ImageDraw.Draw(L); d.rectangle([0,0,int(W*t/TOTAL),10],fill=YEL)
    return L.convert("RGB")
def seg(j):
    k,n0,n1=j; A=assets(); _,src,t0,_=SHOTS[k]; ss=0 if isinstance(src,str) else src[1]; nm=src if isinstance(src,str) else src[0]
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-threads","2","-crf","17","-preset","medium","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{OUT}/seg{k:02d}.mp4"],stdin=subprocess.PIPE)
    for n,im in zip(range(n0,n1),frames(nm,ss,n1-n0)): e.stdin.write(compose(im,k,n/FPS,A).tobytes())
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
            k=shot_at(int(t*FPS)); _,src,t0,_=SHOTS[k]; ss=(0 if isinstance(src,str) else src[1])+t-t0; nm=src if isinstance(src,str) else src[0]
            compose(next(frames(nm,ss,1)),k,t,A).resize((540,960)).save(f"{OUT}/still_{t:05.1f}.png")
    else: main()
