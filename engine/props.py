"""QUIZ FACTORY - elements de decor thematiques (accessoires 3D selon le theme du quiz).
Chaque theme declare ses objets ; Timeline.props() les anime image par image.
Ajouter un theme = ajouter une entree dans THEMES + une fonction d'animation."""
import math
import os
import numpy as np
from .meshgen import sphere, ellipsoid, capsule, box, smin, smax, mesh_from_sdf
from .character import T, Rx, Ry, Rz, S, FLOOR_Y

PHI = (1 + 5 ** 0.5) / 2
_ICO = np.array([(0, 1, PHI), (0, -1, PHI), (0, 1, -PHI), (0, -1, -PHI),
                 (1, PHI, 0), (-1, PHI, 0), (1, -PHI, 0), (-1, -PHI, 0),
                 (PHI, 0, 1), (-PHI, 0, 1), (PHI, 0, -1), (-PHI, 0, -1)], np.float32)
_ICO /= np.linalg.norm(_ICO, axis=1, keepdims=True)
BALL_R = 0.11


# ------------------------------------------------------------------ football
def ball_sdf(p):
    return sphere(p, (0, 0, 0), BALL_R)


def ball_color(p, n):
    v = p / np.linalg.norm(p, axis=1, keepdims=True)
    m = (v @ _ICO.T).max(1)
    N = len(p)
    col = np.tile(np.array([0.96, 0.96, 0.98], np.float32), (N, 1))
    patch = m > 0.935
    col[patch] = (0.05, 0.05, 0.07)
    seam = (m > 0.905) & (m <= 0.935)
    col[seam] = (0.55, 0.55, 0.6)
    return col, np.full(N, 0.05, np.float32), np.full(N, 0.6, np.float32)


def trophy_sdf(p):
    d = box(p, (0, 0.05, 0), (0.09, 0.05, 0.09), 0.015)                      # socle
    d = smin(d, capsule(p, (0, 0.1, 0), (0, 0.2, 0), 0.028, 0.02), 0.02)       # pied
    cup = ellipsoid(p, (0, 0.33, 0), (0.12, 0.15, 0.12))
    inner = ellipsoid(p, (0, 0.36, 0), (0.105, 0.14, 0.105))
    cup = smax(cup, -inner, 0.01)
    cup = smax(cup, p[:, 1] - 0.43, 0.01)                                    # bord ouvert
    d = smin(d, cup, 0.03)
    for s in (-1, 1):                                                        # anses
        h = capsule(p, (s * 0.11, 0.38, 0), (s * 0.19, 0.36, 0), 0.016)
        h = smin(h, capsule(p, (s * 0.19, 0.36, 0), (s * 0.12, 0.26, 0), 0.016), 0.02)
        d = smin(d, h, 0.015)
    return d


def trophy_color(p, n):
    N = len(p)
    col = np.tile(np.array([1.0, 0.76, 0.28], np.float32), (N, 1))
    base = p[:, 1] < 0.1
    col[base] = (0.12, 0.25, 0.14)
    emi = np.full(N, 0.18, np.float32); emi[base] = 0
    return col, emi, np.full(N, 1.0, np.float32)


def _tube(a, b, r, col, emi=0.0, spec=0.4, seg=10):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    ax = b - a; L = np.linalg.norm(ax); ax /= L
    t = np.cross(ax, (0, 1, 0) if abs(ax[1]) < 0.9 else (1, 0, 0)); t /= np.linalg.norm(t)
    bt = np.cross(ax, t)
    verts, faces = [], []
    for i in range(seg):
        ang = 2 * math.pi * i / seg
        n = t * math.cos(ang) + bt * math.sin(ang)
        for P in (a, b):
            verts.append(list(P + n * r) + list(n) + list(col) + [emi, spec])
    for i in range(seg):
        j = (i + 1) % seg
        a0, b0, a1, b1 = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        faces += [(a0, a1, b0), (b0, a1, b1)]
    return np.array(verts, np.float32), np.array(faces, np.uint32)


def goal_mesh():
    W, H, D = 3.0, 1.35, 0.9
    white = (0.95, 0.95, 1.0); net = (0.55, 0.6, 0.75)
    parts = []
    for x in (-W / 2, W / 2):
        parts.append(_tube((x, 0, 0), (x, H, 0), 0.045, white, 0.35, 0.6))
        parts.append(_tube((x, H, 0), (x, H, -D), 0.02, white, 0.2))
        parts.append(_tube((x, 0, -D), (x, H, -D), 0.02, white, 0.2))
    parts.append(_tube((-W / 2, H, 0), (W / 2, H, 0), 0.045, white, 0.35, 0.6))
    parts.append(_tube((-W / 2, H, -D), (W / 2, H, -D), 0.02, white, 0.2))
    # filet : fond + toit + cotes
    for i in range(1, 16):
        x = -W / 2 + W * i / 16
        parts.append(_tube((x, 0, -D), (x, H, -D), 0.006, net, 0.25, 0.1, 6))
        parts.append(_tube((x, H, 0), (x, H, -D), 0.006, net, 0.25, 0.1, 6))
    for j in range(1, 8):
        y = H * j / 8
        parts.append(_tube((-W / 2, y, -D), (W / 2, y, -D), 0.006, net, 0.25, 0.1, 6))
        for x in (-W / 2, W / 2):
            parts.append(_tube((x, y, 0), (x, y, -D), 0.006, net, 0.25, 0.1, 6))
    for j in range(1, 5):
        z = -D * j / 5
        parts.append(_tube((-W / 2, H, z), (W / 2, H, z), 0.006, net, 0.25, 0.1, 6))
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v); F.append(f + off); off += len(v)
    return np.concatenate(V), np.concatenate(F)



# ------------------------------------------------------------------ miami (GTA / Vice City... decor original)
def _frond_pts(k, n=7):
    """points le long d'une palme k (arc qui part du sommet et retombe)."""
    a = 2 * math.pi * k / n + 0.35 * (k % 2)
    out = []
    for i in range(5):
        u = (i + 1) / 5.0
        r = 0.95 * u
        y = 0.18 * math.sin(u * math.pi * 0.9) - 0.55 * u * u
        out.append((r * math.cos(a), y, r * math.sin(a), 0.11 * (1 - 0.55 * u) + 0.02))
    return out


def palm_crown_sdf(p):
    d = sphere(p, (0, 0, 0), 0.11)
    for k in range(7):
        prev = (0.0, 0.0, 0.0)
        for (x, y, z, w) in _frond_pts(k):
            mid = ((prev[0] + x) / 2, (prev[1] + y) / 2, (prev[2] + z) / 2)
            L = math.dist(prev, (x, y, z)) / 2 + 0.03
            # ellipsoide aplatie orientee le long du segment (approchee par capsule large + aplatissement)
            q = p.copy()
            q[:, 1] = (q[:, 1] - mid[1]) * 2.6 + mid[1]
            d = smin(d, capsule(q, prev, (x, y * 1.0 + (y - mid[1]) * 1.6, z), w * 0.9, w * 0.6) / 2.6, 0.03)
            prev = (x, y, z)
    for c in ((0.05, -0.08, 0.04), (-0.06, -0.09, -0.02), (0.0, -0.1, -0.06)):   # noix de coco
        d = smin(d, sphere(p, c, 0.055), 0.01)
    return d


def palm_crown_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.12, 0.75, 0.42], np.float32), (N, 1))
    r = np.linalg.norm(p[:, [0, 2]], axis=1)
    col[:, 1] = 0.55 + 0.35 * np.clip(r, 0, 1)
    nut = (r < 0.13) & (p[:, 1] < -0.03)
    col[nut] = (0.35, 0.2, 0.08)
    emi = np.full(N, 0.12, np.float32); emi[nut] = 0
    return col, emi, np.full(N, 0.35, np.float32)


def palm_trunk_sdf(p):
    d = None
    prev = (0.0, 0.0, 0.0)
    for i in range(1, 9):
        u = i / 8
        cur = (0.32 * u * u, 2.3 * u, 0.0)
        r0 = 0.1 - 0.035 * (u - 1 / 8); r1 = 0.1 - 0.035 * u
        c = capsule(p, prev, cur, r0, r1)
        d = c if d is None else smin(d, c, 0.03)
        prev = cur
    return d


def palm_trunk_color(p, n):
    N = len(p)
    band = (np.sin(p[:, 1] * 38) > 0.55)
    col = np.tile(np.array([0.55, 0.36, 0.2], np.float32), (N, 1))
    col[band] = (0.4, 0.25, 0.13)
    return col, np.zeros(N, np.float32), np.full(N, 0.15, np.float32)


def sun_mesh(R=1.0, seg=96, rows=40):
    """disque de coucher de soleil synthwave : degrade jaune -> rose, bandes vides en bas."""
    verts, faces = [], []
    gaps = [(-0.05, 0.03), (-0.25, 0.06), (-0.45, 0.085), (-0.65, 0.11), (-0.85, 0.13)]
    def inside_gap(y):
        return any(abs(y - c) < h / 2 for c, h in gaps)
    for j in range(rows):
        y0 = -R + 2 * R * j / rows; y1 = -R + 2 * R * (j + 1) / rows
        ym = (y0 + y1) / 2
        if inside_gap(ym / R):
            continue
        w0 = math.sqrt(max(R * R - y0 * y0, 0)); w1 = math.sqrt(max(R * R - y1 * y1, 0))
        k = (ym / R + 1) / 2
        col = (1.0, 0.25 + 0.6 * k, 0.55 - 0.45 * k)
        base = len(verts)
        for (x, y) in ((-w0, y0), (w0, y0), (-w1, y1), (w1, y1)):
            verts.append([x, y, 0, 0, 0, 1, *col, 1.3, 0.0])
        faces += [(base, base + 1, base + 2), (base + 2, base + 1, base + 3)]
    return np.array(verts, np.float32), np.array(faces, np.uint32)


def car_sdf(p):
    d = box(p, (0, 0.085, 0), (0.30, 0.045, 0.13), 0.035)                  # caisse basse
    d = smin(d, box(p, (-0.03, 0.15, 0), (0.15, 0.04, 0.11), 0.04), 0.03)    # habitacle
    d = smax(d, -box(p, (0.1, 0.18, 0), (0.06, 0.03, 0.2), 0.01), 0.01)      # pare-brise creuse
    for x in (-0.19, 0.19):                                                  # roues
        for z in (-0.13, 0.13):
            d = smin(d, capsule(p, (x, 0.055, z - 0.025), (x, 0.055, z + 0.025), 0.055), 0.004)
    return d


def car_color(p, n):
    N = len(p)
    col = np.tile(np.array([1.0, 0.25, 0.65], np.float32), (N, 1))          # rose neon
    emi = np.full(N, 0.25, np.float32); spec = np.full(N, 0.45, np.float32)
    wheel = (p[:, 1] < 0.11) & (np.abs(np.abs(p[:, 2]) - 0.13) < 0.035) & (np.abs(np.abs(p[:, 0]) - 0.19) < 0.06)
    col[wheel] = (0.08, 0.08, 0.1); spec[wheel] = 0.3; emi[wheel] = 0
    glass = (p[:, 1] > 0.16) & ~wheel
    col[glass] = (0.2, 0.7, 1.0); emi[glass] = 0.5
    head = (p[:, 0] > 0.3) & (p[:, 1] > 0.07) & (p[:, 1] < 0.11)
    col[head] = (1.0, 1.0, 0.8); emi[head] = 3.0
    stripe = (np.abs(p[:, 1] - 0.09) < 0.008) & ~head & ~wheel
    col[stripe] = (0.3, 0.95, 1.0); emi[stripe] = 2.5
    return col, emi, spec


THEMES = {
    "football": {
        "ball": (ball_sdf, (-0.12, -0.12, -0.12), (0.12, 0.12, 0.12), 0.004, ball_color),
        "trophy": (trophy_sdf, (-0.22, -0.01, -0.14), (0.22, 0.46, 0.14), 0.005, trophy_color),
        "goal": "procedural",
    },
    "miami": {
        "trunk": (palm_trunk_sdf, (-0.15, -0.05, -0.15), (0.48, 2.36, 0.15), 0.012, palm_trunk_color),
        "crown": (palm_crown_sdf, (-1.08, -0.72, -1.08), (1.08, 0.3, 1.08), 0.014, palm_crown_color),
        "sun": "procedural_sun",
        "car": (car_sdf, (-0.36, -0.01, -0.2), (0.36, 0.22, 0.2), 0.006, car_color),
    },
}

ALIASES = {"foot": "football", "football": "football", "soccer": "football",
           "miami": "miami", "gta": "miami", "gta 6": "miami", "gta6": "miami", "vice city": "miami"}


def theme_of(quiz):
    return ALIASES.get(str(quiz.get("theme", "")).lower())


def build_props(cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    out = {}
    for theme, items in THEMES.items():
        for name, spec in items.items():
            key = f"{theme}_{name}"
            path = os.path.join(cache_dir, key + ".npz")
            if os.path.exists(path):
                z = np.load(path); out[key] = (z["v"], z["f"]); continue
            if spec == "procedural":
                v, f = goal_mesh()
            elif spec == "procedural_sun":
                v, f = sun_mesh()
            else:
                fn, lo, hi, step, cf = spec
                v, f = mesh_from_sdf(fn, lo, hi, step, cf)
            np.savez_compressed(path, v=v, f=f)
            out[key] = (v, f)
    return out


# ------------------------------------------------------------------ animation
BALL_HOME = (0.48, 0.24)   # (x, z) du ballon pose a cote du presentateur


def football_frame(t, tl):
    """Retourne liste (nom, matrice) pour l'image t."""
    items = []
    bx, bz = BALL_HOME
    y0 = FLOOR_Y + BALL_R
    y, spin, x = y0, 0.0, bx
    # arrivee du ballon : tombe du ciel et rebondit
    if t < 2.2:
        k = t / 2.2
        h = 2.6 * max(0.0, abs(math.cos(k * math.pi * 2.6)) * (1 - k) ** 1.6)
        y = y0 + h; spin = t * 400; x = bx + 0.6 * (1 - k)
    # petits ponts a chaque bonne reponse
    for b in tl.blocks:
        d = t - (b["R"] + 0.05)
        if 0 <= d < 1.6:
            h = 0.9 * abs(math.sin(d / 1.6 * math.pi * 2.0)) * (1 - d / 1.6)
            y = y0 + h; spin = d * 600
    if tl.foot_on_ball(t):
        y, spin = y0, 0.0
    items.append(("football_ball", T(x, y, bz) @ Ry(spin * 0.7) @ Rx(spin)))
    items.append(("football_goal", T(0, 0, -3.1)))
    items.append(("football_trophy", T(2.9, 1.06, -1.6) @ Ry(t * 40) @ S(1.25, 1.25, 1.25)))
    items.append(("football_trophy", T(-2.9, 1.06, -1.6) @ Ry(-t * 40) @ S(1.25, 1.25, 1.25)))
    return items


CAR_HOME = (-0.62, 0.12)


def miami_frame(t, tl):
    items = []
    # soleil synthwave derriere le plateau
    items.append(("miami_sun", T(0, 2.2, -3.9) @ S(1.1, 1.1, 1.0)))
    # deux palmiers qui se balancent
    for sx, ph, yaw in ((-1.55, 0.0, 180), (1.5, 1.7, 0)):
        sway = 2.5 * math.sin(t * 0.9 + ph)
        base = T(sx, FLOOR_Y - 0.12, -2.5) @ Ry(yaw) @ Rz(sway)
        items.append(("miami_trunk", base))
        items.append(("miami_crown", base @ T(0.32, 2.3, 0) @ Rz(1.5 * math.sin(t * 1.3 + ph)) @ Ry(t * 3)))
    # petite voiture retro : arrive en roulant, tourne sur elle-meme a chaque bonne reponse
    cx, cz = CAR_HOME
    x, yaw, hop = cx, 30.0, 0.0
    if t < 3.2:
        k = min(1.0, max(0.0, (t - 1.4) / 1.8)); e = 1 - (1 - k) ** 3
        x = cx - 1.8 * (1 - e); yaw = 0.0 + 30 * e
    for b in tl.blocks:
        d = t - (b["R"] + 0.05)
        if 0 <= d < 1.2:
            yaw = 30 + 360 * (1 - (1 - d / 1.2) ** 2)
            hop = 0.12 * math.sin(min(d / 0.5, 1) * math.pi)
    items.append(("miami_car", T(x, FLOOR_Y + hop, cz) @ Ry(yaw) @ S(0.95, 0.95, 0.95)))
    return items


FRAMES = {"football": football_frame, "miami": miami_frame}
