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
            elif isinstance(spec, str):
                v, f = PROCEDURAL[spec]()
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


# ====================================================================== decors supplementaires (dec. 2026)
# Tous originaux : aucun logo, personnage ou objet de marque.

def _cone(p, base_y, h, R):
    """cone plein, pointe en haut (approximation de distance suffisante pour marching cubes)."""
    y = p[:, 1] - base_y
    r = np.sqrt(p[:, 0] ** 2 + p[:, 2] ** 2)
    k = R / h
    side = (r - R * (1 - y / h)) / math.sqrt(1 + k * k)
    return np.maximum(np.maximum(side, -y), y - h)


def tree_sdf(p):
    d = capsule(p, (0, 0, 0), (0, 0.35, 0), 0.08)
    for base, h, R in ((0.25, 0.85, 0.62), (0.7, 0.75, 0.48), (1.1, 0.7, 0.34)):
        d = smin(d, _cone(p, base, h, R), 0.04)
    for (x, y, z) in ((0.38, 0.5, 0.25), (-0.3, 0.55, 0.32), (0.1, 0.45, -0.45), (-0.25, 0.95, -0.2),
                      (0.28, 0.98, 0.1), (0.0, 1.0, 0.3), (-0.12, 1.35, 0.15), (0.15, 1.4, -0.12), (-0.42, 0.42, -0.1)):
        d = smin(d, sphere(p, (x, y, z), 0.055), 0.005)
    return d


def tree_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.1, 0.55, 0.25], np.float32), (N, 1))
    emi = np.full(N, 0.05, np.float32); spec = np.full(N, 0.3, np.float32)
    trunk = p[:, 1] < 0.3
    col[trunk] = (0.45, 0.28, 0.14)
    pts = np.array([(0.38, 0.5, 0.25), (-0.3, 0.55, 0.32), (0.1, 0.45, -0.45), (-0.25, 0.95, -0.2), (0.28, 0.98, 0.1),
                    (0.0, 1.0, 0.3), (-0.12, 1.35, 0.15), (0.15, 1.4, -0.12), (-0.42, 0.42, -0.1)])
    cols = [(1, 0.15, 0.2), (1, 0.8, 0.2), (0.3, 0.6, 1), (1, 0.15, 0.2), (1, 0.8, 0.2), (0.9, 0.3, 1), (1, 0.8, 0.2), (0.3, 0.6, 1), (1, 0.15, 0.2)]
    for c, cc in zip(pts, cols):
        m = np.linalg.norm(p - c, axis=1) < 0.075
        col[m] = cc; emi[m] = 1.4; spec[m] = 0.9
    return col, emi, spec


def gift_sdf(p):
    return box(p, (0, 0.13, 0), (0.15, 0.13, 0.15), 0.02)


def gift_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.85, 0.12, 0.2], np.float32), (N, 1))
    rib = (np.abs(p[:, 0]) < 0.035) | (np.abs(p[:, 2]) < 0.035)
    col[rib] = (1.0, 0.82, 0.25)
    emi = np.zeros(N, np.float32); emi[rib] = 0.4
    return col, emi, np.full(N, 0.6, np.float32)


def star_mesh(R=1.0, r=0.42, depth=0.12, col=(1.0, 0.82, 0.3), emi=2.0):
    """etoile a 5 branches extrudee (emissive)."""
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        rr = R if i % 2 == 0 else r
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    verts, faces = [], []
    for zf, nz in ((depth, 1), (-depth, -1)):
        c = len(verts); verts.append([0, 0, zf * 1.6, 0, 0, nz, *col, emi, 0.5])
        for (x, y) in pts:
            verts.append([x, y, zf, 0, 0, nz, *col, emi, 0.5])
        for i in range(10):
            a, b = c + 1 + i, c + 1 + (i + 1) % 10
            faces.append((c, a, b) if nz > 0 else (c, b, a))
    return np.array(verts, np.float32), np.array(faces, np.uint32)


def bolt_mesh(depth=0.08, col=(1.0, 0.85, 0.15), emi=2.2):
    """eclair stylise extrude."""
    poly = [(0.15, 1.0), (-0.35, 0.05), (0.0, 0.05), (-0.2, -1.0), (0.4, 0.15), (0.05, 0.15), (0.3, 1.0)]
    verts, faces = [], []
    cx = sum(x for x, _ in poly) / len(poly); cy = sum(y for _, y in poly) / len(poly)
    for zf, nz in ((depth, 1), (-depth, -1)):
        c = len(verts); verts.append([cx, cy, zf, 0, 0, nz, *col, emi, 0.5])
        for (x, y) in poly:
            verts.append([x, y, zf, 0, 0, nz, *col, emi, 0.5])
        n = len(poly)
        for i in range(n):
            a, b = c + 1 + i, c + 1 + (i + 1) % n
            faces.append((c, a, b) if nz > 0 else (c, b, a))
    # bords
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        nx, ny = (y1 - y0), -(x1 - x0); L = math.hypot(nx, ny) or 1; nx /= L; ny /= L
        b = len(verts)
        for (x, y, z) in ((x0, y0, depth), (x1, y1, depth), (x0, y0, -depth), (x1, y1, -depth)):
            verts.append([x, y, z, nx, ny, 0, *col, emi * 0.6, 0.5])
        faces += [(b, b + 2, b + 1), (b + 1, b + 2, b + 3)]
    return np.array(verts, np.float32), np.array(faces, np.uint32)


def globe_sdf(p):
    return sphere(p, (0, 0, 0), 1.0)


def globe_color(p, n):
    N = len(p); q = p / (np.linalg.norm(p, axis=1, keepdims=True) + 1e-6)
    land = (np.sin(q[:, 0] * 5.1 + 1.3) * np.sin(q[:, 1] * 4.3) + np.sin(q[:, 2] * 6.2 + q[:, 0] * 2.1) * 0.7
            + np.sin(q[:, 1] * 9.0 + q[:, 2] * 3.0) * 0.3) > 0.45
    col = np.tile(np.array([0.1, 0.45, 0.95], np.float32), (N, 1))
    col[land] = (0.25, 0.85, 0.35)
    ice = np.abs(q[:, 1]) > 0.88
    col[ice] = (0.92, 0.96, 1.0)
    emi = np.full(N, 0.25, np.float32)
    grid = (np.abs(np.sin(np.arctan2(q[:, 2], q[:, 0]) * 6)) < 0.04) | (np.abs(np.sin(np.arcsin(np.clip(q[:, 1], -1, 1)) * 6)) < 0.04)
    col[grid] = (0.6, 0.9, 1.0); emi[grid] = 1.2
    return col, emi, np.full(N, 0.5, np.float32)


def plane_sdf(p):
    d = capsule(p, (-0.2, 0, 0), (0.22, 0, 0), 0.045, 0.03)
    d = smin(d, box(p, (0.02, 0, 0), (0.06, 0.008, 0.22), 0.01), 0.01)
    d = smin(d, box(p, (-0.18, 0.04, 0), (0.03, 0.05, 0.006), 0.005), 0.01)
    d = smin(d, box(p, (-0.18, 0, 0), (0.03, 0.006, 0.08), 0.005), 0.01)
    return d


def plane_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.95, 0.95, 1.0], np.float32), (N, 1))
    tail = p[:, 0] < -0.12
    col[tail] = (1.0, 0.3, 0.4)
    return col, np.full(N, 0.15, np.float32), np.full(N, 0.8, np.float32)


def gem_sdf(p):
    """octaedre (gemme)."""
    return (np.abs(p[:, 0]) + np.abs(p[:, 1]) * 0.75 + np.abs(p[:, 2]) - 0.16) * 0.57


def gem_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.3, 0.85, 1.0], np.float32), (N, 1))
    return col, np.full(N, 0.9, np.float32), np.full(N, 1.0, np.float32)


def rock_sdf(p):
    d = ellipsoid(p, (0, 0.1, 0), (0.22, 0.14, 0.18))
    d = smin(d, ellipsoid(p, (0.18, 0.06, 0.05), (0.12, 0.09, 0.1)), 0.05)
    return d


def rock_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.45, 0.42, 0.4], np.float32), (N, 1))
    moss = n[:, 1] > 0.75
    col[moss] = (0.3, 0.6, 0.25)
    return col, np.zeros(N, np.float32), np.full(N, 0.15, np.float32)


def speaker_sdf(p):
    d = box(p, (0, 0.55, 0), (0.32, 0.55, 0.26), 0.03)
    for y, r in ((0.32, 0.2), (0.8, 0.13)):
        d = smax(d, -sphere(p, (0, y, 0.42), r * 1.25), 0.02)
        d = smin(d, sphere(p, (0, y, 0.33), r * 0.55), 0.02)
    return d


def speaker_color(p, n):
    N = len(p)
    col = np.tile(np.array([0.08, 0.08, 0.1], np.float32), (N, 1))
    emi = np.zeros(N, np.float32)
    ring = (p[:, 2] > 0.2) & (((np.abs(np.hypot(p[:, 0], p[:, 1] - 0.32) - 0.2) < 0.025)) | (np.abs(np.hypot(p[:, 0], p[:, 1] - 0.8) - 0.13) < 0.02))
    col[ring] = (1.0, 0.75, 0.2); emi[ring] = 2.0
    cone = (p[:, 2] > 0.25) & ~ring & ((np.hypot(p[:, 0], p[:, 1] - 0.32) < 0.2) | (np.hypot(p[:, 0], p[:, 1] - 0.8) < 0.13))
    col[cone] = (0.25, 0.25, 0.28)
    return col, emi, np.full(N, 0.5, np.float32)


def disc_sdf(p):
    r = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2)
    d = np.maximum(r - 1.0, np.abs(p[:, 2]) - 0.03)
    return d


def disc_color(p, n):
    N = len(p); r = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2)
    col = np.tile(np.array([1.0, 0.78, 0.25], np.float32), (N, 1))
    emi = np.full(N, 0.35, np.float32)
    groove = (np.sin(r * 90) > 0.6) & (r > 0.4)
    col[groove] = (0.8, 0.58, 0.15)
    label = r < 0.35
    col[label] = (0.85, 0.1, 0.25); emi[label] = 0.6
    hole = r < 0.05
    col[hole] = (0.05, 0.05, 0.05)
    return col, emi, np.full(N, 1.0, np.float32)


def _vox_boxes(boxes, cols):
    """maillage de cubes (voxels) : liste de (centre, demi-taille), couleurs par face haute/laterale."""
    verts, faces = [], []
    for (c, h), (top, side, emi) in zip(boxes, cols):
        cx, cy, cz = c
        for axis in range(3):
            for s in (-1, 1):
                nrm = [0, 0, 0]; nrm[axis] = s
                col = top if (axis == 1 and s == 1) else side
                u, v = [a for a in range(3) if a != axis]
                b = len(verts)
                for du, dv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    pnt = [cx, cy, cz]; pnt[axis] += s * h; pnt[u] += du * h; pnt[v] += dv * h
                    verts.append([*pnt, *nrm, *col, emi, 0.3])
                f = [(b, b + 1, b + 2), (b, b + 2, b + 3)]
                # orientation : normale sortante
                a_, b_, c_ = [np.array(verts[i][:3]) for i in f[0]]
                if np.dot(np.cross(b_ - a_, c_ - a_), nrm) < 0:
                    f = [(x, z, y) for (x, y, z) in f]
                faces += f
    return np.array(verts, np.float32), np.array(faces, np.uint32)


GRASS = ((0.35, 0.8, 0.25), (0.55, 0.38, 0.22), 0.05)
DIRT = ((0.55, 0.38, 0.22), (0.5, 0.34, 0.2), 0.0)
WOOD = ((0.5, 0.36, 0.2), (0.42, 0.28, 0.15), 0.0)
LEAF = ((0.2, 0.6, 0.2), (0.16, 0.52, 0.18), 0.05)
DIAM = ((0.4, 0.95, 1.0), (0.3, 0.85, 0.95), 1.2)


def voxel_tree_mesh():
    s = 0.13; boxes, cols = [], []
    for k in range(4):
        boxes.append(((0, s + 2 * s * k, 0), s)); cols.append(WOOD)
    for y in (8, 10):
        for x in (-2, 0, 2):
            for z in (-2, 0, 2):
                if y == 10 and (abs(x) == 2 and abs(z) == 2):
                    continue
                boxes.append(((x * s, y * s, z * s), s)); cols.append(LEAF)
    boxes.append(((0, 12 * s, 0), s)); cols.append(LEAF)
    return _vox_boxes(boxes, cols)


def voxel_ground_mesh():
    s = 0.13; boxes, cols = [], []
    for (x, z, kind) in ((0, 0, GRASS), (2, 0, GRASS), (0, 2, DIRT), (2, 2, DIAM)):
        boxes.append(((x * s, s, z * s), s)); cols.append(kind)
    boxes.append(((0, 3 * s, 0), s)); cols.append(GRASS)
    return _vox_boxes(boxes, cols)


def voxel_cube_mesh():
    return _vox_boxes([((0, 0, 0), 0.13)], [GRASS])


def balloon_sdf(p):
    d = ellipsoid(p, (0, 0.9, 0), (0.16, 0.2, 0.16))
    d = smin(d, capsule(p, (0, 0.7, 0), (0, 0.0, 0), 0.006), 0.01)
    return d


def balloon_color(p, n):
    N = len(p)
    col = np.tile(np.array([1.0, 0.8, 0.3], np.float32), (N, 1))
    string = p[:, 1] < 0.7
    col[string] = (0.9, 0.9, 0.9)
    emi = np.full(N, 0.3, np.float32); emi[string] = 0
    return col, emi, np.full(N, 1.0, np.float32)


def spark_sdf(p):
    return sphere(p, (0, 0, 0), 0.03)


def spark_color(p, n):
    N = len(p)
    return np.tile(np.array([1.0, 0.9, 0.6], np.float32), (N, 1)), np.full(N, 4.0, np.float32), np.full(N, 0.2, np.float32)


THEMES.update({
    "noel": {"tree": (tree_sdf, (-0.7, -0.05, -0.7), (0.7, 1.86, 0.7), 0.016, tree_color),
             "gift": (gift_sdf, (-0.2, -0.02, -0.2), (0.2, 0.3, 0.2), 0.008, gift_color),
             "star": "procedural_star"},
    "monde": {"globe": (globe_sdf, (-1.05, -1.05, -1.05), (1.05, 1.05, 1.05), 0.02, globe_color),
              "plane": (plane_sdf, (-0.26, -0.08, -0.26), (0.28, 0.1, 0.26), 0.006, plane_color)},
    "electrique": {"bolt": "procedural_bolt",
                   "gem": (gem_sdf, (-0.2, -0.25, -0.2), (0.2, 0.25, 0.2), 0.008, gem_color)},
    "jungle": {"rock": (rock_sdf, (-0.26, -0.06, -0.22), (0.34, 0.26, 0.22), 0.01, rock_color)},
    "rap": {"speaker": (speaker_sdf, (-0.36, -0.02, -0.3), (0.36, 1.14, 0.3), 0.014, speaker_color),
            "disc": (disc_sdf, (-1.02, -1.02, -0.05), (1.02, 1.02, 0.05), 0.012, disc_color)},
    "voxel": {"tree": "procedural_vtree", "ground": "procedural_vground", "cube": "procedural_vcube"},
    "fete": {"balloon": (balloon_sdf, (-0.2, -0.02, -0.2), (0.2, 1.14, 0.2), 0.01, balloon_color),
             "spark": (spark_sdf, (-0.05, -0.05, -0.05), (0.05, 0.05, 0.05), 0.01, spark_color)},
})
PROCEDURAL = {"procedural_star": star_mesh, "procedural_bolt": bolt_mesh, "procedural_vtree": voxel_tree_mesh,
              "procedural_vground": voxel_ground_mesh, "procedural_vcube": voxel_cube_mesh}
ALIASES.update({k: k for k in ("noel", "monde", "electrique", "jungle", "rap", "voxel", "fete")})


def _correct_pulse(t, tl, dur=1.0):
    for b in tl.blocks:
        d = t - (b["R"] + 0.05)
        if 0 <= d < dur:
            return d / dur
    return None


def noel_frame(t, tl):
    items = [("noel_star", T(0, 2.25, -3.9) @ Ry(20 * math.sin(t * 0.8)) @ S(0.9, 0.9, 0.9))]
    for sx, ph in ((-1.5, 0.0), (1.45, 1.3)):
        sc = 1.25 + 0.02 * math.sin(t * 2 + ph)
        items.append(("noel_tree", T(sx, FLOOR_Y - 0.1, -2.5) @ S(sc, sc, sc)))
    k = _correct_pulse(t, tl, 0.8)
    hop = 0.15 * math.sin(k * math.pi) if k is not None else 0.0
    items.append(("noel_gift", T(-0.62, FLOOR_Y + hop, 0.12) @ Ry(25)))
    items.append(("noel_gift", T(-0.85, FLOOR_Y, -0.05) @ Ry(-15) @ S(0.75, 1.3, 0.75)))
    items.append(("noel_gift", T(0.6, FLOOR_Y + hop * 0.7, 0.15) @ Ry(40) @ S(0.85, 0.85, 0.85)))
    return items


def monde_frame(t, tl):
    a = t * 0.7
    items = [("monde_globe", T(0, 2.2, -3.9) @ Ry(t * 18) @ Rx(-12))]
    px, pz = 1.35 * math.cos(a), 1.35 * math.sin(a)
    items.append(("monde_plane", T(px, 2.35 + 0.15 * math.sin(a * 2), -3.9 + pz) @ Ry(-math.degrees(a) - 90) @ S(1.6, 1.6, 1.6)))
    return items


def electrique_frame(t, tl):
    items = [("electrique_bolt", T(0, 2.25, -3.9) @ Ry(15 * math.sin(t * 1.2)) @ S(0.9, 0.9, 0.9))]
    k = _correct_pulse(t, tl, 0.6)
    flash = 1.0 + (0.25 * math.sin(k * math.pi) if k is not None else 0.0)
    for sx, ph in ((-1.45, 0.0), (1.45, 2.0)):
        items.append(("electrique_bolt", T(sx, 1.4 + 0.08 * math.sin(t * 2 + ph), -2.5) @ Rz(-15 * (1 if sx < 0 else -1)) @ S(0.55 * flash, 0.55 * flash, 0.55)))
    for i, (x, y, z) in enumerate(((-0.95, 1.9, -1.8), (0.95, 2.0, -1.8), (-0.6, 0.5, 0.0), (0.7, 0.45, 0.05))):
        items.append(("electrique_gem", T(x, y + 0.06 * math.sin(t * 2.2 + i), z) @ Ry(t * 60 + i * 40)))
    return items


def jungle_frame(t, tl):
    items = [("miami_sun", T(0, 2.2, -3.9) @ S(1.1, 1.1, 1.0))]
    for sx, ph, yaw in ((-1.55, 0.0, 180), (1.5, 1.7, 0)):
        sway = 2.5 * math.sin(t * 0.9 + ph)
        base = T(sx, FLOOR_Y - 0.12, -2.5) @ Ry(yaw) @ Rz(sway)
        items.append(("miami_trunk", base))
        items.append(("miami_crown", base @ T(0.32, 2.3, 0) @ Rz(1.5 * math.sin(t * 1.3 + ph)) @ Ry(t * 3)))
    items.append(("jungle_rock", T(-0.66, FLOOR_Y, 0.1) @ Ry(30)))
    items.append(("jungle_rock", T(0.62, FLOOR_Y, 0.12) @ Ry(-60) @ S(0.8, 0.8, 0.8)))
    return items


def rap_frame(t, tl):
    beat = abs(math.sin(t * math.pi * 2.0)) ** 6     # ~120 bpm
    items = [("rap_disc", T(0, 2.25, -3.9) @ Rz(-t * 40) @ S(0.95, 0.95, 0.95))]
    for sx in (-1.45, 1.45):
        s = 1.0 + 0.04 * beat
        items.append(("rap_speaker", T(sx, FLOOR_Y - 0.05, -2.4) @ Ry(18 if sx < 0 else -18) @ S(s, s, s)))
    items.append(("rap_speaker", T(-0.68, FLOOR_Y, 0.08) @ Ry(25) @ S(0.32, 0.32, 0.32)))
    return items


def voxel_frame(t, tl):
    items = []
    for sx in (-1.5, 1.45):
        items.append(("voxel_tree", T(sx, FLOOR_Y - 0.1, -2.5) @ S(1.15, 1.15, 1.15)))
    items.append(("voxel_ground", T(-0.85, FLOOR_Y - 0.13, -0.05) @ Ry(20)))
    for i, (x, y, z) in enumerate(((-0.8, 2.1, -2.6), (0.85, 2.3, -2.8), (0.0, 2.75, -3.6))):
        items.append(("voxel_cube", T(x, y + 0.08 * math.sin(t * 1.6 + i), z) @ Ry(t * 25 + i * 30) @ Rx(10)))
    k = _correct_pulse(t, tl, 0.9)
    if k is not None:
        items.append(("voxel_cube", T(0.62, FLOOR_Y + 0.13 + 0.5 * math.sin(k * math.pi), 0.15) @ Ry(k * 360)))
    else:
        items.append(("voxel_cube", T(0.62, FLOOR_Y + 0.13, 0.15)))
    return items


def fete_frame(t, tl):
    items = [("noel_star", T(0, 2.25, -3.9) @ Ry(t * 30) @ S(0.85, 0.85, 0.85))]
    for i, (x, z, ph) in enumerate(((-1.45, -2.4, 0), (-1.25, -2.2, 1), (-1.6, -2.1, 2), (1.4, -2.4, 0.5), (1.2, -2.2, 1.5), (1.55, -2.1, 2.5))):
        items.append(("fete_balloon", T(x, 0.9 + 0.06 * math.sin(t * 1.5 + ph), z) @ Rz(5 * math.sin(t + ph)) @ S(1.3, 1.3, 1.3)))
    items.append(("noel_gift", T(-0.62, FLOOR_Y, 0.12) @ Ry(25)))
    items.append(("noel_gift", T(0.6, FLOOR_Y, 0.15) @ Ry(40) @ S(0.85, 0.85, 0.85)))
    # feux d'artifice a chaque bonne reponse
    k = _correct_pulse(t, tl, 1.4)
    if k is not None:
        for c, (cx, cy) in enumerate(((-0.9, 2.5), (0.95, 2.7))):
            for j in range(14):
                a = j / 14 * 2 * math.pi
                r = 0.55 * (1 - (1 - k) ** 2)
                items.append(("fete_spark", T(cx + r * math.cos(a), cy + r * math.sin(a) - 0.3 * k * k, -2.6) @ S(1 - k * 0.7, 1 - k * 0.7, 1 - k * 0.7)))
    return items


FRAMES.update({"noel": noel_frame, "monde": monde_frame, "electrique": electrique_frame, "jungle": jungle_frame,
               "rap": rap_frame, "voxel": voxel_frame, "fete": fete_frame})
