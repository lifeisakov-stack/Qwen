# Склейка реплик в один трек + тайминги: python assemble_voice.py episodes/<тема>
import sys, os, json, numpy as np, soundfile as sf, librosa
ep = sys.argv[1]; L = json.load(open(os.path.join(ep, "lines.json"), encoding="utf-8"))
out = []; tim = []; t = 0; prev = None; sr = 24000
for i, (w, txt) in enumerate(L):
    a, sr = sf.read(os.path.join(ep, "voice", f"l{i:02d}.wav"))
    a, _ = librosa.effects.trim(a, top_db=35); a = a / (np.sqrt(np.mean(a**2)) + 1e-9) * 0.08
    gap = 0.12 if i == 0 else (0.35 if w != prev else 0.25)
    out.append(np.zeros(int(gap*sr))); t += gap
    tim.append({"i": i, "who": w, "text": txt, "start": round(t, 3), "end": round(t + len(a)/sr, 3)})
    out.append(a); t += len(a)/sr; prev = w
out.append(np.zeros(int(.6*sr))); y = np.concatenate(out); y = y/np.max(np.abs(y))*0.95
sf.write(os.path.join(ep, "dialog.wav"), y, sr)
json.dump(tim, open(os.path.join(ep, "timings.json"), "w"), ensure_ascii=False, indent=1)
os.system(f'ffmpeg -v error -y -i "{ep}/dialog.wav" -af loudnorm=I=-14:TP=-1.5 -ar 44100 -b:a 192k "{ep}/dialog.mp3"')
print("длительность", round(len(y)/sr, 1), "с")
