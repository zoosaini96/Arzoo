"""usage: fixvoice.py WORKSPACE - tighten the drawn-out 'paindi hai' and match c5/c6 tone to the main mic"""
import numpy as np,wave,sys,subprocess
S=sys.argv[1]; sr=48000; bands=[60,100,150,220,320,450,650,900,1300,1900,2700,3900,5500,8000,12000,16000]
def L(p): w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
def save(p,x):
    w=wave.open(p,"wb"); w.setparams((1,2,sr,0,"NONE","")); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
# 1) remove 0.2 s of steady hum, pitch-aligned, 15 ms crossfade
x=L(f"{S}/tr/r1.wav"); o=int(24.3*sr); i0=int(24.5*sr); n=int(.015*sr); ref=x[o:o+n]
c=[np.dot(ref,x[i0+k:i0+k+n])/np.linalg.norm(x[i0+k:i0+k+n]) for k in range(-250,251)]; k=int(np.argmax(c))-250
print("splice corr",round(max(c)/np.linalg.norm(ref),3),"shift ms",round(k/48,2)); r=np.linspace(0,1,n)
mid=ref*(1-r)+x[i0+k:i0+k+n]*r; sil=int(24.85*sr); y=np.concatenate([x[:o],mid,x[i0+k+n:]])
adj=(len(x)-int(.2*sr))-len(y); p=sil-int(.2*sr)              # keep length exact inside the silence
y=np.concatenate([y[:p],np.zeros(adj),y[p:]]) if adj>0 else np.concatenate([y[:p],y[p-adj:]]); save(f"{S}/src/c1e.wav",y)
# 2) tone match
def spec(x,a,b):
    x=x[int(a*sr):int(b*sr)]; N=4096; P=np.array([np.abs(np.fft.rfft(x[i:i+N]*np.hanning(N)))**2 for i in range(0,len(x)-N,N//2)]); e=P.sum(1); f=np.fft.rfftfreq(N,1/sr)
    B=lambda M:np.array([10*np.log10(M[(f>=p)&(f<q)].sum()+1e-12) for p,q in zip(bands,bands[1:])]); v=B(P[e>np.percentile(e,95)*.02].mean(0)); q=B(P[e<np.percentile(e,8)].mean(0)); t=10*np.log10((10**(v/10)).sum()); return v-t,q-t,t
a,_,la=spec(x,0,32.5); b,_,lb=spec(L(f"{S}/tr/r4.wav"),.4,6.4); ref=(a+b)/2; mid=[int((p*q)**.5) for p,q in zip(bands,bands[1:])]
for nme,s,e in (("5",.1,3.7),("6",.4,8.3)):
    g=np.zeros(len(mid)); src=f"{S}/tr/r{nme}.wav"; out=f"{S}/src/c{nme}e.wav"; vol=0
    for it in range(5):
        G=";".join(f"entry({m},{v:.2f})" for m,v in zip(mid,g)); G=f"entry(20,{g[0]:.2f});"+G+f";entry(20000,{g[-1]:.2f})"
        subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-af",f"afftdn=nr=16:nf=-52:tn=1,firequalizer=gain_entry='{G}',volume={vol:.2f}dB","-ac","1","-ar","48000",out],check=True)
        v,q,l=spec(L(out),s,e); d=ref-v
        if it<4: g=np.clip(g+np.convolve(np.r_[d[0],d,d[-1]],[.2,.6,.2],"valid")*.9,-26,8); vol+=(la+lb)/2-l
    print("clip",nme,"remaining tone difference dB",d.round(1),"\n  noise",q.round(0),"level diff",round((la+lb)/2-l,1))
