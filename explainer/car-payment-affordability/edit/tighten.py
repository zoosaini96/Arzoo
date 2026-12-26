"""Income figures only: trim silence and shorten the drawn-out 'thousand' so it runs into 'a year'. Run after match.py."""
import soundfile as sf,numpy as np,subprocess,os
O=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/out"
for i,th in ((0,1.38),(3,.62),(6,.86),(9,.82)):          # th = where 'thousand' starts in num{i}.wav
    src=f"{O}/orig{i}.wav"
    if not os.path.exists(src): os.rename(f"{O}/num{i}.wav",src)
    x,sr=sf.read(src); n=int(.01*sr); e=np.array([np.sqrt((x[k:k+n]**2).mean()) for k in range(0,len(x)-n,n)]); on=np.where(e>10**(-27/20))[0]
    a=max(0,on[0]*n-int(.02*sr)); b=min(len(x),(on[-1]+1)*n+int(.015*sr)); c=int(th*sr)
    sf.write(f"{O}/h.wav",x[a:c],sr); sf.write(f"{O}/w.wav",x[c:b],sr)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{O}/w.wav","-af","atempo=1.32",f"{O}/w2.wav"],check=True)
    h=x[a:c]; w=sf.read(f"{O}/w2.wav")[0]; f=int(.012*sr); r=np.linspace(0,1,f)
    y=np.r_[h[:-f],h[-f:]*(1-r)+w[:f]*r,w[f:]]; g=int(.045*sr); y[-g:]*=np.linspace(1,0,g); y[:f]*=r
    sf.write(f"{O}/num{i}.wav",y,sr); print(i,"was",round(len(x)/sr,2),"now",round(len(y)/sr,2))
