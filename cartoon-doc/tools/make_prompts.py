#!/usr/bin/env python3
"""Промпты картинок для каждой сцены.

python tools/make_prompts.py episodes/<тема>

Создаёт в папке эпизода:
  prompts.txt  — нумерованный список (удобно копировать в любой генератор)
  prompts.json — [{"file": "images/scene_001.png", "prompt": "..."}]
Картинки сохранять в episodes/<тема>/images/scene_001.png (или .jpg/.webp).
Анимированные клипы (image-to-video), если есть: episodes/<тема>/clips/scene_001.mp4
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ep = Path(sys.argv[1]).resolve()
    style = json.loads((ROOT / "style.json").read_text(encoding="utf-8"))
    script = json.loads((ep / "script.json").read_text(encoding="utf-8"))
    out, lines = [], []
    for i, s in enumerate(script["scenes"], 1):
        p = style["prompt_prefix"] + s["img"].rstrip(".") + "." + style["prompt_suffix"]
        f = f"images/scene_{i:03d}.png"
        out.append({"file": f, "prompt": p, "text": s["t"], "caption": s.get("cap", "")})
        lines.append(f"### scene_{i:03d}\n{p}\n")
    (ep / "prompts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (ep / "prompts.txt").write_text("\n".join(lines), encoding="utf-8")
    (ep / "images").mkdir(exist_ok=True)
    print(f"{len(out)} промптов -> {ep/'prompts.txt'}")


if __name__ == "__main__":
    main()
