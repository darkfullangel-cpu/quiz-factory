"""Miniature YouTube 16:9 (1280x720) pour le Grand Quiz, dans l'esprit du modèle D « Affiche ».
Fond : une image du plateau rendue par le moteur, sans interface, presentateur a gauche.
Usage : python3 miniatures/thumb_long.py quiz_gq1.json <instant_s> "<THÈME>" <sortie.jpg>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine import ui
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
W, H = 1920, 1080


def background(quiz_path, t):
    from engine.render import Renderer
    from engine.timeline_long import LongTimeline
    r = Renderer(W, H, cache="cache_hq", samples=4)
    tl = LongTimeline(json.load(open(quiz_path, encoding="utf-8")), r)
    F = tl.frame(t); F["ui"] = []
    return Image.frombytes("RGB", (W, H), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM)


def compose(bg, theme):
    img = bg.convert("RGBA")
    # assombrit la moitie droite (degrade) pour le texte
    x = np.linspace(0, 1, W)[None, :]
    a = np.clip((x - 0.38) / 0.25, 0, 1) * 0.82
    arr = np.asarray(bg.convert("RGB")).astype(np.float32) * (1 - a[:, :, None])
    img = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    cx = 1350
    d.text((cx, 250), "LE GRAND QUIZ", font=ImageFont.truetype(ANTON, 130), fill=(255, 220, 60), anchor="mm")
    s = 260
    while s > 80 and d.textlength(theme, font=ImageFont.truetype(ANTON, s)) > 1000:
        s -= 6
    f = ImageFont.truetype(ANTON, s)
    g = ui.glow_layer(img.size, lambda dd: dd.text((cx, 500), theme, font=f, fill=(255, 60, 200, 255), anchor="mm", stroke_width=12), 22)
    img.alpha_composite(g)
    d.text((cx, 500), theme, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(20, 8, 50))
    sub, fs = "30 QUESTIONS • TU FAIS COMBIEN ?", 60
    while fs > 30 and d.textlength(sub, font=ui.font(fs, 900)) > 2 * (W - cx - 50):
        fs -= 2
    d.text((cx, 740), sub, font=ui.font(fs, 900), fill=(120, 230, 255), anchor="mm")
    d.text((cx, 840), "QUIZ FACTORY", font=ui.font(44, 800), fill=(255, 255, 255, 210), anchor="mm")
    return img.convert("RGB").resize((1280, 720), Image.LANCZOS)


if __name__ == "__main__":
    q, t, theme, out = sys.argv[1], float(sys.argv[2]), sys.argv[3].upper(), sys.argv[4]
    compose(background(q, t), theme).save(out, quality=92)
    print(out)
