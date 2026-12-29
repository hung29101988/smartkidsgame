# K1 中文字卡 37 張 3D 圖（取代舊 MiniMax 相）。用法：python3 gen_cards_3d.py [大圖資料夾]；次序同 index.html 嘅 deck 一樣
import os, sys, math, random; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/art/src")); sys.dont_write_bytecode = True
from cardkit import *


def ten(n):                                                        # 十格框（直放）：左行藍 5、右行橙 5，一眼睇到 5 嘅結構
    k = Card("#ffffff", "#ffe6b0" if n > 5 else "#cbe9ff"); c = 176; x0, y0 = 384 - c, 72
    k.shape(lambda d: d.rounded_rectangle([v * 3 for v in (x0 - 18, y0 + 2, x0 + 2 * c + 18, y0 + 5 * c + 34)], 110, fill=(40, 40, 90, 80)), 9)
    def f(d):
        d.rounded_rectangle([v * 3 for v in (x0 - 20, y0 - 20, x0 + 2 * c + 20, y0 + 5 * c + 20)], 110, fill=(92, 112, 190, 255))
        for i in range(10): x, y = x0 + i // 5 * c, y0 + i % 5 * c; d.rounded_rectangle([v * 3 for v in (x + 6, y + 6, x + c - 6, y + c - 6)], 66, fill=(255, 255, 255, 255) if i < n else (226, 233, 250, 255))
    k.shape(f)
    for i in range(n): k.put("w-blue" if i < 5 else "w-orange-ball", x0 + i // 5 * c + c / 2, y0 + i % 5 * c + c - 20, h=138, shadow=0)
    return k
def shelf(p):                                                      # 上／中／下：三層架，熊仔喺邊層就有顏色
    k = Card("#fffaf0", "#ffd9a8"); q = lambda *v: [a * 3 for a in v]
    k.shape(lambda d: (d.rounded_rectangle(q(70, 44, 570, 990), 70, fill=(160, 98, 48, 255)), [d.rounded_rectangle(q(100, y, 540, y + 270), 36, fill=(255, 240, 214, 255)) for y in (74, 382, 690)]))
    for i, y in enumerate((338, 646, 954)): k.put("w-bear", 320, y, h=242, dim=i != p)
    return k.arrow(664, (210, 518, 826)[p], 180, 150)
def size(big):                                                     # 大／小：同一隻狗，大細唔同
    k = Card("#ffffff", "#c9ecff", "#9bd7f5"); k.put("w-dog", 270, 900, h=620, dim=not big); return k.put("w-dog", 625, 900, h=230, dim=big)
def person(n, c, s="#ffffff"): k = Card(s, c); k.glow(384, 480, 320, a=170); return k.put(n, 384, 960, h=800)

def make():
    for n in range(1, 11): yield ten(n)
    yield Card("#ffffff", "#ffc9d4").put("w-mouth", 384, 720, w=660)
    yield Card("#ffffff", "#c4e6ff").put("w-hands", 384, 760, w=690, shadow=0)
    k = Card("#ffffff", "#d3f2c4"); k.put("w-ear", 300, 860, h=690, shadow=0)
    yield k.lines([[(545 + math.cos(t) * r, 500 + math.sin(t) * r) for t in [i / 12 * 1.8 - .9 for i in range(13)]] for r in (60, 115, 170)], 20, (90, 180, 90, 230))
    yield Card("#ffffff", "#ffe39a").put("w-eyes", 384, 730, w=690, shadow=0)
    k = Card("#ffffff", "#ffb6c8"); k.glow(384, 500, 320, a=170); yield k.put("w-heart", 384, 850, w=690)
    yield Card("#ffffff", "#d9ccff").put("w-foot", 384, 930, h=820, shadow=0)
    k = Card("#fff6c4", "#58b7ff"); k.glow(384, 510, 330, (255, 246, 170), 220); yield k.put("w-sun", 384, 870, h=720, shadow=0)
    k = Card("#41489e", "#171b52"); rain_dots(k, 60, (255, 246, 190, 235), 5); k.glow(384, 500, 300, (255, 236, 150), 90); yield k.put("w-moon", 384, 850, h=700, shadow=0)
    k = Card().scene("meadow", y=720, x=.95); yield k.put("w-mountain", 384, 900, w=700)
    k = Card("#e9f9ff", "#6cc6f7"); k.shape(lambda d: [d.ellipse([v * 3 for v in (384 - r, 880 - r * .2, 384 + r, 880 + r * .2)], outline=(255, 255, 255, 210), width=24) for r in (190, 290, 390)]); yield k.put("w-water", 384, 900, h=720, shadow=0)
    k = Card("#ffdf9a", "#c94a1e"); k.glow(384, 600, 330, (255, 220, 110), 210); k.put("w-wood", 384, 980, w=470); yield k.put("w-fire", 384, 850, h=720, shadow=0)
    k = Card().scene("forest", floor="meadow", y=660); k.put("prop-tree", 300, 830, h=740); yield k.put("w-wood", 560, 975, w=370)
    yield Card("#ffffff", "#cdd5e4", "#b8c2d6").put("w-stone", 384, 860, w=660)
    k = Card().scene("meadow", y=900, x=.35); k.put("w-cloud", 200, 420, w=300, shadow=0); k.put("w-cloud", 570, 250, w=330, shadow=0); k.put("w-bird", 560, 600, h=190, shadow=0); yield k.arrow(250, 660, -90, 260)
    k = Card("#d5e2f5", "#6f8fc0"); random.seed(4); P = [(random.uniform(20, 750), random.uniform(560, 1000)) for _ in range(46)]; k.lines([[(x, y), (x - 9, y + 40)] for x, y in P], 9, (70, 150, 240, 235)); yield k.put("w-rain", 384, 660, w=680, shadow=0)
    k = Card("#ffffff", "#ffd0e4", "#8fdc7c"); yield k.put("w-flower", 384, 940, h=820)
    k = Card().scene("meadow", y=560, x=.2); k.put("w-grass", 160, 800, w=330); k.put("w-grass", 620, 790, w=320); yield k.put("w-grass", 384, 950, w=690)
    yield person("of-0-idle", "#ffe08a")
    yield size(True); yield size(False)
    yield shelf(0); yield shelf(2); yield shelf(1)
    yield person("w-father", "#a9d2ff"); yield person("w-mother", "#dcc2ff"); yield person("w-brother", "#b9eba6"); yield person("w-sister", "#ffc3de")

if __name__ == "__main__": save(make(), __file__)
