"""usage: mix.py WORKSPACE OUTNAME SEGMENT..."""
import subprocess,sys,json,re
S,name,*segs=sys.argv[1:]
SEG={"c1a_hook":("c1.mp4",0,5),"c1a":("c1.mp4",0,5),"c1b":("c1.mp4",5,17.0),"c1c":("c1e.wav",17.3,32.7),"c2":("c2.mov",.3,5),"c3":("c3.mov",.4,2.1),"c4":("c4.mp4",.4,6.4),"c5":("c5e.wav",.1,3.8),"c6":("c6e.wav",.3,8.5),"end":("c4.mp4",15.72,16.7)}
W,P,OK,NO,RISE,CH=("1489",.16),("2357",.26),("2870",.2),("2357",.28),("1489",.16),("951",.22)
SFX={"c1a_hook":[(0,"3005",.3)],"c1a":[],"c1b":[(5.0,*W),(6.35,*P),(8.3,*P),(11.0,*W),(12.2,*P),(13.46,*P)],
 "c1c":[(17.7,*W),(18.15,*P),(19.05,*P),(22.0,*NO),(26.2,*RISE),(28.8,*OK)],"c2":[(.55,"3005",.3),(2.75,*W)],"c3":[(.6,*OK)],
 "c4":[(.6,*W),(2.4,*P),(4.5,*P)],"c5":[(2.55,*P)],"c6":[(1.62,*P),(5.72,*P)],"end":[(16.4,*CH)]}
SFX["c1a"]=[(2.3,*W)]; SFX["c1a_hook"]+=[(2.3,*W)]
inp=[];fc=[];lab="";t0=0;ev=[];i=0
for s in segs:
    f,a,b=SEG[s]; d=round((b-a)*30)/30; full=6.0 if s=='end' else d
    if s=='end': E=t0+1.3
    if f: inp+=["-i",f"{S}/src/{f}"]; fc.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,afade=t=in:d=0.01,afade=t=out:st={b-a-.02}:d=0.02,apad=whole_dur={full}[p{i}]"); lab+=f"[p{i}]"; i+=1
    ev+=[(t0+max(0,x-a),k,v) for x,k,v in SFX[s]]; t0+=full
T=t0
fc.append(f"{lab}concat=n={i}:v=0:a=1,highpass=f=85,afftdn=nr=10:nf=-45,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2.5,acompressor=threshold=-28dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-2:LRA=6,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={T},asplit[sp][key]")
inp+=["-i",f"{S}/dl/music/m801.mp3"]
fc.append(f"[{i}:a]atrim=0:{T},aresample=48000,volume='if(lt(t,{E}),0.17,0.17+0.2*min(1,(t-{E})/0.6))':eval=frame,afade=t=in:d=0.5,afade=t=out:st={T-1.8}:d=1.8[m0];[m0][key]sidechaincompress=threshold=0.04:ratio=2.5:attack=30:release=350[mu]")
i+=1; mix="[sp][mu]"
for n,(t,k,v) in enumerate(ev): inp+=["-i",f"{S}/dl/sfx/s{k}.mp3"]; fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[x{n}]"); mix+=f"[x{n}]"; i+=1
fc.append(f"{mix}amix=inputs={len(ev)+2}:normalize=0:duration=first,atrim=0:{T}[a]")
raw=f"{S}/out/{name}.wav"
def R(*c):
    p=subprocess.run(["ffmpeg","-hide_banner","-y",*c],capture_output=True,text=True)
    if p.returncode: sys.exit("\n".join(l[:300] for l in p.stderr.splitlines() if not l.startswith(("  ","Input"))))
    return p.stderr
R(*inp,"-filter_complex",";".join(fc),"-map","[a]",raw)
I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",R("-i",raw,"-af","ebur128","-f","null","-"))[-1])
open(f"{S}/out/{name}.txt","w").write("".join(f"file '{S}/out/{s}.mp4'\n" for s in segs))
R("-f","concat","-safe","0","-i",f"{S}/out/{name}.txt","-i",raw,"-map","0:v","-map","1:a","-c:v","copy","-af",f"volume={-14-I}dB,alimiter=limit=.8:level=false","-c:a","aac","-b:a","192k","-ar","48000","-t",str(T),"-movflags","+faststart",f"{S}/out/{name}.mp4")
print(name,"T",T,"premaster",I)
