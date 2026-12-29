# K2 中文字卡 34 張 3D 圖（取代舊 MiniMax 相）。用法：python3 gen_cards_3d.py [大圖資料夾]；次序同 index.html 嘅 deck 一樣
import os, sys, math, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/art/src")); sys.dont_write_bytecode = True
from cardkit import *


def plain(n, c, g=None, h=0, w=0, y=930): k = Card("#ffffff", c, g); k.glow(384, 500, 320, a=170); return k.put(n, 384, y, h=h, w=w)
def animal(n, s, x, h=700): return Card().scene(s, floor="meadow", y=690, x=x).put(n, 384, 940, h=h)
def notes(k, P, c=(122, 75, 224, 255)):                            # 音符
    def f(d):
        for x, y, s in P: d.ellipse([v * 3 for v in (x - 24*s, y - 17*s, x + 24*s, y + 17*s)], fill=c); d.rectangle([v * 3 for v in (x + 15*s, y - 105*s, x + 24*s, y)], fill=c); d.polygon([v * 3 for v in (x + 15*s, y - 108*s, x + 62*s, y - 74*s, x + 62*s, y - 46*s, x + 15*s, y - 76*s)], fill=c)
    return k.shape(f)
def heart(k, P, c=(255, 63, 98, 255)): 
    g = lambda t: (16 * math.sin(t) ** 3 / 17, -(13 * math.cos(t) - 5 * math.cos(2*t) - 2 * math.cos(3*t) - math.cos(4*t)) / 17)
    return k.shape(lambda d: [d.polygon([((x + g(i / 60 * math.tau)[0] * s) * 3, (y + g(i / 60 * math.tau)[1] * s) * 3) for i in range(60)], fill=c) for x, y, s in P])
def four():                                                        # 用：一卡四格，每格一件工具做緊嘢
    k = Card("#ffffff", "#ffffff"); q = lambda *v: [a * 3 for a in v]
    B = ((14, 14, "#ffe9a8"), (391, 14, "#c9ecff"), (14, 519, "#d6f5c6"), (391, 519, "#ffd3e2")); k.shape(lambda d: [d.rounded_rectangle(q(x, y, x + 363, y + 491), 110, fill=hexc(c) + (255,)) for x, y, c in B])
    k.shape(lambda d: d.rounded_rectangle(q(50, 300, 340, 455), 24, fill=(255, 255, 255, 255))); k.lines([[(80 + i * 6, 400 + math.sin(i / 3.2) * 24) for i in range(26)]], 11, (47, 123, 232, 255)); k.put("w-pencil", 255, 390, h=300, rot=-24, shadow=0)
    k.put("w-tooth", 535, 455, h=280, shadow=0); k.put("w-toothbrush", 650, 290, h=250, shadow=0)
    k.lines([[(x, y), (x - 6, y + 30)] for x, y in ((50, 580), (110, 555), (300, 570), (340, 640), (45, 680), (345, 760), (45, 800), (190, 545))], 8, (70, 150, 240, 255)); k.put("w-rain-umbrella", 196, 850, h=290, shadow=0); k.put("w-cat", 196, 985, h=200, shadow=0)
    return k.put("of-0-eat", 572, 985, h=420, shadow=0)

def make():
    yield plain("of-0-sit", "#ffd9a8", "#ffc37d", h=830)
    k = Card().scene("meadow", y=650, x=.4); k.shape(lambda d: d.rectangle([0, 860 * 3, W * 3, H * 3], fill=(236, 205, 150, 255))); yield k.put("of-0-walk2", 384, 960, h=680)
    k = Card().scene("meadow", y=650, x=.85); k.lines([[(20, 560), (190, 560)], [(10, 680), (150, 680)], [(30, 800), (180, 800)]], 18); yield k.put("of-0-run0", 420, 940, h=640)
    k = Card("#e9fbff", "#7fd0ff", "#8fdc7c"); k.shape(lambda d: d.ellipse([v * 3 for v in (234, 900, 534, 950)], fill=(40, 60, 40, 90)), 8); k.lines([[(x, 730), (x, 850)] for x in (250, 384, 518)], 18); yield k.put("of-0-jump", 384, 690, h=620, shadow=0)
    yield plain("of-0-eat", "#ffe39a", "#ffcf70", h=820)
    yield plain("of-0-drink", "#bfe9ff", "#8fd3f5", h=820)
    k = Card().scene("forest", floor="meadow", y=640); yield k.put("of-0-look", 384, 960, h=800)
    k = Card("#ffffff", "#e0d0ff", "#c4a8f5"); k.put("of-0-listen", 330, 950, h=740); yield notes(k, ((650, 330, 1.25), (690, 560, .95), (610, 175, .8)))
    k = Card("#ffffff", "#ffd3e2", "#ffb3cc"); k.put("of-0-win", 480, 960, h=600); k.put("w-shirt", 200, 400, h=260, shadow=0); k.put("w-socks", 160, 680, h=210, shadow=0); k.put("w-shoes", 170, 900, w=230); yield k.arrow(490, 230, 60, 190)
    yield four()
    yield plain("of-0-have", "#ffe08a", "#ffd062", h=830)
    k = plain("of-0-can", "#c8f0b8", "#9adf84", h=780); yield k.lines([[(300, 90), (362, 150), (480, 34)]], 34, (46, 170, 70, 255))
    k = Card("#ffffff", "#ffb6cb", "#ff94b4"); heart(k, ((110, 110, 70), (655, 105, 80), (250, 60, 34), (505, 65, 38))); yield k.put("of-0-hug", 384, 960, h=770)
    k = Card("#ffffff", "#bfe9ff", "#ffd58a"); k.put("of-0-win", 400, 760, h=600); k.put("w-blocks", 185, 960, h=330); k.put("w-robot", 600, 960, h=330); yield k.put("w-football", 410, 990, h=150)
    k = Card("#fff3c4", "#b05be0", "#8a3cc4"); k.glow(384, 520, 330, (255, 250, 210), 200); k.put("of-0-sing", 384, 965, h=760); yield notes(k, ((90, 200, 1.15), (640, 170, 1.3), (230, 130, .8), (520, 120, .8)), (255, 255, 255, 255))
    yield animal("w-dog", "meadow", .3); yield animal("w-cat", "meadow", .6)
    k = Card("#aeeaff", "#1f7fd6"); k.shape(lambda d: [d.ellipse([v * 3 for v in (x - r, y - r, x + r, y + r)], outline=(255, 255, 255, 220), width=15) for x, y, r in ((620, 260, 40), (680, 160, 26), (90, 330, 30), (130, 220, 18), (650, 860, 24))]); k.put("w-grass", 190, 1010, w=360, shadow=0); yield k.put("w-fish", 384, 740, w=640, shadow=0)
    yield animal("w-bird", "forest", .3); yield animal("w-cow", "meadow", .1); yield animal("w-sheep", "meadow", .75); yield animal("w-horse", "meadow", .45)
    yield plain("w-rice", "#ffd0c4", h=640, y=850); yield plain("w-noodles", "#c4e2ff", h=700, y=880); yield plain("w-egg", "#ffe39a", h=700); yield plain("w-meat", "#ffd9b0", w=700, y=740); yield plain("w-bok-choy", "#cdf0bb", h=700, y=880)
    k = Card("#ffffff", "#c8f2b6", "#98db84"); k.put("w-watermelon", 384, 600, w=560, shadow=0); k.put("w-melon", 205, 960, h=360); yield k.put("w-pumpkin", 575, 960, w=330)
    k = Card().scene("meadow", y=620, x=.4); k.shape(lambda d: (d.rectangle([0, 700 * 3, W * 3, 930 * 3], fill=(92, 98, 118, 255)), [d.rectangle([v * 3 for v in (x, 880, x + 90, 894)], fill=(255, 255, 255, 255)) for x in range(-20, 800, 170)])); yield k.put("w-car", 384, 860, w=660)
    yield plain("w-book", "#ffc9c9", w=690, y=760)
    k = Card("#ffffff", "#d2f0c4", "#a4dd8c"); k.put("w-football", 300, 760, h=520); yield k.put("w-basketball", 560, 960, h=330)
    yield plain("w-door", "#ffdcb0", "#e8b878", h=830)
    k = Card().scene("meadow", y=640, x=.2); k.put("prop-house", 384, 810, h=680); k.put("w-father", 150, 985, h=250); k.put("w-mother", 620, 985, h=250); yield k.put("of-0-win", 384, 995, h=250)
    k = Card().scene("meadow", y=430, x=.55); k.shape(lambda d: d.polygon([v * 3 for v in (150, 450, 618, 450, 1000, 1040, -232, 1040)], fill=(160, 106, 58, 255)))
    for r, (y, s) in enumerate(((520, .42), (610, .56), (725, .74), (865, .96), (1020, 1.2))): [k.put("w-grass", 384 + (i - 1.5) * 235 * s, y, w=200 * s, shadow=0) for i in range(4)]
    yield k

if __name__ == "__main__": save(make(), __file__)
