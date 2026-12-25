import sherpa_onnx as s, soundfile as sf
d="tts/kokoro-int8-en-v0_19/"
c=s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=d+"model.int8.onnx",voices=d+"voices.bin",tokens=d+"tokens.txt",data_dir=d+"espeak-ng-data"),num_threads=4))
t=s.OfflineTts(c)
import numpy as np
def trim(x):
    x=np.array(x); i=np.where(abs(x)>.012)[0]; return x[max(0,i[0]-600):i[-1]+1500]
S={2:("seventy-five thousand dollars","three hundred thirty thousand dollars","two hundred fifty thousand dollars"),
3:("one hundred thousand dollars","four hundred fifty-five thousand dollars","four hundred thousand dollars"),
4:("one hundred twenty thousand dollars","five hundred sixty thousand dollars","five hundred ten thousand dollars"),
5:("one hundred fifty thousand dollars","seven hundred ten thousand dollars","six hundred eighty thousand dollars")}
for k,(a,b,e) in S.items():
    for n,x in (("a",f"If you make {a} a year, you can get approved for {b}."),("b",f"With the car payment? Only {e}.")):
        r=t.generate(x,sid=6,speed=1.3); sf.write(f"tts/s{k}{n}.wav",trim(r.samples),r.sample_rate); print(k,n,len(trim(r.samples))/r.sample_rate)
r=t.generate("Want to know your number? Comment ready, and let's run it.",sid=6,speed=1.12); sf.write("tts/cta.wav",trim(r.samples),r.sample_rate); print(len(trim(r.samples))/r.sample_rate)
