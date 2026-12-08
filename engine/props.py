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


THEMES = {
    "football": {
        "ball": (ball_sdf, (-0.12, -0.12, -0.12), (0.12, 0.12, 0.12), 0.004, ball_color),
        "trophy": (trophy_sdf, (-0.22, -0.01, -0.14), (0.22, 0.46, 0.14), 0.005, trophy_color),
        "goal": "procedural",
    },
}

ALIASES = {"foot": "football", "football": "football", "soccer": "football"}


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


FRAMES = {"football": football_frame}
