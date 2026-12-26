"""Original video, then 4 repeats with the recorded numbers dubbed over the spoken figures. Picture is only retimed, never altered."""
import json,subprocess,os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SEG=json.load(open(f"{S}/num.json"))
C1,C2,I0,I1,A0,R0=5.6,5.5,20/30,1.70,3.74,3.70
v=["[0:v]trim=0:11.1,setpts=PTS-STARTPTS[p0]"]; lab=["[p0]"]; au=[("b",0,C1,0,1),("c",0,C2,C1,1)]; t=C1+C2; k=1
def vid(a,b,L=None):
    global k; r=1 if L is None else L/(b-a)
    v.append(f"[0:v]trim={a:.4f}:{b:.4f},setpts=(PTS-STARTPTS)*{r:.5f},fps=30[p{k}]"); lab.append(f"[p{k}]"); k+=1
for r in range(4):
    (a,b),(c,d),(e,f)=SEG[r*3:r*3+3]
    sp=1.22; L=round(((b-a)/sp+.04)*30)/30
    vid(0,I0); vid(I0,I1,L); vid(I1,11.1)
    au+=[("b",0,.68,t,1),("n",a,b,t+I0+.02,sp)]; u=t+I0+L          # u = where source 1.70 now sits
    au+=[("b",I1,A0,u,1),("n",c,d,u+A0-I1+.02,1.1)]; w=u+C1-I1
    au+=[("c",0,R0,w,1),("n",e,f,w+R0+.02,1.1)]; t=w+C2
json.dump(dict(total=t,au=au),open(f"{S}/rep/tl.json","w"))
fc=v+["".join(lab)+f"concat=n={len(lab)}:v=1:a=0[v]"]; al=[]
ix={"b":1,"c":2,"n":3}; cnt={x:sum(q[0]==x for q in au) for x in ix}
for x in ix: fc.append(f"[{ix[x]}:a]aformat=channel_layouts=stereo,asplit={cnt[x]}"+"".join(f"[{x}{i}]" for i in range(cnt[x])))
sn=dict.fromkeys(ix,0)
for i,(x,a,b,at,sp) in enumerate(au):
    fc.append(f"[{x}{sn[x]}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.035}:d=0.035,atempo={sp},adelay={int(at*1000)}:all=1[q{i}]"); al.append(f"[q{i}]"); sn[x]+=1
fc.append("".join(al)+f"amix=inputs={len(al)}:normalize=0,alimiter=limit=0.89:level=0,apad=whole_dur={t},atrim=0:{t}[a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{S}/rep/one.mov","-i",f"{S}/out/b.wav","-i",f"{S}/out/c.wav","-i",f"{S}/out/n.wav","-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-crf","19","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart",f"{S}/rep/numbers.mp4"],check=True)
print(t)
