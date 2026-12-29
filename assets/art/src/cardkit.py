# 字卡砌圖工具（K1、K2、K3 嘅 gen_cards 共用）：Card = 一張 768×1024 圖，用網站 3D 圖砌
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); BIG = sys.argv[1] if len(sys.argv) > 1 else ""
W, H = 768, 1024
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

def rain_dots(k, n, c, r, y1=H, seed=3):
    random.seed(seed); P = [(random.uniform(20, W-20), random.uniform(20, y1), random.uniform(r*.6, r)) for _ in range(n)]
    return k.shape(lambda d: [d.ellipse([v * 3 for v in (x-q, y-q, x+q, y+q)], fill=c) for x, y, q in P])
def save(gen, file):                                               # 出圖入嗰個 gen 檔隔籬嘅 img/
    out = os.path.join(os.path.dirname(os.path.abspath(file)), "img"); os.makedirs(out, exist_ok=True); n = 0
    for n, k in enumerate(gen, 1): k.im.convert("RGB").save(f"{out}/{n:02d}.jpg", quality=86, optimize=True, progressive=True)
    print(n, "張")
