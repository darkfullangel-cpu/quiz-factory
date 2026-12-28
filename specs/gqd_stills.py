"""Planche de contrôle du Grand Quiz au pupitre : python specs/gqd_stills.py t1 t2 …"""
import json, sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import time
from PIL import Image
from engine.render import Renderer
from engine.timeline_lives_desk import LivesDeskTimeline
t0 = time.time(); r = Renderer(1920, 1080, cache="cache_hq", samples=4); tl = LivesDeskTimeline(json.load(open("quiz_gq2.json")), r); print("prêt", round(time.time() - t0), "s ; durée", tl.duration)
ts = [float(x) for x in sys.argv[1:]] or [2, tl.t_lock + 1, tl.rules[0] + 2] + [s[0] + 1.6 for s in tl.segs[:3]] + [tl.blocks[j][x] + d for j, x, d in ((0, "C", 1), (8, "C", 3), (17, "R", .6), (23, "C", 2), (31, "C", 4))] + [tl.duration - 3]; ims = []
for t in ts: t1 = time.time(); ims.append(Image.frombytes("RGB", (1920, 1080), r.render(tl.frame(t))).transpose(Image.FLIP_TOP_BOTTOM).resize((960, 540))); print(round(t, 1), round(time.time() - t1, 2), end=" | ")
c = 3; s = Image.new("RGB", (960 * c, 540 * ((len(ims) + c - 1) // c)))
for i, im in enumerate(ims): s.paste(im, (960 * (i % c), 540 * (i // c)))
s.save("controle/gqd.jpg", quality=88)
