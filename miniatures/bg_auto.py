"""Fond de miniature : moment de célébration de la fin (durée - 7,9 s). Usage : python3 miniatures/bg_auto.py <clé>..."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from engine.render import Renderer
from engine.timeline import Timeline
W, H = 1080, 1920
r = Renderer(W, H, cache="cache_hq")
for k in sys.argv[1:]:
    tl = Timeline(json.load(open(f"quiz_{k}.json", encoding="utf-8")), r, compact=True, voiced=True)
    F = tl.frame(tl.duration - 7.9); F["ui"] = []; F["count"] = 0.0; F["flash"] = 0.0; F["screen_flash"] = 0.0
    Image.frombytes("RGB", (W, H), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM).save(f"miniatures/bg_{k}.png"); print("ok", k)
