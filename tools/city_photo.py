#!/usr/bin/env python3
"""Tạo ảnh biểu tượng thành phố: cắt khung 16:9 và in một màu mực theo data/city-themes.yaml.

Dùng: python tools/city_photo.py <id thành phố> <ảnh gốc tải từ trang nguồn>
"""
import os, sys, yaml
from PIL import Image, ImageColor, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = (1400, 788)


def main(cid, src):
    t = yaml.safe_load(open(os.path.join(ROOT, "data", "city-themes.yaml"), encoding="utf-8"))[cid]
    im = Image.open(src)
    im.draft("RGB", (SIZE[0] * 2, SIZE[1] * 2))
    im = ImageOps.exif_transpose(im).convert("RGB")
    l, tp, r, b = t["photo"]["crop"]
    im = im.crop((round(l * im.width), round(tp * im.height), round(r * im.width), round(b * im.height)))
    im = ImageOps.fit(im, SIZE, Image.LANCZOS, centering=(0.5, 0.5))
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=1)
    ink = ImageColor.getrgb(t["ink"])
    out = ImageOps.colorize(g, tuple(int(c * 0.4) for c in ink), (250, 249, 246), mid=ink, midpoint=105)
    dst = os.path.join(ROOT, "photos", "thanh-pho", f"{cid}.jpg")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    out.save(dst, quality=80, progressive=True, optimize=True)
    print(dst, os.path.getsize(dst) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
