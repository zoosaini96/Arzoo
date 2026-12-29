"""Speak a hook line and write the audio plus phoneme timings.
usage: voice.py MODEL_DIR OUT_PREFIX VOICE SPEED "line" """
import sys, os, json, numpy as np, onnx, soundfile as sf
from onnx import helper, TensorProto
from kokoro_onnx import Kokoro
d, out, voice, speed, line = sys.argv[1:6]
timed = f"{d}/kokoro-timed.onnx"
if not os.path.exists(timed):
    m = onnx.load(f"{d}/kokoro-v1.0.onnx")
    # the model computes token durations internally: expose them as an output
    m.graph.node.append(helper.make_node("Cast", ["/encoder/Clip_output_0"], ["duration"], to=TensorProto.INT64))
    m.graph.output.append(helper.make_tensor_value_info("duration", TensorProto.INT64, None))
    onnx.save(m, timed)
k = Kokoro(timed, f"{d}/voices-v1.0.bin")
a, sr, tm = k.create_timed(line, voice=voice, speed=float(speed), lang="en-us")
a = a / np.abs(a).max() * 0.89
sf.write(out + ".wav", a, sr)
json.dump({"dur": len(a) / sr, "ph": [[t[0], t[1], t[2]] if isinstance(t, tuple) else [t.phoneme, t.start, t.end] for t in tm]},
          open(out + ".json", "w"), ensure_ascii=False)
print(line, round(len(a) / sr, 2), "s"); print(" ".join(f"{t[0]}@{t[1]:.2f}" if isinstance(t, tuple) else f"{t.phoneme}@{t.start:.2f}" for t in tm))
