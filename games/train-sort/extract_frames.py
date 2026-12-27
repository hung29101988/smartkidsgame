#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
由故事影片抽 4 格做卡（768×768 jpg）。
1) 睇 contact sheet 揀時間點：
     python3 extract_frames.py sheet road            # → img/_video/road_sheet.jpg（每 0.5 秒一格，有時間標）
2) 抽格 + 裁正方形：
     python3 extract_frames.py cut road 1.0:0.50 3.5:0.45 5.2:0.5 8.8:0.55
   每個參數 = 秒數:裁切中心 x（0–1，佔畫面闊度比例；省略 = 0.5）
   可再加 @zoom，例如 8.8:0.55@1.2（1.2 = 拉近 1.2 倍）
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
VID = os.path.join(IMG, "_video")
OUT = 768


def grab(video, t):
    fd, p = tempfile.mkstemp(suffix=".png"); os.close(fd)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", video,
                    "-frames:v", "1", p], check=True)
    im = Image.open(p).convert("RGB"); os.unlink(p)
    return im


def duration(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", video], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def sheet(sid, step=0.5, cols=5, tw=360):
    video = os.path.join(VID, sid + ".mp4")
    d = duration(video)
    ts = [round(i * step, 2) for i in range(int(d / step) + 1) if i * step < d - 0.05]
    thumbs = []
    for t in ts:
        im = grab(video, t)
        im = im.resize((tw, int(im.height * tw / im.width)))
        ImageDraw.Draw(im).rectangle([0, 0, 64, 24], fill="black")
        ImageDraw.Draw(im).text((6, 5), "%.1fs" % t, fill="yellow")
        thumbs.append(im)
    th = thumbs[0].height
    rows = (len(thumbs) + cols - 1) // cols
    s = Image.new("RGB", (cols * tw, rows * th), "white")
    for i, im in enumerate(thumbs):
        s.paste(im, ((i % cols) * tw, (i // cols) * th))
    dst = os.path.join(VID, sid + "_sheet.jpg")
    s.save(dst, quality=85)
    print("duration %.2fs, %d frames →" % (d, len(ts)), dst)


def cut(sid, specs):
    video = os.path.join(VID, sid + ".mp4")
    for i, spec in enumerate(specs, 1):
        zoom = 1.0
        if "@" in spec:
            spec, z = spec.split("@"); zoom = float(z)
        t, _, cx = spec.partition(":")
        cx = float(cx) if cx else 0.5
        im = grab(video, float(t))
        side = int(min(im.width, im.height) / zoom)
        x0 = int(cx * im.width - side / 2)
        x0 = max(0, min(im.width - side, x0))
        y0 = (im.height - side) // 2 if zoom == 1.0 else max(0, im.height - side)  # 拉近時貼底（保留雙腳/地面）
        card = im.crop((x0, y0, x0 + side, y0 + side)).resize((OUT, OUT), Image.LANCZOS)
        card = ImageEnhance.Color(card).enhance(1.08)
        card = ImageEnhance.Contrast(card).enhance(1.04)
        dst = os.path.join(IMG, "%s%d.jpg" % (sid, i))
        card.save(dst, quality=88)
        print("✅", dst, "← %.2fs cx=%.2f zoom=%.2f" % (float(t), cx, zoom))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, sid = sys.argv[1], sys.argv[2]
    if cmd == "sheet":
        sheet(sid)
    elif cmd == "cut" and len(sys.argv) == 7:
        cut(sid, sys.argv[3:])
    else:
        sys.exit(__doc__)
