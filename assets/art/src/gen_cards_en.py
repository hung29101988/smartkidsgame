# 英文字卡 N班、K1–K3 嘅新圖（其餘借用中文字卡嘅圖，見各頁 deck 嘅 p）。用法：python3 gen_cards_en.py [大圖資料夾]
# 出去 games/flashcard-en-n|k1|k2|k3/img/<名>.jpg（768×1024）；大圖 = words.py 出嘅高清 PNG
import os, sys, math, random; sys.dont_write_bytecode = True
from cardkit import *

def plain(n, c, h=0, w=0, y=930, g=None, **o): k = Card("#ffffff", c, g); k.glow(384, 500, 320, a=170); return k.put(n, 384, y, h=h, w=w, **o)
def animal(n, s, x, h=700, floor="meadow", y=940): return Card().scene(s, floor=floor, y=690, x=x).put(n, 384, y, h=h)
def shape(P, c, bg, fy, rad=34):                                   # 形狀：立體邊＋笑臉。P = 多邊形點；fy = 塊面高度
    k = Card("#ffffff", bg); k.glow(384, 500, 330, a=170); dk = tuple(int(v * .68) for v in hexc(c)); lt = tuple(int(v + (255 - v) * .32) for v in hexc(c))
    def rnd(d, dx, dy, f, w): q = [((x + dx) * 3, (y + dy) * 3) for x, y in P]; d.polygon(q, fill=f); d.line(q + q[:2], fill=f, width=w * 3, joint="curve"); [d.ellipse((x - w*1.5, y - w*1.5, x + w*1.5, y + w*1.5), fill=f) for x, y in q]
    k.shape(lambda d: rnd(d, 0, 46, (40, 30, 80, 80), rad), 12)
    k.shape(lambda d: (rnd(d, 0, 26, dk + (255,), rad), rnd(d, 0, 0, hexc(c) + (255,), rad), rnd(d, 0, 0, lt + (255,), max(2, rad - 26))))
    def face(d):
        E = lambda x, y, a, b, f: d.ellipse([v * 3 for v in (x - a, y - b, x + a, y + b)], fill=f)
        for s in (-1, 1): E(384 + s * 72, fy, 29, 35, (30, 18, 16, 255)); E(384 + s * 72 + 10, fy - 13, 10, 11, (255, 255, 255, 255)); E(384 + s * 72 - 9, fy + 14, 5, 5, (255, 255, 255, 255)); E(384 + s * 128, fy + 46, 25, 15, (255, 120, 120, 170))
        d.arc([v * 3 for v in (350, fy + 12, 418, fy + 70)], 15, 165, fill=(90, 36, 24, 255), width=27)
    return k.shape(face)
snow = lambda k, n=70: rain_dots(k, n, (255, 255, 255, 235), 9)

def make():
    # ---- N班（0）；rabbit 同 K1 一樣 ----
    def hearts(k, P): g = lambda t: (16 * math.sin(t) ** 3 / 17, -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)) / 17); return k.shape(lambda d: [d.polygon([((x + g(i / 60 * math.tau)[0] * s) * 3, (y + g(i / 60 * math.tau)[1] * s) * 3) for i in range(60)], fill=(255, 63, 98, 255)) for x, y, s in P])
    k = Card().scene("meadow", y=660, x=.3); k.put("w-sister", 222, 920, h=470, flip=1); yield 0, "hello", k.put("w-brother", 552, 920, h=470)
    k = Card().scene("meadow", y=560, x=.6); k.shape(lambda d: (d.rectangle([0, 600 * 3, W * 3, 740 * 3], fill=(92, 98, 118, 255)), [d.rectangle([v * 3 for v in (x, 706, x + 70, 717)], fill=(255, 255, 255, 255)) for x in range(-20, 800, 140)])); k.put("w-bus", 560, 685, w=370); k.lines([[(250, 520), (340, 520)], [(220, 580), (330, 580)], [(260, 640), (340, 640)]], 14); yield 0, "bye", k.put("w-mother", 235, 1000, h=520)
    k = Card("#ffffff", "#ffd3e2", "#ffb3cc"); hearts(k, ((384, 120, 74), (240, 190, 38), (530, 190, 38))); k.put("w-mother", 205, 880, h=560); yield 0, "thanks", k.put("of-0-have", 566, 960, h=480)
    k = Card("#ffffff", "#ffc9c4", "#ffaaa2"); k.put("of-0-hurt", 384, 960, h=690); yield 0, "no", k.lines([[(320, 60), (448, 188)], [(448, 60), (320, 188)]], 40, (232, 50, 60, 255))
    yield 0, "rabbit", animal("w-rabbit", "meadow", .45, 760)
    # ---- K1 ----
    yield 1, "nose", plain("w-nose", "#ffd9b0", h=640, y=830)
    k = Card().scene("meadow", y=640, x=.2); k.put("w-father", 235, 800, h=470); k.put("w-mother", 535, 800, h=460); k.put("w-brother", 150, 985, h=340); k.put("w-sister", 620, 985, h=340); yield 1, "family", k.put("of-0-win", 384, 995, h=350)
    k = Card().scene("meadow", y=560, x=.3); k.shape(lambda d: (d.ellipse([v * 3 for v in (-120, 700, 888, 1180)], fill=(92, 190, 240, 255)), [d.ellipse([v * 3 for v in (384 - r, 915 - r * .16, 384 + r, 915 + r * .16)], outline=(255, 255, 255, 200), width=18) for r in (250, 340)])); yield 1, "duck", k.put("w-duck", 384, 930, h=680, shadow=0)
    yield 1, "pig", animal("w-pig", "meadow", .75); yield 1, "rabbit", animal("w-rabbit", "meadow", .45, 760); yield 1, "bear", animal("w-bear", "forest", .2)
    # ---- K2 ----
    yield 2, "orange", plain("w-orange", "#ffd9a0", h=640, y=870); yield 2, "pear", plain("w-pear", "#d9f0a8", h=720); yield 2, "grapes", plain("w-grape", "#dcc8ff", h=720)
    yield 2, "hat", plain("w-top-hat", "#ffe0a8", w=620, y=790); yield 2, "shirt", plain("w-shirt", "#ffe39a", w=670, y=850, shadow=0); yield 2, "dress", plain("w-dress", "#ffd3e6", h=780, shadow=0); yield 2, "shoes", plain("w-shoes", "#cdeffb", w=670, y=770); yield 2, "socks", plain("w-socks", "#fff0a8", h=700, shadow=0)
    yield 2, "cup", plain("w-cup", "#ffd4c4", h=640, y=850); yield 2, "bed", plain("w-bed", "#d5dcff", w=690, y=790); yield 2, "chair", plain("w-chair", "#d2f0c4", h=760)
    k = Card().scene("beach", y=430, x=.2); k.shape(lambda d: d.rectangle([0, 425 * 3, W * 3, H * 3], fill=(66, 170, 232, 255))); k.put("w-boat", 384, 900, h=700, shadow=0)
    yield 2, "boat", k.lines([[(x + i * 8, y + math.sin(i / 2.4) * 9) for i in range(24)] for x, y in ((40, 520), (560, 500), (110, 890), (290, 915), (480, 890), (60, 975), (520, 975))], 11, (255, 255, 255, 215))
    k = Card().scene("meadow", y=640, x=.65); k.shape(lambda d: ([d.rounded_rectangle([v * 3 for v in (x, 845, x + 44, 935)], 18, fill=(150, 98, 56, 255)) for x in range(-10, 800, 86)], [d.rectangle([v * 3 for v in (0, y, W, y + 15)], fill=(150, 160, 182, 255)) for y in (862, 902)])); yield 2, "train", k.put("w-steam-train", 384, 895, w=690)
    yield 2, "tree", Card().scene("meadow", y=690, x=.15).put("prop-tree", 384, 950, h=840)
    yield 2, "circle", shape([(384 + math.cos(i / 90 * math.tau) * 262, 500 + math.sin(i / 90 * math.tau) * 262) for i in range(90)], "#ff5a6e", "#ffd0d6", 480)
    yield 2, "square", shape([(150, 266), (618, 266), (618, 734), (150, 734)], "#ffa51f", "#ffe6b0", 480)
    yield 2, "triangle", shape([(384, 220), (660, 730), (108, 730)], "#35b85a", "#cbf0cf", 560)
    yield 2, "rectangle", shape([(90, 340), (678, 340), (678, 660), (90, 660)], "#3f8ff0", "#c9e2ff", 480)
    yield 2, "frog", animal("w-frog", "forest", .6, 680)
    # ---- K3 ----
    k = Card().scene("meadow", y=860, x=.4); k.put("w-balloon", 300, 690, h=600, shadow=0); yield 3, "up", k.arrow(610, 460, -90, 330)
    k = Card().scene("meadow", y=760, x=.1); k.put("prop-tree", 270, 860, h=800); k.put("w-apple", 600, 900, h=230, rot=-14, shadow=0); yield 3, "down", k.arrow(600, 480, 90, 300, "#2f7be8")
    k = Card("#ffffff", "#ffe08a", "#ffd062"); [k.put("w-apple", x, y, h=270) for x, y in ((384, 700), (200, 930), (568, 930))]; yield 3, "few", k
    k = Card("#fff6c4", "#4fb4ff"); l = Image.open(f"{ART}/floor-meadow.webp").convert("RGBA").resize((2000, 324)).crop((500, 0, 500 + W, 324)); k.glow(384, 330, 330, (255, 246, 170), 230); k.im.paste(l, (0, 700)); k.put("w-sun", 384, 600, h=540, shadow=0); k.put("w-flower", 150, 930, h=250); k.put("w-flower", 625, 940, h=230); yield 3, "sunny", k.put("of-0-win", 384, 985, h=330)
    k = Card().scene("snow", y=640, x=.3); k.put("prop-house", 540, 760, h=360); k.put("w-cloud", 220, 270, w=330, shadow=0); k.put("w-cloud", 580, 200, w=280, shadow=0); k.put("of-0-win", 270, 950, h=400); yield 3, "snowy", snow(k, 120)
    k = Card().scene("meadow", y=560, x=.8); k.put("prop-house", 215, 690, h=420); k.put("w-tractor", 540, 760, h=320); k.put("w-cow", 160, 975, h=310); k.put("w-pig", 390, 990, h=270); yield 3, "farm", k.put("w-chicken", 610, 985, h=260)
    k = Card().scene("beach", y=430, x=.6); k.shape(lambda d: d.rectangle([0, 425 * 3, W * 3, H * 3], fill=(40, 130, 210, 255))); k.put("w-ship", 384, 850, w=700, shadow=0)
    yield 3, "ship", k.lines([[(x + i * 8, y + math.sin(i / 2.4) * 9) for i in range(24)] for x, y in ((40, 855), (300, 880), (550, 855), (120, 950), (460, 960))], 11, (255, 255, 255, 215))
    yield 3, "drum", plain("w-drum", "#ffd9a8", h=640, y=870)
    k = Card().scene("meadow", y=860, x=.5); yield 3, "kite", k.put("w-kite", 384, 800, h=680, rot=-10, shadow=0)
    yield 3, "crab", animal("w-crab", "beach", .3, 480, "beach", 900)
    yield 3, "snowman", snow(Card().scene("snow", y=660, x=.6).put("prop-snowman", 384, 950, h=780), 60)
    yield 3, "penguin", snow(animal("w-penguin", "snow", .1, 700, "snow"), 40); yield 3, "zebra", animal("w-zebra", "desert", .5, 720, "desert"); yield 3, "giraffe", animal("w-giraffe", "desert", .1, 820, "desert"); yield 3, "butterfly", animal("w-butterfly", "meadow", .55, 600, y=800)
    for n, c, h, y in (("strawberry", "#ffc9d0", 720, 930), ("carrot", "#ffd9b0", 780, 940), ("bread", "#ffe3b8", 600, 850), ("ice-cream", "#ffd0e6", 780, 940)): yield 3, n, plain("w-" + n, c, h=h, y=y)

if __name__ == "__main__":
    n = 0
    for lv, name, k in make(): n += 1; k.im.convert("RGB").save(os.path.join(ART, f"../../games/flashcard-en-{"k%d" % lv if lv else "n"}/img/{name}.jpg"), quality=86, optimize=True, progressive=True)
    print(n, "張")
