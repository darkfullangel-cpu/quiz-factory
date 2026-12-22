"""Miniatures 16:9 du Grand Quiz n°2 « 3 vies » : scènes 3D composées exprès (coeurs, pose, lumière).
Usage : python3 miniatures/thumb_gq2.py miniatures/gq2 [A B C D E]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import ui
from engine.meshgen import mesh_from_sdf
from engine.character import T, Rx, Ry, Rz, S
from engine.timeline import P
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
W, H = 1920, 1080
RED, YEL, WHI, CYA = (255, 45, 70), (255, 220, 50), (255, 255, 255), (120, 230, 255)


def _f(p):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    return x * x + 2.6 * z * z + y * y - 1 - y * np.cbrt(x * x + 0.11 * z * z)


def heart(p):
    e = 1e-2
    g = [(_f(p + d) - _f(p - d)) / (2 * e) for d in np.eye(3, dtype=np.float32) * e]
    return _f(p) / np.maximum(np.sqrt(sum(k * k for k in g)), 0.35)


def zig(y):
    ys = [-1.3, -0.75, -0.4, -0.05, 0.3, 0.62, 1.4]
    return np.interp(y, ys, [0.0, 0.14, -0.16, 0.18, -0.14, 0.12, 0.0])


def half(s, gap=0.02):
    return lambda p: np.maximum(heart(p), s * (zig(p[:, 1]) - p[:, 0]) + gap)


def paint(col, emi):
    def c(p, n):
        N = len(p); C = np.tile(np.array(col, np.float32), (N, 1)); inner = heart(p) < -0.02
        C[inner] = np.array(col) * 0.45
        return C, np.full(N, emi, np.float32), np.full(N, 0.9, np.float32)
    return c


def add_props(r):
    lo, hi = (-1.3, -1.15, -0.75), (1.3, 1.35, 0.75)
    for n, col, emi in (("on", (0.95, 0.03, 0.08), 0.55), ("off", (0.20, 0.19, 0.28), 0.05)):
        for k, fn in (("", heart), ("_L", half(-1)), ("_R", half(1))):
            path = f"cache_hq/heart_{n}{k}.npz"
            if not os.path.exists(path):
                v, f = mesh_from_sdf(fn, lo, hi, 0.03, paint(col, emi)); np.savez_compressed(path, v=v, f=f)
            z = np.load(path); r.props["h_" + n + k] = r._lit_vao(z["v"], z["f"])


def whole(x, y, z, s, yaw=0, roll=0, st="on"):
    return [("h_" + st, T(x, y, z) @ Rz(roll) @ Ry(yaw) @ S(s, s, s))]


def broken(x, y, z, s, yaw=0, roll=0, st="off", open_=9, sep=0.09):
    b = T(x, y, z) @ Rz(roll) @ Ry(yaw) @ S(s, s, s)
    return [(f"h_{st}_L", b @ T(-sep, 0, 0) @ Rz(open_)), (f"h_{st}_R", b @ T(sep, 0, 0) @ Rz(-open_))]


def shot(r, tl, pose, cam, props, light=None, expo=1.0, t=8.9, parts=False, screens=True):
    F = tl.frame(t); F["ui"] = []; F["pulse"] = F["flash"] = F["screen_flash"] = 0
    F["pose"] = dict(fL_x=.115, fR_x=-.115, mouth_open=0, eye_x=0, eye_y=0) | pose
    F["cam"] = cam; F["props"] = props; F["exposure"] = expo; F["host_pos"] = (0, 0, 0); F["key_col"] = (1.1, 1.03, 1.12)
    if not parts: F["particles"] = np.zeros((0, 6), np.float32)
    if not screens: F["screens"] = []
    if light:
        c = np.array(light)
        F["wall_a"] = tuple(c); F["wall_b"] = tuple(c * .6); F["ring1"] = F["ring2"] = tuple(c)
        F["rim1"] = tuple(c * 1.9); F["rim2"] = tuple(c * 1.6)
        for b in F["beams"]: b["col"] = tuple(c * .9)
    im = Image.frombytes("RGB", (W, H), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM)
    from PIL import ImageEnhance as E_
    return E_.Contrast(E_.Color(im).enhance(1.3)).enhance(1.12).convert("RGBA")


def cam(x, y, z, tx=None, ty=None, fov=38):
    return dict(pos=(x, y, z), target=(x if tx is None else tx, y if ty is None else ty, 0), fov=fov)


def A(s): return ImageFont.truetype(ANTON, s)


def fit(text, maxw, start):
    d = ImageDraw.Draw(Image.new("L", (4, 4))); s = start
    while d.textlength(text, font=A(s)) > maxw: s -= 4
    return A(s)


def txt(img, xy, text, maxw, start, fill=WHI, glow=(0, 0, 0), stroke=14, rot=0):
    f = fit(text, maxw, start); lay = Image.new("RGBA", img.size)
    ImageDraw.Draw(lay).text(xy, text, font=f, fill=glow + (255,), anchor="mm", stroke_width=stroke + 14)
    lay = lay.filter(ImageFilter.GaussianBlur(20))
    d = ImageDraw.Draw(lay)
    d.text((xy[0] + 7, xy[1] + 9), text, font=f, fill=(10, 4, 25), anchor="mm", stroke_width=stroke, stroke_fill=(10, 4, 25))
    d.text(xy, text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(16, 6, 40))
    if rot: lay = lay.rotate(rot, center=xy, resample=Image.BICUBIC)
    img.alpha_composite(lay)


def shade(img, side="right", start=.42, amt=.6):
    x = np.linspace(0, 1, W)[None, :]
    if side == "left": x = 1 - x
    a = np.clip((x - start) / .3, 0, 1) * amt
    y = np.linspace(-1, 1, H)[:, None]; a = 1 - (1 - a) * (1 - .35 * np.clip(np.abs(y) - .5, 0, 1))
    arr = np.asarray(img.convert("RGB")).astype(np.float32) * (1 - a[:, :, None])
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


SCARED = dict(smile=-0.9, mouth_open=.75, brow_L=1.6, brow_R=1.6, brow_ang=-14)


def opt_A(r, tl):  # 3 vies : un coeur vivant, deux brisés
    pose = P(R_fwd=70, R_side=62, R_elbow=20, R_wz=20, R_hand="open", head_y=16, head_x=-6, spine_y=8, **SCARED)
    pose["eye_x"] = 12; pose["eye_y"] = 4
    pr = whole(.70, 2.02, .1, .235, -8, 6) + broken(1.27, 2.02, .1, .2, -12, -4, "off", 7, .06) + broken(1.80, 2.02, .1, .2, -16, 4, "off", 7, .06)
    im = shade(shot(r, tl, pose, cam(.80, 1.58, 2.25, fov=40), pr, expo=1.25), amt=.35)
    txt(im, (1330, 660), "3 VIES", 1000, 400, WHI, (255, 20, 70), 16)
    txt(im, (1330, 910), "30 QUESTIONS", 760, 150, YEL, (0, 0, 0), 11)
    return im


def opt_B(r, tl):  # le mur du 30
    pose = P(R_fwd=30, R_side=20, R_elbow=20, L_hand="point", L_fwd=12, L_side=100, L_elbow=6, L_wx=0, L_twist=0,
             head_y=10, head_x=-2, smile=.9, mouth_open=.5, brow_L=1.3, brow_R=-.2, brow_ang=6)
    im = shade(shot(r, tl, pose, cam(.80, 1.56, 2.25, fov=40), broken(-.36, 2.12, -.25, .15, 14, 10, "on", 7, .05), light=(1.0, .12, .16), expo=1.25), amt=.45)
    txt(im, (1400, 450), "30", 900, 680, RED, (255, 0, 40), 20)
    txt(im, (1360, 900), "TU TOMBES AVANT ?", 1000, 190, WHI, (0, 0, 0), 12)
    return im


def opt_C(r, tl):  # derniere vie : coeur geant fissure au premier plan
    pose = P(R_fwd=78, R_side=30, R_elbow=62, R_hand="open", head_y=12, head_x=8, spine_x=4, **SCARED)
    pose["eye_x"] = 14; pose["eye_y"] = -6
    im = shot(r, tl, pose, cam(.66, 1.56, 2.25, fov=40), broken(.86, 1.74, .4, .37, -10, 6, "on", 4, .035), light=(1.0, .1, .2), expo=1.2, screens=False)
    im = shade(im, start=.9, amt=.3)
    txt(im, (1260, 900), "DERNIÈRE VIE", 1080, 270, WHI, (255, 0, 50), 15)
    return im


def opt_D(r, tl):  # defi direct au spectateur
    pose = P(yaw=12, R_fwd=92, R_side=14, R_elbow=8, R_wx=-6, R_hand="point", spine_x=8, head_x=4, head_z=-6,
             smile=1.0, mouth_open=.35, brow_L=1.2, brow_R=-.5, brow_ang=12)
    pr = whole(.75, 2.1, -.1, .17, -10, 10) + whole(1.27, 2.14, -.1, .17, -10, 0) + broken(1.79, 2.1, -.1, .17, -14, -8, "on", 8, .06)
    im = shade(shot(r, tl, pose, cam(.80, 1.6, 2.2, fov=40), pr, expo=1.25, parts=True), amt=.4)
    txt(im, (1310, 500), "TU VAS", 900, 270, WHI, (180, 40, 255), 15, 3)
    txt(im, (1340, 820), "PERDRE", 1000, 380, YEL, (255, 60, 0), 17, 3)
    return im


def opt_E(r, tl):  # survivant : bras en l'air, pluie de coeurs brises
    pose = P(R_fwd=25, R_side=150, R_elbow=15, R_hand="fist", L_fwd=25, L_side=140, L_elbow=25, L_twist=0, L_hand="fist",
             head_x=-8, smile=1.0, mouth_open=.7, brow_L=1.2, brow_R=1.2, spine_x=-5)
    pr = []
    for x, y, z, s, k in ((-1.55, 2.4, -.6, .24, 20), (-1.25, 1.5, -.1, .2, -25), (1.55, 2.4, -.6, .24, -18), (1.25, 1.5, -.1, .2, 22), (.9, 1.75, -1.4, .15, 30), (-.95, 1.8, -1.4, .15, -30)):
        pr += broken(x, y, z, s, 0, k)
    pr += whole(0, 2.36, .05, .19)
    im = shot(r, tl, pose, cam(0, 1.66, 2.75, fov=40), pr, light=(.15, .75, 1.0), expo=1.25, parts=True, screens=False)
    txt(im, (960, 880), "SURVIVRAS-TU ?", 1500, 300, WHI, (0, 120, 255), 16)
    return im


if __name__ == "__main__":
    out = sys.argv[1]; which = sys.argv[2:] or list("ABCDE"); os.makedirs(out, exist_ok=True)
    from engine.render import Renderer
    from engine.timeline_long import LongTimeline
    r = Renderer(W, H, cache="cache_hq", samples=4); add_props(r)
    tl = LongTimeline(json.load(open("quiz_gq1.json", encoding="utf-8")), r)
    for k in which:
        globals()["opt_" + k](r, tl).convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"{out}/{k}.jpg", quality=93); print(k, flush=True)
    ims = [Image.open(f"{out}/{k}.jpg") for k in "ABCDE" if os.path.exists(f"{out}/{k}.jpg")]
    sh = Image.new("RGB", (1300, 370 * ((len(ims) + 1) // 2)))
    for i, m in enumerate(ims): sh.paste(m.resize((640, 360)), ((i % 2) * 650, (i // 2) * 370))
    sh.save(f"{out}/planche.jpg", quality=90)
