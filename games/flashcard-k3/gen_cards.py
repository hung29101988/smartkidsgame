# K3 中文字卡 50 張圖：用網站自己嘅 3D 圖砌（唔使 MiniMax、唔使錢）。
# 用法：python3 gen_cards.py [大圖資料夾]   → img/01.jpg … 50.jpg（768×1024，同字卡一樣 3:4，唔會被切）
# 大圖資料夾 = words.py 出嘅高清 PNG（冇就用 assets/art/3d 嘅 webp）。次序要同 index.html 嘅 deck 一樣。
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, "../../assets/art"); BIG = sys.argv[1] if len(sys.argv) > 1 else ""
W, H = 768, 1024; OUT = os.path.join(HERE, "img"); os.makedirs(OUT, exist_ok=True)
hexc = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

def art(n):
    for p in (os.path.join(BIG, n + ".png"), os.path.join(ART, "3d", n + ".webp"), os.path.join(ART, n + ".webp")):
        if os.path.exists(p) and (BIG or not p.endswith(".png")):
            a = Image.open(p).convert("RGBA"); return a.crop(a.split()[3].point(lambda v: 255 if v > 12 else 0).getbbox())
    raise SystemExit("冇呢幅圖：" + n)

class Card:
    def __init__(s, c1="#ffffff", c2="#cfe8ff", ground=None):      # 中間光、四邊深；ground = 地面顏色
        g = Image.radial_gradient("L").resize((W * 2, H * 2)).crop((W // 2, H // 2 - 60, W // 2 + W, H // 2 - 60 + H))
        s.im = Image.composite(Image.new("RGB", (W, H), hexc(c2)), Image.new("RGB", (W, H), hexc(c1)), g.point(lambda v: min(255, int(v * 1.7)))).convert("RGBA")
        if ground:
            l = s.layer(); ImageDraw.Draw(l).ellipse((-260, 770, W + 260, 1500), fill=hexc(ground) + (255,)); s.im.alpha_composite(l)
    layer = lambda s: Image.new("RGBA", (W, H))
    def scene(s, back, floor=None, y=700, x=.5):                    # 網站遊戲場景：遠景＋地面
        b = Image.open(f"{ART}/back-{back}.webp").convert("RGBA"); k = y / b.height; b = b.resize((int(b.width * k), y)); o = int((b.width - W) * x); s.im.paste(b.crop((o, 0, o + W, y)), (0, 0))
        f = Image.open(f"{ART}/floor-{floor or back}.webp").convert("RGBA").resize((2000, H - y)); s.im.paste(f.crop((600, 0, 600 + W, H - y)), (0, y)); return s
    def put(s, n, x, y, h=0, w=0, flip=0, rot=0, dim=0, shadow=1, a=None):   # x 中心、y 腳底
        a = a or art(n); k = h / a.height if h else w / a.width; a = a.resize((max(1, int(a.width * k)), max(1, int(a.height * k))), Image.LANCZOS)
        if flip: a = a.transpose(Image.FLIP_LEFT_RIGHT)
        if rot: a = a.rotate(rot, Image.BICUBIC, expand=True)
        if dim:                                                    # 唔係主角：變灰變淡
            al = a.split()[3].point(lambda v: int(v * .42)); g = a.convert("L"); a = Image.merge("RGBA", (g, g, g, al))
        if shadow:
            l = s.layer(); r = a.width * .40; ImageDraw.Draw(l).ellipse((x - r, y - r * .13 - 4, x + r, y + r * .13 + 4), fill=(40, 30, 60, 40 if dim else 95)); s.im.alpha_composite(l.filter(ImageFilter.GaussianBlur(9)))
        l = s.layer(); l.paste(a, (int(x - a.width / 2), int(y - a.height)), a); s.im.alpha_composite(l); return s
    def shape(s, fn, blur=0):                                       # 4 倍大畫完再縮細 = 邊位順滑
        l = Image.new("RGBA", (W * 3, H * 3)); fn(ImageDraw.Draw(l)); l = l.resize((W, H), Image.LANCZOS); s.im.alpha_composite(l.filter(ImageFilter.GaussianBlur(blur)) if blur else l); return s
    def arrow(s, x, y, ang, L=230, col="#ff3d5e"):                  # 立體箭嘴；ang 0=右 90=下 180=左
        def pts(k, dy=0):
            t = L * .30; P = [(-L/2, -t*.42), (L*.12, -t*.42), (L*.12, -t), (L/2, 0), (L*.12, t), (L*.12, t*.42), (-L/2, t*.42)]; r = math.radians(ang)
            return [((x + (px*math.cos(r) - py*math.sin(r)) * k) * 3, (y + dy + (px*math.sin(r) + py*math.cos(r)) * k) * 3) for px, py in P]
        def rnd(d, p, c, w): d.polygon(p, fill=c); d.line(p + p[:2], fill=c, width=w * 3, joint="curve")
        dk = tuple(int(v * .62) for v in hexc(col))
        s.shape(lambda d: rnd(d, pts(1, 16), (30, 20, 60, 90), 40), 7)
        return s.shape(lambda d: (rnd(d, pts(1, 9), dk + (255,), 38), rnd(d, pts(1), (255, 255, 255, 255), 38), rnd(d, pts(1), hexc(col) + (255,), 18)))
    def glow(s, x, y, r, c=(255, 255, 255), a=200):
        m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse((x-r, y-r, x+r, y+r), fill=a); l = Image.new("RGBA", (W, H), c); l.putalpha(m.filter(ImageFilter.GaussianBlur(r * .28))); s.im.alpha_composite(l); return s
    def lines(s, L, w=12, c=(255, 255, 255, 220)):                  # 圓頭線
        def f(d):
            for p in L:
                q = [(a * 3, b * 3) for a, b in p]; d.line(q, fill=c, width=w * 3, joint="curve"); [d.ellipse((a - w*1.5, b - w*1.5, a + w*1.5, b + w*1.5), fill=c) for a, b in (q[0], q[-1])]
        return s.shape(f)

def color(ball, c1, c2, things):                                    # 顏色卡：大波＋兩樣同色嘅嘢
    k = Card(c1, c2); k.glow(384, 380, 300, a=170); k.put(ball, 384, 640, w=520)
    for (n, h), x in zip(things, (205, 565) if len(things) == 2 else (384,)): k.put(n, x, 965, h=h)
    return k
def pencil(k, x, y, L, on=1):                                       # 橫放嘅鉛筆（長／短）
    h = 150; c = lambda v: hexc(v) + (255,) if on else (150, 155, 170, 120)
    if on: k.shape(lambda d: d.rounded_rectangle([v * 3 for v in (x + 10, y + h - 6, x + L - 20, y + h + 22)], 30, fill=(40, 30, 60, 90)), 8)
    def f(d):
        R = lambda a, b, e, g, m: d.rectangle([v * 3 for v in (a, b, e, g)], fill=m); b = x + L - 110
        d.rounded_rectangle([v * 3 for v in (x, y, x + 70, y + h)], 60, fill=c("#ff8fb0")); R(x + 38, y, x + 74, y + h, c("#c9d3e2")); R(x + 74, y, b, y + h, c("#ffc21f"))
        if on: R(x + 74, y, b, y + h * .28, c("#ffe06a")); R(x + 74, y + h * .74, b, y + h, c("#ee9a0a")); R(x + 50, y, x + 57, y + h, c("#93a2ba"))
        d.polygon([(b * 3, y * 3), ((x + L) * 3, (y + h / 2) * 3), (b * 3, (y + h) * 3)], fill=c("#ffe0b0")); d.polygon([((x + L - 28) * 3, (y + h / 2 - 19) * 3), ((x + L) * 3, (y + h / 2) * 3), ((x + L - 28) * 3, (y + h / 2 + 19) * 3)], fill=c("#ff3d5e"))
    return k.shape(f)
def rain_dots(k, n, c, r, y1=H, seed=3):
    random.seed(seed); P = [(random.uniform(20, W-20), random.uniform(20, y1), random.uniform(r*.6, r)) for _ in range(n)]
    return k.shape(lambda d: [d.ellipse([v * 3 for v in (x-q, y-q, x+q, y+q)], fill=c) for x, y, q in P])

def pencils(on):                                            # 長／短：兩枝都見到，主角先有顏色
    k = Card("#ffffff", "#b9e6ff"); pencil(k, 54, 280, 660, on == "long"); pencil(k, 54, 600, 300, on == "short"); return k
def side(d):                                                       # 左／右：兩個蘋果，箭嘴指住有顏色嗰個
    k = Card("#ffffff", "#ffd9a8", "#ffc37d"); L = d == "L"; k.arrow(384, 300, 180 if L else 0, 420, "#ff3d5e" if L else "#2f7be8")
    k.put("w-apple", 205, 850, h=370, dim=not L); return k.put("w-apple", 563, 850, h=370, dim=L)
def tall(d):
    k = Card("#ffffff", "#bff0c0", "#8fdc7c"); T = d == "tall"; k.put("w-giraffe", 250, 920, h=800, dim=not T); k.put("w-mouse", 585, 920, h=300, dim=T)
    return k.arrow(640, 330, -90, 260) if T else k.arrow(585, 480, 90, 200, "#2f7be8")

def make():
    yield color("w-red", "#ffffff", "#ffb3b8", [("w-strawberry", 290), ("w-fire-engine", 200)])
    yield color("w-orange-ball", "#ffffff", "#ffd09a", [("w-carrot", 300), ("w-pumpkin", 250)])
    yield color("w-yellow", "#ffffff", "#ffec8c", [("w-banana", 300), ("w-duck", 290)])
    yield color("w-green", "#ffffff", "#b4eda6", [("w-frog", 290), ("w-broccoli", 290)])
    yield color("w-blue", "#ffffff", "#a9d2ff", [("w-whale", 210), ("w-blueberry", 280)])
    yield color("w-purple", "#ffffff", "#d9bcff", [("w-grape", 290), ("w-eggplant", 300)])
    yield color("w-pink", "#ffffff", "#ffc3de", [("w-pig", 290), ("w-ice-cream", 300)])
    yield color("w-brown", "#ffffff", "#e6c6a2", [("w-bear", 290), ("w-wood", 230)])
    yield color("w-black", "#ffffff", "#aeb4c6", [("w-top-hat", 250)])
    yield color("w-white", "#a8d4ff", "#5f9fe6", [("w-sheep", 290), ("w-rabbit", 300)])
    yield side("L"); yield side("R")
    k = Card().scene("meadow", y=620, x=.1); k.put("prop-bush", 384, 830, w=700); k.put("w-dog", 384, 965, h=440); yield k.arrow(384, 330, 90, 220)
    k = Card().scene("meadow", y=620, x=.1); k.put("w-dog", 384, 800, h=440, shadow=0); k.put("prop-bush", 384, 940, w=720); yield k.arrow(384, 180, 90, 220)
    k = Card("#fffbe0", "#ffd34d"); k.lines([[(384 + math.cos(t) * 400, 500 + math.sin(t) * 400), (384 + math.cos(t) * 620, 500 + math.sin(t) * 620)] for t in [i / 14 * math.tau for i in range(14)]], 26, (255, 255, 255, 150)); yield k.put("of-0-win", 384, 900, h=700)
    k = Card("#ffffff", "#ffe08a", "#ffd062"); random.seed(5); R = [(384 + (i - (5 - j) / 2) * 118, 905 - j * 118, j) for j in range(6) for i in range(6 - j)]   # 一座蘋果山
    [k.put("w-apple", x, y, h=190, rot=random.uniform(-7, 7), shadow=j < 1) for x, y, j in reversed(R)]; yield k
    yield Card("#ffffff", "#ffe08a", "#ffd062").put("w-apple", 384, 900, h=185)
    yield tall("tall"); yield tall("low")
    k = Card("#f3f9ff", "#8db9ea"); k.put("of-0-cry", 384, 900, h=720); yield k
    yield pencils("long"); yield pencils("short")
    k = Card("#dff4ff", "#4fa8f0"); k.lines([[(x, y), (x, y + L)] for x, y, L in ((90, 420, 330), (190, 640, 260), (300, 860, 130), (470, 860, 130), (590, 640, 260), (690, 420, 330), (140, 140, 160), (640, 120, 170))], 16, (255, 255, 255, 215)); yield k.put("w-rocket", 384, 860, h=760, shadow=0)
    k = Card().scene("meadow", y=640, x=.75); yield k.put("w-snail", 370, 910, w=620)
    k = Card("#4b5bb5", "#1d2561"); rain_dots(k, 40, (255, 244, 190, 220), 5)
    k.shape(lambda d: (d.rounded_rectangle([v * 3 for v in (70, 90, 698, 1100)], 150, fill=(178, 112, 58, 255)), d.rounded_rectangle([v * 3 for v in (104, 124, 664, 1100)], 120, fill=(255, 250, 240, 255)), d.rounded_rectangle([v * 3 for v in (150, 160, 618, 520)], 210, fill=(205, 226, 255, 255)), d.rounded_rectangle([v * 3 for v in (162, 160, 606, 500)], 200, fill=(236, 245, 255, 255))))
    k.put("of-0-sleep", 384, 985, h=690, shadow=0)
    k.shape(lambda d: (d.rounded_rectangle([v * 3 for v in (96, 690, 672, 1150)], 90, fill=(47, 123, 232, 255)), d.rounded_rectangle([v * 3 for v in (96, 690, 672, 780)], 90, fill=(255, 255, 255, 255)), [d.ellipse([v * 3 for v in (x-26, y-26, x+26, y+26)], fill=(255, 214, 77, 255)) for x, y in ((190, 860), (384, 860), (578, 860), (287, 960), (481, 960))]))
    yield k.lines([[(x, y), (x+z, y), (x, y+z), (x+z, y+z)] for x, y, z in ((430, 238, 34), (492, 188, 46), (565, 140, 60))], 11, (47, 90, 200, 255))
    k = Card().scene("snow", y=640); k.put("prop-snowman", 190, 860, h=430); k.put("w-ice", 580, 700, h=230); k.put("g0-hurt", 430, 960, h=440); yield rain_dots(k, 70, (255, 255, 255, 235), 9)
    k = Card("#fff3b0", "#ff8a3d", "#ffc66b"); k.glow(384, 350, 330, (255, 240, 120), 230); k.put("w-sun", 384, 620, h=580, shadow=0); k.put("w-ice-cream", 200, 960, h=320); k.put("hero-retry", 545, 970, h=350)
    yield k.shape(lambda d: [(d.ellipse([v * 3 for v in (x-13, y-13, x+13, y+13)], fill=(70, 170, 255, 255)), d.polygon([v * 3 for v in (x-12, y-5, x, y-34, x+12, y-5)], fill=(70, 170, 255, 255))) for x, y in ((425, 700), (405, 770), (668, 700), (690, 770))])
    k = Card("#fffce8", "#ffc85a"); k.glow(384, 420, 300, (255, 250, 200), 230); yield k.put("chest1", 384, 820, w=640)
    yield Card("#ffffff", "#c3cdf5").put("chest0", 384, 780, w=620)
    k = Card().scene("beach", y=860, x=.2); k.put("w-bird", 400, 640, h=430, shadow=0); k.put("w-butterfly", 180, 330, h=190, shadow=0); yield k.lines([[(110, 560), (200, 560)], [(70, 490), (190, 490)], [(120, 420), (190, 420)]], 14)
    k = Card("#fff2b8", "#ff9f6b"); k.glow(384, 520, 380, (255, 240, 150), 230); k.put("w-sun", 384, 720, h=560, shadow=0); l = Image.open(f"{ART}/floor-meadow.webp").convert("RGBA").resize((2000, 420)).crop((500, 0, 500 + W, 420)); k.im.paste(l, (0, 604)); yield k.put("of-0-win", 384, 960, h=420)
    k = Card().scene("night", y=700, x=.55); k.shape(lambda d: d.rectangle([0, 0, W * 3, 700 * 3], fill=(20, 26, 90, 110))); k.put("w-moon", 370, 560, h=460, shadow=0); k.put("prop-house", 384, 950, h=380); yield rain_dots(k, 36, (255, 246, 190, 235), 5, 560)
    k = Card().scene("meadow", y=700, x=.3); k.put("w-kite", 520, 470, h=400, rot=-18, shadow=0); k.put("prop-tree", 250, 930, h=430, rot=-14)
    S = lambda x, y, L, r: [(x + L * i / 20, y + math.sin(i / 20 * 5) * 14) for i in range(21)] + [(x + L + math.cos(t) * r * (1 - q / 34), y - 14 - r + math.sin(t) * r * (1 - q / 34)) for q, t in [(q, math.pi / 2 - q / 24 * math.tau * .8) for q in range(24)]]
    yield k.lines([S(40, 300, 260, 48), S(60, 610, 420, 60), S(330, 800, 260, 44)], 15, (255, 255, 255, 240))
    k = Card("#d6f1ff", "#4fb0f7"); k.put("w-cloud", 384, 660, w=660, shadow=0); k.put("w-cloud", 170, 280, w=250, shadow=0); yield k.put("w-cloud", 590, 930, w=290, shadow=0)
    k = Card("#41489e", "#171b52"); rain_dots(k, 60, (255, 246, 190, 235), 5); k.glow(384, 500, 300, (255, 226, 120), 120); k.put("star", 384, 760, w=540, shadow=0); k.put("star", 150, 260, w=150, rot=14, shadow=0); yield k.put("star", 640, 950, w=130, rot=-12, shadow=0)
    k = Card().scene("meadow", y=640, x=.5); k.put("w-school", 384, 850, w=700); yield k.put("of-0-idle", 200, 985, h=280)
    k = Card().scene("forest", floor="meadow", y=600); k.put("prop-tree", 130, 660, h=430); k.put("w-playground", 390, 860, w=740); yield k.put("of-0-win", 560, 990, h=270)
    k = Card("#e9f7ff", "#8fd0ff", "#d5dbe8"); k.put("w-shop", 384, 850, w=680); k.put("w-basket", 610, 980, h=190); yield k.put("of-0-idle", 330, 990, h=280)
    k = Card().scene("meadow", y=620, x=.4); k.shape(lambda d: (d.rectangle([0, 760 * 3, W * 3, 960 * 3], fill=(92, 98, 118, 255)), [d.rectangle([v * 3 for v in (x, 912, x + 90, 926)], fill=(255, 255, 255, 255)) for x in range(-20, 800, 170)])); yield k.put("w-bus", 384, 890, w=660)
    k = Card("#d6f1ff", "#3f9ff0"); k.put("w-cloud", 180, 330, w=270, shadow=0); k.put("w-cloud", 600, 930, w=300, shadow=0); yield k.put("w-plane", 384, 700, w=690, rot=8, shadow=0)
    for n, c, h in (("w-apple", "#ffc2bd", 640), ("w-banana", "#fff09a", 720), ("w-watermelon", "#bdf0b4", 500), ("w-milk", "#b5dcff", 700), ("w-cake", "#ffcfe4", 640)): k = Card("#ffffff", c); k.glow(384, 520, 310, a=170); yield k.put(n, 384, 860 if h > 550 else 780, h=h)
    for n, s, x in (("w-tiger", "forest", .3), ("w-lion", "desert", .2), ("w-elephant", "meadow", .6), ("w-monkey", "bamboo", .1), ("w-panda", "bamboo", .8)): yield Card().scene(s, floor="desert" if s == "desert" else "meadow", y=690, x=x).put(n, 384, 940, h=700 if n != "w-elephant" else 560)

if __name__ == "__main__":
    n = 0
    for n, k in enumerate(make(), 1): k.im.convert("RGB").save(f"{OUT}/{n:02d}.jpg", quality=86, optimize=True, progressive=True)
    print(n, "張")
