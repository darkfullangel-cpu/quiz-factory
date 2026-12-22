"""Images mystère du Grand Quiz n°2 : silhouettes (Natural Earth, domaine public), drapeaux (flag-icons, MIT), flamant rose (Noto Emoji, OFL)."""
import json, glob, io, re, math, os
import cairosvg
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + "/assets/mystere/"
NP = "/tmp/np/"
topo = json.load(open(glob.glob(NP + "x_world*/package/countries-50m.json")[0])); S, T_ = topo["transform"]["scale"], topo["transform"]["translate"]
def arc(i):
    a = topo["arcs"][~i if i < 0 else i]; x = y = 0; o = []
    for dx, dy in a: x += dx; y += dy; o.append((x * S[0] + T_[0], y * S[1] + T_[1]))
    return o[::-1] if i < 0 else o
def rings(cid):
    r = []
    for g in topo["objects"]["countries"]["geometries"]:
        if g.get("id") != cid: continue
        for poly in ([g["arcs"]] if g["type"] == "Polygon" else g["arcs"]):
            pts = []
            for i in poly[0]: pts += arc(i)
            r.append(pts)
    area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:]))) / 2
    m = max(map(area, r)); big = max(r, key=area); cx = sum(p[0] for p in big) / len(big); cy = sum(p[1] for p in big) / len(big)
    return [p for p in r if area(p) > m * .0004 and abs(p[0][0] - cx) < 25 and abs(p[0][1] - cy) < 30]
W, H = 1000, 600
def fit_map(cid):
    R = rings(cid); lat = sum(p[1] for q in R for p in q) / sum(len(q) for q in R); k = math.cos(math.radians(lat))
    X = [p[0] * k for q in R for p in q]; Y = [-p[1] for q in R for p in q]
    s = min((W - 120) / (max(X) - min(X)), (H - 50) / (max(Y) - min(Y))); ox = W / 2 - s * (max(X) + min(X)) / 2; oy = H / 2 - s * (max(Y) + min(Y)) / 2
    im = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(im)
    for q in R: d.polygon([(2 * (p[0] * k * s + ox), 2 * (-p[1] * s + oy)) for p in q], fill=255)
    return im.resize((W, H), Image.LANCZOS)
def sil(mask, col):
    im = Image.new("RGBA", (W, H), (28, 16, 70, 255)); im.paste(Image.new("RGBA", (W, H), col), (0, 0), mask); return im
for cid in ("380", "152", "352", "036"):
    m = fit_map(cid); sil(m, (120, 230, 255, 255)).save(OUT + f"map_{cid}.png"); sil(m, (90, 240, 140, 255)).save(OUT + f"map_{cid}_r.png")
for c in ("br", "kr"):
    f = Image.open(io.BytesIO(cairosvg.svg2png(url=glob.glob(NP + "x_flag*/package/flags/4x3/")[0] + c + ".svg", output_width=800))).convert("RGBA")
    f = f.crop((0, 0, 800, 600)); im = Image.new("RGBA", (W, H), (28, 16, 70, 255)); im.alpha_composite(f, (100, 0)); 
    im.save(OUT + f"flag_{c}.png"); im.save(OUT + f"flag_{c}_r.png")
s = open(glob.glob(NP + "x_svgmoji*/package/sprites/all.svg")[0], encoding="utf-8").read(); i = s.find('id="1F9A9"'); a = s.rfind("<svg", 0, i); b = s.find("</svg>", i) + 6
svg = re.sub(r'enable-background:[^"]*', "", s[a:b])
bird = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=580, output_height=580))).convert("RGBA")
im = Image.new("RGBA", (W, H), (28, 16, 70, 255)); im.alpha_composite(bird, (210, 10)); im.save(OUT + "bird_r.png")
m = Image.new("L", (W, H)); m.paste(bird.split()[3], (210, 10)); sil(m, (120, 230, 255, 255)).save(OUT + "bird.png")
fs = sorted(glob.glob(OUT + "*.png")); sh = Image.new("RGB", (1500, 300 * ((len(fs) + 4) // 5)))
for k, f in enumerate(fs): sh.paste(Image.open(f).convert("RGB").resize((290, 174)), (k % 5 * 300, k // 5 * 300))
sh.save(ROOT + "/controle/mystere.jpg")
