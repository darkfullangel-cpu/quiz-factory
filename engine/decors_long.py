"""Fonds peints 16:9 du Grand Quiz (14 m x 5,25 m) : un univers par manche. Même technique que decors.py."""
import math, random, functools
import cairocffi as cairo
from PIL import Image, ImageFilter
from . import decors as D
W, H, PX = 4480, 1680, 320


def wide(fn):
    @functools.wraps(fn)
    def f():
        o = (D.W, D.H, D.PX); D.W, D.H, D.PX = W, H, PX
        try: return fn()
        finally: D.W, D.H, D.PX = o
    return f
X = lambda x: W / 2 + x * PX
Y = lambda y: H - (y - D.Y0) * PX
def rays(c, cx, cy, n, col, a):
    for i in range(n): q = 2 * math.pi * i / n; c.move_to(cx, cy); c.arc(cx, cy, 5000, q, q + math.pi / n); c.close_path(); c.set_source_rgba(*col, a); c.fill()
def heart(c, x, y, r):
    c.move_to(x, y + r * .95); c.curve_to(x - r * 1.5, y - r * .1, x - r * .8, y - r * 1.15, x, y - r * .35); c.curve_to(x + r * .8, y - r * 1.15, x + r * 1.5, y - r * .1, x, y + r * .95); c.close_path()
def bulbs(pts, r, col, odd):
    s, l = D.surf()
    for i, (x, y) in enumerate(pts):
        if i % 2 == odd: l.arc(x, y, r, 0, 7); l.set_source_rgb(*col); l.fill()
    return D.lights(s, 26, 1.5)


def _arches(cols, bg0, bg1, ray, bulb):
    s, c = D.surf(); D.grad(c, [(0, bg0), (1, bg1)]); cx, cy = X(0), Y(1.5); rays(c, cx, cy, 34, ray, .20); pts = []
    for r, col, w in ((5.1, cols[0], .42), (4.15, cols[1], .40), (3.2, cols[0], .38), (2.3, cols[1], .34), (1.45, cols[2], .30)):
        R, bw = r * PX, w * PX
        def path(q): c.new_path(); c.move_to(cx - q, H); c.line_to(cx - q, cy); c.arc(cx, cy, q, math.pi, 0); c.line_to(cx + q, H)
        path(R); c.set_line_width(bw + 16); c.set_source_rgba(0, 0, 0, .30); c.stroke(); path(R); c.set_line_width(bw); c.set_source_rgb(*col); c.stroke()
        for o in (-.5, .5): path(R + o * bw); c.set_line_width(7); c.set_source_rgb(*bulb); c.stroke()
        m = int(math.pi * R / 62); pts += [(cx - R * math.cos(math.pi * i / m), cy - R * math.sin(math.pi * i / m)) for i in range(m + 1)] + [(cx + q * R, cy + 62 * j) for j in range(1, 10) for q in (-1, 1)]
    return [D.lay(D.finish(D.img(s), 2.4, .22, .85)), D.lay(bulbs(pts, 13, (1, .92, .66), 0), z=-3.18, anim=("tw", 2.2, 0)), D.lay(bulbs(pts, 13, (1, .92, .66), 1), z=-3.17, anim=("tw", 2.2, math.pi))]
@wide
def jeu(): return _arches([(.22, .06, .42), (.52, .08, .44), (.86, .18, .40)], (.10, .02, .22), (.30, .04, .34), (.95, .20, .55), (1, .72, .30))
@wide
def or_():
    L = _arches([(.62, .34, .05), (.86, .52, .10), (.98, .74, .24)], (.62, .30, .04), (.95, .58, .12), (1, .92, .50), (1, .95, .70)); s, c = D.surf(); rn = random.Random(5)
    for _ in range(46): heart(c, rn.uniform(0, W), rn.uniform(0, H * .7), rn.uniform(16, 40)); c.set_source_rgba(.98, .22, .34, rn.uniform(.6, .95)); c.fill()
    return L + [D.lay(D.cut(s, 1.5), z=-2.95, anim=("dy", .10, 5))]


@wide
def biblio():
    """Manche 1, culture générale : grande bibliothèque, globe et lampes."""
    s, c = D.surf(); D.grad(c, [(0, (.22, .11, .06)), (1, (.32, .17, .09))]); rn = random.Random(12); pal = [(.62, .16, .16), (.14, .30, .46), (.16, .40, .30), (.80, .58, .22), (.44, .20, .40), (.84, .74, .56), (.76, .34, .14), (.18, .22, .38)]; bay = 1.55
    for b in range(-5, 6):
        x0 = b * bay - bay / 2
        for q in range(8):
            y = -.05 + .60 * q; c.rectangle(X(x0), Y(y + .60), bay * PX, .60 * PX); c.set_source_rgb(.12, .055, .03); c.fill(); x = X(x0) + 26; end = X(x0 + bay) - 26
            while x < end - 16:
                if rn.random() < .06: x += rn.uniform(30, 70); continue
                w = rn.uniform(15, 34); h = rn.uniform(.36, .52) * PX; k = rn.uniform(.75, 1.1); col = rn.choice(pal); w = min(w, end - x)
                g = cairo.LinearGradient(x, 0, x + w, 0); g.add_color_stop_rgb(0, *[v * k * .65 for v in col]); g.add_color_stop_rgb(.4, *[min(1, v * k * 1.1) for v in col]); g.add_color_stop_rgb(1, *[v * k * .6 for v in col])
                c.rectangle(x, Y(y + .03) - h, w, h); c.set_source(g); c.fill(); c.set_source_rgba(.95, .80, .42, .75)
                for f in (.16, .80): c.rectangle(x + 2, Y(y + .03) - h * f, w - 4, 4); c.fill()
                x += w + 2
            c.rectangle(X(x0), Y(y + .035), bay * PX, .05 * PX); c.set_source_rgb(.52, .30, .15); c.fill()
        for sx in (x0,): g = cairo.LinearGradient(X(sx) - 26, 0, X(sx) + 26, 0); g.add_color_stop_rgb(0, .34, .18, .09); g.add_color_stop_rgb(.5, .66, .40, .20); g.add_color_stop_rgb(1, .30, .15, .08); c.rectangle(X(sx) - 26, 0, 52, H); c.set_source(g); c.fill()
    T, l = D.surf()
    for b in range(-5, 6): l.arc(X(b * bay - bay / 2), Y(2.95), 26, 0, 7); l.set_source_rgb(1, .86, .56); l.fill()
    return [D.lay(D.finish(D.img(s), 3.2, .26, .80)), D.lay(D.lights(T, 90, 1.7), z=-3.1, tw=(1.6, 1))]


@wide
def musee():
    """Manche 2, image mystère : galerie de tableaux cachés sous les projecteurs."""
    s, c = D.surf(); D.grad(c, [(0, (.03, .14, .20)), (.8, (.06, .28, .34)), (1, (.05, .16, .20))]); from . import ui; from PIL import ImageDraw
    for x in range(0, W, 96): c.rectangle(x, 0, 44, H); c.set_source_rgba(1, 1, 1, .022); c.fill()
    fr = [(-2.95, 2.45, 1.15, 1.45), (-1.45, 2.62, 1.05, 1.05), (1.55, 2.62, 1.25, 1.05), (3.15, 2.45, 1.15, 1.45), (4.75, 2.60, 1.25, 1.05)]; cols = [(.44, .16, .48), (.80, .36, .18), (.14, .36, .62), (.62, .16, .28), (.20, .46, .32)]
    for (x, y, w, h), col in zip(fr, cols):
        a, b, w, h = X(x - w / 2), Y(y + h / 2), w * PX, h * PX; c.rectangle(a + 14, b + 22, w, h); c.set_source_rgba(0, 0, 0, .45); c.fill(); g = cairo.LinearGradient(a, b, a + w, b + h); [g.add_color_stop_rgb(p, *q) for p, q in ((0, (.98, .82, .40)), (.4, (.66, .42, .10)), (.7, (.96, .76, .32)), (1, (.55, .33, .08)))]; c.rectangle(a, b, w, h); c.set_source(g); c.fill()
        c.rectangle(a + 34, b + 34, w - 68, h - 68); g = cairo.LinearGradient(0, b, 0, b + h); g.add_color_stop_rgb(0, *[v * 1.15 for v in col]); g.add_color_stop_rgb(1, *[v * .5 for v in col]); c.set_source(g); c.fill()
    im = D.img(s); d = ImageDraw.Draw(im); f = ui.font(210, 900)
    for x, y, w, h in fr: d.text((X(x), Y(y)), "?", font=f, fill=(255, 236, 190, 255), anchor="mm")
    L, l = D.surf()
    for x, y, w, h in fr:
        g = cairo.LinearGradient(0, Y(4.5), 0, Y(y - h / 2)); g.add_color_stop_rgba(0, 1, .93, .72, .55); g.add_color_stop_rgba(1, 1, .93, .72, .0); l.move_to(X(x) - 26, Y(4.6)); l.line_to(X(x) + 26, Y(4.6)); l.line_to(X(x + w * .62), Y(y - h / 2)); l.line_to(X(x - w * .62), Y(y - h / 2)); l.close_path(); l.set_source(g); l.fill()
    return [D.lay(D.finish(im, 2.6, .30, .85)), D.lay(D.cut(L, 14), z=-3.1, gain=.62, tw=(1.1, 2))]


@wide
def vraifaux():
    """Manche 3 : panneaux lumineux VRAI (vert) et FAUX (rouge) alternés."""
    s, c = D.surf(); D.grad(c, [(0, (.05, .05, .13)), (1, (.09, .08, .20))]); A, a = D.surf(); B, b = D.surf()
    for i in range(-6, 7):
        v = i % 2 == 0; x = i * 1.32 - .66; col = (.05, .46, .28) if v else (.60, .08, .16); g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *[k * 1.25 for k in col]); g.add_color_stop_rgb(1, *[k * .35 for k in col]); D.rr(c, X(x - .60), Y(4.75), 1.20 * PX, 5.2 * PX, 40); c.set_source(g); c.fill()
        l = a if v else b; D.rr(l, X(x - .60), Y(4.75), 1.20 * PX, 5.2 * PX, 40); l.set_line_width(9); l.set_source_rgb(*((.35, 1, .62) if v else (1, .36, .42))); l.stroke(); l.set_line_width(40); l.set_line_cap(cairo.LINE_CAP_ROUND)
        for y in (3.55, 2.15, .85):
            if v: l.move_to(X(x) - 74, Y(y)); l.line_to(X(x) - 20, Y(y) + 58); l.line_to(X(x) + 82, Y(y) - 66)
            else: l.move_to(X(x) - 62, Y(y) - 62); l.line_to(X(x) + 62, Y(y) + 62); l.move_to(X(x) + 62, Y(y) - 62); l.line_to(X(x) - 62, Y(y) + 62)
            l.stroke()
    return [D.lay(D.finish(D.img(s), 3, .28)), D.lay(D.lights(A, 40, 1.1), z=-3.15, gain=.72, anim=("tw", .8, 0)), D.lay(D.lights(B, 40, 1.1), z=-3.14, gain=.72, anim=("tw", .8, math.pi))]


@wide
def intrus():
    """Manche 4 : un mur de visages identiques… et un intrus."""
    s, c = D.surf(); D.grad(c, [(0, (.98, .62, .16)), (1, (.92, .36, .20))]); rays(c, X(0), Y(1.6), 30, (1, .92, .45), .22); N, n = D.surf()
    def face(l, x, y, r, col, odd):
        l.save(); l.translate(x, y)
        if odd: D.rr(l, -r, -r, 2 * r, 2 * r, r * .3)
        else: l.new_path(); l.arc(0, 0, r, 0, 7)
        l.set_source_rgb(*col); l.fill_preserve(); l.set_line_width(7); l.set_source_rgb(*[v * .6 for v in col]); l.stroke()
        for e in (-1, 1): l.arc(e * r * .36, -r * .16, r * .22, 0, 7); l.set_source_rgb(1, 1, 1); l.fill(); l.arc(e * r * .36 + r * .06, -r * .14, r * .11, 0, 7); l.set_source_rgb(.08, .06, .14); l.fill()
        l.set_line_width(r * .10); l.set_source_rgb(.08, .06, .14); l.new_path(); (l.arc_negative if odd else l.arc)(0, r * (.62 if odd else .18), r * .36, *((-.5, math.pi + .5) if odd else (.35, math.pi - .35))); l.stroke(); l.restore()
    for j in range(6):
        for i in range(-9, 10):
            x, y = i * .86 + (j % 2) * .43, .35 + j * .82; odd = j == 3 and i == -2; face(n if odd else c, X(x), Y(y), 98, (.94, .20, .52) if odd else (.10, .62, .68), odd)
    return [D.lay(D.finish(D.img(s), 4, .14, .92)), D.lay(D.cut(N, 1.6), z=-3.12, anim=("dy", .035, 1.6))]


@wide
def finale():
    """Finale, mort subite : arène rouge, projecteurs, flammes et braises."""
    s, c = D.surf(); D.grad(c, [(0, (.07, .01, .03)), (.6, (.34, .03, .06)), (1, (.62, .12, .05))]); rays(c, X(0), Y(1.4), 26, (1, .16, .12), .17); rn = random.Random(3)
    for j in range(5):
        for i in range(138): c.arc(i * W / 136 + rn.uniform(-9, 9), Y(1.15 + .23 * j) + rn.uniform(-7, 7), 21, 0, 7); k = .10 + .035 * j; c.set_source_rgb(k * 1.3, k * .18, k * .25); c.fill()
    L, l = D.surf()
    for x, a in ((-3.4, .30), (-1.9, .16), (1.3, -.10), (3.0, -.22), (4.7, -.34)):
        g = cairo.LinearGradient(0, 0, 0, Y(1.0)); g.add_color_stop_rgba(0, 1, .55, .40, .75); g.add_color_stop_rgba(1, 1, .3, .2, 0); l.move_to(X(x) - 20, 0); l.line_to(X(x) + 20, 0); l.line_to(X(x + a * 4) + 190, Y(.9)); l.line_to(X(x + a * 4) - 190, Y(.9)); l.close_path(); l.set_source(g); l.fill()
    out = [D.lay(D.finish(D.img(s), 3.5, .30)), D.lay(D.cut(L, 12), z=-3.15, gain=.7, tw=(1.5, 0))]
    for q in range(2):
        F, f = D.surf(); r2 = random.Random(20 + q)
        for i in range(40):
            x = (i + .5 * q) * W / 39; h = r2.uniform(150, 330)
            for k, col in ((1, (.96, .26, .05)), (.66, (1, .58, .10)), (.36, (1, .92, .52))): f.move_to(x - 78 * k, Y(.80)); f.curve_to(x - 84 * k, Y(.80) - h * k * .5, x - 18 * k, Y(.80) - h * k * .5, x + r2.uniform(-20, 20), Y(.80) - h * k); f.curve_to(x + 26 * k, Y(.80) - h * k * .5, x + 84 * k, Y(.80) - h * k * .45, x + 78 * k, Y(.80)); f.close_path(); f.set_source_rgb(*col); f.fill()
        g = cairo.LinearGradient(0, Y(.86), 0, Y(.30)); g.add_color_stop_rgb(0, .96, .30, .06); g.add_color_stop_rgb(1, .30, .03, .03); f.rectangle(0, Y(.81), W, H); f.set_source(g); f.fill(); out.append(D.lay(D.cut(F, 5), z=-3.05 + .1 * q, gain=.9, anim=("dy", .07, 1.1 + .3 * q, q * 2)))
    for q in range(3):
        E, e = D.surf()
        for _ in range(22): e.arc(rn.uniform(0, W), rn.uniform(0, H * .8), rn.uniform(3, 7), 0, 7); e.set_source_rgb(1, .62, .22); e.fill()
        out.append(D.lay(D.lights(E, 18, 1.6), z=-2.9, anim=("tw", 1.3 + .4 * q, 2 * q)))
    return out


THEMES = {"jeu": (jeu, (1.7, .9, .7), (1.2, .7, 1.4), (1.05, .97, .93)), "or": (or_, (1.8, 1.3, .5), (1.6, 1.1, .5), (1.10, 1.02, .88)), "biblio": (biblio, (1.7, 1.1, .6), (1.4, 1.0, .7), (1.06, .98, .88)), "musee": (musee, (.7, 1.4, 1.5), (1.6, 1.2, .6), (1.03, 1.0, .96)),
          "vraifaux": (vraifaux, (.6, 1.6, .9), (1.6, .5, .6), (1.03, .99, .97)), "intrus": (intrus, (1.7, 1.1, .5), (.7, 1.5, 1.5), (1.10, 1.03, .95)), "finale": (finale, (1.8, .5, .3), (1.7, .7, .3), (1.05, .92, .88))}


def setup(r):
    out = {}
    for n, (fn, *_) in THEMES.items():
        out[n] = fn()
        for i, y in enumerate(out[n]): y["tex"] = f"dl_{n}_{i}"; r.texture(y["tex"], y.pop("img"))
    return out


def layers(L, name, t, cz, al=1.):
    out = []
    for i, y in enumerate(L[name]):
        k = (cz - y["z"]) / (cz + 3.2); a = 1.; dy = 0.; an = y["anim"]
        if an:
            ph = an[3] if len(an) > 3 else (an[2] if an[0] == "tw" else 0)
            if an[0] == "tw": a = .62 + .38 * math.sin(t * an[1] * 2 + ph)
            else: dy = an[1] * math.sin(2 * math.pi * t / an[2] + ph)
        if "tw" in y: a *= .82 + .10 * math.sin(t * y["tw"][0] * 1.7) + .08 * math.sin(t * y["tw"][0] * 2.9 + y["tw"][1])
        out.append(dict(tex=y["tex"], pos=(0, 1.76 + (D.Y0 + H / PX / 2 - 1.76) * k + dy, y["z"]), yaw=0, w=W / PX * k, gain=D.GAIN * y["gain"] if i == 0 else 1.35 * y["gain"], alpha=a * al))
    return out
