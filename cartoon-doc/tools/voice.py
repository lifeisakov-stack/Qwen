#!/usr/bin/env python3
"""Озвучка диктора Qwen3-TTS — по одной фразе на сцену (можно продолжать после обрыва).

python tools/voice.py episodes/<тема>                 # CustomVoice, голос из script.json
python tools/voice.py episodes/<тема> --clone ref.wav --ref-text "текст образца"   # клон голоса (1.7B Base)
python tools/voice.py episodes/<тема> --only 5 6 7     # переозвучить отдельные сцены

Результат: episodes/<тема>/voice/s001.wav ... Сборка (assemble.py) берёт длительности из них.
Ударения: если слово звучит неправильно — замени его в script.json синонимом или перестрой фразу
и переозвучь только эту сцену через --only.
Озвучку ElevenLabs тоже можно: положи файлы voice/s001.mp3 ... — сборка подхватит.
"""
import argparse
import json
import os
from pathlib import Path

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

LANGS = {"ru": "Russian", "en": "English"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--clone", help="wav-образец голоса для клонирования (модель 1.7B Base)")
    ap.add_argument("--ref-text", default="", help="что сказано в образце")
    ap.add_argument("--only", nargs="*", type=int, default=[])
    ap.add_argument("--force", action="store_true", help="перезаписать готовые")
    a = ap.parse_args()

    ep = Path(a.episode).resolve()
    script = json.loads((ep / "script.json").read_text(encoding="utf-8"))
    lang = LANGS[script.get("lang", "ru")]
    vcfg = script.get("voice", {})
    out = ep / "voice"
    out.mkdir(exist_ok=True)
    dev = "cuda:0" if torch.cuda.is_available() else "cpu"

    if a.clone:
        m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map=dev, dtype=torch.bfloat16)
        prompt = m.create_voice_clone_prompt(a.clone, a.ref_text)
    else:
        m = Qwen3TTSModel.from_pretrained(os.environ.get("QWEN_TTS_CUSTOM", "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"), device_map=dev, dtype=torch.bfloat16)

    for i, s in enumerate(script["scenes"], 1):
        if a.only and i not in a.only:
            continue
        f = out / f"s{i:03d}.wav"
        if f.exists() and not (a.force or a.only):
            continue
        if a.clone:
            w, sr = m.generate_voice_clone(text=s["t"], language=lang, voice_clone_prompt=prompt)
        else:
            w, sr = m.generate_custom_voice(text=s["t"], language=lang,
                                            speaker=vcfg.get("speaker", "Ryan"),
                                            instruct=vcfg.get("instruct", ""))
        sf.write(f, w[0].astype("float32"), sr)
        print(f"{i:03d} {len(w[0]) / sr:.1f}s  {s['t']}", flush=True)


if __name__ == "__main__":
    main()
