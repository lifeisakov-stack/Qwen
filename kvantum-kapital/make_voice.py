# Озвучка диалога Рома/Тим — Qwen3-TTS 1.7B Base (GPU, если есть; иначе CPU)
# python make_voice.py episodes/<тема>/lines.json [номера реплик...]
import os, sys, json, glob, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
HERE = os.path.dirname(os.path.abspath(__file__))
lines_path = os.path.abspath(sys.argv[1]); only = [int(x) for x in sys.argv[2:]]
out = os.path.join(os.path.dirname(lines_path), "voice"); os.makedirs(out, exist_ok=True)
dev = "cuda:0" if torch.cuda.is_available() else "cpu"
repo = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
snap = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots/*"))
m = Qwen3TTSModel.from_pretrained(snap[0] if snap else repo, device_map=dev, dtype=torch.bfloat16)
V = json.load(open(os.path.join(HERE, "voices", "voices.json"), encoding="utf-8"))
P = {k: m.create_voice_clone_prompt(os.path.join(HERE, "voices", v["file"]), v["text"]) for k, v in V.items()}
L = json.load(open(lines_path, encoding="utf-8"))
for i, (who, text) in enumerate(L):
    if only and i not in only: continue
    t = time.time(); w, sr = m.generate_voice_clone(text=text, language="Russian", voice_clone_prompt=P[who])
    sf.write(os.path.join(out, f"l{i:02d}.wav"), w[0].astype("float32"), sr)
    print(f"{i} {who} {time.time()-t:.1f}s {text}", flush=True)
