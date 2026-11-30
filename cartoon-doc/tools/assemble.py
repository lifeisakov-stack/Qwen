#!/usr/bin/env python3
"""Сборка видео формата cartoon-doc.

python tools/assemble.py episodes/<тема>                  # полное видео -> <тема>.mp4
python tools/assemble.py episodes/<тема> --scenes 1-12    # кусок (для проверки)
python tools/assemble.py episodes/<тема> --frames         # только стоп-кадры с титрами на утверждение

Для каждой сцены берётся (по приоритету):
  clips/scene_NNN.mp4   — анимированный клип (image-to-video), обрезается/зацикливается под длину фразы
  images/scene_NNN.*    — картинка, к ней «камера»: медленный наезд/отъезд/панорама (Ken Burns)
  (нет ничего)          — тёмная карточка-заглушка с текстом сцены (аниматик)
Длина сцены = длина озвучки voice/sNNN.(wav|mp3) + пауза; без озвучки — оценка по числу слов.
Титр (поле "cap") — крупный белый текст с чёрной обводкой внизу по центру, как в референсе.
Склейки — жёсткие, без переходов. Фоновой музыки в референсе нет; можно добавить --music file.mp3 (тихо).
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sh(cmd):
    subprocess.run(cmd, check=True)


def dur(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def find(folder, stem, exts):
    for e in exts:
        p = folder / f"{stem}{e}"
        if p.exists():
            return p
    return None


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def camera(move, d, W, H, cam):
    """Плавная камера: масштаб по кадру (eval=frame) + кроп. Возвращает цепочку фильтров."""
    z0, z1, pr = cam["zoom_from"], cam["zoom_to"], cam["pan_rel"]
    BW, BH = int(W * 1.5), int(H * 1.5)
    e = f"(0.5-0.5*cos(PI*min(t/{d:.3f}\\,1)))"
    if move in ("in", "in_up"):
        z = f"({z0}+({z1}-{z0})*{e})"
    elif move == "out":
        z = f"({z1}-({z1}-{z0})*{e})"
    else:
        z = f"{1 + pr * 1.2:.3f}"
    fx, fy = "0.5", "0.5"
    if move == "pan_right":
        fx = e
    elif move == "pan_left":
        fx = f"(1-{e})"
    elif move == "in_up":
        fy = f"(0.6-0.2*{e})"
    return (f"scale={BW}:{BH}:force_original_aspect_ratio=increase,crop={BW}:{BH},"
            f"scale=w='trunc({BW}*{z}/2)*2':h='trunc({BH}*{z}/2)*2':eval=frame:flags=bicubic,"
            f"crop={BW}:{BH}:x='(iw-{BW})*{fx}':y='(ih-{BH})*{fy}',scale={W}:{H}:flags=lanczos")


def caption_filter(cap, style, lang, W, H):
    c = style["caption"]
    font = ROOT / (c["font_ru"] if lang == "ru" else c["font_en"])
    text = cap.upper() if c.get("uppercase") else cap
    size = int(H * c["size_rel"])
    bw = max(2, int(H * c["border_rel"]))
    bottom = int(H * c["bottom_rel"])
    return (f"drawtext=fontfile='{font}':text='{esc(text)}':fontsize={size}:fontcolor={c['color']}"
            f":borderw={bw}:bordercolor={c['border']}:x=(w-text_w)/2:y=h-text_h-{bottom}")


def placeholder(text, out, W, H, style, lang):
    font = ROOT / style["caption"]["font_ru" if lang == "ru" else "font_en"]
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) > 38:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    dt = ",".join(
        f"drawtext=fontfile='{font}':text='{esc(l)}':fontsize={H//22}:fontcolor=0xd8d2c4:x=(w-text_w)/2:y=h/2-{len(lines)*H//40}+{k*H//20}"
        for k, l in enumerate(lines))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x2b2f33:s={W}x{H}", "-frames:v", "1",
        "-vf", "noise=alls=8:allf=t," + dt, str(out)])


def parse_range(r, n):
    if not r:
        return list(range(1, n + 1))
    out = []
    for part in r.split(","):
        if "-" in part:
            a, b = part.split("-"); out += range(int(a), int(b) + 1)
        else:
            out.append(int(part))
    return [i for i in out if 1 <= i <= n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--scenes", default="")
    ap.add_argument("--frames", action="store_true")
    ap.add_argument("--music", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    ep = Path(a.episode).resolve()
    style = json.loads((ROOT / "style.json").read_text(encoding="utf-8"))
    script = json.loads((ep / "script.json").read_text(encoding="utf-8"))
    lang = script.get("lang", "ru")
    V = style["video"]; W, H, FPS = V["w"], V["h"], V["fps"]
    wps = V["words_per_sec_ru" if lang == "ru" else "words_per_sec_en"]
    scenes = script["scenes"]
    idx = parse_range(a.scenes, len(scenes))
    cycle = style["camera"]["cycle"]

    tmp = Path(tempfile.mkdtemp(prefix="cdoc_"))
    if a.frames:
        fr = ep / "frames"; fr.mkdir(exist_ok=True)

    segs, audio = [], []
    for k, i in enumerate(idx):
        s = scenes[i - 1]
        stem = f"scene_{i:03d}"
        vf = find(ep / "voice", f"s{i:03d}", [".wav", ".mp3"])
        d = (dur(vf) if vf else max(1.2, len(re.findall(r"\w+", s["t"])) / wps)) + V["gap_sec"]
        clip = find(ep / "clips", stem, [".mp4", ".mov", ".webm"])
        img = find(ep / "images", stem, [".png", ".jpg", ".jpeg", ".webp"])
        if not clip and not img:
            img = tmp / f"{stem}_ph.png"
            placeholder(s["t"], img, W, H, style, lang)
        cap = caption_filter(s["cap"], style, lang, W, H) if s.get("cap") else None

        if a.frames:
            src = img if img else clip
            chain = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}" + (f",{cap}" if cap else "")
            sh(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-frames:v", "1", "-vf", chain, str(fr / f"{stem}.jpg")])
            continue

        seg = tmp / f"{stem}.mp4"
        if clip:
            chain = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
            inp = ["-stream_loop", "-1", "-i", str(clip)]
        else:
            move = s.get("move") or cycle[k % len(cycle)]
            chain = f"{camera(move, d, W, H, style['camera'])},fps={FPS}"
            inp = ["-loop", "1", "-framerate", str(FPS), "-i", str(img)]
        if cap:
            chain += "," + cap
        chain += ",format=yuv420p,setsar=1"
        sh(["ffmpeg", "-v", "error", "-y", *inp, "-t", f"{d:.3f}", "-an", "-vf", chain,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-r", str(FPS), str(seg)])
        segs.append(seg)
        # аудио сцены, выровненное ровно под длину сегмента
        aseg = tmp / f"{stem}.wav"
        if vf:
            sh(["ffmpeg", "-v", "error", "-y", "-i", str(vf), "-af", f"apad,atrim=0:{d:.3f}", "-ar", "48000", "-ac", "2", str(aseg)])
        else:
            sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{d:.3f}", str(aseg)])
        audio.append(aseg)
        print(f"{i:03d} {d:5.2f}s {'clip' if clip else 'img '} {s.get('cap','')}", flush=True)

    if a.frames:
        print(f"Кадры -> {ep/'frames'}")
        return

    (tmp / "v.txt").write_text("".join(f"file '{p}'\n" for p in segs))
    (tmp / "a.txt").write_text("".join(f"file '{p}'\n" for p in audio))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "v.txt"), "-c", "copy", str(tmp / "v.mp4")])
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "a.txt"), "-c", "pcm_s16le", str(tmp / "a.wav")])
    out = Path(a.out) if a.out else ep / (ep.name + ("" if not a.scenes else "_part") + ".mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(tmp / "v.mp4"), "-i", str(tmp / "a.wav")]
    if a.music:
        cmd += ["-stream_loop", "-1", "-i", a.music, "-filter_complex",
                "[2:a]volume=0.08[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)]
    sh(cmd)
    print(f"Готово: {out} ({dur(out):.1f} сек)")


if __name__ == "__main__":
    main()
