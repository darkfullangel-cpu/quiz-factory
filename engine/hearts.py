"""Coeurs 3D (entiers ou brisés) et coeurs plats pour le compteur de vies."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .meshgen import mesh_from_sdf
from .character import T, Ry, Rz, S


def _f(p):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    return x * x + 2.6 * z * z + y * y - 1 - y * np.cbrt(x * x + 0.11 * z * z)


def heart(p):
    e = 1e-2
    g = [(_f(p + d) - _f(p - d)) / (2 * e) for d in np.eye(3, dtype=np.float32) * e]
    return _f(p) / np.maximum(np.sqrt(sum(k * k for k in g)), 0.35)


def zig(y):
    return np.interp(y, [-1.3, -0.75, -0.4, -0.05, 0.3, 0.62, 1.4], [0.0, 0.14, -0.16, 0.18, -0.14, 0.12, 0.0])


def half(s, gap=0.02):
    return lambda p: np.maximum(heart(p), s * (zig(p[:, 1]) - p[:, 0]) + gap)


def paint(col, emi):
    def c(p, n):
        N = len(p); C = np.tile(np.array(col, np.float32), (N, 1)); C[heart(p) < -0.02] *= 0.45
        return C, np.full(N, emi, np.float32), np.full(N, 0.9, np.float32)
    return c


def add_props(r, cache="cache_hq"):
    if not hasattr(r, "props"): return
    lo, hi = (-1.3, -1.15, -0.75), (1.3, 1.35, 0.75)
    for n, col, emi in (("on", (0.95, 0.03, 0.08), 0.55), ("off", (0.20, 0.19, 0.28), 0.05), ("gold", (1.0, 0.62, 0.08), 0.6)):
        for k, fn in (("", heart), ("_L", half(-1)), ("_R", half(1))):
            path = f"{cache}/heart_{n}{k}.npz"
            if not os.path.exists(path):
                v, f = mesh_from_sdf(fn, lo, hi, 0.03, paint(col, emi)); np.savez_compressed(path, v=v, f=f)
            z = np.load(path); r.props["h_" + n + k] = r._lit_vao(z["v"], z["f"])


def whole(x, y, z, s, yaw=0, roll=0, st="on"):
    return [("h_" + st, T(x, y, z) @ Rz(roll) @ Ry(yaw) @ S(s, s, s))]


def broken(x, y, z, s, yaw=0, roll=0, st="off", open_=9, sep=0.09):
    b = T(x, y, z) @ Rz(roll) @ Ry(yaw) @ S(s, s, s)
    return [(f"h_{st}_L", b @ T(-sep, 0, 0) @ Rz(open_)), (f"h_{st}_R", b @ T(sep, 0, 0) @ Rz(-open_))]


def flat(state="on"):
    """Coeur 2D brillant 220x220 (HUD)."""
    k = 3; n = 220 * k; t = np.linspace(0, 2 * np.pi, 300)
    X = 16 * np.sin(t) ** 3; Y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    pts = [(n / 2 + x * n / 44, n / 2 - y * n / 44 - n * .02) for x, y in zip(X, Y)]
    col = {"on": (255, 40, 75), "gold": (255, 200, 50), "off": (70, 66, 96)}[state]
    img = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(img); d.polygon(pts, fill=col + (255,))
    d.line(pts + pts[:2], fill=(255, 255, 255, 255 if state != "off" else 90), width=6 * k, joint="curve")
    if state != "off": d.ellipse((n * .24, n * .2, n * .4, n * .33), fill=(255, 255, 255, 150))
    img = img.resize((220, 220), Image.LANCZOS)
    g = Image.new("RGBA", (220, 220), col + (0,)); g.putalpha(img.split()[3].filter(ImageFilter.GaussianBlur(9)))
    if state != "off": g.alpha_composite(img); return g
    return img
