"""QUIZ FACTORY - présentateur v2 : mêmes traits, gestes plus humains.
- bras pilotés par la position des mains (cinématique inverse) : jamais à travers le corps ;
- ressorts par articulation (buste, puis épaule, puis main) : départs et arrêts décalés, léger rebond ;
- regard vivant (caméra, question, réflexion), paupières, respiration, poids qui passe d'une jambe à l'autre ;
- tenue sans néon."""
from bisect import bisect_right
import math, os
import numpy as np
from .meshgen import sphere, ellipsoid, capsule, box, smin, smax, mesh_from_sdf, solid
from . import character as C
from .character import T, Rx, Ry, Rz, S, SKIN, UPPER_ARM, FOREARM, SH_X, SH_Y, HIP_Y, NECK_Y, FLOOR_Y, ANKLE_H, HIP_JX, _leg_ik, _bone

SOLE = np.array([0.80, 0.80, 0.82], np.float32); TEE = np.array([0.80, 0.79, 0.77], np.float32)
OUTFITS = {
    "violet": dict(kind="blazer", main=(0.20, 0.12, 0.36), pants=(0.075, 0.07, 0.11), shoe=(0.72, 0.71, 0.70)),
    "bordeaux": dict(kind="blazer", main=(0.40, 0.055, 0.10), pants=(0.07, 0.07, 0.085), shoe=(0.10, 0.09, 0.09)),
    "sweat": dict(kind="sweat", main=(0.92, 0.42, 0.08), pants=(0.13, 0.15, 0.22), shoe=(0.75, 0.74, 0.73)),
}


def torso_sdf(kind):
    def f(p):
        d = ellipsoid(p, (0, -0.10, 0.0), (0.203, 0.27, 0.142))
        d = smin(d, ellipsoid(p, (0, 0.17, 0.002), (0.166, 0.19, 0.118)), 0.07)
        d = smin(d, ellipsoid(p, (0, 0.36, 0.0), (0.198, 0.165, 0.130)), 0.07)
        d = smin(d, capsule(p, (-0.175, 0.452, -0.008), (0.175, 0.452, -0.008), 0.067), 0.06)
        d = smax(d, -(p[:, 1] + 0.125), 0.015)                          # bas de veste net
        if kind == "blazer":
            w = 0.075 * np.clip((p[:, 1] - 0.14) / 0.34, 0, 1)            # creux de l'encolure en V
            d = d + 0.007 * np.clip((w - np.abs(p[:, 0])) / 0.012 + .5, 0, 1) * np.clip(p[:, 2] / .02, 0, 1)
        else:
            d = smin(d, ellipsoid(p, (0, 0.485, -0.045), (0.105, 0.045, 0.085)), 0.03)   # capuche rabattue
        d = smin(d, capsule(p, (0, 0.47, -0.005), (0, 0.60, -0.005), 0.056), 0.02)
        return d
    return f


def torso_color(o):
    main = np.array(o["main"], np.float32)
    def c(p, n):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; N = len(p); col = np.tile(main, (N, 1)); spec = np.full(N, 0.12, np.float32)
        front = z > 0.02; neck = np.sqrt(x * x + (z + 0.005) ** 2)
        if o["kind"] == "blazer":
            w = 0.078 * np.clip((y - 0.14) / 0.34, 0, 1); e = lambda v: np.clip(v / 0.005 + .5, 0, 1)     # bords fondus (pas d'escalier)
            mix = lambda a, c: a[:, None] * np.asarray(c, np.float32) + (1 - a[:, None]) * col
            fr = e(z - .02) * e(y - .14) * e(.50 - y); ax = np.abs(x); lw = .034 * np.clip((y - .14) / .1, 0, 1)
            col = mix(fr * e(w + lw - ax), main * .72); col = mix(fr * e(w - ax), TEE)
            col = mix(front * (y <= .14) * np.clip(1 - np.abs(x) / .005, 0, 1), main * .45)
            for by in (0.10, 0.02): col = mix(front * np.clip((.0095 - np.hypot(x - .018, y - by)) / .004, 0, 1), main * .3)
            col = mix(front * e(.04 - np.abs(ax - .105)) * np.clip(1 - np.abs(y + .01) / .006, 0, 1), main * .5)
            col = mix(e(y - .488) * e(.522 - y) * e(.090 - neck), TEE)
        else:
            col[y < -0.095] = main * 0.8; pk = front & (np.abs(np.abs(x) - (0.115 - 0.25 * np.clip(y - 0.0, 0, .12))) < 0.0035) & (y > -0.02) & (y < 0.10); col[pk] = main * 0.6
            for s in (-1, 1): col[front & (np.abs(x - s * 0.035) < 0.0045) & (y > 0.33) & (y < 0.475)] = TEE
            col[(y > 0.49) & (y < 0.528) & (neck < 0.09)] = main * 0.8
        sk = np.clip((y - .522) / .004 + .5, 0, 1) * np.clip((.090 - neck) / .005 + .5, 0, 1); col = sk[:, None] * SKIN + (1 - sk[:, None]) * col; col[y < -0.119] = main * 0.4
        return col, np.zeros(N, np.float32), spec
    return c


def parts_for(name):
    o = OUTFITS[name]; m = np.array(o["main"], np.float32); pa = np.array(o["pants"], np.float32); k = o["kind"]
    def fore(p, n):
        N = len(p); col = np.tile(m, (N, 1)); y = p[:, 1]; col[y < -FOREARM + 0.02] = TEE if k == "blazer" else m * .8
        return col, np.zeros(N, np.float32), np.full(N, 0.12, np.float32)
    def hand_c(p, n):
        N = len(p); return np.tile(SKIN, (N, 1)), np.zeros(N, np.float32), np.full(N, 0.12, np.float32)
    def shoe_c(p, n):
        y = p[:, 1]; N = len(p); col = np.tile(np.array(o["shoe"], np.float32), (N, 1)); col[y > 0.0] = pa; col[y < -0.068] = SOLE
        col[(y > -0.03) & (y < 0.0) & (p[:, 2] > 0.09) & (np.sin(p[:, 2] * 420) > 0.2)] = SOLE * .9
        return col, np.zeros(N, np.float32), np.full(N, 0.3, np.float32)
    def mic_c(p, n):
        z = p[:, 2]; N = len(p); col = np.tile(np.array([0.05, 0.05, 0.06], np.float32), (N, 1)); col[z > 0.083] = (0.42, 0.42, 0.45); return col, np.zeros(N, np.float32), np.full(N, 0.5, np.float32)
    arm = lambda p: capsule(p, (0, 0, 0), (0, -UPPER_ARM, 0), 0.063, 0.059)
    def farm(p):
        d = capsule(p, (0, 0, 0), (0, -FOREARM + 0.015, 0), 0.060, 0.049); return smin(d, capsule(p, (0, -FOREARM, 0), (0, -FOREARM - 0.02, 0), 0.034), 0.006)
    hips = lambda p: smin(ellipsoid(p, (0, -0.07, 0), (0.150, 0.085, 0.108)), ellipsoid(p, (0, -0.11, 0.0), (0.135, 0.07, 0.1)), 0.03)
    thigh = lambda p: capsule(p, (0, 0.03, 0), (0, -C.THIGH, 0.0), 0.088, 0.080)
    shin = lambda p: smin(sphere(p, (0, 0, 0), 0.080), capsule(p, (0, 0, 0), (0, -C.SHIN + 0.0, 0), 0.077, 0.071), 0.02)
    lid = lambda p: np.maximum(np.linalg.norm(p, axis=1) - 0.0462, -p[:, 1])
    P = {"torso": (torso_sdf(k), (-0.3, -0.2, -0.2), (0.3, 0.72, 0.2), 0.0042, torso_color(o)), "hips": (hips, (-.2, -.22, -.16), (.2, .06, .16), .008, solid(pa, 0, .1)),
         "thigh": (thigh, (-.13, -.58, -.13), (.13, .16, .13), .0075, solid(pa, 0, .1)), "shin": (shin, (-.11, -.5, -.11), (.11, .11, .11), .007, solid(pa, 0, .1)),
         "shoe": (C.shoe_sdf, (-.09, -.11, -.11), (.09, .09, .2), .005, shoe_c), "upper_arm": (arm, (-.09, -.37, -.09), (.09, .09, .09), .006, solid(m, 0, .12)),
         "forearm": (farm, (-.08, -.31, -.08), (.08, .08, .08), .005, fore), "lid": (lid, (-.052, -.004, -.052), (.052, .052, .052), .0022, solid(SKIN * .93, 0, .1)), "mic": (C.mic_sdf, (-.04, -.04, -.12), (.04, .04, .16), .003, mic_c)}
    for kd in ("open", "point", "fist"):
        for s, nm in ((1, "R"), (-1, "L")): P[f"hand_{kd}_{nm}"] = (C.hand_sdf_factory(kd, s), (-.07, -.2, -.07), (.07, .05, .11), .0035, hand_c)
    return P


def desk_mesh():
    def f(p):
        d = box(p, (0, 0.47, 0), (0.98, 0.47, 0.17), 0.05); d = smin(d, box(p, (0, 0.975, 0.0), (1.06, 0.028, 0.23), 0.02), 0.015); return d
    def c(p, n):
        N = len(p); col = np.tile(np.array([0.075, 0.05, 0.13], np.float32), (N, 1)); emi = np.zeros(N, np.float32); y = p[:, 1]
        col[y > 0.94] = (0.16, 0.12, 0.25); s = (y > 0.955) & (y < 0.985) & (p[:, 2] > 0.2); col[s] = (1.0, 0.62, 0.2); emi[s] = 1.2
        return col, emi, np.full(N, 0.35, np.float32)
    return mesh_from_sdf(f, (-1.12, -.02, -.28), (1.12, 1.03, .28), .014, c)


def install(r, name, cache="cache_hq"):
    """Remplace les pièces du présentateur dans le moteur de rendu."""
    d = f"{cache}/host2_{name}"; os.makedirs(d, exist_ok=True)
    for k, (fn, lo, hi, st, cf) in parts_for(name).items():
        f = f"{d}/{k}.npz"
        if not os.path.exists(f): v, i = mesh_from_sdf(fn, lo, hi, st, cf); np.savez_compressed(f, v=v, f=i)
        z = np.load(f); r.parts[k] = r._lit_vao(z["v"], z["f"])
    f = f"{cache}/desk2.npz"
    if not os.path.exists(f): v, i = desk_mesh(); np.savez_compressed(f, v=v, f=i)
    z = np.load(f); r.props["desk"] = r._lit_vao(z["v"], z["f"])


# ------------------------------------------------------------------ gestes : (main, doigts, paume) par rapport au bassin
def G(R=None, L=None, **k): return dict(R=R, L=L, **k)
REST = lambda s: ((s * .262, -.02, .075), (0, -1, .16), (-s, 0, .15), "open")
MIC = ((.085, .405, .205), (-.95, .12, .25), (.1, .15, -1), "mic")
def mir(h): return tuple((-v[0], v[1], v[2]) if isinstance(v, tuple) else v for v in h)
OPEN = ((-.245, .215, .30), (-.30, .12, .92), (.15, .97, -.1), "open")
OPEN_L = ((.18, .15, .30), (-.05, .02, 1), (-.45, .85, 0), "open")
SHOW = ((-.30, .37, .27), (-.45, .72, .50), (.25, .25, .95), "open")
CAM = ((-.17, .33, .37), (.10, .05, 1), (.85, -.5, 0), "point")
UP = ((-.215, .47, .25), (-.03, 1, .12), (.25, -.1, 1), "point")
CHIN = ((-.075, .455, .215), (.30, .90, -.22), (.25, -.15, -.95), "fist")
PROP = ((-.03, .215, .215), (-.98, .1, .1), (0, .25, -.95), "fist")
FIST = ((-.225, .36, .27), (.12, .95, .25), (.75, 0, -.65), "fist")
CLASP = ((-.06, .15, .265), (.80, -.12, .5), (.35, .45, -.8), "open")
DK_R = ((-.20, .125, .40), (.25, -.10, .95), (0, -1, -.1), "open")
DK_F = ((-.13, .13, .40), (.75, -.05, .6), (0, -1, 0), "open")


def unit(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)


class Host:
    """events : liste (instant, pose) ; pose = G(R, L, smile, brow, lean, turn, head, look...)."""
    KEYS = dict(spine_x=(6, .85), spine_y=(5, .85), spine_z=(4, .9), pelvis=(2.6, .95), crouch=(9, .6), head_x=(9, .75), head_y=(8, .8), head_z=(6, .8), shrug=(9, .8), smile=(9, .95), brow=(15, .8), brow_d=(12, .9), gx=(38, 1), gy=(38, 1), lid=(26, 1), open=(34, .95))

    def __init__(self, events, words, speak, syl, dur, desk=False, fps=60, seed=3):
        self.fps = fps; rng = np.random.default_rng(seed); n = int((dur + 1) * fps) + 2; sub = 4; dt = 1 / (fps * sub)
        ks = list(self.KEYS); st = {k: [0., 0.] for k in ks}; vec = {}; self.rows = []; events = sorted(events, key=lambda e: e[0]); tm = [e[0] for e in events]; NB = (30, 60) if dur < 100 else (int(dur / 2) + 30, int(dur / 1.8) + 60)
        words = sorted(words); wt = [a for a, _ in words]; syl = sorted(syl); st_ = [a for a, _, _ in syl]; speak = sorted(speak); sk = [a for a, _ in speak]
        shift = np.cumsum(np.r_[0, rng.uniform(2.2, 3.6, NB[0])]); blink = np.cumsum(np.r_[.9, rng.uniform(1.8, 4.2, NB[1])]); glance = [e[0] for e in events if "look" in e[1]]; bl = sorted(list(blink) + glance)
        for h in "RL":
            p, f, q, _ = self.hand(events[0][1], h)
            vec[h] = [np.array(p, float), np.zeros(3), unit(f), np.zeros(3), unit(q), np.zeros(3)]
        for i in range(n * sub):
            t = i * dt; ev = lambda d: events[max(0, bisect_right(tm, t - d) - 1)][1]; e = ev(0); eh = ev(.07)
            w = -1 if int(np.searchsorted(shift, t)) % 2 else 1; br = math.sin(t * 2 * math.pi / 3.9); js = bisect_right(sk, t); sp = any(a <= t <= b for a, b in speak[max(0, js - 4):js])
            beat = max([math.sin(min(max((t - a + .10) / .30, 0), 1) * math.pi) * am for a, am in words[bisect_right(wt, t - .2):bisect_right(wt, t + .1)] if -.1 < t - a < .2] or [0.])
            lk = e.get("look", (0, 0)); dr = .5 * math.sin(t * .7) + .5 * math.sin(t * 1.13 + 2)
            tg = dict(spine_x=e.get("lean", 0) + .5 * br + 1.2 * beat, spine_y=e.get("turn", 0) + 1.5 * dr, spine_z=(0 if desk else -1.6 * w) + e.get("tilt", 0) * .3, pelvis=0 if desk else .034 * w, crouch=.022 + e.get("crouch", 0) + .006 * beat,
                      head_x=e.get("head", 0) + 3.4 * beat + .8 * dr - .45 * lk[1], head_y=.5 * lk[0] - .3 * e.get("turn", 0) + 2.2 * math.sin(t * .9 + 1), head_z=e.get("tilt", 0) + 1.4 * math.sin(t * .63), shrug=.006 * br + e.get("shrug", 0),
                      smile=e.get("smile", .45), brow=e.get("brow", .15) + .45 * beat, brow_d=e.get("brow_d", 0), gx=lk[0], gy=lk[1], lid=0, open=0)
            for b in bl[bisect_right(bl, t - .12):bisect_right(bl, t)]:
                if 0 <= t - b < .11: tg["lid"] = 1
            js = bisect_right(st_, t + .03)
            for a, b, am in syl[max(0, js - 12):js]:
                if a - .03 <= t <= b + .03: tg["open"] = max(tg["open"], am * math.sin(min(max((t - a + .03) / (b - a + .06), 0), 1) * math.pi) ** .7)
            for k in ks:
                x, v = st[k]; om, z = self.KEYS[k]; v += dt * (om * om * (tg[k] - x) - 2 * z * om * v); st[k] = [x + dt * v, v]
            for h in "RL":
                e2 = e if h == "R" else eh; p, f, q, kd = self.hand(e2, h); s = -1 if h == "R" else 1; p = np.array(p, float); free = kd != "mic" and p[1] > .08 and not e2.get("still")
                if sp and free: p += beat * np.array([s * .012, -.045, .03])
                if free: p += np.array([.006 * math.sin(t * 1.3 + s), .007 * math.sin(t * 1.7 + 2 * s), .005 * math.sin(t * 1.1)])
                V = vec[h]
                for j, (tv, om, z) in enumerate(((p, 9.5, .74), (unit(f), 8., .70), (unit(q), 8., .78))):
                    V[2 * j + 1] = V[2 * j + 1] + dt * (om * om * (tv - V[2 * j]) - 2 * z * om * V[2 * j + 1]); V[2 * j] = V[2 * j] + dt * V[2 * j + 1]
            if i % sub == 0:
                r = {k: st[k][0] for k in ks}
                for h in "RL": r[h] = [vec[h][0].copy(), vec[h][2].copy(), vec[h][4].copy(), self.hand(ev(.10), h)[3]]
                self.rows.append(r)
        self.desk = desk

    @staticmethod
    def hand(e, h):
        x = e.get(h)
        return x if x else REST(-1 if h == "R" else 1)

    def draws(self, t):
        x = t * self.fps; i = min(int(x), len(self.rows) - 2); u = min(x - i, 1); A, B = self.rows[i], self.rows[i + 1]; g = lambda k: A[k] * (1 - u) + B[k] * u
        out = []; root = T(g("pelvis"), FLOOR_Y - g("crouch"), 0) @ Rz(0); fwd = np.array([0, 0, 1.])
        for s in (1, -1):
            H = np.array([g("pelvis") + s * HIP_JX * .96, FLOOR_Y - g("crouch") + HIP_Y - .05 + s * g("pelvis") * .35, 0]); an = np.array([s * .125, FLOOR_Y + ANKLE_H, .035 if s < 0 else -.01]); kf = unit((s * .22, 0, 1))
            K, a = _leg_ik(H, an, kf); out += [("thigh", _bone(H, K, kf), 0.), ("shin", _bone(K, a, kf), 0.), ("shoe", T(*a) @ Ry(s * 14), 0.)]
        hb = root @ T(0, HIP_Y, 0); out.append(("hips", hb @ Rz(math.degrees(g("pelvis")) * .5), 0.)); hips = hb @ Rz(g("spine_z")) @ Ry(g("spine_y")) @ Rx(g("spine_x")); out.append(("torso", hips, 0.))
        head = hips @ T(0, NECK_Y + g("shrug") * .4, 0) @ Ry(g("head_y")) @ Rz(g("head_z")) @ Rx(g("head_x") - g("spine_x") * .6); out += [("head", head, 0.), ("hair", head, 0.)]
        cl = lambda v, m: max(-m, min(m, v)); ex = cl(g("gx") - g("head_y") - g("spine_y"), 24); ey = cl(g("gy") + g("head_x") + g("spine_x") * .4, 20); br, bd = g("brow"), g("brow_d")
        for s in (-1, 1):
            c = head @ T(s * .056, .172, .102); out.append(("eye", c @ Ry(ex) @ Rx(-ey), 0.))
            out.append(("lid", c @ Ry(ex * .3) @ Rx(-(43 + 9 * br) + ey * -.45 + g("lid") * 96 + 5 * max(0, g("smile") - .6)), 0.))
            out.append(("brow", head @ T(s * .061, .233 + .015 * (br + s * bd * .55), .133) @ Rx(-12) @ Rz(s * (3 - 5 * max(0, br - .5) + 2 * abs(bd))), 0.))
        op, sm = max(0, g("open")), g("smile"); mw, mh = 1 + .25 * sm - .28 * op, .42 + 1.75 * op; out.append(("mouth", head @ T(0, .074 - .006 * op, .127) @ S(mw, mh, 1), sm * 15 + 1.))
        if op > .12: out.append(("teeth", head @ T(0, .074 - .006 * op + .0088 * mh, .134) @ S(mw * .95, 1, 1), sm * 15 + 1.))
        for h, s in (("R", -1), ("L", 1)):
            p, f, q = [A[h][j] * (1 - u) + B[h][j] * u for j in range(3)]; kd = B[h][3]; sh = (hips @ np.array([s * .193, .452 + g("shrug"), 0, 1.]))[:3]
            base = hb if self.desk and p[1] < .16 else hips; w = (base @ np.r_[p, 1.])[:3]; R3 = hips[:3, :3]
            d = w - sh; L = np.linalg.norm(d); mx = UPPER_ARM + FOREARM - .008; d /= L
            if L > mx: w = sh + d * mx; L = mx
            L = max(L, .12); ca = (UPPER_ARM ** 2 + L * L - FOREARM ** 2) / (2 * UPPER_ARM * L); al = math.acos(max(-1, min(1, ca))); pole = R3 @ np.array([s * .55, -1., -.45]); pn = unit(pole - d * (pole @ d)); el = sh + UPPER_ARM * (d * math.cos(al) + pn * math.sin(al))
            out += [("upper_arm", _bone(sh, el, fwd), 0.), ("forearm", _bone(el, w, pn * -1 + 1e-3), 0.)]
            fa = unit(w - el); fd = unit(R3 @ f); ang = math.acos(max(-1, min(1, float(fa @ fd)))); lim = math.radians(62)
            if ang > lim: fd = unit(math.sin(ang - lim) / math.sin(ang) * fa + math.sin(lim) / math.sin(ang) * fd)
            pal = R3 @ q; pal = unit(pal - fd * (pal @ fd)); X = pal * -s; Y = -fd; m = np.eye(4, dtype=np.float32); m[:3, 0] = X; m[:3, 1] = Y; m[:3, 2] = np.cross(X, Y); m[:3, 3] = w + fd * .012
            out.append((f"hand_{'fist' if kd == 'mic' else kd}_{h}", m, 0.))
            if kd == "mic": out.append(("mic", m @ T(s * -.018, -.105, 0.) @ Rx(-12), 0.))
        return out
