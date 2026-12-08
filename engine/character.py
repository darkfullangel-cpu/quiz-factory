"""QUIZ FACTORY - presentateur 3D cartoon (jeune et tendance, sans barbe).
Maillages generes par SDF, squelette hierarchique, poses + expressions du visage."""
import os
import numpy as np
from .meshgen import (sphere, ellipsoid, capsule, smin, smax, rot_z, rot_x,
                      mesh_from_sdf, solid)

# ---------------- palette du personnage ----------------
SKIN = np.array([0.98, 0.74, 0.60], np.float32)
HAIR = np.array([0.15, 0.09, 0.06], np.float32)
SUIT = np.array([0.17, 0.11, 0.38], np.float32)     # blazer violet nuit
PANTS = np.array([0.10, 0.08, 0.22], np.float32)
SHIRT = np.array([0.95, 0.95, 0.98], np.float32)
NEON_C = np.array([0.25, 0.85, 1.00], np.float32)   # liseres neon cyan
NEON_M = np.array([1.00, 0.30, 0.85], np.float32)   # magenta
SHOE = np.array([0.09, 0.08, 0.12], np.float32)

UPPER_ARM = 0.28
FOREARM = 0.25
SH_X, SH_Y = 0.205, 0.47
HIP_Y = 0.95
NECK_Y = 0.555


def _sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------- parties ----------------
def torso_sdf(p):
    d = ellipsoid(p, (0, 0.03, -0.005), (0.158, 0.10, 0.098))
    d = smin(d, ellipsoid(p, (0, 0.20, 0), (0.145, 0.15, 0.104)), 0.06)
    d = smin(d, ellipsoid(p, (0, 0.375, 0.005), (0.205, 0.165, 0.135)), 0.06)
    d = smin(d, capsule(p, (-0.19, 0.455, -0.005), (0.19, 0.455, -0.005), 0.072), 0.05)
    d = smin(d, capsule(p, (0, 0.47, -0.005), (0, 0.60, -0.005), 0.058), 0.025)
    return d


def torso_color(p, n):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    N = len(p)
    col = np.tile(SUIT, (N, 1)); emi = np.zeros(N, np.float32); spec = np.full(N, 0.25, np.float32)
    w = 0.088 * np.clip((y - 0.16) / (0.50 - 0.16), 0, 1)
    front = z > 0.02
    vreg = front & (y > 0.16) & (np.abs(x) < w)
    col[vreg] = SHIRT; spec[vreg] = 0.1
    lap = front & (y > 0.16) & (y < 0.505) & (np.abs(x) >= w) & (np.abs(x) < w + 0.013)
    col[lap] = NEON_C; emi[lap] = 1.6
    collar = (y > 0.485) & (y < 0.525) & (np.sqrt(x * x + (z + 0.005) ** 2) < 0.085)
    col[collar] = SHIRT; emi[collar] = 0; spec[collar] = 0.1
    skin = (y >= 0.525) & (np.sqrt(x * x + (z + 0.005) ** 2) < 0.08)
    col[skin] = SKIN; emi[skin] = 0; spec[skin] = 0.15
    hem = (y > -0.075) & (y < -0.058)
    col[hem] = PANTS; emi[hem] = 0
    pants = y <= -0.075
    col[pants] = PANTS; emi[pants] = 0
    # poche poitrine lumineuse (petit detail)
    pocket = front & (np.abs(x - 0.12) < 0.035) & (np.abs(y - 0.36) < 0.004)
    col[pocket] = NEON_C; emi[pocket] = 1.4
    return col, emi, spec


def upper_arm_sdf(p):
    d = capsule(p, (0, 0.0, 0), (0, -UPPER_ARM, 0), 0.066, 0.056)
    return d


def forearm_sdf(p):
    d = capsule(p, (0, 0.0, 0), (0, -FOREARM + 0.01, 0), 0.056, 0.048)
    d = smin(d, capsule(p, (0, -FOREARM + 0.005, 0), (0, -FOREARM - 0.02, 0), 0.038), 0.01)
    return d


def forearm_color(p, n):
    y = p[:, 1]; N = len(p)
    col = np.tile(SUIT, (N, 1)); emi = np.zeros(N, np.float32); spec = np.full(N, 0.25, np.float32)
    cuff = (y < -FOREARM + 0.03) & (y > -FOREARM + 0.012)
    col[cuff] = NEON_C; emi[cuff] = 1.6
    sh = y <= -FOREARM + 0.012
    col[sh] = SHIRT; emi[sh] = 0
    return col, emi, spec


def hand_sdf_factory(kind, s):
    """s = +1 main droite (paume vers +x), -1 main gauche."""
    zs = [-0.03, -0.01, 0.01, 0.03]

    def f(p):
        d = capsule(p, (0, 0.02, 0), (0, -0.02, 0), 0.03)  # poignet
        d = smin(d, ellipsoid(p, (0, -0.058, 0.004), (0.027, 0.056, 0.05)), 0.02)
        for i, z in enumerate(zs):
            if kind == "open":
                L = [0.055, 0.065, 0.062, 0.05][i]
                fd = capsule(p, (0, -0.095, z), (s * 0.006, -0.095 - L, z * 1.15), 0.0128, 0.011)
            elif kind == "point" and i == 3:
                fd = capsule(p, (0, -0.095, z), (s * 0.004, -0.175, z * 1.1), 0.0128, 0.011)
            else:  # doigts replies
                fd = capsule(p, (0, -0.098, z), (s * 0.022, -0.118, z), 0.0135)
                fd = smin(fd, capsule(p, (s * 0.022, -0.118, z), (s * 0.04, -0.095, z), 0.013), 0.006)
            d = smin(d, fd, 0.008)
        if kind == "open":
            d = smin(d, capsule(p, (0, -0.035, 0.035), (s * 0.012, -0.08, 0.078), 0.0145, 0.012), 0.012)
        else:
            d = smin(d, capsule(p, (0, -0.035, 0.038), (s * 0.03, -0.085, 0.045), 0.0145, 0.013), 0.012)
        return d
    return f


def hand_color(p, n):
    N = len(p)
    col = np.tile(SKIN, (N, 1)); emi = np.zeros(N, np.float32); spec = np.full(N, 0.15, np.float32)
    sh = p[:, 1] > 0.012
    col[sh] = SHIRT
    return col, emi, spec


def mic_sdf(p):
    d = capsule(p, (0, 0, -0.10), (0, 0, 0.075), 0.017, 0.021)
    d = smin(d, sphere(p, (0, 0, 0.115), 0.034), 0.01)
    return d


def mic_color(p, n):
    z = p[:, 2]; N = len(p)
    col = np.tile(np.array([0.08, 0.08, 0.1], np.float32), (N, 1))
    emi = np.zeros(N, np.float32); spec = np.full(N, 0.8, np.float32)
    head = z > 0.083
    col[head] = (0.75, 0.75, 0.8)
    ring = (z > 0.06) & (z < 0.083)
    col[ring] = NEON_C; emi[ring] = 2.0
    return col, emi, spec


def legs_sdf(p):
    d = None
    for s in (-1, 1):
        t = capsule(p, (s * 0.092, 0.99, 0), (s * 0.102, 0.52, 0.01), 0.094, 0.074)
        t = smin(t, capsule(p, (s * 0.102, 0.52, 0.01), (s * 0.108, 0.10, -0.005), 0.072, 0.06), 0.03)
        t = smin(t, ellipsoid(p, (s * 0.11, 0.055, 0.045), (0.066, 0.055, 0.135)), 0.03)
        d = t if d is None else smin(d, t, 0.02)
    return d


def legs_color(p, n):
    y = p[:, 1]; N = len(p)
    col = np.tile(PANTS, (N, 1)); emi = np.zeros(N, np.float32); spec = np.full(N, 0.2, np.float32)
    # bande neon laterale sur le pantalon
    side = (np.abs(np.abs(p[:, 0]) - 0.1) < 0.012) & (np.abs(p[:, 0]) > 0.15) & (y > 0.2)
    shoe = y < 0.12
    col[shoe] = SHOE; spec[shoe] = 0.6
    sole = y < 0.018
    col[sole] = (0.92, 0.92, 0.95)
    lace = shoe & (y > 0.085) & (p[:, 2] > 0.06)
    col[lace] = NEON_M; emi[lace] = 1.2
    return col, emi, spec



FLOOR_Y = 0.121  # dessus du plateau
THIGH = 0.46
SHIN = 0.40
ANKLE_H = 0.088
HIP_JX = 0.095


def thigh_sdf(p):
    d = capsule(p, (0, 0.03, 0), (0, -THIGH, 0.004), 0.093, 0.072)
    return d


def shin_sdf(p):
    d = sphere(p, (0, 0, 0), 0.074)
    d = smin(d, capsule(p, (0, 0, 0), (0, -SHIN + 0.02, 0), 0.071, 0.058), 0.02)
    return d


def shoe_sdf(p):
    d = ellipsoid(p, (0, -0.035, 0.045), (0.066, 0.055, 0.135))
    d = smin(d, capsule(p, (0, 0.03, 0), (0, -0.02, 0), 0.056), 0.03)
    return d


def shoe_color(p, n):
    y = p[:, 1]; N = len(p)
    col = np.tile(SHOE, (N, 1)); emi = np.zeros(N, np.float32); spec = np.full(N, 0.6, np.float32)
    top = y > 0.0
    col[top] = PANTS; spec[top] = 0.2
    sole = y < -0.072
    col[sole] = (0.92, 0.92, 0.95)
    lace = (y > -0.03) & (y < 0.0) & (p[:, 2] > 0.1)
    col[lace] = NEON_M; emi[lace] = 0.5
    return col, emi, spec


def _leg_ik(H, A, fwd):
    """Hanche H, cheville cible A (monde), direction avant fwd. Retourne (genou, cheville atteinte)."""
    v = A - H; L = float(np.linalg.norm(v))
    Lmax = THIGH + SHIN - 1e-3
    d = v / max(L, 1e-6)
    if L > Lmax:
        A = H + d * Lmax; L = Lmax
    L = max(L, 0.25)
    ca = (THIGH ** 2 + L ** 2 - SHIN ** 2) / (2 * THIGH * L)
    a = np.arccos(np.clip(ca, -1, 1))
    n = fwd - d * np.dot(fwd, d); nn = np.linalg.norm(n)
    n = n / nn if nn > 1e-6 else np.array([0, 0, 1.0])
    K = H + THIGH * (d * np.cos(a) + n * np.sin(a))
    return K, A


def _bone(P0, P1, fwd):
    """Matrice monde d'un os dont l'axe local -y va de P0 vers P1, z local vers l'avant."""
    u = P1 - P0; u = u / max(np.linalg.norm(u), 1e-6)
    y = -u
    z = fwd - y * np.dot(fwd, y); z = z / max(np.linalg.norm(z), 1e-6)
    x = np.cross(y, z)
    m = np.eye(4, dtype=np.float32)
    m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z; m[:3, 3] = P0
    return m


def head_sdf(p):
    d = ellipsoid(p, (0, 0.20, -0.01), (0.15, 0.16, 0.155))
    d = smin(d, ellipsoid(p, (0, 0.11, 0.025), (0.125, 0.115, 0.118)), 0.06)
    d = smin(d, ellipsoid(p, (0, 0.045, 0.06), (0.062, 0.042, 0.05)), 0.04)
    d = smin(d, ellipsoid(p, (0, 0.135, 0.146), (0.022, 0.03, 0.026)), 0.016)
    for s in (-1, 1):
        d = smin(d, ellipsoid(p, (s * 0.147, 0.15, 0.0), (0.022, 0.042, 0.032)), 0.012)
    d = smin(d, capsule(p, (0, -0.06, -0.01), (0, 0.06, -0.01), 0.057), 0.03)
    return d


def head_color(p, n):
    N = len(p)
    col = np.tile(SKIN, (N, 1)); emi = np.zeros(N, np.float32); spec = np.full(N, 0.18, np.float32)
    for s in (-1, 1):
        dd = np.linalg.norm(p - np.array([s * 0.08, 0.095, 0.11]), axis=1)
        w = np.clip(1 - dd / 0.045, 0, 1)[:, None] * 0.35
        col = col * (1 - w) + np.array([1.0, 0.55, 0.55]) * w
    return col, emi, spec


def hair_sdf(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    cap = ellipsoid(p, (0, 0.212, -0.018), (0.162, 0.172, 0.168))
    hl = 0.15 + 0.14 * _sstep(-0.02, 0.12, z) - 0.035 * _sstep(0.09, 0.15, np.abs(x)) * _sstep(0.0, 0.1, z)
    d = smax(cap, hl - y, 0.02)
    top = ellipsoid(p, (0, 0.29, -0.03), (0.157, 0.07, 0.158))
    d = smin(d, top, 0.04)
    q = rot_x(p, -22, (0.0, 0.36, 0.05))
    quiff = ellipsoid(q, (0.012, 0.345, 0.05), (0.12, 0.06, 0.105))
    d = smin(d, quiff, 0.04)
    q2 = rot_z(p, -18, (0.05, 0.37, 0.10))
    flick = ellipsoid(q2, (0.045, 0.36, 0.10), (0.075, 0.04, 0.06))
    d = smin(d, flick, 0.03)
    return d


def hair_color(p, n):
    N = len(p)
    stripe = 0.93 + 0.07 * np.sin(p[:, 0] * 120 + p[:, 2] * 30 + p[:, 1] * 40)
    col = HAIR[None, :] * stripe[:, None]
    return col, np.zeros(N, np.float32), np.full(N, 0.55, np.float32)


EYE_R = 0.043


def eye_sdf(p):
    d = sphere(p, (0, 0, 0), EYE_R)
    return d


def eye_color(p, n):
    N = len(p)
    v = p / np.linalg.norm(p, axis=1, keepdims=True)
    col = np.tile(np.array([0.98, 0.98, 1.0], np.float32), (N, 1))
    iris = v[:, 2] > 0.80
    col[iris] = (0.36, 0.22, 0.12)
    ring = (v[:, 2] > 0.80) & (v[:, 2] < 0.83)
    col[ring] = (0.18, 0.1, 0.05)
    pupil = v[:, 2] > 0.94
    col[pupil] = (0.03, 0.02, 0.02)
    hl = np.linalg.norm(v - np.array([0.33, 0.33, 0.88]) / np.linalg.norm([0.33, 0.33, 0.88]), axis=1) < 0.16
    col[hl] = (1, 1, 1)
    emi = np.zeros(N, np.float32); emi[hl] = 0.8
    return col, emi, np.full(N, 0.9, np.float32)


def brow_sdf(p):
    return capsule(p, (-0.03, -0.004, 0), (0.03, 0.004, 0), 0.0115, 0.009)


def mouth_sdf(p):
    return ellipsoid(p, (0, 0, 0), (0.042, 0.016, 0.017))


def teeth_sdf(p):
    return ellipsoid(p, (0, 0, 0), (0.032, 0.0065, 0.010))


PART_SPECS = {
    # nom : (sdf, bornes lo, hi, pas, couleur)
    "torso": (torso_sdf, (-0.3, -0.16, -0.2), (0.3, 0.72, 0.2), 0.0085, torso_color),
    "thigh": (thigh_sdf, (-0.12, -0.56, -0.12), (0.12, 0.14, 0.12), 0.0075, solid(PANTS, 0, 0.2)),
    "shin": (shin_sdf, (-0.1, -0.44, -0.1), (0.1, 0.1, 0.1), 0.0065, solid(PANTS, 0, 0.2)),
    "shoe": (shoe_sdf, (-0.09, -0.11, -0.11), (0.09, 0.09, 0.2), 0.005, shoe_color),
    "upper_arm": (upper_arm_sdf, (-0.08, -0.36, -0.08), (0.08, 0.08, 0.08), 0.006, solid(SUIT, 0, 0.25)),
    "forearm": (forearm_sdf, (-0.07, -0.3, -0.07), (0.07, 0.07, 0.07), 0.005, forearm_color),
    "head": (head_sdf, (-0.2, -0.1, -0.2), (0.2, 0.38, 0.2), 0.0055, head_color),
    "hair": (hair_sdf, (-0.2, 0.08, -0.22), (0.2, 0.46, 0.22), 0.0045, hair_color),
    "eye": (eye_sdf, (-0.05, -0.05, -0.05), (0.05, 0.05, 0.05), 0.0025, eye_color),
    "brow": (brow_sdf, (-0.05, -0.02, -0.02), (0.05, 0.02, 0.02), 0.002, solid(HAIR, 0, 0.3)),
    "mouth": (mouth_sdf, (-0.05, -0.02, -0.02), (0.05, 0.02, 0.02), 0.0018, solid((0.42, 0.07, 0.10), 0, 0.3)),
    "teeth": (teeth_sdf, (-0.04, -0.01, -0.015), (0.04, 0.01, 0.015), 0.0015, solid((1, 1, 1), 0.1, 0.4)),
    "mic": (mic_sdf, (-0.04, -0.04, -0.12), (0.04, 0.04, 0.16), 0.003, mic_color),
}
for _k in ("open", "point", "fist"):
    for _s, _n in ((1, "R"), (-1, "L")):
        PART_SPECS[f"hand_{_k}_{_n}"] = (hand_sdf_factory(_k, _s), (-0.07, -0.2, -0.07), (0.07, 0.05, 0.11), 0.0035, hand_color)


def build_parts(cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    parts = {}
    for name, (fn, lo, hi, step, cf) in PART_SPECS.items():
        path = os.path.join(cache_dir, name + ".npz")
        if os.path.exists(path):
            z = np.load(path); parts[name] = (z["v"], z["f"]); continue
        v, f = mesh_from_sdf(fn, lo, hi, step, cf)
        np.savez_compressed(path, v=v, f=f)
        parts[name] = (v, f)
    return parts


# ---------------- squelette ----------------
def T(x, y, z):
    m = np.eye(4, dtype=np.float32); m[:3, 3] = (x, y, z); return m


def Rx(a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a)
    m = np.eye(4, dtype=np.float32); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m


def Ry(a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a)
    m = np.eye(4, dtype=np.float32); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m


def Rz(a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a)
    m = np.eye(4, dtype=np.float32); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m


def S(x, y, z):
    m = np.eye(4, dtype=np.float32); m[0, 0] = x; m[1, 1] = y; m[2, 2] = z; return m


def pose_to_draws(P):
    """P : dict de parametres de pose. Retourne liste de (partie, matrice monde, bend)."""
    g = lambda k, d=0.0: P.get(k, d)
    out = []
    root = T(g("root_x") + g("pelvis_x"), FLOOR_Y + g("root_y") - g("crouch", 0.018), g("root_z")) @ Ry(g("yaw")) @ Rz(g("sway"))
    yaw = np.radians(g("yaw")); fwd = np.array([np.sin(yaw), 0.0, np.cos(yaw)])
    for side, sx in (("L", 1), ("R", -1)):
        H = (root @ np.array([sx * HIP_JX, HIP_Y - 0.02, 0, 1.0]))[:3]
        fx, fz, lift, fyaw = g("f" + side + "_x", sx * 0.115), g("f" + side + "_z", 0.02), g("f" + side + "_lift"), g("f" + side + "_yaw")
        A = np.array([fx, FLOOR_Y + ANKLE_H + lift, fz])
        K, A = _leg_ik(H, A, fwd)
        out.append(("thigh", _bone(H, K, fwd), 0.0))
        out.append(("shin", _bone(K, A, fwd), 0.0))
        out.append(("shoe", T(*A) @ Ry(np.degrees(yaw) + sx * 6 + fyaw) @ Rx(-g("f" + side + "_pitch")), 0.0))
    hips = root @ T(0, HIP_Y, 0) @ Rz(g("spine_z")) @ Ry(g("spine_y")) @ Rx(g("spine_x"))
    out.append(("torso", hips, 0.0))
    head = hips @ T(0, NECK_Y, 0) @ Ry(g("head_y")) @ Rz(g("head_z")) @ Rx(g("head_x"))
    out.append(("head", head, 0.0))
    out.append(("hair", head @ S(1, 1 + 0.02 * g("hair_bounce"), 1), 0.0))
    # yeux
    blink = g("blink")
    for s in (-1, 1):
        e = head @ T(s * 0.056, 0.172, 0.104) @ Ry(g("eye_x")) @ Rx(-g("eye_y")) @ S(1, max(0.08, 1 - blink), 1)
        out.append(("eye", e, 0.0))
        side = "L" if s > 0 else "R"
        br = head @ T(s * 0.062, 0.236 + 0.014 * g("brow_" + side), 0.133) @ Rx(-12) @ Rz(s * (-4 + g("brow_ang")))
        out.append(("brow", br, 0.0))
    op = g("mouth_open"); sm = g("smile")
    mw = 1.0 + 0.25 * sm - 0.25 * op
    mh = 0.45 + 1.9 * op
    mo = head @ T(0, 0.074 - 0.006 * op, 0.127) @ S(mw, mh, 1)
    out.append(("mouth", mo, sm * 9.0 + 2.0))
    if op > 0.12:
        te = head @ T(0, 0.074 - 0.006 * op + 0.016 * mh * 0.55, 0.134) @ S(mw * 0.95, 1, 1)
        out.append(("teeth", te, sm * 9.0 + 2.0))
    # bras
    for side, sx in (("R", -1), ("L", 1)):
        fwd, sid, tw = g(side + "_fwd"), g(side + "_side"), g(side + "_twist")
        sh = hips @ T(sx * SH_X, SH_Y, 0) @ Rz(sx * sid) @ Rx(-fwd) @ Ry(sx * tw)
        out.append(("upper_arm", sh, 0.0))
        el = sh @ T(0, -UPPER_ARM, 0) @ Rx(-g(side + "_elbow"))
        out.append(("forearm", el, 0.0))
        wr = el @ T(0, -FOREARM - 0.005, 0) @ Ry(g(side + "_wy") * (1 if sx < 0 else -1)) @ Rz(g(side + "_wz") * (-1 if sx < 0 else 1)) @ Rx(-g(side + "_wx"))
        kind = P.get(side + "_hand", "open")
        if kind == "mic":
            out.append((f"hand_fist_{side}", wr, 0.0))
            out.append(("mic", wr @ T(sx * -0.018, -0.105, 0.0) @ Rx(g("mic_tilt", -10)), 0.0))
        else:
            out.append((f"hand_{kind}_{side}", wr, 0.0))
    return out
