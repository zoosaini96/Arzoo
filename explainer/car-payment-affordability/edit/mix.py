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
    add(f"{S}/out/{f}.wav",f"atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.03}:d=0.03,adelay={ms(t)}:all=1",f"v{n}"); sp.append(f"[v{n-1}]")
# recorded numbers: EQ toward the lav-mic tone, same loudness target
subprocess.run(["ffmpeg","-v","error","-y","-i",f"{S}/src/n.mov","-vn","-af","highpass=f=85,afftdn=nf=-30,equalizer=f=2200:t=q:w=1:g=-2,highshelf=f=4000:g=-5,highshelf=f=9000:g=-3,acompressor=threshold=-22dB:ratio=3:attack=5:release=90,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000",f"{S}/out/n.wav"],check=True)
for a,b,t in tl["NUM"]:
    add(f"{S}/out/n.wav",f"atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.04}:d=0.04,atempo={tl['SPEED']},adelay={ms(t)}:all=1",f"v{n}"); sp.append(f"[v{n-1}]")
fc.append("".join(sp)+f"amix=inputs={len(sp)}:normalize=0,apad=whole_dur={T},atrim=0:{T},asplit[sp][key]")
add(f"{S}/dl/music/745.mp3",f"atrim=0:{T},loudnorm=I=-24:TP=-3,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={T-1.8}:d=1.8","m0")
fc.append("[m0][key]sidechaincompress=threshold=0.03:ratio=3:attack=30:release=350[mu]")
fx=[]
def sfx(i,t,v): add(f"{S}/dl/sfx/s{i}.mp3",f"volume={v},adelay={ms(t)}:all=1",f"x{n}"); fx.append(f"[x{n-1}]")
sfx(3005,0.02,.5)
for r,c,t in tl["REV"]: sfx({0:2354,1:2357,2:2568}[c],t-.03,{0:.3,1:.4,2:.5}[c])
sfx(166,C1-.12,.25)
for t in tl["LOSS"]: sfx(3005,t,.45)
sfx(951,tl["CM"],.35)
fc.append("[sp][mu]"+"".join(fx)+f"amix=inputs={2+len(fx)}:normalize=0:duration=first,volume=1.35,alimiter=limit=0.86:level=0,atrim=0:{T}[a]")
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-i",f"{S}/out/video.mp4","-filter_complex",";".join(fc),"-map",f"{n}:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart",f"{S}/out/final.mp4"],check=True)
