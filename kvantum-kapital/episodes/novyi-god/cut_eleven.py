# Нарезка двух дорожек ElevenLabs (voice/ded.mp3, voice/sneg.mp3) на реплики voice/lNN.wav
# по пословным таймкодам, склейка в dialog.wav/dialog.mp3 (−14 LUFS) и timings.json.
import json, subprocess, os
here = os.path.dirname(os.path.abspath(__file__)); V = f'{here}/voice'
L = json.load(open(f'{here}/lines.json'))
# (начало, конец) реплик в каждой дорожке; где смех/усмешка — начало с тега, чтобы смех попал в реплику
SEG = {'R': [(0.10,2.90),(3.24,4.80),(5.10,13.60),(13.93,22.00),(22.20,25.75),(25.95,30.70),(30.95,36.00),(36.45,41.35),(41.40,44.75),(45.00,49.60),(49.73,51.88),(52.08,53.12)],
       'G': [(0.10,1.75),(2.30,3.92),(4.74,5.52),(6.25,10.00),(10.62,11.84),(12.72,14.00),(14.74,16.72),(17.58,19.28),(20.18,21.60),(22.50,24.12),(24.50,26.00)]}
src = {'R': f'{V}/ded.mp3', 'G': f'{V}/sneg.mp3'}
k = {'R': 0, 'G': 0}; parts = []; tim = []; t = 0.0; prev = None
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
for i, (w, txt) in enumerate(L):
    a, b = SEG[w][k[w]]; k[w] += 1
    out = f'{V}/l{i:02d}.wav'
    subprocess.run(['ffmpeg','-y','-v','error','-i',src[w],'-ss',str(a),'-to',str(b),'-af','afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse','-ar','44100','-ac','1',out], check=True)
    gap = 0.12 if i == 0 else (0.35 if w != prev else 0.25)
    g = f'{V}/gap{i:02d}.wav'
    subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t',str(gap),g], check=True)
    t += gap; d = dur(out)
    tim.append({'i': i, 'who': w, 'text': txt, 'start': round(t, 3), 'end': round(t + d, 3)}); t += d
    parts += [g, out]; prev = w
tail = f'{V}/tail.wav'; subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','1.6',tail], check=True); parts.append(tail)
open(f'{V}/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{V}/list.txt','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','44100',f'{here}/dialog.wav'], check=True)
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{here}/dialog.wav','-b:a','192k',f'{here}/dialog.mp3'], check=True)
for p in parts:
    if os.path.basename(p).startswith(('gap','tail')): os.remove(p)
os.remove(f'{V}/list.txt')
json.dump(tim, open(f'{here}/timings.json','w'), ensure_ascii=False, indent=1)
print('длительность', round(dur(f'{here}/dialog.wav'), 1), 'с')
