import whisper,json
m=whisper.load_model("small.en")
o={}
for k in ["s2a","s2b","s3a","s3b","s4a","s4b","s5a","s5b","cta"]:
    r=m.transcribe(f"tts/{k}.wav",word_timestamps=True,fp16=False); o[k]=[(w["word"],float(w["start"]),float(w["end"])) for s in r["segments"] for w in s["words"]]
    print(k,r["text"],[(w[0].strip(),round(w[1],2)) for w in o[k]][-3:])
json.dump(o,open("tts/w.json","w"))
