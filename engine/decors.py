"""Fonds de plateau peints (texture placée derrière le présentateur au pupitre). Chaque fonction renvoie une image 2400x2200 (5 m x 4,58 m)."""
import math, os, random
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageFilter, ImageChops
W, H = 2400, 2520; PX = 480; Y0 = -.30           # px par mètre, bas de l'image sous le sol
GAIN = 1.7
_x = np.linspace(0, GAIN, 4000); _y = (_x * (2.51 * _x + .03)) / (_x * (2.43 * _x + .59) + .14)
X = lambda x: W / 2 + x * PX
Y = lambda y: H - (y - Y0) * PX


def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)
def img(s): return Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1).copy()
def grad(c, stops, x0=0, y0=0, x1=0, y1=H):
    g = cairo.LinearGradient(x0, y0, x1, y1); [g.add_color_stop_rgb(p, *k) for p, k in stops]; c.set_source(g); c.paint()
def rr(c, x, y, w, h, r):
    c.new_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def glow(base, light, r=40, k=1.0):
    """Ajoute le halo lumineux d'un calque de lumières."""
    b = Image.new("RGB", (W, H)); b.paste(light.convert("RGB"), (0, 0), light.split()[3]); s = b.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H))
    s = s.point(lambda v: min(255, int(v * k))); out = ImageChops.screen(base.convert("RGB"), s); out.paste(light.convert("RGB"), (0, 0), light.split()[3]); return out
def finish(im, blur=5, vig=.35, gam=1.):
    a = 255 * (np.asarray(im.convert("RGB").filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255) ** gam; yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * .5)) ** 2 + ((yy - H * .5) / (H * .62)) ** 2); a *= (1 - vig * np.clip(d - .35, 0, 1))[..., None]; return Image.fromarray(np.clip(np.interp(np.clip(a / 255 * .93, 0, .885), _y, _x) / GAIN * 255, 0, 255).astype(np.uint8)).convert("RGBA")   # inverse la courbe du moteur : couleurs fidèles


def arches():
    """Arches d'ampoules, façon grand jeu télévisé."""
    s, c = surf(); grad(c, [(0, (.10, .02, .22)), (1, (.30, .04, .34))]); cx, cy = X(0), Y(1.55); n = 28
    for i in range(n):
        a = 2 * math.pi * i / n; c.move_to(cx, cy); c.arc(cx, cy, 2600, a, a + math.pi / n); c.close_path(); c.set_source_rgba(.95, .20, .55, .20); c.fill()
    L, l = surf()
    for k, (r, col, w) in enumerate(((2.15, (.20, .05, .36), .34), (1.62, (.46, .07, .42), .32), (1.12, (.80, .16, .38), .28))):
        R = r * PX; bw = w * PX
        c.set_line_width(bw); c.set_source_rgba(0, 0, 0, .35); c.arc(cx, cy + 14, R, math.pi, 0); c.line_to(cx + R, H); c.move_to(cx - R, cy); c.line_to(cx - R, H); c.stroke()
        c.set_source_rgb(*col); c.arc(cx, cy, R, math.pi, 0); c.line_to(cx + R, H); c.move_to(cx - R, cy); c.line_to(cx - R, H); c.stroke()
        for off in (-bw * .5, bw * .5):
            c.set_line_width(9); c.set_source_rgb(1, .72, .30); c.arc(cx, cy, R + off, math.pi, 0); c.line_to(cx + R + off, H); c.move_to(cx - R - off, cy); c.line_to(cx - R - off, H); c.stroke()
        m = int(math.pi * R / 78); pts = [(cx - R * math.cos(math.pi * i / m), cy - R * math.sin(math.pi * i / m)) for i in range(m + 1)] + [(cx + q * R, cy + 78 * j) for j in range(1, 14) for q in (-1, 1)]
        for x, y in pts: l.arc(x, y, 19, 0, 7); l.set_source_rgb(1, .90, .62); l.fill()
    return finish(glow(img(s), img(L), 46, 1.5), 3, .3, .80)


def ville():
    """Grande baie vitrée sur une ville la nuit."""
    s, c = surf(); grad(c, [(0, (.04, .05, .20)), (.45, (.22, .12, .42)), (.72, (.85, .34, .42)), (.86, (1, .62, .36))]); rn = random.Random(4)
    for _ in range(140): c.arc(rn.uniform(0, W), rn.uniform(0, H * .42), rn.uniform(1.5, 4), 0, 7); c.set_source_rgba(1, 1, 1, rn.uniform(.3, .9)); c.fill()
    L, l = surf(); l.arc(X(-.95), Y(2.72), 78, 0, 7); l.set_source_rgb(1, .95, .82); l.fill()
    for layer, (col, lo, hi, a) in enumerate((((.36, .17, .42), 1.5, 2.5, .45), ((.17, .09, .28), 1.1, 2.15, .75), ((.07, .05, .15), .9, 1.75, 1))):
        x = -40
        while x < W:
            w = rn.uniform(110, 230); h = Y(rn.uniform(lo, hi)); c.rectangle(x, h, w, H - h); c.set_source_rgb(*col); c.fill()
            if rn.random() < .35: c.rectangle(x + w * .46, h - 90, 9, 90); c.fill()
            for yy in range(int(h) + 26, H, 40):
                for xx in range(int(x) + 16, int(x + w) - 22, 34):
                    if rn.random() < .42: l.rectangle(xx, yy, 17, 22); l.set_source_rgba(*rn.choice([(1, .80, .42), (1, .90, .65), (.65, .85, 1)]), a); l.fill()
            x += w + rn.uniform(0, 14)
    im = glow(img(s), img(L), 22, .9).filter(ImageFilter.GaussianBlur(7)); s, c = surf(); c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(im.convert("RGBA").tobytes("raw", "BGRA")), cairo.FORMAT_ARGB32, W, H)); c.paint()
    for x in (-2.4, -1.2, 0, 1.2, 2.4): c.rectangle(X(x) - 17, 0, 34, H); c.set_source_rgb(.09, .06, .13); c.fill(); c.rectangle(X(x) - 17, 0, 6, H); c.set_source_rgb(.30, .22, .38); c.fill()
    for y in (3.05,): c.rectangle(0, Y(y) - 15, W, 30); c.set_source_rgb(.09, .06, .13); c.fill()
    return finish(img(s), 2.5, .3)


def mur_led():
    """Mur de dalles lumineuses hexagonales."""
    s, c = surf(); grad(c, [(0, (.02, .06, .13)), (1, (.03, .11, .19))]); L, l = surf(); R = 118; rn = random.Random(9); pal = [(.05, .62, .72), (.03, .40, .62), (.10, .78, .66), (1, .55, .16), (.98, .74, .22)]
    for j in range(-1, 13):
        for i in range(-1, 14):
            x = i * R * 1.76 + (j % 2) * R * .88; y = j * R * 1.53; path = lambda k, r: [k.line_to(x + r * math.cos(math.pi / 6 + a * math.pi / 3), y + r * math.sin(math.pi / 6 + a * math.pi / 3)) for a in range(6)]
            c.new_path(); path(c, R * .93); c.close_path(); c.set_source_rgb(.05, .15, .23); c.fill_preserve(); c.set_source_rgb(.10, .30, .40); c.set_line_width(6); c.stroke(); u = rn.random()
            if u < .40:
                col = rn.choice(pal); k = rn.uniform(.45, 1); g = cairo.RadialGradient(x, y, 8, x, y, R); g.add_color_stop_rgba(0, *[min(1, v * 1.15) for v in col], k); g.add_color_stop_rgba(1, *[v * .75 for v in col], k); l.new_path(); path(l, R * .86); l.close_path(); l.set_source(g); l.fill()
    return finish(glow(img(s), img(L), 60, .75), 4, .3, .74)


def cosy():
    """Studio chaleureux : étagères, livres, plantes et guirlande."""
    s, c = surf(); grad(c, [(0, (.13, .20, .24)), (1, (.20, .30, .33))]); L, l = surf(); rn = random.Random(12); bk = [(.80, .30, .22), (.92, .66, .26), (.24, .47, .52), (.90, .84, .72), (.52, .24, .32), (.36, .55, .38), (.20, .25, .42)]
    for x0, x1 in ((-2.4, -.62), (.62, 2.4)):
        a, b = X(x0), X(x1); c.rectangle(a, 0, b - a, H); c.set_source_rgb(.17, .10, .07); c.fill()
        for y in (-.38, .12, .62, 1.12, 1.62, 2.12, 2.62, 3.12, 3.62, 4.12):
            yy = Y(y); g = cairo.LinearGradient(0, yy - 230, 0, yy); g.add_color_stop_rgb(0, .46, .27, .15); g.add_color_stop_rgb(1, .27, .16, .10); c.rectangle(a + 14, yy - 226, b - a - 28, 226); c.set_source(g); c.fill(); x = a + 34
            while x < b - 70:
                u = rn.random()
                if u < .70:
                    for _ in range(rn.randint(3, 6)):
                        w = rn.uniform(24, 46); h = rn.uniform(125, 185)
                        if x + w > b - 30: break
                        cl = rn.choice(bk); c.rectangle(x, yy - h, w, h); c.set_source_rgb(*cl); c.fill(); c.rectangle(x + 5, yy - h * .82, w - 10, 9); c.set_source_rgba(1, .9, .7, .6); c.fill(); x += w + 3
                    x += 14
                elif u < .85 and x + 130 < b - 30:
                    c.rectangle(x + 28, yy - 62, 74, 62); c.set_source_rgb(.88, .82, .74); c.fill()
                    for q in range(11): an = math.pi * (1.08 + .84 * q / 10); c.move_to(x + 65, yy - 60); c.curve_to(x + 65 + 40 * math.cos(an), yy - 90, x + 65 + 80 * math.cos(an), yy - 60 + 110 * math.sin(an), x + 65 + 88 * math.cos(an), yy - 60 + 100 * math.sin(an)); c.set_line_width(15); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(.22, .46 + .02 * (q % 4), .26); c.stroke()
                    x += 142
                elif x + 110 < b - 30:
                    c.arc(x + 50, yy - 105, 42, 0, math.pi); c.line_to(x + 8, yy - 152); c.line_to(x + 92, yy - 152); c.close_path(); c.set_source_rgb(.95, .72, .22); c.fill(); c.rectangle(x + 43, yy - 70, 14, 45); c.rectangle(x + 20, yy - 27, 60, 27); c.fill(); x += 118
                else: break
            c.rectangle(a, yy, b - a, 17); c.set_source_rgb(.50, .30, .17); c.fill()
    for k in range(26):
        x = X(-2.4) + k * W / 25; u = (k % 13) / 12; y = Y(3.02) + 150 * (4 * u * (1 - u)); c.arc(x, y, 5, 0, 7); c.fill(); l.arc(x, y + 14, 17, 0, 7); l.set_source_rgb(1, .84, .52); l.fill()
    return finish(glow(img(s), img(L), 55, 1.2), 8, .3, .84)


def paysage():
    """Décor du thème : ici un paysage en blocs, de jour."""
    s, c = surf(); grad(c, [(0, (.22, .52, .92)), (.75, (.68, .88, 1))]); rn = random.Random(7); B = 78
    def cube(x, y, top, side): c.rectangle(x, y, B + 1, B + 1); c.set_source_rgb(*[v * rn.uniform(.93, 1.05) for v in side]); c.fill(); c.rectangle(x, y, B + 1, B * .30) if top else None; c.set_source_rgb(*(top or side)); c.fill()
    c.rectangle(X(-1.12), Y(3.0), 150, 150); c.set_source_rgb(1, .95, .62); c.fill()
    for x, y, n in ((-2.0, 3.35, 5), (.35, 2.75, 5), (1.25, 3.2, 4), (-1.3, 2.35, 3)):
        c.rectangle(X(x), Y(y), n * B, B * .62); c.set_source_rgba(1, 1, 1, .92); c.fill(); c.rectangle(X(x) + B, Y(y) - B * .5, (n - 2) * B, B * .55); c.fill()
    for (g, d, base, am, f, ph) in (((.50, .72, .72), (.46, .64, .70), 1.75, .32, .9, 1.), ((.36, .66, .38), (.40, .50, .36), 1.42, .22, 1.3, 3.), ((.33, .72, .25), (.47, .32, .20), 1.10, .13, 1.9, 5.)):
        for i in range(W // B + 1):
            h = base + am * math.sin(i * f * .33 + ph) + am * .5 * math.sin(i * f * .81 + ph * 2); y = round(Y(h) / B) * B
            for j, yy in enumerate(range(int(y), H, B)): cube(i * B, yy, g if j == 0 else None, d)
            if base < 1.2 and i % 7 == 2:
                for q in range(3): c.rectangle(i * B, y - (q + 1) * B, B, B); c.set_source_rgb(.40, .27, .16); c.fill()
                for ax in range(-2, 3):
                    for ay in range(3, 6):
                        if ay == 5 and abs(ax) == 2: continue
                        c.rectangle((i + ax) * B, y - (ay + 1) * B, B + 1, B + 1); c.set_source_rgb(.16, rn.uniform(.46, .58), .17); c.fill()
    return finish(img(s), 5, .18)


def pop():
    """Fond pop : dégradé vif, grands points d'interrogation et formes."""
    s, c = surf(); grad(c, [(0, (1, .70, .16)), (.55, (1, .40, .30)), (1, (.86, .16, .46))], 0, 0, W * .5, H)
    c.arc(X(0), Y(2.0), 1.42 * PX, 0, 7); c.set_source_rgba(1, .86, .42, .55); c.fill(); c.arc(X(0), Y(2.0), 1.02 * PX, 0, 7); c.set_source_rgba(1, .94, .66, .60); c.fill()
    im = img(s); from . import ui; from PIL import ImageDraw
    for x, y, sz, an, col in ((-1.05, 2.45, 430, 16, (150, 20, 90)), (1.1, 2.15, 520, -14, (255, 250, 235)), (-1.75, 1.6, 520, -10, (255, 250, 235)), (-.98, 1.42, 300, -18, (255, 200, 50)), (1.02, 1.32, 280, 20, (150, 20, 90)), (1.85, 2.9, 520, 12, (150, 20, 90)), (-.6, 3.6, 460, 8, (255, 250, 235)), (.8, 3.7, 380, -12, (150, 20, 90))):
        t = Image.new("RGBA", (900, 900)); sh = Image.new("RGBA", (900, 900)); f = ui.font(sz, 900)
        ImageDraw.Draw(sh).text((468, 480), "?", font=f, fill=(90, 10, 60, 110), anchor="mm"); ImageDraw.Draw(t).text((450, 450), "?", font=f, fill=col + (255,), anchor="mm"); sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(t); sh = sh.rotate(an, resample=Image.BICUBIC); im.paste(sh, (int(X(x) - 450), int(Y(y) - 450)), sh)
    return finish(im, 2.5, .16)


# nom : (fonction, gain, reflet gauche/droite, lumière principale, titre)
DECORS = {"arches": (arches, GAIN, (1.9, .7, .8), (1.7, .9, .5), (1.02, .95, .90), "Grand jeu tele"), "ville": (ville, GAIN, (1.6, .8, .7), (.8, .7, 1.6), (1.0, .94, .92), "Ville la nuit"),
          "mur_led": (mur_led, GAIN, (.3, 1.4, 1.5), (1.7, 1.0, .4), (1.0, .96, .92), "Mur lumineux"), "cosy": (cosy, GAIN, (1.6, 1.1, .6), (1.5, 1.0, .6), (1.05, .96, .86), "Studio cosy"),
          "paysage": (paysage, GAIN, (1., 1.1, 1.2), (1.2, 1.2, .9), (1.12, 1.08, 1.0), "Decor du theme"), "pop": (pop, GAIN, (1.7, 1., .5), (1.7, .6, .7), (1.10, 1.02, .96), "Fond pop")}


def apply(F, r, name):
    fn, gain, r1, r2, key, _ = DECORS[name]; r.texture("decor_" + name, fn()) if "decor_" + name not in r.textures else None
    F["screens"] = [dict(tex="decor_" + name, pos=(0, Y0 + H / PX / 2, -3.3), yaw=0, w=5.0, gain=gain)] + [s for s in F["screens"] if s["tex"] == "logo"]
    F["beams"] = []; F["podiums"] = []; F["props"] = [p for p in F["props"] if p[0] == "desk"]; F["rim1"], F["rim2"], F["key_col"] = r1, r2, key; return F


# =====================================================================  FONDS PAR THÈME (calques animés)
PATH = []
def lay(im, z=-3.2, anim=None, gain=1.0, **k): return dict(img=im, z=z, anim=anim, gain=gain, **k)
def lights(s, r=30, k=1.2):
    """Calque de lumières avec halo (RGBA) pour les scintillements."""
    L = img(s); b = Image.new("RGB", (W, H)); b.paste(L.convert("RGB"), (0, 0), L.split()[3])
    g = b.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H)).point(lambda v: min(255, int(v * k))); g.paste(L.convert("RGB"), (0, 0), L.split()[3])
    a = Image.fromarray(np.asarray(g).max(2)); a2 = np.asarray(g).astype(np.float32) / np.maximum(np.asarray(a).astype(np.float32), 1)[..., None]
    o = Image.fromarray((np.clip(a2, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); o.putalpha(a); return o
def cut(s, blur=3):
    """Calque découpé (RGBA) légèrement flou."""
    a = np.asarray(img(s)).astype(np.float32); al = a[..., 3:] / 255; p = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return p.filter(ImageFilter.GaussianBlur(blur))
def text(s_img, x, y, t, sz, col, glow_col=None, an=0):
    from . import ui; from PIL import ImageDraw
    n = Image.new("RGBA", (1700, 700)); f = ui.font(sz, 900)
    if glow_col: g = Image.new("RGBA", n.size, glow_col + (0,)); ImageDraw.Draw(g).text((850, 350), t, font=f, fill=glow_col + (255,), anchor="mm", stroke_width=10); n = g.filter(ImageFilter.GaussianBlur(26)); n.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(n).text((850, 350), t, font=f, fill=col + (255,), anchor="mm"); n = n.rotate(an, resample=Image.BICUBIC); s_img.alpha_composite(n, (max(0, int(X(x) - 850)), int(Y(y) - 350))) if X(x) >= 850 else s_img.alpha_composite(n.crop((int(850 - X(x)), 0, 1700, 700)), (0, int(Y(y) - 350)))
    return s_img
def bricks(c, base, rn, bw=112, bh=46):
    for j in range(H // bh + 1):
        for i in range(-1, W // bw + 2):
            k = rn.uniform(.82, 1.12); c.rectangle(i * bw + (j % 2) * bw / 2 + 3, j * bh + 3, bw - 6, bh - 6); c.set_source_rgb(*[min(1, v * k) for v in base]); c.fill()
def disc(c, x, y, r, col, lab):
    c.save(); c.translate(x, y); c.arc(10, 16, r, 0, 7); c.set_source_rgba(0, 0, 0, .4); c.fill(); c.arc(0, 0, r, 0, 7); c.set_source_rgb(*col); c.fill()
    for q in range(14): c.arc(0, 0, r * (.42 + .04 * q), 0, 7); c.set_line_width(2.5); c.set_source_rgba(0, 0, 0, .18); c.stroke()
    for a in (-.9, 2.24): c.move_to(0, 0); c.arc(0, 0, r, a, a + .42); c.close_path(); c.set_source_rgba(1, 1, 1, .28); c.fill()
    c.arc(0, 0, r * .36, 0, 7); c.set_source_rgb(*lab); c.fill(); c.arc(0, 0, r * .05, 0, 7); c.set_source_rgb(.05, .03, .05); c.fill(); c.restore()
def skyline(c, l, rn, y0, lo, hi, col, a, x0=0, x1=W, deco=0.0, win=((1, .80, .42), (1, .90, .65), (.65, .85, 1))):
    x = x0 - 30
    while x < x1:
        w = rn.uniform(95, 200); h = Y(rn.uniform(lo, hi)); c.set_source_rgb(*col); c.rectangle(x, h, w, Y(y0) - h); c.fill()
        if rn.random() < deco:
            for q in range(1, 4): c.rectangle(x + w * .14 * q, h - 34 * q, w * (1 - .28 * q), 36); c.fill()
            c.move_to(x + w * .44, h - 100); c.line_to(x + w * .5, h - 260); c.line_to(x + w * .56, h - 100); c.close_path(); c.fill()
        for yy in range(int(h) + 22, int(Y(y0)) - 20, 36):
            for xx in range(int(x) + 14, int(x + w) - 20, 30):
                if rn.random() < .40: l.rectangle(xx, yy, 14, 19); l.set_source_rgba(*rn.choice(win), a); l.fill()
        x += w + rn.uniform(0, 10)


def d_rapus():
    s, c = surf(); rn = random.Random(3); c.set_source_rgb(.13, .06, .06); c.paint(); bricks(c, (.44, .17, .13), rn)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, .05, .0, .10, .75); g.add_color_stop_rgba(.4, .05, 0, .10, .15); g.add_color_stop_rgba(1, .03, 0, .05, .6); c.set_source(g); c.paint()
    L, l = surf(); x0, x1, y0, y1 = X(-1.62), X(-.36), Y(2.95), Y(1.02); c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip(); l.rectangle(x0, y0, x1 - x0, y1 - y0); l.clip()
    g = cairo.LinearGradient(0, y0, 0, y1); [g.add_color_stop_rgb(p, *k) for p, k in ((0, (.05, .06, .24)), (.55, (.42, .16, .46)), (1, (1, .52, .34)))]; c.set_source(g); c.paint()
    skyline(c, l, rn, .8, 1.7, 2.35, (.26, .13, .38), .5, x0, x1, .5); skyline(c, l, rn, .8, 1.3, 2.0, (.10, .06, .18), 1, x0, x1, .35); c.restore()
    im = glow(img(s), img(L), 16, .8); s, c = surf(); c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(im.convert("RGBA").tobytes("raw", "BGRA")), cairo.FORMAT_ARGB32, W, H)); c.paint()
    c.set_source_rgb(.07, .05, .06)
    for x in (x0, (x0 + x1) / 2, x1): c.rectangle(x - 13, y0 - 13, 26, y1 - y0 + 26); c.fill()
    for y in (y0, y0 + (y1 - y0) * .36, y0 + (y1 - y0) * .70, y1): c.rectangle(x0 - 13, y - 11, x1 - x0 + 26, 22); c.fill()
    for x, y, r, col, lab in ((.98, 2.14, 180, (.96, .72, .22), (.60, .10, .14)), (1.36, 1.44, 165, (.80, .82, .88), (.13, .22, .52)), (.66, 1.46, 122, (.96, .72, .22), (.10, .10, .12)), (-.1, 3.5, 170, (.96, .72, .22), (.13, .22, .52))): disc(c, X(x), Y(y), r, col, lab)
    im = finish(img(s), 2.6, .32); T2, t = surf(); rn = random.Random(8)
    for k in range(34): u = k / 33; t.arc(X(-2.4) + u * W, Y(3.06) + 60 * abs(math.sin(u * math.pi * 5)), 13, 0, 7); t.set_source_rgb(1, .80, .45); t.fill()
    return [lay(im), lay(lights(T2, 34, 1.3), anim=("tw", 1.1, 0))]


def d_rapnoms():
    s, c = surf(); grad(c, [(0, (.02, .02, .09)), (.6, (.06, .05, .20)), (1, (.03, .02, .08))]); rn = random.Random(5); B = []
    for q, (x, a, col) in enumerate(((-1.9, .42, (.16, .32, 1)), (-1.15, .20, (.95, .96, 1)), (-.4, -.10, (1, .16, .22)), (.4, .10, (.16, .32, 1)), (1.15, -.20, (.95, .96, 1)), (1.9, -.42, (1, .16, .22)))):
        t, k = surf(); k.save(); k.translate(X(x), Y(4.55)); k.rotate(-a); g = cairo.LinearGradient(0, 0, 0, 1900); g.add_color_stop_rgba(0, *col, .85); g.add_color_stop_rgba(.5, *col, .30); g.add_color_stop_rgba(1, *col, 0); k.move_to(-24, 0); k.line_to(24, 0); k.line_to(250, 1900); k.line_to(-250, 1900); k.close_path(); k.set_source(g); k.fill(); k.restore(); B.append(lay(cut(t, 9), anim=("tw", 1.3 + .27 * q, q * 1.3), gain=1.25))
    c.set_source_rgb(.10, .10, .15); c.rectangle(0, Y(4.62), W, 26); c.rectangle(0, Y(4.40), W, 20); c.fill()
    for i in range(30): c.move_to(i * 82, Y(4.62)); c.line_to(i * 82 + 82, Y(4.40)); c.set_line_width(9); c.stroke()
    for sx in (-1, 1):
        for j in range(5):
            w, h = 330, 232; x, y = X(sx * 1.30) - w / 2, Y(1.02 + .5 * j) - h; c.rectangle(x, y, w, h - 6); c.set_source_rgb(.085, .085, .12); c.fill(); c.rectangle(x + 5, y + 5, w - 10, h - 16); c.set_line_width(4); c.set_source_rgb(.20, .20, .28); c.stroke()
            for cx in (.27, .73): c.arc(x + w * cx, y + h * .48, 66, 0, 7); c.set_source_rgb(.03, .03, .05); c.fill_preserve(); c.set_line_width(7); c.set_source_rgb(.33, .33, .45); c.stroke(); c.arc(x + w * cx, y + h * .48, 24, 0, 7); c.set_source_rgb(.26, .26, .36); c.fill()
    t, k = surf()
    for row, (yb, r, col) in enumerate(((1.42, 52, (.13, .10, .28)), (1.22, 64, (.07, .05, .16)), (1.02, 76, (.03, .02, .07)))):
        for i in range(17):
            x = i * W / 16 + rn.uniform(-40, 40); y = Y(yb + rn.uniform(-.05, .09)); k.set_source_rgb(*col); k.arc(x, y, r, 0, 7); k.fill(); k.rectangle(x - r * 1.5, y + r * .8, r * 3, H); k.fill()
            if rn.random() < .6: a = rn.uniform(-.35, .35); k.set_line_width(r * .5); k.set_line_cap(cairo.LINE_CAP_ROUND); k.move_to(x + r * 1.1, y + r); k.line_to(x + r * 1.1 + 180 * math.sin(a), y - rn.uniform(120, 210)); k.stroke()
    T2, l = surf()
    for _ in range(46): l.arc(rn.uniform(0, W), Y(rn.uniform(.95, 1.5)), rn.uniform(5, 9), 0, 7); l.set_source_rgb(.9, .95, 1); l.fill()
    return [lay(finish(img(s), 3, .3, .8))] + B + [lay(cut(t, 4), z=-2.9, anim=("dy", .02, 2.6)), lay(lights(T2, 22, 1.6), z=-2.85, anim=("tw", 1.9, .5))]


def d_reveillon():
    s, c = surf(); grad(c, [(0, (.05, .16, .20)), (1, (.08, .25, .27))]); rn = random.Random(6)
    for i in range(0, W, 96): c.rectangle(i, 0, 48, H); c.set_source_rgba(.6, 1, .9, .05); c.fill()
    x0, x1, y0, y1 = X(.42), X(1.62), Y(3.05), Y(1.10); g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, .05, .09, .28); g.add_color_stop_rgb(1, .26, .38, .66); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill(); c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    c.arc(X(1.3), Y(2.7), 58, 0, 7); c.set_source_rgb(1, .97, .86); c.fill()
    for x, h in ((.5, .5), (.78, .72), (1.05, .5), (1.34, .8), (1.6, .55)):
        for q in range(3): c.move_to(X(x), Y(1.2 + h - q * .13)); c.line_to(X(x) - 60 - 26 * q, Y(1.2 + h * .55 - q * .15)); c.line_to(X(x) + 60 + 26 * q, Y(1.2 + h * .55 - q * .15)); c.close_path(); c.set_source_rgb(.10, .20, .32); c.fill()
    c.arc(X(.8), Y(.55), 420, 0, 7); c.arc(X(1.6), Y(.5), 420, 0, 7); c.set_source_rgb(.88, .93, 1); c.fill(); c.restore(); c.set_source_rgb(.93, .86, .76)
    for x in (x0, (x0 + x1) / 2, x1): c.rectangle(x - 15, y0 - 15, 30, y1 - y0 + 30); c.fill()
    for y in (y0, (y0 + y1) / 2, y1): c.rectangle(x0 - 15, y - 13, x1 - x0 + 30, 26); c.fill()
    c.rectangle(x0 - 40, y1 + 8, x1 - x0 + 80, 40); c.fill()
    A, a = surf(); B2, b = surf(); cx = X(-1.05)
    for q in range(6):
        yt, w = 3.02 - .38 * q, 150 + 86 * q; c.move_to(cx, Y(yt)); c.curve_to(cx + w * .3, Y(yt - .3), cx + w * .7, Y(yt - .5), cx + w, Y(yt - .58)); c.curve_to(cx + w * .4, Y(yt - .70), cx - w * .4, Y(yt - .70), cx - w, Y(yt - .58)); c.curve_to(cx - w * .7, Y(yt - .5), cx - w * .3, Y(yt - .3), cx, Y(yt)); c.set_source_rgb(.05 + .012 * q, .30 + .022 * (q % 2), .17); c.fill()
    for q in range(66):
        u = rn.uniform(.06, 1); y = 3.0 - 2.4 * u; x = cx + rn.uniform(-1, 1) * (70 + 500 * u) * .82; r = rn.uniform(15, 24)
        if q % 3: k = a if q % 2 else b; k.arc(x, Y(y), 9, 0, 7); k.set_source_rgb(*rn.choice([(1, .85, .45), (1, .55, .35), (.6, .85, 1)])); k.fill()
        else: cl = rn.choice([(.86, .12, .16), (.95, .70, .22), (.85, .86, .92)]); c.arc(x, Y(y), r, 0, 7); c.set_source_rgb(*cl); c.fill(); c.arc(x - r * .3, Y(y) - r * .3, r * .3, 0, 7); c.set_source_rgba(1, 1, 1, .75); c.fill()
    for k in range(10): an = math.pi / 5 * k - math.pi / 2; rr_ = 74 if k % 2 == 0 else 32; (a.move_to if k == 0 else a.line_to)(cx + rr_ * math.cos(an), Y(3.10) + rr_ * math.sin(an))
    a.close_path(); a.set_source_rgb(1, .88, .45); a.fill()
    for k in range(40): u = k / 39; kk = a if k % 2 else b; kk.arc(u * W, Y(4.35) + 130 * abs(math.sin(u * math.pi * 4)), 15, 0, 7); kk.set_source_rgb(1, .80, .45); kk.fill()
    N, n = surf()
    for _ in range(110): n.arc(rn.uniform(x0 + 20, x1 - 20), rn.uniform(y0 + 20, y1 - 20), rn.uniform(3.5, 8), 0, 7); n.set_source_rgba(1, 1, 1, .9); n.fill()
    return [lay(finish(img(s), 3.2, .32, .9)), lay(cut(N, 2), z=-3.19, anim=("dy", .05, 1.7)), lay(lights(A, 30, 1.5), anim=("tw", 1.4, 0)), lay(lights(B2, 30, 1.5), anim=("tw", 1.4, math.pi))]


def palm(c, x, y, h, lean, col, s=1.0):
    c.set_source_rgb(*col); c.set_line_cap(cairo.LINE_CAP_ROUND); tx, ty = x + lean, y - h
    for q in range(140): u = q / 139; c.arc(x + lean * u ** 1.6, y - h * u, (22 - 9 * u) * s, 0, 7); c.fill()
    for q in range(9):
        an = math.pi * (-1.12 + 1.24 * q / 8); L_ = 250 * s; ex, ey = tx + L_ * math.cos(an), ty + L_ * .55 * math.sin(an) + 95 * s; mx, my = tx + L_ * .55 * math.cos(an), ty + L_ * .62 * math.sin(an) - 50 * s
        c.move_to(tx, ty); c.curve_to(mx, my, mx, my, ex, ey); c.curve_to(mx - 8, my + 46 * s, mx - 6, my + 50 * s, tx, ty + 12 * s); c.close_path(); c.fill()


def d_gta6b():
    s, c = surf(); grad(c, [(0, (.16, .08, .42)), (.38, (.72, .16, .55)), (.62, (1, .42, .42)), (.78, (1, .74, .40))]); rn = random.Random(2)
    c.arc(X(.0), Y(1.95), 1.02 * PX, 0, 7); g = cairo.LinearGradient(0, Y(2.97), 0, Y(1)); g.add_color_stop_rgb(0, 1, .93, .52); g.add_color_stop_rgb(1, 1, .42, .45); c.set_source(g); c.fill()
    for x, y, w in ((-1.6, 3.0, 520), (.7, 2.75, 620), (-.9, 2.45, 420), (1.2, 2.2, 420)):
        for q in range(4): c.save(); c.translate(X(x) + q * w * .2, Y(y) + (q % 2) * 12); c.scale(w * .22, 22); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgba(1, .70, .66, .55); c.fill()
    A, a = surf(); B2, b = surf(); xs = [(-2.45, .72, 1.75, (.96, .62, .66)), (-1.72, .60, 2.25, (.45, .72, .78)), (-1.10, .52, 1.62, (.98, .82, .60)), (.60, .56, 1.70, (.62, .56, .86)), (1.18, .60, 2.32, (.98, .64, .58)), (1.80, .70, 1.85, (.50, .78, .74))]
    for q, (x, w, h, col) in enumerate(xs):
        xx, ww, yy = X(x), w * PX, Y(h); c.rectangle(xx, yy, ww, H); c.set_source_rgb(*[v * .62 for v in col]); c.fill(); c.rectangle(xx + ww * .36, yy - 90, ww * .28, H); c.set_source_rgb(*[v * .74 for v in col]); c.fill()
        k = a if q % 2 else b; nc = [(1, .25, .70), (.25, .95, 1), (1, .75, .30)][q % 3]
        for off in (.36, .64): k.rectangle(xx + ww * off - 4, yy - 90, 8, H); k.set_source_rgb(*nc); k.fill()
        k.rectangle(xx, yy - 3, ww, 9); k.set_source_rgb(*nc); k.fill()
        for r in range(12):
            for z in (.10, .72): c.rectangle(xx + ww * z, yy + 46 + r * 78, ww * .17, 44); c.set_source_rgb(*((1, .86, .52) if rn.random() < .55 else (.20, .16, .32))); c.fill()
    P1, p = surf(); [palm(p, X(x), Y(.2), h * PX, l, (.10, .035, .16), sc) for x, h, l, sc in ((-1.36, 2.35, 90, 1.25), (1.34, 2.15, -80, 1.2), (-2.0, 2.9, 60, 1.3), (2.0, 2.8, -70, 1.3), (-.74, 1.75, -40, .8))]
    return [lay(finish(img(s), 4, .18)), lay(lights(A, 26, 1.3), anim=("tw", 1.2, 0)), lay(lights(B2, 26, 1.3), anim=("tw", 1.6, 2)), lay(cut(P1, 2.5), z=-2.7, anim=("dx", .025, 3.4))]


def d_legendes():
    s, c = surf(); grad(c, [(0, (.02, .04, .12)), (.5, (.05, .10, .26)), (1, (.04, .08, .16))]); rn = random.Random(1); cols = [(.90, .22, .24), (.95, .95, .98), (.22, .42, .92), (.98, .80, .25), (.20, .16, .28), (.32, .30, .42)]
    for tier, (y0, y1) in enumerate(((1.42, 2.15), (2.32, 3.10), (3.26, 4.2))):
        c.rectangle(0, Y(y1), W, Y(y0) - Y(y1)); c.set_source_rgb(.07, .08, .18); c.fill(); yy = Y(y1) + 14
        while yy < Y(y0) - 6:
            for i in range(W // 30 + 1): c.arc(i * 30 + rn.uniform(-6, 6) + (int(yy) % 60) / 4, yy + rn.uniform(-3, 3), 11, 0, 7); k = rn.uniform(.35, .85); c.set_source_rgb(*[v * k for v in rn.choice(cols)]); c.fill()
            yy += 25
        c.rectangle(0, Y(y0), W, 62 if tier else 74); c.set_source_rgb(.03, .16, .34) if tier else c.set_source_rgb(.88, .10, .22); c.fill()
    im = img(s); [text(im, x, 1.345, "QUIZ FACTORY", 46, (255, 255, 255)) for x in (-1.62, -.62, .62, 1.62)]; [text(im, x, 2.255, "★  LÉGENDES  ★", 36, (255, 215, 90)) for x in (-1.5, 0, 1.5)]
    s, c = surf(); c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(im.tobytes("raw", "BGRA")), cairo.FORMAT_ARGB32, W, H)); c.paint()
    for q in range(12): c.rectangle(0, Y(1.265 - .14 * q), W, .15 * PX); c.set_source_rgb(*((.16, .52, .18) if q % 2 else (.20, .62, .22))); c.fill()
    c.rectangle(0, Y(1.22), W, 8); c.set_source_rgb(.95, 1, .95); c.fill()
    A, a = surf()
    for sx in (-1.55, 1.55):
        for i in range(6):
            for j in range(3): a.arc(X(sx) + (i - 2.5) * 62, Y(4.42) + j * 56, 23, 0, 7); a.set_source_rgb(1, 1, .94); a.fill()
    F = []
    for q in range(4):
        t, l = surf()
        for _ in range(9): l.arc(rn.uniform(0, W), Y(rn.uniform(1.5, 4.1)), rn.uniform(7, 12), 0, 7); l.set_source_rgb(1, 1, 1); l.fill()
        F.append(lay(lights(t, 26, 1.8), anim=("fl", 1.9 + .31 * q, q * 1.7)))
    G, g = surf(); g.set_line_width(3); g.set_source_rgba(1, 1, 1, .35); gx0, gx1, gy = X(-1.28), X(1.28), Y(2.30)
    for i in range(33): x = gx0 + i * (gx1 - gx0) / 32; g.move_to(x, gy); g.line_to(x, Y(1.0)); g.stroke()
    for j in range(17): g.move_to(gx0, gy + j * 38); g.line_to(gx1, gy + j * 38); g.stroke()
    g.set_source_rgb(.96, .97, 1); g.set_line_width(24); g.move_to(gx0, Y(.9)); g.line_to(gx0, gy); g.line_to(gx1, gy); g.line_to(gx1, Y(.9)); g.stroke()
    return [lay(finish(img(s), 5, .3, .85)), lay(lights(A, 90, 1.5))] + F + [lay(cut(G, 1.8), z=-2.6)]


def d_francegeo():
    s, c = surf(); grad(c, [(0, (.26, .56, .93)), (.70, (.80, .92, 1))]); rn = random.Random(11); c.arc(X(-.55), Y(2.75), 80, 0, 7); c.set_source_rgb(1, .95, .70); c.fill()
    def ridge(pts, col): c.move_to(0, H); [c.line_to(X(x), Y(y)) for x, y in pts]; c.line_to(W, H); c.close_path(); c.set_source_rgb(*col); c.fill()
    ridge([(-2.6, 1.9), (-2.1, 2.35), (-1.8, 2.15), (-1.12, 2.86), (-.7, 2.25), (-.35, 2.42), (.1, 1.9), (.6, 2.0), (1.1, 1.7), (2.6, 1.6)], (.50, .60, .80))
    for pts in ([(-1.12, 2.86), (-.86, 2.48), (-.97, 2.40), (-1.06, 2.52), (-1.17, 2.36), (-1.28, 2.50), (-1.43, 2.54)], [(-2.1, 2.35), (-1.93, 2.24), (-2.05, 2.16), (-2.2, 2.2), (-2.33, 2.14)], [(-.35, 2.42), (-.16, 2.2), (-.33, 2.24), (-.5, 2.33)]): c.move_to(X(pts[0][0]), Y(pts[0][1])); [c.line_to(X(x), Y(y)) for x, y in pts[1:]]; c.close_path(); c.set_source_rgb(.97, .98, 1); c.fill()
    def hill(cx, cy, rx, ry, col): c.save(); c.translate(X(cx), Y(cy)); c.scale(rx * PX, ry * PX); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*col); c.fill()
    hill(1.3, .9, 2.4, 1.0, (.50, .72, .42)); hill(-1.6, .75, 2.2, 1.0, (.42, .66, .36))
    ex, ey = X(1.04), Y(1.80); c.set_source_rgb(.33, .28, .34); k = PX * 1.12            # tour Eiffel stylisée
    for sx in (-1, 1): c.move_to(ex + sx * .25 * k, ey); c.curve_to(ex + sx * .13 * k, ey - .30 * k, ex + sx * .06 * k, ey - .55 * k, ex + sx * .012 * k, ey - 1.0 * k); c.line_to(ex, ey - 1.0 * k); c.curve_to(ex + sx * .01 * k, ey - .55 * k, ex + sx * .06 * k, ey - .30 * k, ex + sx * .14 * k, ey); c.close_path(); c.fill()
    for yy, w, h in ((.235, .17, .035), (.50, .095, .028), (.90, .035, .02)): c.rectangle(ex - w * k, ey - yy * k - h * k, 2 * w * k, h * k); c.fill()
    c.rectangle(ex - 3, ey - 1.09 * k, 6, .1 * k); c.fill(); c.set_line_width(7); c.arc(ex, ey, .135 * k, math.pi, 0); c.stroke()
    for q in range(5):
        for sx in (-1, 1): a = .20 - .035 * q; c.set_line_width(4); c.move_to(ex + sx * a * k, ey - .05 * k - q * .09 * k); c.line_to(ex - sx * (a - .06) * k * .4, ey - .14 * k - q * .09 * k); c.stroke()
    for i, (x, y, w, h) in enumerate(((-1.92, 1.62, .30, .20), (-1.60, 1.66, .24, .26), (-1.02, 1.62, .30, .20), (-.70, 1.56, .26, .20))):
        c.rectangle(X(x), Y(y + h), w * PX, h * PX + 40); c.set_source_rgb(.96, .90, .78); c.fill(); c.move_to(X(x) - 12, Y(y + h)); c.line_to(X(x + w / 2), Y(y + h + .13)); c.line_to(X(x + w) + 12, Y(y + h)); c.close_path(); c.set_source_rgb(.78, .36, .24); c.fill()
        for z in (.2, .6): c.rectangle(X(x + w * z), Y(y + h * .75), 24, 32); c.set_source_rgb(.36, .46, .62); c.fill()
    c.rectangle(X(-1.32), Y(2.08), .20 * PX, 260); c.set_source_rgb(.93, .88, .78); c.fill(); c.move_to(X(-1.34), Y(2.08)); c.line_to(X(-1.22), Y(2.46)); c.line_to(X(-1.10), Y(2.08)); c.close_path(); c.set_source_rgb(.38, .40, .52); c.fill()
    hill(0, .35, 3.4, 1.12, (.36, .62, .30)); c.save(); c.translate(X(0), Y(.35)); c.scale(3.4 * PX, 1.12 * PX); c.arc(0, 0, 1, 0, 7); c.restore(); c.clip()
    for q in range(-16, 17): c.move_to(X(q * .055), Y(1.52)); c.line_to(X(q * .40), Y(-.3)); c.line_to(X(q * .40 + .24), Y(-.3)); c.line_to(X(q * .055 + .03), Y(1.52)); c.close_path(); c.set_source_rgb(.52, .34, .74); c.fill()
    N, n = surf()
    for x, y, k2 in ((-1.7, 3.2, 1.1), (1.55, 2.98, 1.2), (.2, 3.5, 1.3), (-.3, 4.4, 1.5), (1.7, 4.3, 1.1)):
        for dx, dy, r in ((-90, 0, 48), (-35, -28, 62), (38, -20, 56), (92, 4, 42), (0, 10, 60)): n.arc(X(x) + dx * k2, Y(y) + dy * k2, r * k2, 0, 7); n.set_source_rgba(1, 1, 1, .95); n.fill()
    return [lay(finish(img(s), 4, .12)), lay(cut(N, 7), z=-3.15, anim=("dx", .22, 26))]


def d_hp():
    s, c = surf(); grad(c, [(0, (.07, .06, .13)), (.6, (.17, .13, .20)), (1, (.12, .08, .12))]); rn = random.Random(13)
    for j in range(H // 74 + 1):
        for i in range(-1, W // 150 + 2): k = rn.uniform(.80, 1.16); c.rectangle(i * 150 + (j % 2) * 75 + 3, j * 74 + 3, 144, 68); c.set_source_rgb(.25 * k, .20 * k, .27 * k); c.fill()
    L, l = surf()
    def gothic(k, x, w, y0, y1): r = w; k.new_path(); k.move_to(x - w / 2, y1); k.line_to(x - w / 2, y0); k.arc(x + w / 2, y0, r, math.pi, 4 * math.pi / 3); k.arc(x - w / 2, y0, r, 5 * math.pi / 3, 0); k.line_to(x + w / 2, y1); k.close_path()
    for x in (-1.02, 1.02, 0):
        xx, w = X(x), 390 if x else 470; y0, y1 = (Y(2.45), Y(1.15)) if x else (Y(3.0), Y(1.0)); gothic(c, xx, w + 60, y0, y1 + 26); c.set_source_rgb(.36, .29, .36); c.fill(); c.save(); gothic(c, xx, w, y0, y1); c.clip(); g = cairo.LinearGradient(0, y0 - w * .8, 0, y1); g.add_color_stop_rgb(0, .05, .08, .30); g.add_color_stop_rgb(1, .24, .30, .62); c.set_source(g); c.paint()
        for _ in range(46): c.arc(rn.uniform(xx - w, xx + w), rn.uniform(y0 - w, y1), rn.uniform(1.5, 4.5), 0, 7); c.set_source_rgba(1, 1, .9, .9); c.fill()
        if x > 0: c.arc(xx + 30, y0 + 60, 84, 0, 7); c.set_source_rgb(1, .96, .80); c.fill()
        c.set_source_rgb(.09, .07, .17)
        for tx, th, tw in ((-150, 1.9, 74), (-40, 2.18, 60), (70, 1.75, 90)): c.rectangle(xx + tx, Y(th), tw, H); c.fill(); c.move_to(xx + tx - 14, Y(th)); c.line_to(xx + tx + tw / 2, Y(th + .30)); c.line_to(xx + tx + tw + 14, Y(th)); c.close_path(); c.fill()
        c.restore(); c.set_source_rgb(.30, .24, .32); c.rectangle(xx - 8, y0 - w * .85, 16, y1 - y0 + w * .85); c.fill(); [c.rectangle(xx - w / 2, yy, w, 12) or c.fill() for yy in (y0, (y0 + y1) / 2)]
    for x, col, tr in ((-1.62, (.52, .07, .11), (.92, .70, .25)), (-.50, (.10, .22, .46), (.80, .82, .88)), (.50, (.52, .07, .11), (.92, .70, .25)), (1.62, (.09, .34, .22), (.80, .82, .88))):
        xx, w = X(x), 122; c.move_to(xx - w / 2, Y(4.2)); c.line_to(xx + w / 2, Y(4.2)); c.line_to(xx + w / 2, Y(2.05)); c.line_to(xx, Y(1.82)); c.line_to(xx - w / 2, Y(2.05)); c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_line_width(9); c.set_source_rgb(*tr); c.stroke(); c.save(); c.translate(xx, Y(2.5)); [(c.line_to if q else c.move_to)((34 if q % 2 == 0 else 13) * math.cos(q * math.pi / 4), (34 if q % 2 == 0 else 13) * math.sin(q * math.pi / 4)) for q in range(8)]; c.close_path(); c.set_source_rgb(*tr); c.fill(); c.restore()
    out = [lay(finish(img(s), 3.2, .34, .82))]
    for g_ in range(3):
        t, k = surf(); f, m = surf(); rn = random.Random(20 + g_)
        for q in range(9):
            x, y = -2.2 + 4.4 * ((q * 3 + g_) % 27) / 26, rn.uniform(2.0, 4.4); xx, yy = X(x), Y(y)
            if abs(x) < .34 and y < 2.6: continue
            k.rectangle(xx - 13, yy, 26, 120); k.set_source_rgb(.96, .90, .76); k.fill(); m.save(); m.translate(xx, yy - 24); m.scale(12, 27); m.arc(0, 0, 1, 0, 7); m.restore(); m.set_source_rgb(1, .80, .36); m.fill()
        z = -3.1 + .22 * g_; an = ("dy", .035, 3.1 + .6 * g_, g_ * 2.); out += [lay(cut(t, 2), z=z, anim=an), lay(lights(f, 52, 1.7), z=z + .01, anim=an, tw=(5.1 + g_, g_))]
    return out


def d_records():
    import json, glob
    s, c = surf(); grad(c, [(0, (.03, .05, .17)), (.6, (.06, .16, .34)), (1, (.05, .20, .36))]); rn = random.Random(17)
    for _ in range(230): c.arc(rn.uniform(0, W), rn.uniform(0, H), rn.uniform(1.5, 5), 0, 7); c.set_source_rgba(1, 1, 1, rn.uniform(.3, .9)); c.fill()
    cx, cy, R = X(0), Y(2.12), 1.16 * PX
    for k in range(12): c.arc(cx, cy, R + 12 * k, 0, 7); c.set_source_rgba(.35, .75, 1, .055); c.fill()
    g = cairo.RadialGradient(cx - R * .4, cy - R * .45, R * .1, cx, cy, R); g.add_color_stop_rgb(0, .32, .72, .98); g.add_color_stop_rgb(.7, .08, .38, .78); g.add_color_stop_rgb(1, .03, .16, .44); c.arc(cx, cy, R, 0, 7); c.set_source(g); c.fill(); c.save(); c.arc(cx, cy, R, 0, 7); c.clip()
    topo = json.load(open(ROOT_ + "/assets/monde/land-110m.json")); S_, T_ = topo["transform"]["scale"], topo["transform"]["translate"]; lon0, lat0 = math.radians(-35), math.radians(18)
    def arc(i):
        a = topo["arcs"][~i if i < 0 else i]; x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x * S_[0] + T_[0], y * S_[1] + T_[1]))
        return o[::-1] if i < 0 else o
    for ge in topo["objects"]["land"]["geometries"]:
        for poly in (ge["arcs"] if ge["type"] == "MultiPolygon" else [ge["arcs"]]):
            pts = [p for i in poly[0] for p in arc(i)]; P_ = []; vis = 0
            for lo, la in pts:
                lo, la = math.radians(lo) - lon0, math.radians(la); x = math.cos(la) * math.sin(lo); y = math.cos(lat0) * math.sin(la) - math.sin(lat0) * math.cos(la) * math.cos(lo); z = math.sin(lat0) * math.sin(la) + math.cos(lat0) * math.cos(la) * math.cos(lo)
                if z < 0: n = math.hypot(x, y) or 1; x, y = x / n * 1.03, y / n * 1.03
                else: vis += 1
                P_.append((cx + R * x, cy - R * y))
            if vis < 3: continue
            c.move_to(*P_[0]); [c.line_to(*p) for p in P_[1:]]; c.close_path(); c.set_source_rgb(.42, .80, .42); c.fill_preserve(); c.set_line_width(4); c.set_source_rgb(.26, .60, .34); c.stroke()
    g = cairo.RadialGradient(cx - R * .4, cy - R * .45, R * .5, cx - R * .1, cy - R * .1, R * 1.15); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, .02, .12, .72); c.set_source(g); c.paint(); c.restore()
    T3, t = surf()
    for x, sc in ((-1.08, 1.0), (1.08, 1.0)):
        xx, yy, k = X(x), Y(1.22), 215 * sc; g = cairo.LinearGradient(xx - k * .6, 0, xx + k * .6, 0); [g.add_color_stop_rgb(p, *q) for p, q in ((0, (.72, .42, .06)), (.35, (1, .90, .48)), (.6, (.98, .72, .18)), (1, (.60, .34, .05)))]; t.set_source(g)
        t.rectangle(xx - k * .42, yy, k * .84, k * .20); t.rectangle(xx - k * .30, yy - k * .18, k * .60, k * .19); t.fill(); t.move_to(xx - k * .10, yy - k * .17); t.curve_to(xx - k * .05, yy - k * .5, xx - k * .05, yy - k * .5, xx - k * .12, yy - k * .62); t.line_to(xx + k * .12, yy - k * .62); t.curve_to(xx + k * .05, yy - k * .5, xx + k * .05, yy - k * .5, xx + k * .10, yy - k * .17); t.close_path(); t.fill()
        t.move_to(xx - k * .48, yy - k * 1.50); t.curve_to(xx - k * .46, yy - k * .85, xx - k * .30, yy - k * .62, xx, yy - k * .58); t.curve_to(xx + k * .30, yy - k * .62, xx + k * .46, yy - k * .85, xx + k * .48, yy - k * 1.50); t.close_path(); t.fill(); t.set_line_width(k * .085)
        for sx in (-1, 1): t.move_to(xx + sx * k * .46, yy - k * 1.38); t.curve_to(xx + sx * k * .86, yy - k * 1.42, xx + sx * k * .80, yy - k * .84, xx + sx * k * .34, yy - k * .82); t.stroke()
        t.save(); t.translate(xx, yy - k * 1.10); [(t.line_to if q else t.move_to)(k * (.20 if q % 2 == 0 else .085) * math.sin(q * math.pi / 5), -k * (.20 if q % 2 == 0 else .085) * math.cos(q * math.pi / 5)) for q in range(10)]; t.close_path(); t.set_source_rgb(1, .98, .86); t.fill(); t.restore()
    out = [lay(finish(img(s), 2.6, .2, .92)), lay(cut(T3, 1.6), z=-2.5)]
    for q in range(3):
        f, l = surf()
        for _ in range(9): l.arc(rn.uniform(0, W), rn.uniform(0, H * .72), rn.uniform(5, 9), 0, 7); l.set_source_rgb(1, .93, .70); l.fill()
        out.append(lay(lights(f, 24, 1.7), z=-3.15, anim=("tw", 1.5 + .4 * q, q * 2.1)))
    return out


def d_dessins():
    s, c = surf(); grad(c, [(0, (.24, .66, .98)), (.72, (.80, .95, 1))]); cx, cy = X(0), Y(1.4)
    for i in range(18): a = 2 * math.pi * i / 18; c.move_to(cx, cy); c.arc(cx, cy, 2700, a, a + math.pi / 18); c.close_path(); c.set_source_rgba(1, 1, 1, .20); c.fill()
    for q, col in enumerate(((.96, .30, .34), (1, .62, .22), (1, .88, .30), (.42, .82, .42), (.30, .62, .96), (.60, .42, .88))): c.arc(X(.0), Y(1.35), (1.50 - .085 * q) * PX, math.pi, 0); c.set_line_width(.09 * PX); c.set_source_rgb(*col); c.stroke()
    def hill(x, y, rx, ry, col): c.save(); c.translate(X(x), Y(y)); c.scale(rx * PX, ry * PX); c.arc(0, 0, 1, 0, 7); c.restore(); c.set_source_rgb(*col); c.fill()
    hill(-1.3, .8, 1.5, 1.0, (.36, .78, .42)); hill(1.4, .75, 1.6, 1.0, (.44, .84, .40)); hill(0, .45, 2.8, .95, (.56, .90, .42))
    for x, y, r in ((-.86, 1.66, 100), (.92, 1.62, 115), (-1.32, 1.72, 85), (1.40, 1.70, 80)): c.rectangle(X(x) - 15, Y(y), 30, 150); c.set_source_rgb(.55, .34, .20); c.fill(); [(c.arc(X(x) + dx * r, Y(y) + dy * r, r * .72, 0, 7), c.set_source_rgb(.18, .62 + .06 * q, .32), c.fill()) for q, (dx, dy) in enumerate(((-.5, 0), (.5, 0), (0, -.55), (0, .05)))]
    R_, r = surf()
    for sx in (-1, 1):
        for q in range(6): x = sx * (2.5 - .19 * q); g = cairo.LinearGradient(X(x) - 60, 0, X(x) + 60, 0); g.add_color_stop_rgb(0, .52, .05, .10); g.add_color_stop_rgb(.5, .90, .16, .20); g.add_color_stop_rgb(1, .52, .05, .10); r.rectangle(X(x) - 52, 0, 104, H); r.set_source(g); r.fill()
    for i in range(13): x = i * W / 12; r.arc(x, Y(4.32), W / 23, 0, math.pi); g = cairo.LinearGradient(0, Y(4.7), 0, Y(4.1)); g.add_color_stop_rgb(0, .62, .06, .12); g.add_color_stop_rgb(1, .92, .18, .22); r.set_source(g); r.fill(); r.arc(x, Y(4.32), W / 23, 0, math.pi); r.set_line_width(12); r.set_source_rgb(1, .80, .30); r.stroke()
    r.rectangle(0, 0, W, Y(4.31)); r.set_source_rgb(.66, .07, .13); r.fill()
    N, n = surf(); O, o = surf()
    for x, y, k2 in ((-1.05, 2.95, 1.0), (1.12, 2.82, 1.1), (-.2, 3.6, 1.3), (1.3, 3.7, 1.0)):
        for dx, dy, rr_ in ((-90, 0, 48), (-35, -28, 62), (38, -20, 56), (92, 4, 42), (0, 10, 60)): n.arc(X(x) + dx * k2, Y(y) + dy * k2, rr_ * k2, 0, 7); n.set_source_rgba(1, 1, 1, 1); n.fill()
    for x, y, col in ((-1.18, 2.25, (.96, .30, .44)), (1.22, 2.18, (.98, .72, .20)), (-.72, 2.55, (.46, .38, .92)), (.78, 2.48, (.20, .72, .72))):
        o.move_to(X(x), Y(y) + 62); o.curve_to(X(x) + 14, Y(y) + 160, X(x) - 14, Y(y) + 220, X(x), Y(y) + 330); o.set_line_width(4); o.set_source_rgb(.95, .95, .95); o.stroke(); o.save(); o.translate(X(x), Y(y)); o.scale(54, 66); o.arc(0, 0, 1, 0, 7); o.restore(); o.set_source_rgb(*col); o.fill(); o.save(); o.translate(X(x) - 18, Y(y) - 24); o.scale(11, 17); o.arc(0, 0, 1, 0, 7); o.restore(); o.set_source_rgba(1, 1, 1, .7); o.fill()
    return [lay(finish(img(s), 3.5, .10)), lay(cut(N, 6), z=-3.15, anim=("dx", .16, 21)), lay(cut(O, 2), z=-2.9, anim=("dy", .05, 3.7)), lay(cut(R_, 2), z=-2.75, anim=("dx", .012, 5))]


def d_israel():
    """Israël : Méditerranée en fin d'après-midi, immeubles blancs Bauhaus de Tel Aviv, plage et palmiers."""
    s, c = surf(); grad(c, [(0, (.16, .42, .82)), (.42, (.46, .70, .96)), (.62, (.86, .92, 1))]); rn = random.Random(29)
    c.arc(X(.95), Y(3.55), 78, 0, 7); c.set_source_rgb(1, .97, .82); c.fill()
    for k in range(10): c.arc(X(.95), Y(3.55), 78 + 16 * k, 0, 7); c.set_source_rgba(1, .96, .80, .05); c.fill()
    hz = Y(1.55); c.set_source_rgb(.58, .66, .80)                                   # tours lointaines (brume)
    x = X(-2.7)
    while x < X(2.7):
        w = rn.uniform(50, 120); h = rn.uniform(.25, .95) * PX * (1.6 if abs(x - X(-1.35)) < 260 else 1)
        c.rectangle(x, hz - h, w, h + 2); c.fill(); x += w + rn.uniform(4, 30)
    g = cairo.LinearGradient(0, hz, 0, Y(.55)); g.add_color_stop_rgb(0, .10, .45, .74); g.add_color_stop_rgb(1, .22, .68, .86); c.rectangle(0, hz, W, Y(.55) - hz); c.set_source(g); c.fill()
    g = cairo.LinearGradient(0, Y(.75), 0, H); g.add_color_stop_rgb(0, .96, .86, .64); g.add_color_stop_rgb(1, .86, .72, .50); c.rectangle(0, Y(.75), W, H); c.set_source(g); c.fill()
    c.move_to(0, Y(.75)); [c.line_to(X(-2.5 + .1 * q), Y(.75 + .025 * math.sin(q * 1.3))) for q in range(51)]; c.line_to(W, Y(.70)); c.line_to(W, Y(.80)); c.line_to(0, Y(.80)); c.set_source_rgba(1, 1, 1, .55); c.fill()
    B, b = surf()                                                                    # immeubles Bauhaus (blancs, angles arrondis, balcons en bandeaux)
    for x0, w, h in ((-2.55, .78, 2.05), (-1.86, .62, 1.62), (1.30, .66, 1.72), (1.92, .72, 2.20)):
        xx, ww, yt, yb = X(x0), w * PX, Y(h), Y(.68); rad = ww * .28
        b.new_path(); b.move_to(xx, yb); b.line_to(xx, yt); b.line_to(xx + ww - rad, yt); b.arc(xx + ww - rad, yt + rad, rad, -math.pi / 2, 0); b.line_to(xx + ww, yb); b.close_path()
        g = cairo.LinearGradient(xx, 0, xx + ww, 0); g.add_color_stop_rgb(0, .97, .97, .95); g.add_color_stop_rgb(.7, .93, .92, .89); g.add_color_stop_rgb(1, .80, .80, .82); b.set_source(g); b.fill()
        for yy in np.arange(yt + 70, yb - 40, 118):
            b.rectangle(xx + 26, yy, ww - 52, 46); b.set_source_rgb(.30, .44, .62); b.fill()
            b.rectangle(xx + 14, yy + 46, ww - 28, 16); b.set_source_rgb(1, 1, 1); b.fill(); b.rectangle(xx + 14, yy + 62, ww - 28, 6); b.set_source_rgba(0, 0, 0, .12); b.fill()
        b.rectangle(xx + ww * .45, yt - 30, ww * .12, 30); b.set_source_rgb(.90, .90, .88); b.fill()
    fx, fy, fw, fh = X(.74), Y(2.42), 300, 216                                     # drapeau d'Israël sur un mât (toit de l'immeuble de gauche)
    b.rectangle(fx - 11, fy - 16, 12, Y(.78) - fy + 16); b.set_source_rgb(.62, .64, .68); b.fill(); b.arc(fx - 6, fy - 26, 14, 0, 7); b.set_source_rgb(.85, .80, .55); b.fill()
    wave = lambda u, v: (fx + u * fw, fy + v * fh + 15 * math.sin(u * 5.2) * u)
    def quad(u0, u1, v0, v1, col):
        b.new_path(); b.move_to(*wave(u0, v0)); [b.line_to(*wave(u0 + (u1 - u0) * q / 30, v0)) for q in range(31)]; [b.line_to(*wave(u1 - (u1 - u0) * q / 30, v1)) for q in range(31)]; b.close_path(); b.set_source_rgb(*col); b.fill()
    quad(0, 1, 0, 1, (.98, .98, .98)); BL = (.0, .22, .72); quad(0, 1, .10, .25, BL); quad(0, 1, .75, .90, BL)
    cx, cy = wave(.5, .5); R = fh * .19; b.set_line_width(fh * .035); b.set_source_rgb(*BL); b.set_line_join(cairo.LINE_JOIN_MITER)
    for a0 in (-math.pi / 2, math.pi / 2): b.new_path(); [(b.line_to if q else b.move_to)(cx + R * math.cos(a0 + q * 2 * math.pi / 3), cy + R * math.sin(a0 + q * 2 * math.pi / 3)) for q in range(3)]; b.close_path(); b.stroke()
    for q in range(30): u = q / 30; quad(u, u + 1 / 30, 0, 1, (0, 0, 0)) if False else None; b.new_path(); b.move_to(*wave(u, 0)); b.line_to(*wave(u + 1 / 30, 0)); b.line_to(*wave(u + 1 / 30, 1)); b.line_to(*wave(u, 1)); b.close_path(); b.set_source_rgba(0, 0, 0, .10 * max(0, math.sin(u * 5.2 + 1.6))); b.fill()
    N, n = surf()
    for x, y, k2 in ((-1.6, 3.9, 1.0), (.1, 4.25, 1.3), (1.9, 3.95, .9), (-.6, 3.35, .8)):
        for dx, dy, r in ((-90, 0, 48), (-35, -28, 62), (38, -20, 56), (92, 4, 42), (0, 10, 60)): n.arc(X(x) + dx * k2, Y(y) + dy * k2, r * k2, 0, 7); n.set_source_rgba(1, 1, 1, .92); n.fill()
    L, l = surf()
    for _ in range(70): l.rectangle(rn.uniform(0, W), rn.uniform(hz + 20, Y(.85)), rn.uniform(14, 40), 4); l.set_source_rgba(1, 1, .95, .9); l.fill()
    P1, p = surf(); [palm(p, X(x), Y(.1), h * PX, lean, (.16, .30, .20), sc) for x, h, lean, sc in ((-1.30, 2.55, 70, 1.15), (1.62, 2.35, -60, 1.1), (-2.15, 3.05, 50, 1.3), (2.2, 2.95, -60, 1.3))]
    return [lay(finish(img(s), 3.5, .14)), lay(cut(N, 6), z=-3.15, anim=("dx", .18, 24)), lay(lights(L, 18, 1.4), z=-3.12, anim=("tw", 1.3, 0)), lay(cut(B, 1.6), z=-2.9), lay(cut(P1, 2.2), z=-2.7, anim=("dx", .02, 3.8))]


import os as _o
ROOT_ = _o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))
THEMES9 = {"rapus": (d_rapus, (1.7, .8, .6), (.9, .6, 1.5), (1.04, .94, .88)), "rapnoms": (d_rapnoms, (.5, .7, 1.8), (1.8, .5, .6), (1.0, .96, .96)), "reveillon": (d_reveillon, (1.7, 1.0, .5), (.7, .9, 1.5), (1.06, .96, .86)),
           "gta6b": (d_gta6b, (1.8, .7, .9), (1.7, .9, .5), (1.08, .96, .90)), "legendes": (d_legendes, (1.2, 1.3, 1.5), (1.2, 1.4, 1.3), (1.08, 1.05, 1.0)), "francegeo": (d_francegeo, (1.1, 1.2, 1.4), (1.3, 1.2, .9), (1.12, 1.07, 1.0)),
           "hp": (d_hp, (1.7, 1.1, .5), (.7, .8, 1.6), (1.04, .94, .84)), "records": (d_records, (.7, 1.2, 1.7), (1.6, 1.2, .5), (1.05, 1.0, .95)), "dessins": (d_dessins, (1.3, 1.2, 1.2), (1.5, 1.1, .9), (1.12, 1.06, 1.0)),
           "israel": (d_israel, (1.2, 1.25, 1.45), (1.45, 1.25, 1.0), (1.10, 1.06, 1.0))}

from .decors_jan import THEMES_JAN
THEMES9.update(THEMES_JAN)


def setup(r, name):
    fn = THEMES9[name][0]; L = fn(); bw = W / PX
    if os.environ.get("QF_NET") == "tiktok":                                           # TikTok recompresse fort : fond adouci, sans petites particules
        from PIL import ImageFilter
        L = [y for y in L if not (y.get("anim") and y["anim"][0] == "dy")]
        for y in L: y["img"] = y["img"].filter(ImageFilter.GaussianBlur(2.2))
    for i, y in enumerate(L):
        im = y.pop("img"); y["tex"] = f"dk_{name}_{i}"; r.texture(y["tex"], im)
    return L


def apply9(F, layers, name, t):
    """Remplace le plateau par les calques animés du thème."""
    _, r1, r2, key = THEMES9[name]; out = []; cz = F["cam"]["pos"][2]
    for i, L in enumerate(layers):
        k = (cz - L["z"]) / (cz + 3.2); a = 1.; dx = dy = 0.; an = L["anim"]               # k : garde la même taille apparente quel que soit le plan
        if an:
            ph = an[3] if len(an) > 3 else (an[2] if an[0] in ("tw", "fl") else 0)
            if an[0] == "tw": a = .62 + .38 * math.sin(t * an[1] * 2 + ph)
            elif an[0] == "fl": a = max(0, math.sin(t * an[1] * 2 + ph)) ** 14
            elif an[0] == "dx": dx = an[1] * math.sin(2 * math.pi * t / an[2] + ph)
            elif an[0] == "dy": dy = an[1] * math.sin(2 * math.pi * t / an[2] + ph)
        if "tw" in L: a *= .82 + .10 * math.sin(t * L["tw"][0] * 1.7) + .08 * math.sin(t * L["tw"][0] * 2.9 + L["tw"][1])
        w = 5.0 * k; cy = 1.76 + (Y0 + H / PX / 2 - 1.76) * k
        out.append(dict(tex=L["tex"], pos=(dx, cy + dy, L["z"]), yaw=0, w=w, gain=GAIN * L["gain"] if i == 0 else 1.35 * L["gain"], alpha=a))
    F["screens"] = out + F["screens_desk"]; F["beams"] = []; F["podiums"] = []; F["decor"] = True; F["rim1"], F["rim2"], F["key_col"] = r1, r2, key; return F
