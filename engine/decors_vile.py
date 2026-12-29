"""Fond Vilebrequin (29/12/2026) : atelier de préparateur et monospace Multipla dessiné en style cartoon brillant (aucun logo)."""
import math, random
import cairocffi as cairo
from PIL import Image
from .decors import surf, img, grad, rr, lay, lights, cut, finish, text, X, Y, W, H, PX
from .decors_jan import ell, halo


def body_path(c):
    c.new_path(); c.move_to(40, -70)
    c.curve_to(10, -80, 5, -150, 15, -225); c.curve_to(25, -285, 60, -305, 120, -312); c.curve_to(200, -318, 250, -320, 272, -325)
    c.curve_to(300, -335, 296, -398, 318, -432); c.curve_to(332, -452, 352, -464, 388, -470); c.curve_to(432, -600, 472, -722, 545, -754)
    c.curve_to(800, -768, 1100, -765, 1215, -752); c.curve_to(1265, -745, 1287, -705, 1290, -650); c.line_to(1298, -200); c.curve_to(1300, -120, 1290, -75, 1250, -70); c.close_path()


def glass_path(c):
    c.new_path(); c.move_to(400, -480); c.curve_to(444, -604, 484, -708, 552, -738); c.line_to(1203, -732)
    c.curve_to(1244, -725, 1260, -696, 1260, -650); c.line_to(1262, -484); c.close_path()


def wheel(c, x, y):
    c.arc(x, y, 152, 0, 7); c.set_source_rgb(.05, .05, .06); c.fill()
    c.arc(x, y, 128, 0, 7); g = cairo.RadialGradient(x - 30, y - 30, 20, x, y, 130); g.add_color_stop_rgb(0, .22, .22, .24); g.add_color_stop_rgb(1, .08, .08, .09); c.set_source(g); c.fill()
    c.arc(x, y, 84, 0, 7); g = cairo.RadialGradient(x - 25, y - 30, 8, x, y, 88); g.add_color_stop_rgb(0, .98, .98, 1); g.add_color_stop_rgb(.7, .70, .72, .76); g.add_color_stop_rgb(1, .45, .46, .50); c.set_source(g); c.fill()
    c.set_source_rgb(.30, .31, .34)
    for a in range(5):
        t = a * 2 * math.pi / 5 - .3; c.save(); c.translate(x, y); c.rotate(t); rr(c, 22, -13, 56, 26, 12); c.fill(); c.restore()
    c.arc(x, y, 22, 0, 7); c.set_source_rgb(.85, .86, .9); c.fill(); c.arc(x, y, 22, 0, 7); c.set_line_width(5); c.set_source_rgb(.3, .3, .33); c.stroke()


def draw_car(c, ox, oy, s, col=(.10, .42, .92)):
    c.save(); c.translate(ox, oy); c.scale(s, s)
    ell(c, 650, -10, 700, 46); c.set_source_rgba(0, 0, 0, .45); c.fill()                                       # ombre
    for x in (250, 1040): c.arc(x, -125, 160, math.pi, 0); c.set_source_rgb(.04, .04, .05); c.fill()
    body_path(c); g = cairo.LinearGradient(0, -760, 0, -70)
    for p, k in ((0, 1.25), (.45, 1.12), (.62, 1.0), (1, .62)): g.add_color_stop_rgb(p, *[min(1, v * k) for v in col])
    c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    c.rectangle(0, -150, 1310, 90); c.set_source_rgb(.20, .20, .23); c.fill()                                   # bas de caisse gris
    c.rectangle(110, -262, 1190, 30); c.set_source_rgb(.18, .18, .21); c.fill()                                 # baguette latérale
    g = cairo.LinearGradient(0, -472, 0, -420); g.add_color_stop_rgba(0, 1, 1, 1, .50); g.add_color_stop_rgba(1, 1, 1, 1, 0); c.rectangle(0, -472, 1310, 52); c.set_source(g); c.fill()
    g = cairo.LinearGradient(0, -322, 0, -280); g.add_color_stop_rgba(0, 1, 1, 1, .45); g.add_color_stop_rgba(1, 1, 1, 1, 0); c.rectangle(40, -324, 240, 44); c.set_source(g); c.fill()   # reflet du capot
    for x in (250, 1040): c.arc(x, -125, 160, math.pi, 0); c.set_source_rgb(.04, .04, .05); c.fill()
    c.restore()
    c.set_line_width(5); c.set_source_rgba(.02, .08, .25, .85)                                                  # portes et poignées
    for x0, x1 in ((586, 590), (845, 848), (1078, 1080)): c.move_to(x0, -480); c.curve_to(x0 + 6, -350, x1, -250, x1 - 4, -150); c.stroke()
    for x in (785, 1020): rr(c, x, -452, 52, 16, 8); c.set_source_rgb(.03, .10, .28); c.fill()
    glass_path(c); g = cairo.LinearGradient(400, -740, 900, -460); g.add_color_stop_rgb(0, .55, .78, .92); g.add_color_stop_rgb(.5, .16, .30, .42); g.add_color_stop_rgb(1, .08, .14, .22); c.set_source(g); c.fill_preserve(); c.save(); c.clip()
    for x, w in ((520, 90), (700, 46), (960, 70)): c.move_to(x, -470); c.line_to(x + w, -470); c.line_to(x + w + 190, -740); c.line_to(x + 190, -740); c.close_path(); c.set_source_rgba(1, 1, 1, .30); c.fill()
    c.restore(); c.set_source_rgb(.10, .10, .12)
    for a, b in (((582, -482), (616, -736)), ((845, -483), (845, -734)), ((1076, -484), (1076, -733))): c.move_to(*a); c.line_to(*b); c.set_line_width(26); c.stroke()
    glass_path(c); c.set_line_width(10); c.set_source_rgb(.10, .10, .12); c.stroke()
    ell(c, 572, -508, 32, 24); c.set_source_rgb(*[v * .8 for v in col]); c.fill()                               # rétroviseur
    for x, y, a, b in ((62, -198, 44, 40), (318, -410, 24, 34)):                                              # les deux étages de phares du Multipla
        ell(c, x, y, a + 9, b + 9); c.set_source_rgb(.12, .12, .14); c.fill(); ell(c, x, y, a, b); g = cairo.RadialGradient(x - a * .3, y - b * .3, 2, x, y, a); g.add_color_stop_rgb(0, 1, 1, .95); g.add_color_stop_rgb(1, .70, .78, .85); c.set_source(g); c.fill()
    rr(c, 150, -215, 70, 26, 10); c.set_source_rgb(1, .62, .10); c.fill(); rr(c, 1268, -600, 26, 150, 10); c.set_source_rgb(.85, .10, .08); c.fill()
    c.move_to(340, -474); c.line_to(1294, -486); c.set_line_width(7); c.set_source_rgb(.02, .08, .22); c.stroke()
    body_path(c); c.set_line_width(8); c.set_source_rgb(.02, .08, .22); c.stroke()
    wheel(c, 250, -125); wheel(c, 1040, -125); c.restore()


def d_vile():
    s, c = surf(); rn = random.Random(29); grad(c, [(0, (.10, .12, .16)), (.6, (.18, .20, .25)), (1, (.07, .07, .09))])
    for x in range(0, W, 90): c.rectangle(x, 0, 6, H); c.set_source_rgba(0, 0, 0, .25); c.fill(); c.rectangle(x + 6, 0, 3, H); c.set_source_rgba(1, 1, 1, .06); c.fill()
    gx0, gx1, gy = X(-1.05), X(1.05), Y(3.55)                                                                # grand rideau métallique au fond
    c.rectangle(gx0 - 40, gy - 40, gx1 - gx0 + 80, Y(1.0) - gy + 40); c.set_source_rgb(.85, .36, .06); c.fill()
    for y in range(int(gy), int(Y(1.0)), 34):
        g = cairo.LinearGradient(0, y, 0, y + 34); g.add_color_stop_rgb(0, .52, .55, .60); g.add_color_stop_rgb(.5, .36, .38, .43); g.add_color_stop_rgb(1, .24, .26, .30); c.rectangle(gx0, y, gx1 - gx0, 34); c.set_source(g); c.fill()
    for x in (-1.5, 1.5): c.rectangle(X(x) - 36, 0, 72, H); c.set_source_rgb(.95, .70, .08); c.fill(); [(c.rectangle(X(x) - 36, y, 72, 40), c.set_source_rgb(.08, .08, .1), c.fill()) for y in range(0, H, 110)]
    for j in range(8):                                                                                       # sol damier
        for i in range(-14, 15):
            y0, y1 = Y(.95) + j * 52, Y(.95) + (j + 1) * 52; k0, k1 = 1 + j * .16, 1 + (j + 1) * .16; x = lambda u, k: W / 2 + u * 150 * k
            c.move_to(x(i, k0), y0); c.line_to(x(i + 1, k0), y0); c.line_to(x(i + 1, k1), y1); c.line_to(x(i, k1), y1); c.close_path(); c.set_source_rgb(*((.82, .82, .80) if (i + j) % 2 else (.12, .12, .14))); c.fill()
    P, p = surf(); L, l = surf()
    for sx in (-1, 1):
        x0, w, y0, h = X(sx * 1.2) - 190, 380, Y(2.4), 330; rr(p, x0, y0, w, h, 12); p.set_source_rgb(.15, .30, .52); p.fill()   # panneau à outils
        for a in range(9):
            for b in range(8): p.arc(x0 + 26 + a * 41, y0 + 24 + b * 40, 4, 0, 7); p.set_source_rgb(.07, .15, .28); p.fill()
        for q in range(4):
            x, y, n = x0 + 60 + q * 88, y0 + 66, 190 - q * 22; p.set_source_rgb(.86, .88, .92); p.rectangle(x - 10, y, 20, n); p.fill(); ell(p, x, y, 27, 27); p.fill(); ell(p, x, y + n, 23, 23); p.fill(); p.set_source_rgb(.15, .30, .52); p.rectangle(x - 9, y - 34, 18, 34); p.fill(); ell(p, x, y + n, 10, 10); p.fill()
        x = X(sx * 1.3)                                                                                      # établi, jerricans et pneus
        rr(p, x - 230, Y(1.62), 460, 40, 8); p.set_source_rgb(.48, .30, .16); p.fill(); p.rectangle(x - 210, Y(1.62), 26, Y(1.0) - Y(1.62)); p.rectangle(x + 184, Y(1.62), 26, Y(1.0) - Y(1.62)); p.fill()
        for q, cl in enumerate(((.86, .12, .10), (.95, .62, .08))):
            xx = x - 150 + q * 120; rr(p, xx, Y(1.62) - 150, 96, 150, 12); p.set_source_rgb(*cl); p.fill(); rr(p, xx + 14, Y(1.62) - 172, 40, 26, 8); p.fill(); p.rectangle(xx + 18, Y(1.62) - 120, 60, 10); p.set_source_rgba(0, 0, 0, .25); p.fill()
        for q in range(3): yy = Y(.98) - q * 80; rr(p, x - 140 + 50 * sx, yy - 76, 280, 76, 32); p.set_source_rgb(.05, .05, .06); p.fill(); [(p.rectangle(x - 122 + 50 * sx + a * 26, yy - 68, 8, 60), p.set_source_rgb(.16, .16, .18), p.fill()) for a in range(10)]
    for sx in (-1, 1):                                                                                       # pont élévateur
        x = X(sx * 1.55); p.rectangle(x - 46, Y(3.9), 92, Y(1.0) - Y(3.9)); p.set_source_rgb(.85, .14, .10); p.fill(); p.rectangle(x - 46, Y(3.9), 16, Y(1.0) - Y(3.9)); p.set_source_rgb(1, .45, .38); p.fill()
    p.rectangle(X(-1.55), Y(1.40), X(1.55) - X(-1.55), 46); p.set_source_rgb(.95, .72, .10); p.fill()
    for q in range(19): x = X(-1.55) + q * 80; p.move_to(x, Y(1.40)); p.line_to(x + 34, Y(1.40)); p.line_to(x + 10, Y(1.40) + 46); p.line_to(x - 24, Y(1.40) + 46); p.close_path(); p.set_source_rgb(.10, .10, .12); p.fill()
    draw_car(p, X(.08) - .74 * 650, Y(1.40), .74, (.10, .42, .92))
    for sx in (-1, 1):                                                                                       # drapeaux à damier en haut
        x0 = X(sx * 1.08) - 120; p.save(); p.translate(x0 + 120, Y(3.72)); p.rotate(-.08 * sx)
        for a in range(6):
            for b in range(4): p.rectangle(-120 + a * 40, b * 40, 40, 40); p.set_source_rgb(*((1, 1, 1) if (a + b) % 2 else (.05, .05, .06))); p.fill()
        p.restore()
    l.set_line_width(12); l.set_source_rgb(1, .55, .12)
    for x in (gx0 - 60, gx1 + 48): l.rectangle(x, gy - 50, 12, Y(1.62) - gy); l.fill()
    L2 = img(L); text(L2, 0, 3.0, "1 294 CH", 150, (255, 190, 90), glow_col=(255, 110, 20))
    out = [lay(finish(img(s), 3, .32, 1.05)), lay(lights_img(L2), z=-3.16, tw=(1.1, 0)), lay(cut(P, .6), z=-3.12)]
    for q in range(2):
        F, f = surf(); rn = random.Random(52 + q)
        for _ in range(14): x, y, r = X(rn.uniform(-2.3, 2.3)), Y(rn.uniform(.6, 1.3)), rn.uniform(230, 420); f.save(); f.translate(x, y); f.scale(1, .42); halo(f, 0, 0, r, (.86, .87, .90), .24); f.restore()
        out.append(lay(cut(F, 8), z=-2.8 + .1 * q, anim=("dx", .24 * (-1) ** q, 11 + 3 * q)))
    t, k = surf(); rn = random.Random(5)
    for _ in range(24): ell(k, X(rn.uniform(-1.45, 1.45)), Y(rn.uniform(.9, 3.4)), *([rn.uniform(4, 8)] * 2)); k.set_source_rgb(1, .70, .25); k.fill()
    out.append(lay(lights(t, 18, 1.5), z=-2.7, anim=("dy", .20, 4.2, 0), tw=(2.4, 0)))
    return out


def lights_img(im):
    s, c = surf(); c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(im.tobytes("raw", "BGRa")), cairo.FORMAT_ARGB32, W, H)); c.paint(); return lights(s, 50, 1.2)
