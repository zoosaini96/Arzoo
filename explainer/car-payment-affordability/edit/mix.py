"""Her speech + ducked music + SFX -> final mp4"""
import json,subprocess,os,sys
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); tl=json.load(open(f"{S}/out/tl.json")); T=tl["TOTAL"]; C1,C2=tl["C1"],tl["C2"]
inp=[];fc=[];sp=[];n=0
def add(f,flt,lab):
    global n
    inp.extend(["-i",f]); fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,{flt}[{lab}]"); n+=1
ms=lambda t:int(max(t,0)*1000)
for f,L in (("b",C1),("c",C2)):   # clean and level each take once, then slice
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{S}/src/{f}.mov","-vn","-af",f"atrim=0:{L},highpass=f=85,afftdn=nf=-28,acompressor=threshold=-22dB:ratio=3:attack=5:release=90,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000",f"{S}/out/{f}.wav"],check=True)
for f,a,b,t in tl["AUD"]:
    add(f"{S}/out/{f}.wav",f"atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-.05}:d=0.05,adelay={ms(t)}:all=1",f"v{n}"); sp.append(f"[v{n-1}]")
for i,t in tl["NUMS"]: add(f"{S}/out/num{i}.wav",f"adelay={ms(t)}:all=1",f"v{n}"); sp.append(f"[v{n-1}]")
fc.append("".join(sp)+f"amix=inputs={len(sp)}:normalize=0,apad=whole_dur={T},atrim=0:{T},asplit[sp][key]")
add(f"{S}/dl/music/745.mp3",f"atrim=0:{T},loudnorm=I=-24:TP=-3,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={T-1.8}:d=1.8","m0")
fc.append("[m0][key]sidechaincompress=threshold=0.03:ratio=2.2:attack=60:release=500[mu]")
fx=[]
def sfx(i,t,v): add(f"{S}/dl/sfx/s{i}.mp3",f"volume={v},adelay={ms(t)}:all=1",f"x{n}"); fx.append(f"[x{n-1}]")
sfx(3005,0.02,.25)
for r,c,t in tl["REV"]: sfx({0:2357,1:2357,2:2357}[c],t-.03,{0:.1,1:.12,2:.12}[c])
for t in tl["LOSS"]: sfx(3005,t,.2)
sfx(951,tl["CM"],.22)
fc.append("[sp][mu]"+"".join(fx)+f"amix=inputs={2+len(fx)}:normalize=0:duration=first,volume=1.35,alimiter=limit=0.86:level=0,atrim=0:{T}[a]")
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-i",f"{S}/out/video.mp4","-filter_complex",";".join(fc),"-map",f"{n}:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",f"{S}/out/final.mp4"],check=True)
