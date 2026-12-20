#!/usr/bin/env python3
"""Рендер процедурной анимации эпизода в clips/scene_NNN.mp4 (их подхватывает assemble.py).

python tools/render_anim.py episodes/<тема> --preview            # стоп-кадры -> anim_preview/ + лист sheet_N.jpg
python tools/render_anim.py episodes/<тема> [--scenes 1-20] [-j 4] # клипы под длину озвучки voice/sNNN.*

Раскадровка — episodes/<тема>/anim.py (список S, по сцене на строку script.json).
"""
import argparse
import importlib.util
import json
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stickanim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load(ep):
    spec = importlib.util.spec_from_file_location("anim", ep / "anim.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.S


def dur_of(ep, i, text, style):
    for e in (".wav", ".mp3"):
        f = ep / "voice" / f"s{i:03d}{e}"
        if f.exists():
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                               capture_output=True, text=True, check=True)
            return float(r.stdout.strip()) + style["video"]["gap_sec"]
    return max(1.2, len(re.findall(r"\w+", text)) / style["video"]["words_per_sec_ru"]) + style["video"]["gap_sec"]


def job(args):
    ep, i, spec, d, preview = args
    if preview:
        out = ep / "anim_preview" / f"scene_{i:03d}.png"
        stickanim.render(spec, d, None, preview_png=str(out))
    else:
        out = ep / "clips" / f"scene_{i:03d}.mp4"
        stickanim.render(spec, d + 0.1, str(out))
    return i, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--scenes", default="")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("-j", type=int, default=3)
    a = ap.parse_args()
    ep = Path(a.episode).resolve()
    style = json.loads((ROOT / "style.json").read_text(encoding="utf-8"))
    script = json.loads((ep / "script.json").read_text(encoding="utf-8"))["scenes"]
    S = load(ep)
    assert len(S) == len(script), f"anim.py: {len(S)} сцен, script.json: {len(script)}"
    idx = list(range(1, len(S) + 1))
    if a.scenes:
        idx = []
        for part in a.scenes.split(","):
            if "-" in part:
                x, y = part.split("-"); idx += range(int(x), int(y) + 1)
            else:
                idx.append(int(part))
    (ep / ("anim_preview" if a.preview else "clips")).mkdir(exist_ok=True)
    jobs = [(ep, i, S[i - 1], dur_of(ep, i, script[i - 1]["t"], style), a.preview) for i in idx]
    with Pool(a.j) as p:
        for i, d in p.imap_unordered(job, jobs):
            print(f"{i:03d} {d:.2f}s", flush=True)
    if a.preview:
        from PIL import Image, ImageDraw
        files = [ep / "anim_preview" / f"scene_{i:03d}.png" for i in idx]
        for k in range(0, len(files), 20):
            chunk = files[k:k + 20]
            sheet = Image.new("RGB", (4 * 480, 5 * 270))
            for n, f in enumerate(chunk):
                im = Image.open(f).convert("RGB").resize((480, 270))
                ImageDraw.Draw(im).text((8, 6), f.stem[-3:], fill=(255, 255, 0))
                sheet.paste(im, ((n % 4) * 480, (n // 4) * 270))
            sheet.save(ep / "anim_preview" / f"sheet_{k // 20 + 1}.jpg", quality=85)


if __name__ == "__main__":
    main()
