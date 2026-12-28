"""Miniature du Grand Quiz n°2 avec le présentateur au pupitre (même composition que la version choisie)."""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [ROOT, ROOT + "/miniatures"]; os.chdir(ROOT)
import numpy as np
from PIL import Image, ImageEnhance as E_
from thumb_gq2 import W, H, txt, shade, WHI, YEL
from engine import host2 as HO, decors_long as DL, hearts
from engine.character import T, S
from engine.render import Renderer
from engine.timeline_desk import L_, OPENW
from engine.host2 import G, OPEN, FIST
r = Renderer(W, H, cache="cache_hq", samples=4); HO.install(r, "bordeaux"); hearts.add_props(r); LY = DL.setup(r); ims = []
HEAD = ((-.150, .60, .17), (.35, .93, -.05), (.95, -.25, -.1), "open")               # mains sur les tempes
P = dict(peur=G(OPENW, L_(OPENW), smile=-.5, brow=1.5, brow_d=0, look=(12, 9), head=-5, tilt=5, shrug=.05, still=1), tete=G(HEAD, L_(HEAD), smile=-.5, brow=1.6, look=(10, 8), head=-3, still=1))
base = json.load(open("quiz_gq2.json"))
from engine.timeline_lives_desk import LivesDeskTimeline
class Q:
    def texture(self, *a): pass
tl = LivesDeskTimeline(base, Q()); tl.real = True
for n, (pose, fond) in dict(A=("peur", "finale")).items():
    h = HO.Host([(-1, pose and P[pose]), (0, P[pose])], [], [(0, 3)], [(1.8, 2.6, .95)], 3, desk=True); c = dict(pos=(.80, 1.70, 2.10), target=(.80, 1.70, 0), fov=40); cz = 2.05
    F = dict(time=2.2, cam=c, wall_a=(0, 0, 0), wall_b=(0, 0, 0), ring1=(0, 0, 0), ring2=(0, 0, 0), host_pos=(0, 0, 0), key_dir=(-.3, -.6, -.7), beams=[], podiums=[], particles=np.zeros((0, 6), np.float32), ui=[], decor=True, exposure=1.2)
    F["rim1"], F["rim2"], F["key_col"] = DL.THEMES[fond][1:]; F["draws"] = h.draws(2.2)
    F["props"] = [("desk", T(0, .121, .47) @ S(3.6, 1, 1))] + hearts.whole(.70, 2.04, .1, .225, -8, 6) + hearts.broken(1.25, 2.04, .1, .19, -12, -4, "off", 7, .06) + hearts.broken(1.75, 2.04, .1, .19, -16, 4, "off", 7, .06)
    F["screens"] = DL.layers(LY, fond, 2.2, cz)
    im = Image.frombytes("RGB", (W, H), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM); im = shade(E_.Contrast(E_.Color(im).enhance(1.25)).enhance(1.1).convert("RGBA"), amt=.30)
    txt(im, (1330, 660), "3 VIES", 1000, 400, WHI, (255, 20, 70), 16); txt(im, (1330, 915), "30 QUESTIONS", 760, 150, YEL, (0, 0, 0), 11)
    im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(f"miniatures/gq2/pupitre_{n}.jpg", quality=94); ims.append(im.convert("RGB").resize((1280, 720)))
s = Image.new("RGB", (2560, 1440)); [s.paste(m, (1280 * (i % 2), 720 * (i // 2))) for i, m in enumerate(ims)]; s.save("controle/thumb.jpg", quality=88)
