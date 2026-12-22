"""Fonds de plateau peints (texture placée derrière le présentateur au pupitre). Chaque fonction renvoie une image 2400x2200 (5 m x 4,58 m)."""
import math, random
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
