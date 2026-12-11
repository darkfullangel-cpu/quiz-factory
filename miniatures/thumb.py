"""QUIZ FACTORY — miniatures 1080x1920 (même modèle à chaque vidéo, seul le thème change).
Usage : python3 miniatures/thumb.py <style A|B|C|D> <fond.png> "<THÈME>" <sortie.jpg>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from engine import ui
W, H = 1080, 1920
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"

def fit(text, w, start, weight=900, minsize=60):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); s = start
    while s > minsize and d.textlength(text, font=ui.font(s, weight)) > w: s -= 4
    return ui.font(s, weight)

def darken(bg, top=0.0, bottom=0.0, mid=0.0):
    a = np.zeros((H, 1), np.float32); y = np.linspace(0, 1, H)[:, None]
    a = np.maximum(np.maximum(top * np.clip(1 - y / 0.35, 0, 1), bottom * np.clip((y - 0.55) / 0.45, 0, 1)), mid)
    arr = np.asarray(bg.convert("RGB")).astype(np.float32) * (1 - a[:, :, None] if a.ndim == 2 else 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")

def pill(img, text, cx, cy, fill=(255, 40, 140), fg=(255, 255, 255), size=54, padx=44, pady=22):
    f = ui.font(size, 900); d = ImageDraw.Draw(img); tw = d.textlength(text, font=f)
    box = (cx - tw / 2 - padx, cy - size / 2 - pady, cx + tw / 2 + padx, cy + size / 2 + pady)
    g = ui.glow_layer(img.size, lambda dd: dd.rounded_rectangle(box, 60, fill=fill + (200,)), 16); img.alpha_composite(g)
    d.rounded_rectangle(box, 60, fill=fill + (255,)); d.text((cx, cy), text, font=f, fill=fg, anchor="mm")

def paste_c(img, el, cx, cy): img.alpha_composite(el, (int(cx - el.width / 2), int(cy - el.height / 2)))

def style_A(bg, theme):  # Néon : logo en haut, thème géant au centre bas, bandeau 5 questions
    img = darken(bg, top=0.45, bottom=0.75)
    lg = ui.logo(); lg = lg.resize((int(lg.width * 0.62), int(lg.height * 0.62)), Image.LANCZOS); paste_c(img, lg, W / 2, 230)
    ui.text_center(img, "QUIZ", ui.font(90, 900), W / 2, 1270, fill=(255, 225, 60), glow=(255, 120, 30), stroke=4)
    ui.text_center(img, theme, fit(theme, 960, 200), W / 2, 1420, fill=(255, 255, 255), glow=(255, 60, 200), stroke=6)
    pill(img, "5 QUESTIONS · 3 SECONDES", W / 2, 1590)
    return img

def style_B(bg, theme):  # Défi : bandeau incliné avec le thème + badge « 5/5 ? »
    img = darken(bg, bottom=0.55, mid=0.12)
    band = Image.new("RGBA", (1500, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    bd.rectangle((0, 20, 1500, 280), fill=(255, 210, 40, 255)); bd.rectangle((0, 0, 1500, 20), fill=(255, 60, 160, 255)); bd.rectangle((0, 280, 1500, 300), fill=(255, 60, 160, 255))
    f = fit(theme, 960, 190); bd.text((750, 155), theme, font=f, fill=(25, 10, 60), anchor="mm")
    band = band.rotate(7, resample=Image.BICUBIC, expand=True); paste_c(img, band, W / 2, 1330)
    ui.text_center(img, "QUIZ", ui.font(120, 900), W / 2, 1110, fill=(255, 255, 255), glow=(255, 60, 200), stroke=5)
    # badge
    r = 135; cx, cy = 860, 330
    g = ui.glow_layer(img.size, lambda d: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 40, 140, 230)), 22); img.alpha_composite(g)
    d = ImageDraw.Draw(img); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 40, 140), outline=(255, 255, 255), width=8)
    d.text((cx, cy - 18), "5/5", font=ui.font(96, 900), fill=(255, 255, 255), anchor="mm")
    d.text((cx, cy + 56), "TU Y ARRIVES ?", font=ui.font(24, 900), fill=(255, 230, 120), anchor="mm")
    ui.text_center(img, "QUIZ FACTORY", ui.font(46, 900), W / 2, 1600, fill=(120, 230, 255), glow=(60, 160, 255), stroke=2)
    return img

def style_C(bg, theme):  # Plateau : reprend le panneau question et les 4 réponses de la vidéo
    img = darken(bg, top=0.35, bottom=0.6)
    p = ui.panel(940, 330, border=(90, 220, 255)); paste_c(img, p, W / 2, 330)
    pill(img, "QUIZ FACTORY", W / 2, 165, size=40, padx=34, pady=14)
    ui.text_center(img, "QUIZ", ui.font(80, 900), W / 2, 280, fill=(255, 225, 60), glow=(255, 140, 40), stroke=3)
    ui.text_center(img, theme, fit(theme, 860, 150), W / 2, 400, fill=(255, 255, 255), glow=(255, 70, 200), stroke=4)
    for i, (L, st) in enumerate([("A", "normal"), ("B", "normal"), ("C", "normal"), ("D", "normal")]):
        a = ui.answer_panel(L, "?", st); a = a.resize((int(a.width * 0.95), int(a.height * 0.95)), Image.LANCZOS)
        paste_c(img, a, W / 2 + (-245 if i % 2 == 0 else 245), 1420 + (i // 2) * 150)
    return img

def style_D(bg, theme):  # Affiche : bas sombre, thème énorme en Anton, sous-titre
    from PIL import ImageFont
    img = darken(bg, bottom=0.92)
    d = ImageDraw.Draw(img); s = 260
    while s > 80 and d.textlength(theme, font=ImageFont.truetype(ANTON, s)) > 980: s -= 6
    f = ImageFont.truetype(ANTON, s)
    g = ui.glow_layer(img.size, lambda dd: dd.text((W / 2, 1400), theme, font=f, fill=(255, 60, 200, 255), anchor="mm", stroke_width=10), 18); img.alpha_composite(g)
    d.text((W / 2, 1400), theme, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(20, 8, 50))
    d.text((W / 2, 1220), "LE QUIZ", font=ImageFont.truetype(ANTON, 96), fill=(255, 220, 60), anchor="mm")
    d.text((W / 2, 1580), "TU FAIS COMBIEN SUR 5 ?", font=ui.font(52, 900), fill=(120, 230, 255), anchor="mm")
    d.text((W / 2, 1680), "QUIZ FACTORY", font=ui.font(36, 800), fill=(255, 255, 255, 200), anchor="mm")
    return img

if __name__ == "__main__":
    st, bgp, theme, out = sys.argv[1:5]
    bg = Image.open(bgp).convert("RGBA")
    im = {"A": style_A, "B": style_B, "C": style_C, "D": style_D}[st](bg, theme.upper())
    im.convert("RGB").save(out, quality=92); print(out)
