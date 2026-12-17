#!/usr/bin/env python3
"""Генерирует 3D-картинки (WebP) и озвучку (OGG) для игры.

  python3 tools/make_assets.py --emoji <папка 3D WebP @lobehub/fluent-emoji-3d/assets> \
      --upscaler <RealESRGAN_x4plus_anime_6B.onnx> --voice <ru_RU-irina-medium.onnx>

Картинки: Microsoft Fluent Emoji 3D (MIT), увеличены нейросетью Real-ESRGAN (BSD-3) до 768 px;
для цветов 3D-шарик перекрашивается в нужный цвет.
Озвучка: Piper TTS (офлайн), русский голос ru_RU-irina-medium.
"""
import argparse
import colorsys
import glob
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from items import BALLOON, CATEGORIES, UI_ICONS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "app", "assets")
IMG = os.path.join(ASSETS, "img")
AUD = os.path.join(ASSETS, "audio")
SIZE = 768

PHRASES = {
    "hello": "Привет! Давай играть и учиться!",
    "repeat": "Повтори!",
    "good1": "Молодец!",
    "good2": "Умница!",
    "good3": "Отлично!",
    "good4": "Правильно!",
    "retry": "Попробуй ещё раз!",
    "finish": "Ура! Все картинки пройдены! Молодец!",
}


# TTS talaffuzi noto'g'ri bo'lgan so'zlar uchun maxsus yozilish (ekranda asl so'z ko'rsatiladi)
SAY = {"wild_lion": "Лэв."}


class Upscaler:
    def __init__(self, path):
        import onnxruntime as ort
        self.s = ort.InferenceSession(path, providers=["CPUExecutionProvider"])

    def rgb(self, arr):  # HxWx3 uint8 -> 4H x 4W x 3 uint8
        x = arr.astype(np.float32).transpose(2, 0, 1)[None] / 255.0
        y = self.s.run(None, {"input": x})[0][0]
        return (np.clip(y, 0, 1).transpose(1, 2, 0) * 255 + 0.5).astype(np.uint8)


def load_emoji(folder, cp):
    files = glob.glob(os.path.join(folder, cp + ".webp")) + glob.glob(os.path.join(folder, cp + "-fe0f.webp"))
    if not files:
        raise FileNotFoundError(cp)
    return Image.open(files[0]).convert("RGBA")


def upscale(up, im, size):
    """RGB — нейросетью (на белом фоне), альфа — плавной интерполяцией."""
    w, h = im.size
    pad = 8
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (255, 255, 255, 0))
    canvas.paste(im, (pad, pad))
    white = Image.new("RGBA", canvas.size, (255, 255, 255, 255))
    rgb = np.array(Image.alpha_composite(white, canvas).convert("RGB"))
    big = Image.fromarray(up.rgb(rgb))
    alpha = canvas.getchannel("A").resize(big.size, Image.LANCZOS)
    big.putalpha(alpha)
    s = 4
    big = big.crop((pad * s, pad * s, (w + pad) * s, (h + pad) * s))
    return big.resize((size, size), Image.LANCZOS)


def recolor_balloon(im, color):
    """Перекрашивает красный 3D-шарик, сохраняя объём (тени и блики)."""
    a = np.array(im).astype(np.float32) / 255.0
    rgb, al = a[..., :3], a[..., 3:]
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in rgb.reshape(-1, 3)]).reshape(rgb.shape)
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    body = ((hue < 0.1) | (hue > 0.72)) & (sat > 0.2)
    ref = np.median(val[body & (al[..., 0] > 0.9)])
    shade = val / ref  # 1 = основной тон, <1 тень, >1 блик
    t = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
    lum = 0.3 * t[0] + 0.59 * t[1] + 0.11 * t[2]
    if lum > 0.9:  # белый: делаем светло-серую тень, чтобы был виден объём
        base = np.clip(0.93 * shade[..., None] ** 1.3, 0, 1) * np.ones(3)
    else:
        base = t[None, None, :] * np.minimum(shade, 1.0)[..., None]
    # блики: смешиваем с белым там, где исходный шарик светлее основного тона или менее насыщен
    hl = np.clip((shade - 1.0) * 1.5, 0, 1) + np.clip((0.75 - sat) * 1.2, 0, 1) * (val > ref)
    hl = np.clip(hl, 0, 1)[..., None]
    if lum < 0.2:
        hl = hl * 0.6
    new = base * (1 - hl) + hl
    out = np.where(body[..., None], new, rgb)
    res = np.concatenate([out, al], axis=-1)
    return Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def save(im, name):
    im.save(os.path.join(IMG, name + ".webp"), "WEBP", quality=88, method=6)


def tts(text, out_ogg, voice, tmpdir):
    wav = os.path.join(tmpdir, "t.wav")
    subprocess.run([sys.executable, "-m", "piper", "-m", voice, "-f", wav,
                    "--length-scale", "1.12", "--sentence-silence", "0.15"],
                   input=text.encode(), check=True, capture_output=True)
    af = ("silenceremove=start_periods=1:start_threshold=-45dB,"
          "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "adelay=60,loudnorm=I=-16:TP=-1.5,apad=pad_dur=0.12")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", af, "-ar", "22050", "-ac", "1",
                    "-c:a", "libvorbis", "-q:a", "4", out_ogg], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emoji", required=True)
    ap.add_argument("--upscaler", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--skip-audio", action="store_true")
    ap.add_argument("--skip-images", action="store_true")
    ap.add_argument("--only", nargs="*", help="faqat shu ovoz kalitlarini qayta yaratish")
    a = ap.parse_args()
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(AUD, exist_ok=True)
    up = None if a.skip_images else Upscaler(a.upscaler)
    cache = {}

    def big(cp):
        if cp not in cache:
            cache[cp] = upscale(up, load_emoji(a.emoji, cp), SIZE)
        return cache[cp]

    catalog, speech = [], dict(PHRASES)
    for cid, title, icon, bg, items in CATEGORIES:
        if up:
            save(big(icon).resize((384, 384), Image.LANCZOS), f"cat_{cid}")
        speech[f"cat_{cid}"] = title + "!"
        entries = []
        for iid, name, src in items:
            key = f"{cid}_{iid}"
            if up:
                save(recolor_balloon(big(BALLOON), src) if src.startswith("#") else big(src), key)
                print("img", key, flush=True)
            speech[key] = SAY.get(key, name + ".")
            entries.append({"id": key, "name": name})
        catalog.append({"id": cid, "title": title, "color": bg, "items": entries})

    if up:
        for key, cp in UI_ICONS.items():
            save(big(cp).resize((256, 256), Image.LANCZOS), key)

    with open(os.path.join(ASSETS, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=1)

    if not a.skip_audio:
        with tempfile.TemporaryDirectory() as tmp:
            for key, text in speech.items():
                if a.only and key not in a.only:
                    continue
                tts(text, os.path.join(AUD, key + ".ogg"), a.voice, tmp)
                print("audio", key, text, flush=True)
    print("done:", sum(len(c["items"]) for c in catalog), "items")


if __name__ == "__main__":
    main()
