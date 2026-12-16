# Сборка anim.html: подставляет в anim_tpl.html сцены и тайминги.
# Если есть timings.json и dialog.wav — берёт настоящие, иначе черновые (для кадров на одобрение).
import json, os, sys, wave, struct
here = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(f'{here}/lines.json'))
scenes = json.load(open(f'{here}/scenes.json'))
assert len(lines) == len(scenes)
fps = 30
if os.path.exists(f'{here}/timings.json'):
    T = json.load(open(f'{here}/timings.json'))
    segs = [{'who': x['who'], 's': x['start'], 'e': x['end']} for x in T]
else:  # черновик: ~15 символов в секунду
    t, segs = 0.1, []
    for who, txt in lines:
        d = len(txt) / 15
        segs.append({'who': who, 's': round(t, 3), 'e': round(t + d, 3)}); t += d + 0.35
dur = segs[-1]['e'] + 1.6
n = int(dur * fps)
env = [0.0] * n
wav = f'{here}/dialog.wav'
if os.path.exists(wav):
    import numpy as np, subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    hop = 16000 // fps
    rms = [float(np.sqrt((a[i*hop:(i+1)*hop] ** 2).mean() + 1e-12)) for i in range(n)]
    ref = sorted(rms)[int(n * 0.9)] or 1
    env = [round(min(1.0, r / ref * 1.1), 3) for r in rms]
else:
    for s in segs:
        for f in range(int(s['s'] * fps), int(s['e'] * fps)):
            env[f] = 0.6 if (f // 4) % 2 else 0.1
D = {'fps': fps, 'n': n, 'dur': dur, 'env': env, 'lines': segs}
html = open(f'{here}/anim_tpl.html').read().replace('__D__', json.dumps(D)).replace('__LINES__', json.dumps(scenes, ensure_ascii=False))
open(f'{here}/anim.html', 'w').write(html)
print('frames', n, 'dur', round(dur, 2))
