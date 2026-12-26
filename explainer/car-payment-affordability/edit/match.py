"""Match the recorded numbers to the lav-mic takes: tone (smoothed spectrum), loudness per number, light room sound."""
import json,subprocess,os,numpy as np,soundfile as sf
from scipy.signal import stft,firwin2,fftconvolve,butter,sosfilt
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sr=48000; SP=1.08
def ff(i,o,af): subprocess.run(["ffmpeg","-v","error","-y","-i",i,"-vn","-ac","1","-ar","48000","-af",af,o],check=True)
base="highpass=f=85,afftdn=nf=-28,acompressor=threshold=-22dB:ratio=3:attack=5:release=90"
for f,L in(("b",5.6),("c",5.5)): ff(f"{S}/src/{f}.mov",f"{S}/out/{f}m.wav",f"atrim=0:{L},{base},loudnorm=I=-15:TP=-1.5:LRA=7")
ff(f"{S}/src/n.mov",f"{S}/out/nm.wav","highpass=f=85,afftdn=nf=-28")
ref=np.concatenate([sf.read(f"{S}/out/{f}m.wav")[0] for f in "bc"]); x=sf.read(f"{S}/out/nm.wav")[0]
def act(y):
    n=960; e=np.array([np.sqrt((y[i:i+n]**2).mean()) for i in range(0,len(y)-n,n)]); return 20*np.log10(e[e>e.max()*.1]).mean()
def spec(y):
    f,_,Z=stft(y,sr,nperseg=4096); P=abs(Z)**2; P=P[:,P.sum(0)>P.sum(0).max()*.02].mean(1)
    c=np.geomspace(90,14000,26); return c,10*np.log10([P[(f>q/1.19)&(f<q*1.19)].mean()+1e-15 for q in c])
c,A=spec(ref); _,Bq=spec(x); g=A-Bq; mid=(c>300)&(c<3000); g-=g[mid].mean(); g=np.convolve(np.pad(g,1,'edge'),[.25,.5,.25],'valid'); g=np.clip(g,-14,9)
print("EQ dB:",dict(zip(c.astype(int).tolist(),g.round(1).tolist())))
fr=np.r_[0,c,sr/2]; h=firwin2(2049,fr,10**(np.r_[g[0],g,g[-1]]/20),fs=sr); y=fftconvolve(x,h,'same')
sf.write(f"{S}/out/ny.wav",y*.7/abs(y).max(),sr); ff(f"{S}/out/ny.wav",f"{S}/out/nz.wav","loudnorm=I=-15:TP=-1.5,aresample=48000,"+base.split(',')[-1]); y=sf.read(f"{S}/out/nz.wav")[0]
T=act(ref)-.8
for i,(a,b) in enumerate(json.load(open(f"{S}/num.json"))):
    s=y[int(a*sr):int(b*sr)].copy(); n1,n2=int(.015*sr),int(.05*sr); s[:n1]*=np.linspace(0,1,n1); s[-n2:]*=np.linspace(1,0,n2)
    s*=10**((T-act(s))/20); pk=abs(s).max(); s=np.tanh(s/.85)*.85 if pk>.8 else s
    sf.write(f"{S}/out/t.wav",s,sr); ff(f"{S}/out/t.wav",f"{S}/out/num{i}.wav",f"atempo={SP}"); print(i,round(act(sf.read(f'{S}/out/num{i}.wav')[0]),1),"target",round(T,1),"dur",round(len(s)/sr/SP,2))
_,Q=spec(y); d=A-Q; print("remaining tone gap dB (300-8k):",round(float(np.abs((d-d[mid].mean())[(c>300)&(c<8000)]).mean()),1))
import librosa
for n,z in(("her clips",ref),("recording",x)):
    f0=librosa.pyin(librosa.resample(z,orig_sr=sr,target_sr=16000),fmin=80,fmax=400,sr=16000)[0]; print(n,"median pitch",round(float(np.nanmedian(f0))),"Hz")
