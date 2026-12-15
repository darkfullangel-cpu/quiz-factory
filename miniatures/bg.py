"""Rend un fond propre (sans interface) d'un quiz à un instant donné. Usage : python3 miniatures/bg.py quiz_X.json t1 t2 ..."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from engine.render import Renderer
from engine.timeline import Timeline
W, H = 1080, 1920
q = sys.argv[1]; quiz = json.load(open(q, encoding="utf-8"))
r = Renderer(W, H, cache="cache_hq"); tl = Timeline(quiz, r, compact=True, voiced=True)
k = os.path.splitext(os.path.basename(q))[0].replace("quiz_", "")
for t in map(float, sys.argv[2:]):
    F = tl.frame(t); F["ui"] = []; F["count"] = 0.0; F["flash"] = 0.0; F["screen_flash"] = 0.0
    im = Image.frombytes("RGB", (W, H), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM)
    im.save(f"miniatures/bg_{k}_{t:g}.png"); print("ok", k, t)
