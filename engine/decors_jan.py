"""Fonds de janvier 2027 : cachots de sorcier (hphard), planisphère géant (geohard), grotte en blocs (mchard), ruelle de film d'horreur (menace)."""
import json, math, random
import cairocffi as cairo
from .decors import surf, img, grad, rr, lay, lights, cut, finish, text, bricks, X, Y, W, H, PX, ROOT_


def ell(c, x, y, a, b): c.save(); c.translate(x, y); c.scale(a, b); c.arc(0, 0, 1, 0, 7); c.restore()


def halo(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0); c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()


def d_hphard():
    """Cachots : voûtes de pierre, étagères de potions, torches vertes, chaudron qui bouillonne."""
    s, c = surf(); grad(c, [(0, (.08, .15, .14)), (1, (.08, .12, .12))]); rn = random.Random(41)
    for j in range(H // 92 + 1):
        x = -rn.uniform(0, 120)
        while x < W: w = rn.uniform(130, 240); k = rn.uniform(.75, 1.2); rr(c, x + 4, j * 92 + 4, w - 8, 84, 14); c.set_source_rgb(.25 * k, .34 * k, .32 * k); c.fill(); x += w
    ax, r = X(0), 1.02 * PX; y0 = Y(2.75)                                            # grande voûte centrale, couloir sombre
    c.new_path(); c.move_to(ax - r, H); c.line_to(ax - r, y0); c.arc(ax, y0, r, math.pi, 0); c.line_to(ax + r, H); c.close_path(); g = cairo.RadialGradient(ax, Y(2.3), 60, ax, Y(2.3), 900); g.add_color_stop_rgb(0, .30, .70, .50); g.add_color_stop_rgb(.5, .11, .32, .25); g.add_color_stop_rgb(1, .04, .10, .09); c.set_source(g); c.fill()
    for q, k in ((.74, .8), (.52, 1.05), (.34, 1.4)):
        c.set_line_width(46 * q); c.set_source_rgb(.10 * k, .20 * k, .17 * k); c.new_path(); c.move_to(ax - r * q, H); c.line_to(ax - r * q, y0 + (1 - q) * 160); c.arc(ax, y0 + (1 - q) * 160, r * q, math.pi, 0); c.line_to(ax + r * q, H); c.stroke()
    for i in range(17):
        a = math.pi + math.pi * i / 16; c.save(); c.translate(ax + (r + 42) * math.cos(a), y0 + (r + 42) * math.sin(a)); c.rotate(a); rr(c, -46, -46, 92, 92, 12); k = rn.uniform(.85, 1.15); c.set_source_rgb(.40 * k, .50 * k, .46 * k); c.fill(); c.restore()
    for sx in (-1, 1):
        for j in range(12): k = rn.uniform(.85, 1.15); rr(c, ax + sx * (r + 42) - 46, y0 + 52 + j * 100, 92, 92, 12); c.set_source_rgb(.40 * k, .50 * k, .46 * k); c.fill()
    P, p = surf(); L, l = surf(); cols = [(.25, .95, .45), (.75, .30, .95), (1, .55, .20), (.25, .75, 1), (1, .28, .40), (.95, .90, .35)]
    for sx in (-1, 1):                                                               # étagères
        for q, y in enumerate((1.18, 1.72, 2.26, 2.80)):
            xc = X(sx * 1.14); w = 400; p.rectangle(xc - w / 2, Y(y), w, 26); p.set_source_rgb(.30, .18, .10); p.fill(); p.rectangle(xc - w / 2, Y(y), w, 7); p.set_source_rgb(.52, .33, .18); p.fill()
            x = xc - w / 2 + 34
            while x < xc + w / 2 - 30:
                h, b, col = rn.uniform(90, 160), rn.uniform(24, 38), rn.choice(cols); yb = Y(y); kind = rn.random()
                if kind < .2: p.rectangle(x - 15, yb - h * .9, 30, h * .9); p.set_source_rgb(*[v * .45 for v in col]); p.fill(); p.rectangle(x - 15, yb - h * .7, 30, 8); p.set_source_rgb(.9, .7, .3); p.fill(); x += 44; continue
                p.rectangle(x - b * .3, yb - h, b * .6, h * .5); p.set_source_rgba(.75, .95, .9, .45); p.fill(); p.rectangle(x - b * .36, yb - h - 16, b * .72, 20); p.set_source_rgb(.55, .36, .20); p.fill()
                if kind < .65: ell(p, x, yb - b * 1.05, b * 1.05, b * 1.05)
                else: p.rectangle(x - b * .8, yb - h * .58, b * 1.6, h * .58)
                p.set_source_rgb(*[v * .55 for v in col]); p.fill(); ell(l, x, yb - b * .8, b * .62, b * .52); l.set_source_rgba(*col, .9); l.fill(); ell(p, x - b * .4, yb - b * 1.25, b * .16, b * .34); p.set_source_rgba(1, 1, 1, .7); p.fill(); x += b * 2 + rn.uniform(12, 26)
    for sx in (-1, 1):                                                               # chaînes au plafond et cage à bougie
        x = X(sx * .52)
        for j in range(15): ell(p, x, j * 34 + 8, 9 if j % 2 else 5, 20); p.set_line_width(5); p.set_source_rgb(.36, .40, .40); p.stroke()
        yb = 15 * 34 + 50; p.set_line_width(8); p.new_path(); p.arc(x, yb, 62, math.pi, 0); p.line_to(x + 62, yb + 95); p.line_to(x - 62, yb + 95); p.close_path(); p.stroke(); p.move_to(x, yb - 60); p.line_to(x, yb + 95); p.stroke()
    out = [lay(finish(img(s), 4, .34, .82)), lay(cut(P, 2.2), z=-3.05), lay(lights(L, 26, 1.3), z=-3.04, anim=("tw", 1.1, 0))]
    for q, sx in enumerate((-1, 1)):                                                 # flammes vertes
        f, k = surf(); x, y = X(sx * .52), Y(H and 4.95 - .30) if False else 15 * 34 + 128
        for w, h, col in ((34, 78, (.10, .85, .35)), (22, 54, (.45, 1, .55)), (11, 30, (.92, 1, .85))): k.move_to(x, y - h); k.curve_to(x + w * 1.2, y - h * .35, x + w, y, x, y); k.curve_to(x - w, y, x - w * 1.2, y - h * .35, x, y - h); k.set_source_rgb(*col); k.fill()
        out.append(lay(lights(f, 70, 1.9), z=-3.0, tw=(5.3 + q, q)))
    for q in range(3):                                                               # bulles et braises vertes qui montent
        f, k = surf(); rn = random.Random(70 + q)
        for _ in range(17): ell(k, X(rn.uniform(-1.45, 1.45)), Y(rn.uniform(1.0, 4.2)), *([rn.uniform(5, 13)] * 2)); k.set_source_rgba(.45, 1, .60, .85); k.fill()
        out.append(lay(lights(f, 26, 1.4), z=-2.75, anim=("dy", .16, 5.2 + q, q * 2.1), tw=(1.6 + q * .4, q)))
    return out


def d_geohard():
    """Salle d'explorateur : planisphère géant lumineux, lignes de vol, épingles, longitudes."""
    s, c = surf(); grad(c, [(0, (.10, .34, .50)), (.55, (.14, .52, .66)), (1, (.08, .34, .46))]); rn = random.Random(8)
    topo = json.load(open(ROOT_ + "/assets/monde/land-110m.json")); S, T = topo["transform"]["scale"], topo["transform"]["translate"]
    # carte cadrée sur Atlantique-Europe-Afrique-Asie, plus haute que large pour remplir l'écran vertical
    lon = lambda v: X((v - 28) / 56 * 1.0); lat = lambda v: Y(2.42 + (v - 14) / 56 * 1.12)
    for v in range(-180, 181, 15): c.rectangle(lon(v) - 1.5, 0, 3, H); c.set_source_rgba(.75, .97, 1, .26); c.fill()
    for v in range(-90, 91, 15): c.rectangle(0, lat(v) - 1.5, W, 3); c.set_source_rgba(.6, .95, 1, .55 if v == 0 else .26); c.fill()
    def arc(i):
        a = topo["arcs"][~i if i < 0 else i]; x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x * S[0] + T[0], y * S[1] + T[1]))
        return o[::-1] if i < 0 else o
    def land(k, dx=0, dy=0):
        k.new_path()
        for ge in topo["objects"]["land"]["geometries"]:
            for poly in (ge["arcs"] if ge["type"] == "MultiPolygon" else [ge["arcs"]]):
                for ring in poly:
                    pts = [p for i in ring for p in arc(i)]
                    if max(b for _, b in pts) < -60: continue                        # sans l'Antarctique
                    u = [pts[0]]
                    for a, b in pts[1:]: a += 360 * round((u[-1][0] - a) / 360); u.append((a, b))          # déroule les tracés qui passent le 180e méridien
                    for off in (-360, 0, 360): k.move_to(lon(u[0][0] + off) + dx, lat(u[0][1]) + dy); [k.line_to(lon(a + off) + dx, lat(b) + dy) for a, b in u[1:]]; k.close_path()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    land(c, 16, 26); c.set_source_rgba(0, .04, .08, .55); c.fill()
    land(c); g = cairo.LinearGradient(0, lat(75), 0, lat(-50)); g.add_color_stop_rgb(0, .92, .93, .82); g.add_color_stop_rgb(.25, .62, .80, .46); g.add_color_stop_rgb(.48, .95, .80, .46); g.add_color_stop_rgb(.68, .40, .70, .38); g.add_color_stop_rgb(1, .88, .72, .44); c.set_source(g); c.fill_preserve(); c.set_line_width(6); c.set_source_rgb(1, .97, .84); c.stroke()
    out = [lay(finish(img(s), 1.8, .28, .95))]
    pts = [(2, 48), (31, 30), (77, 24), (18, -34), (-7, 34), (55, -5), (37, 56), (-15, 14), (46, 25), (-20, 64)]
    R, k = surf(); k.set_line_width(5); k.set_dash([22, 16])                         # lignes de vol
    for a, b in ((0, 2), (0, 3), (4, 8), (8, 5), (6, 1), (9, 0), (7, 3), (2, 5)):
        (x0, y0), (x1, y1) = [(lon(u), lat(v)) for u, v in (pts[a], pts[b])]; m = ((x0 + x1) / 2, (y0 + y1) / 2 - .28 * math.hypot(x1 - x0, y1 - y0)); k.move_to(x0, y0); k.curve_to(*m, *m, x1, y1); k.set_source_rgba(1, .96, .70, .95); k.stroke()
    out.append(lay(lights(R, 16, 1.1), z=-3.15, anim=("tw", .8, 0)))
    for q in range(2):                                                               # épingles qui rebondissent doucement
        P, p = surf()
        for i, (u, v) in enumerate(pts):
            if i % 2 != q: continue
            x, y, r = lon(u), lat(v), 34; p.move_to(x, y); p.curve_to(x - 8, y - 40, x - r, y - 52, x - r, y - 84); p.arc(x, y - 84, r, math.pi, 0); p.curve_to(x + r, y - 52, x + 8, y - 40, x, y); p.close_path(); p.set_source_rgb(*((.93, .20, .22) if i % 3 else (1, .62, .10))); p.fill(); ell(p, x, y - 86, 13, 13); p.set_source_rgb(1, 1, 1); p.fill()
        out.append(lay(cut(P, 1.2), z=-3.0, anim=("dy", .028, 1.5, q * math.pi)))
    A, a = surf()                                                                    # deux avions de papier
    for x, y, d in ((-.95, 3.62, 1), (1.05, 1.62, -1)):
        a.save(); a.translate(X(x), Y(y)); a.scale(d * 1.25, 1.25); a.rotate(-.22); a.move_to(95, 0); a.line_to(-80, -46); a.line_to(-42, 6); a.close_path(); a.set_source_rgb(1, 1, 1); a.fill(); a.move_to(95, 0); a.line_to(-42, 6); a.line_to(-60, 52); a.close_path(); a.set_source_rgb(.78, .86, .92); a.fill(); a.restore()
    out.append(lay(cut(A, 1.4), z=-2.8, anim=("dx", .16, 9)))
    return out


def d_mchard():
    """Grotte souterraine en gros blocs : roche sombre, filons de minerai qui brillent, chute et lac de lave."""
    s, c = surf(); rn = random.Random(33); B = 120; L1, l1 = surf(); L2, l2 = surf(); V, v = surf()
    def block(k, x, y, base, seed, px=8):
        r2 = random.Random(seed); u = B / px
        for j in range(px):
            for i in range(px): m = r2.choice((.82, .92, 1, 1.06, 1.16)); k.rectangle(x + i * u, y + j * u, u + .6, u + .6); k.set_source_rgb(*[min(1, q * m) for q in base]); k.fill()
        k.rectangle(x, y, B, 7); k.set_source_rgba(1, 1, 1, .10); k.fill(); k.rectangle(x, y + B - 9, B, 9); k.set_source_rgba(0, 0, 0, .28); k.fill(); k.rectangle(x + B - 7, y, 7, B); k.set_source_rgba(0, 0, 0, .20); k.fill()
    nx, ny = W // B + 1, H // B + 1; cx = nx / 2 - .5
    edge = [(rn.uniform(-.7, .7), rn.uniform(-.7, .7)) for _ in range(ny)]
    lava_y = int(Y(1.02) // B)
    for j in range(ny):
        yy = 4.95 - j * B / PX; half = 3.2 * math.sqrt(max(0, 1 - ((yy - 2.35) / 1.95) ** 2)) if abs(yy - 2.35) < 1.95 else 0
        for i in range(nx):
            x, y = i * B, j * B; d = abs(i - cx) - half - edge[j][0 if i < cx else 1]; seed = i * 977 + j * 131
            if d > 0:                                                                # paroi proche
                g = .34 + .05 * min(d, 2); block(c, x, y, (g * .86, g * .88, g), seed); u = rn.random(); free = j < lava_y and not (int(X(-.98) // B) <= i < int(X(-.98) // B) + 2 or i == int(X(.86) // B))
                if free and u < .17:
                    col, k = ((.36, .95, 1), l1) if u < .07 else ((1, .20, .16), l2) if u < .10 else ((1, .82, .25), l2) if u < .14 else ((.25, 1, .45), l1); e = B / 8
                    for a, b in ((1, 2), (2, 2), (2, 1), (5, 1), (6, 2), (5, 2), (3, 4), (4, 4), (4, 5), (1, 5), (2, 6), (6, 5), (6, 6)): k.rectangle(x + a * e, y + b * e, e, e); k.set_source_rgb(*col); k.fill()
            else:                                                                    # fond de la grotte, plus lointain
                f = max(0, 1 - abs(j - lava_y) / 13); block(c, x, y, (.13 + .30 * f, .11 + .10 * f, .17 + .02 * f), seed)
    for sx, i0 in ((-1, int(X(-.98) // B)), (1, int(X(.86) // B))):                  # chutes de lave
        w = 1 if sx > 0 else 2; top = int(Y(3.35 if sx < 0 else 3.0) // B)
        for j in range(top, lava_y + 1):
            for i in range(i0, i0 + w):
                for a in range(8):
                    for b in range(8): h = random.Random(i * 7 + a).random() * .5 + rn.random() * .5; v.rectangle(i * B + a * 15, j * B + b * 15, 15.6, 15.6); v.set_source_rgb(.92, .13 + .34 * h, .01 + .06 * h * h); v.fill()
    for j in range(lava_y, ny):                                                      # lac
        for a in range(W // 30 + 1):
            for b in range(4): yy = j * B + b * 30 + (40 if j == lava_y else 0); dep = max(.30, 1 - .75 * (yy - lava_y * B) / 620); h = rn.random() ** (1 + 1.6 * (1 - dep)); v.rectangle(a * 30, yy, 30.6, 30.6); v.set_source_rgb(.90 * dep, (.10 + .32 * h) * dep, (.01 + .06 * h * h) * dep); v.fill()
    out = [lay(finish(img(s), 1.6, .34, 1.12)), lay(lights(V, 90, .7), z=-3.12, tw=(1.2, 0)), lay(lights(L1, 26, 1.2), z=-3.08, anim=("tw", 1.1, 0)), lay(lights(L2, 26, 1.2), z=-3.08, anim=("tw", 1.4, 2))]
    F, f = surf()                                                                    # stalactites en blocs au premier plan
    for i, n in ((4, 3), (5, 2), (6, 1), (nx - 5, 3), (nx - 6, 2), (nx - 7, 1), (3, 4), (nx - 4, 4)):
        for j in range(n + 2): block(f, i * B, j * B, (.17, .17, .22), i * 31 + j)
    out.append(lay(cut(F, 1.8), z=-2.75, anim=("dx", .012, 7)))
    for q in range(3):
        t, k = surf(); rn = random.Random(90 + q)
        for _ in range(20): e = rn.choice((8, 11, 15)); k.rectangle(X(rn.uniform(-1.45, 1.45)), Y(rn.uniform(.9, 3.6)), e, e); k.set_source_rgb(1, rn.uniform(.45, .85), .15); k.fill()
        out.append(lay(lights(t, 22, 1.7), z=-2.7, anim=("dy", .20, 4.4 + q * .7, q * 2.), tw=(2.2 + q, q)))
    return out


def d_menace():
    """Ruelle de film d'horreur : pleine lune, briques, escaliers de secours, brume rouge, réverbère qui grésille."""
    s, c = surf(); grad(c, [(0, (.04, .03, .10)), (.35, (.16, .04, .14)), (.62, (.42, .06, .10)), (1, (.10, .02, .05))]); rn = random.Random(66)
    mx, my = X(.02), Y(3.12); [halo(c, mx, my, r, (1, .30, .25), a) for r, a in ((900, .45), (560, .45))]
    ell(c, mx, my, 300, 300); g = cairo.RadialGradient(mx - 60, my - 70, 30, mx, my, 310); g.add_color_stop_rgb(0, 1, .72, .55); g.add_color_stop_rgb(1, .88, .22, .16); c.set_source(g); c.fill()
    for dx, dy, r in ((-110, -60, 48), (70, 40, 66), (120, -110, 34), (-50, 120, 40), (30, -150, 26)): ell(c, mx + dx, my + dy, r, r * .9); c.set_source_rgba(.70, .30, .26, .35); c.fill()
    for x, h, w in ((-.80, 2.55, 210), (-.42, 2.05, 180), (.12, 2.25, 190), (.50, 2.72, 200)): c.rectangle(X(x), Y(h), w, H); c.set_source_rgb(.10, .03, .08); c.fill(); c.rectangle(X(x) + w * .6, Y(h) - 70, 10, 70); c.fill()
    M, m = surf(); L, l = surf(); R, r_ = surf()
    def wall(sx):                                                                   # façades en perspective
        fx = lambda u: X(sx * (.66 + 1.9 * u)); top = lambda u: Y(4.0 + 1.6 * u); m.save(); m.move_to(fx(0), top(0)); m.line_to(fx(1), top(1)); m.line_to(fx(1), H); m.line_to(fx(0), H); m.close_path(); m.clip()
        m.set_source_rgb(.10, .045, .06); m.paint(); n = 54; hor = Y(1.55)
        for j in range(n):
            y0 = top(0) + (H - top(0)) * j / n * 1.0
            for q in range(22):
                u0, u1 = (q + (j % 2) * .5) / 22, (q + 1 + (j % 2) * .5) / 22; yy = lambda u: hor + (y0 - hor) * (1 + 1.15 * u); d = (H - top(0)) / n * .80; dd = lambda u: d * (1 + 1.15 * u); k = rn.uniform(.7, 1.2) * (.75 + .5 * u0)
                m.move_to(fx(u0) + sx * 4, yy(u0)); m.line_to(fx(u1), yy(u1)); m.line_to(fx(u1), yy(u1) + dd(u1)); m.line_to(fx(u0) + sx * 4, yy(u0) + dd(u0)); m.close_path(); m.set_source_rgb(.21 * k, .065 * k, .08 * k); m.fill()
        m.restore()
        for u, y, on in ((.14, 2.95, 1), (.14, 2.05, 0), (.34, 3.25, 0), (.34, 2.15, 1)):
            x0, x1 = sorted((fx(u), fx(u + .115))); yt, yb = Y(y + .52), Y(y); m.rectangle(x0 - 12, yt - 12, x1 - x0 + 24, yb - yt + 24); m.set_source_rgb(.07, .03, .05); m.fill(); k = l if on else m; k.rectangle(x0, yt, x1 - x0, yb - yt); k.set_source_rgb(*((1, .62, .22) if on else (.16, .10, .18))); k.fill()
            for a in (.5,): k.rectangle(x0 + (x1 - x0) * a - 5, yt, 10, yb - yt); k.rectangle(x0, (yt + yb) / 2 - 5, x1 - x0, 10); k.set_source_rgb(.07, .03, .05); k.fill()
        m.set_source_rgb(.05, .03, .05); m.set_line_width(9)                        # escalier de secours
        for y in (2.62, 1.74):
            a, b = fx(.06), fx(.40); m.rectangle(min(a, b), Y(y), abs(b - a), 15); m.fill(); m.move_to(a, Y(y + .24)); m.line_to(b, Y(y + .24)); m.stroke()
            for q in range(11): xx = a + (b - a) * q / 10; m.move_to(xx, Y(y)); m.line_to(xx, Y(y + .24)); m.stroke()
        m.move_to(fx(.08), Y(1.74)); m.line_to(fx(.36), Y(2.62)); m.move_to(fx(.13), Y(1.74)); m.line_to(fx(.41), Y(2.62)); m.stroke()
    wall(-1); wall(1)
    m.move_to(0, Y(3.75)); m.curve_to(X(-.8), Y(3.42), X(.8), Y(3.42), W, Y(3.75)); m.set_line_width(6); m.set_source_rgb(.04, .02, .04); m.stroke()
    lx = X(-.66); m.rectangle(lx - 11, Y(2.72), 22, H); m.set_source_rgb(.05, .04, .06); m.fill(); m.set_line_width(16); m.move_to(lx, Y(2.70)); m.curve_to(lx, Y(2.98), lx + 130, Y(2.98), lx + 130, Y(2.80)); m.stroke(); rr(m, lx + 86, Y(2.82), 88, 30, 10); m.fill()
    rr(r_, lx + 96, Y(2.76), 68, 26, 10); r_.set_source_rgb(1, .90, .70); r_.fill()
    g = cairo.LinearGradient(0, Y(2.74), 0, Y(.9)); g.add_color_stop_rgba(0, 1, .80, .55, .42); g.add_color_stop_rgba(1, 1, .60, .40, 0); r_.move_to(lx + 100, Y(2.72)); r_.line_to(lx + 160, Y(2.72)); r_.line_to(lx + 420, Y(.9)); r_.line_to(lx - 170, Y(.9)); r_.close_path(); r_.set_source(g); r_.fill()
    out = [lay(finish(img(s), 3.2, .36, 1.15)), lay(cut(M, 2.0), z=-3.1), lay(lights(L, 40, 1.2), z=-3.08, tw=(1.0, 0)), lay(cut(R, 3), z=-3.05, tw=(7.5, 1.3))]
    B, b = surf()                                                                    # corbeaux au loin
    for x, y, k in ((-.30, 3.72, 1.0), (.36, 3.50, .8), (.10, 3.92, .7), (.62, 3.86, .9)):
        x, y = X(x), Y(y); b.move_to(x - 62 * k, y - 26 * k); b.curve_to(x - 30 * k, y - 36 * k, x - 12 * k, y - 10 * k, x, y); b.curve_to(x + 12 * k, y - 10 * k, x + 30 * k, y - 36 * k, x + 62 * k, y - 26 * k); b.curve_to(x + 30 * k, y - 16 * k, x + 14 * k, y + 14 * k, x, y + 16 * k); b.curve_to(x - 14 * k, y + 14 * k, x - 30 * k, y - 16 * k, x - 62 * k, y - 26 * k); b.close_path(); b.set_source_rgb(.05, .02, .05); b.fill()
    out.append(lay(cut(B, 1.6), z=-3.0, anim=("dx", .20, 11)))
    for q in range(2):                                                               # nappes de brume
        N, n = surf(); rn = random.Random(12 + q)
        for _ in range(16): x, y, r = X(rn.uniform(-2.4, 2.4)), Y(rn.uniform(.6, 1.65)), rn.uniform(260, 460); n.save(); n.translate(x, y); n.scale(1, .34); halo(n, 0, 0, r, (.86, .30, .32), .30); n.restore()
        out.append(lay(cut(N, 8), z=-2.8 + .1 * q, anim=("dx", .26 * (-1) ** q, 14 + 3 * q)))
    return out


def d_garage():
    """Garage de préparateur : vraie photo du monospace (domaine public ou CC0) sur un pont élévateur, panneau d'outils, pneus, néons, fumée."""
    from PIL import Image, ImageOps
    s, c = surf(); rn = random.Random(29); grad(c, [(0, (.20, .22, .26)), (.62, (.30, .32, .36)), (1, (.12, .12, .14))])
    for x in range(0, W, 96): c.rectangle(x, 0, 5, H); c.set_source_rgba(0, 0, 0, .22); c.fill(); c.rectangle(x + 5, 0, 3, H); c.set_source_rgba(1, 1, 1, .07); c.fill()
    for x in (-1.5, 1.5): c.rectangle(X(x) - 40, 0, 80, H); c.set_source_rgb(.85, .36, .08); c.fill()
    for y in (4.62,): c.rectangle(0, Y(y), W, 60); c.set_source_rgb(.14, .14, .17); c.fill()
    # sol damier
    for j in range(8):
        for i in range(-14, 15):
            y0, y1 = Y(.95) + j * 52, Y(.95) + (j + 1) * 52; k0, k1 = 1 + j * .16, 1 + (j + 1) * .16; x = lambda u, k: W / 2 + u * 150 * k
            c.move_to(x(i, k0), y0); c.line_to(x(i + 1, k0), y0); c.line_to(x(i + 1, k1), y1); c.line_to(x(i, k1), y1); c.close_path(); c.set_source_rgb(*((.80, .80, .78) if (i + j) % 2 else (.13, .13, .15))); c.fill()
    P, p = surf(); L, l = surf()
    for sx in (-1, 1):                                                               # panneaux à outils, bas gauche et bas droite
        x0, w, y0, h = X(sx * 1.12) - 200, 400, Y(1.98), 330; rr(p, x0, y0, w, h, 12); p.set_source_rgb(.72, .52, .30); p.fill()
        for a in range(10):
            for b in range(8): p.arc(x0 + 24 + a * 39, y0 + 24 + b * 40, 4, 0, 7); p.set_source_rgb(.38, .26, .14); p.fill()
        for q in range(4):                                                           # clés plates
            x, y, n = x0 + 62 + q * 92, y0 + 66, 190 - q * 22; p.set_source_rgb(.82, .85, .88); p.rectangle(x - 10, y, 20, n); p.fill(); ell(p, x, y, 27, 27); p.fill(); ell(p, x, y + n, 23, 23); p.fill(); p.set_source_rgb(.72, .52, .30); p.rectangle(x - 9, y - 34, 18, 34); p.fill(); ell(p, x, y + n, 10, 10); p.fill()
        for q in range(3):                                                           # pile de pneus
            x, y = X(sx * 1.13), Y(.98) - q * 86; rr(p, x - 150, y - 82, 300, 82, 34); p.set_source_rgb(.06, .06, .07); p.fill(); [(p.rectangle(x - 132 + a * 27, y - 74, 8, 66), p.set_source_rgb(.16, .16, .18), p.fill()) for a in range(10)]
    for sx in (-1, 1):                                                               # pont élévateur : colonnes et bras
        x = X(sx * 1.62); p.rectangle(x - 46, Y(4.3), 92, H); p.set_source_rgb(.12, .30, .55); p.fill(); p.rectangle(x - 46, Y(4.3), 16, H); p.set_source_rgb(.30, .52, .80); p.fill()
    p.rectangle(X(-1.62), Y(1.40), X(1.62) - X(-1.62), 44); p.set_source_rgb(.95, .72, .10); p.fill()
    for q in range(20): x = X(-1.62) + q * 80; p.move_to(x, Y(1.40)); p.line_to(x + 34, Y(1.40)); p.line_to(x + 10, Y(1.40) + 44); p.line_to(x - 24, Y(1.40) + 44); p.close_path(); p.set_source_rgb(.10, .10, .12); p.fill()
    im = Image.open(ROOT_ + "/assets/garage/car.png").convert("RGBA"); w, h = im.size; bw = 1210; bh = int(bw * h / w); bx, by = int(X(-.03) - bw / 2), int(Y(1.37) - bh)
    for x in (X(-1.25), X(1.25)): l.rectangle(x - 7, Y(4.1), 14, 1500); l.set_source_rgb(1, .55, .12); l.fill()                # néons orange derrière la voiture
    lut = [int(255 * .86 * (v / 255) ** 1.75) for v in range(256)]; im = im.point(lut * 3 + list(range(256))); T = img(P); T.alpha_composite(im.resize((bw, bh), Image.LANCZOS), (bx, by))
    N, n = surf()
    for x in (-1.0, 0, 1.0): rr(n, X(x) - 190, Y(4.42), 380, 30, 14); n.set_source_rgb(.92, .97, 1); n.fill()
    out = [lay(finish(img(s), 3, .32, 1.15)), lay(lights(L, 60, 1.2), z=-3.16, tw=(1.1, 0)), lay(T, z=-3.12), lay(lights(N, 60, 1.1), z=-3.05)]
    for q in range(2):                                                               # fumée de burn
        F, f = surf(); rn = random.Random(52 + q)
        for _ in range(15): x, y, r = X(rn.uniform(-2.3, 2.3)), Y(rn.uniform(.6, 1.35)), rn.uniform(230, 420); f.save(); f.translate(x, y); f.scale(1, .42); halo(f, 0, 0, r, (.86, .87, .90), .26); f.restore()
        out.append(lay(cut(F, 8), z=-2.8 + .1 * q, anim=("dx", .24 * (-1) ** q, 11 + 3 * q)))
    t, k = surf(); rn = random.Random(5)                                             # étincelles
    for _ in range(26): ell(k, X(rn.uniform(-1.45, 1.45)), Y(rn.uniform(.9, 3.4)), *([rn.uniform(4, 8)] * 2)); k.set_source_rgb(1, .70, .25); k.fill()
    out.append(lay(lights(t, 18, 1.5), z=-2.7, anim=("dy", .20, 4.2, 0), tw=(2.4, 0)))
    return out


THEMES_JAN = {"hphard": (d_hphard, (.6, 1.5, .8), (1.3, 1.0, .6), (1.0, 1.0, .92)), "geohard": (d_geohard, (.7, 1.3, 1.4), (1.5, 1.2, .7), (1.08, 1.04, .98)),
              "mchard": (d_mchard, (1.8, .9, .4), (1.7, .7, .3), (1.08, .97, .86)), "vilebrequin": (__import__("engine.decors_vile", fromlist=["d_vile"]).d_vile, (1.5, 1.2, .9), (1.6, .9, .4), (1.05, 1.0, .95)), "menace": (d_menace, (1.7, .6, .5), (1.6, .5, .5), (1.04, .95, .92))}
