"""QUIZ FACTORY - generation de maillages lisses par champs de distance signee (SDF)
puis marching cubes. Permet des formes organiques style cartoon 3D (pas de cylindres bruts)."""
import numpy as np
from skimage.measure import marching_cubes


# ---------- primitives SDF (p : tableau (...,3)) ----------
def sphere(p, c, r):
    return np.linalg.norm(p - np.asarray(c, np.float32), axis=-1) - r


def ellipsoid(p, c, r):
    r = np.asarray(r, np.float32)
    q = (p - np.asarray(c, np.float32)) / r
    k0 = np.linalg.norm(q, axis=-1)
    k1 = np.linalg.norm(q / r, axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)


def capsule(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32)
    pa = p - a; ba = b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0.0, 1.0)
    r = ra + (rb - ra) * h
    return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - r


def box(p, c, half, rad=0.0):
    q = np.abs(p - np.asarray(c, np.float32)) - (np.asarray(half, np.float32) - rad)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - rad


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def rot_x(p, deg, c=(0, 0, 0)):
    a = np.radians(deg); c = np.asarray(c, np.float32)
    q = p - c
    y = q[..., 1] * np.cos(a) - q[..., 2] * np.sin(a)
    z = q[..., 1] * np.sin(a) + q[..., 2] * np.cos(a)
    return np.stack([q[..., 0], y, z], -1) + c


def rot_z(p, deg, c=(0, 0, 0)):
    a = np.radians(deg); c = np.asarray(c, np.float32)
    q = p - c
    x = q[..., 0] * np.cos(a) - q[..., 1] * np.sin(a)
    y = q[..., 0] * np.sin(a) + q[..., 1] * np.cos(a)
    return np.stack([x, y, q[..., 2]], -1) + c


# ---------- maillage ----------
import os as _os
# finesse des maillages : 1.0 = historique ; 0.6 = maillages plus fins (couleurs et bords plus nets)
MESH_FINE = float(_os.environ.get("QF_MESH_FINE", "0.6"))
def mesh_from_sdf(fn, lo, hi, step, color_fn, smooth_normals=True):
    """fn(p)->distance ; color_fn(p, n)->(rgb Nx3, emissive N, spec N).
    Retourne un tableau de sommets interleaves (pos3 n3 col3 emi1 spec1) et indices."""
    step = step * MESH_FINE
    lo = np.asarray(lo, np.float32); hi = np.asarray(hi, np.float32)
    n = np.ceil((hi - lo) / step).astype(int) + 1
    xs = [lo[i] + np.arange(n[i]) * step for i in range(3)]
    X, Y, Z = np.meshgrid(*xs, indexing="ij")
    P = np.stack([X, Y, Z], -1).astype(np.float32)
    D = fn(P.reshape(-1, 3)).reshape(P.shape[:3])
    verts, faces, _, _ = marching_cubes(D, 0.0, spacing=(step, step, step))
    verts = verts.astype(np.float32) + lo
    # normales par gradient du SDF (plus lisse que celles du marching cubes)
    e = step * 0.5
    nrm = np.zeros_like(verts)
    for i in range(3):
        d = np.zeros(3, np.float32); d[i] = e
        nrm[:, i] = fn(verts + d) - fn(verts - d)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-8)
    col, emi, spec = color_fn(verts, nrm)
    data = np.concatenate([verts, nrm, col.astype(np.float32),
                           emi.reshape(-1, 1).astype(np.float32),
                           spec.reshape(-1, 1).astype(np.float32)], 1)
    # marching_cubes de skimage : orientation -> on inverse pour avoir des faces vers l'exterieur
    faces = faces[:, ::-1].astype(np.uint32)
    return data.astype(np.float32), faces


def solid(rgb, emi=0.0, spec=0.2):
    rgb = np.asarray(rgb, np.float32)

    def f(p, n):
        N = len(p)
        return np.tile(rgb, (N, 1)), np.full(N, emi, np.float32), np.full(N, spec, np.float32)
    return f
