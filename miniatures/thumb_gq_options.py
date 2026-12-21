"""Propositions de miniatures YouTube 16:9 pour un Grand Quiz (1280x720).
Gros plan du presentateur (rendu moteur, sans interface) + composition graphique.
Usage : python3 miniatures/thumb_gq_options.py quiz_gq1.json miniatures/gq1_options"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from engine import ui
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
W, H = 1920, 1080


def A(s): return ImageFont.truetype(ANTON, s)


def shot(r, tl, t, cam):
    F = tl.frame(t); F["ui"] = []; F["cam"] = cam
    return Image.frombytes("RGB", (W, H), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")


def shade_right(img, start=0.40, amount=0.85):
    x = np.linspace(0, 1, W)[None, :]
    a = np.clip((x - start) / 0.22, 0, 1) * amount
    arr = np.asarray(img.convert("RGB")).astype(np.float32) * (1 - a[:, :, None])
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def glow_text(img, xy, text, font, fill, glow, stroke=8, anchor="mm", blur=20):
    g = ui.glow_layer(img.size, lambda d: d.text(xy, text, font=font, fill=glow + (255,), anchor=anchor, stroke_width=stroke + 6), blur)
    img.alpha_composite(g)
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(15, 5, 40))


def fit(d, text, maxw, start, mk):
    s = start
    while s > 40 and d.textlength(text, font=mk(s)) > maxw:
        s -= 4
    return mk(s)


def arrow(img, p0, p1, col=(255, 50, 60), w=26):
    d = ImageDraw.Draw(img)
    d.line([p0, p1], fill=col, width=w)
    v = np.array(p1, float) - np.array(p0, float); v /= np.linalg.norm(v); n = np.array([-v[1], v[0]])
    tip = np.array(p1) + v * 40
    d.polygon([tuple(tip), tuple(np.array(p1) + n * 45), tuple(np.array(p1) - n * 45)], fill=col)


def card(img, box, fill, outline, radius=36, width=8):
    d = ImageDraw.Draw(img)
    g = ui.glow_layer(img.size, lambda dd: dd.rounded_rectangle(box, radius, outline=outline + (255,), width=width + 10), 18)
    img.alpha_composite(g)
    d.rounded_rectangle(box, radius, fill=fill, outline=outline, width=width)


def main(qp, outdir):
    from engine.render import Renderer
    from engine.timeline_long import LongTimeline
    os.makedirs(outdir, exist_ok=True)
    r = Renderer(W, H, cache="cache_hq", samples=4)
    q = json.load(open(qp, encoding="utf-8"))
    tl = LongTimeline(q, r)
    b = tl.blocks[0]; b2 = tl.blocks[28]
    close = lambda x, y, z, tx, ty, fov: dict(pos=(x, y, z), target=(tx, ty, 0.0), fov=fov)
    outs = []

    # 1) « Choc » : presentateur en suspense, 30 QUESTIONS, TU TIENS JUSQU'A LA FINALE ?
    im = shade_right(shot(r, tl, b["R"] - 1.05, close(0.95, 1.55, 2.7, 0.95, 1.35, 42)))
    d = ImageDraw.Draw(im)
    glow_text(im, (1370, 300), "30", A(420), (255, 230, 60), (255, 120, 0), stroke=10)
    glow_text(im, (1370, 560), "QUESTIONS", A(150), (255, 255, 255), (255, 50, 200))
    pill_box = (900, 700, 1850, 830)
    card(im, pill_box, (220, 20, 70), (255, 200, 220), radius=60, width=6)
    f = fit(d, "TU TIENS JUSQU'À LA FINALE ?", 880, 70, lambda s: ui.font(s, 900))
    d.text(((pill_box[0] + pill_box[2]) / 2, 765), "TU TIENS JUSQU'À LA FINALE ?", font=f, fill=(255, 255, 255), anchor="mm")
    outs.append(("1_choc", im))

    # 2) « Question piège » : la question de la finale avec un point d'interrogation, le presentateur pointe
    im = shade_right(shot(r, tl, b2["ans"][3] + 0.45, close(0.95, 1.55, 2.8, 0.95, 1.35, 42)), start=0.36)
    d = ImageDraw.Draw(im)
    glow_text(im, (1360, 150), "QUESTION FINALE", A(110), (255, 220, 60), (255, 90, 0))
    card(im, (860, 250, 1860, 520), (35, 15, 80, 240), (90, 220, 255))
    f = fit(d, "Quel pays a le plus", 920, 84, lambda s: ui.font(s, 900))
    d.text((1360, 340), "Quel pays a le plus", font=f, fill=(255, 255, 255), anchor="mm")
    d.text((1360, 440), "d'îles au monde ?", font=f, fill=(255, 255, 255), anchor="mm")
    opts = [("A", "Indonésie", (255, 80, 200)), ("B", "Philippines", (80, 200, 255)), ("C", "???", (255, 170, 60)), ("D", "Canada", (90, 255, 180))]
    for k, (L, txt, c) in enumerate(opts):
        x0 = 860 + (k % 2) * 510; y0 = 570 + (k // 2) * 170
        card(im, (x0, y0, x0 + 490, y0 + 140), (25, 10, 60, 240), c, radius=30, width=6)
        d.ellipse((x0 + 25, y0 + 30, x0 + 105, y0 + 110), fill=c)
        d.text((x0 + 65, y0 + 70), L, font=ui.font(54, 900), fill=(255, 255, 255), anchor="mm")
        d.text((x0 + 130, y0 + 70), txt, font=ui.font(56 if txt != "???" else 70, 900), fill=(255, 255, 255), anchor="lm")
    arrow(im, (640, 820), (840, 760))
    outs.append(("2_question_piege", im))

    # 3) « Score » : jauge /30 avec fleche, presentateur qui celebre
    im = shade_right(shot(r, tl, b["R"] + 1.1, close(0.9, 1.6, 2.9, 0.9, 1.4, 44)))
    d = ImageDraw.Draw(im)
    glow_text(im, (1370, 170), "TON SCORE ?", A(150), (255, 255, 255), (255, 50, 200))
    rows = [("28-30", "LÉGENDE", (255, 90, 200)), ("21-27", "EXPERT", (255, 200, 80)),
            ("11-20", "BON NIVEAU", (120, 255, 170)), ("0-10", "DÉBUTANT", (120, 200, 255))]
    for k, (a_, lab, c) in enumerate(rows):
        y0 = 300 + k * 160
        card(im, (900, y0, 1840, y0 + 130), (25, 10, 60, 240), c, radius=40, width=7)
        d.text((950, y0 + 65), a_, font=A(84), fill=(255, 255, 255), anchor="lm")
        d.text((1800, y0 + 65), lab, font=A(84), fill=c, anchor="rm")
    arrow(im, (760, 360), (880, 365), col=(255, 230, 60))
    outs.append(("3_score", im))

    # 4) « Défi » : gros plan, regard camera, « 99 % ÉCHOUENT » interdit (chiffre invente) -> « PRESQUE PERSONNE N'Y ARRIVE »
    im = shade_right(shot(r, tl, b["ans"][3] + 0.4, close(0.85, 1.6, 2.2, 0.85, 1.5, 40)), start=0.42)
    d = ImageDraw.Draw(im)
    glow_text(im, (1390, 230), "30/30 ?", A(300), (255, 255, 255), (255, 40, 60), stroke=10)
    card(im, (930, 470, 1850, 640), (255, 220, 60, 255), (255, 255, 255), radius=30, width=6)
    f = fit(d, "PRESQUE PERSONNE", 860, 110, A)
    d.text((1390, 555), "PRESQUE PERSONNE", font=f, fill=(25, 10, 50), anchor="mm")
    glow_text(im, (1390, 760), "N'Y ARRIVE", A(160), (255, 230, 60), (255, 100, 0))
    d.text((1390, 920), "LE GRAND QUIZ CULTURE G", font=ui.font(54, 900), fill=(120, 230, 255), anchor="mm")
    outs.append(("4_defi", im))

    paths = []
    for name, im in outs:
        p = os.path.join(outdir, f"{name}.jpg")
        im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=92)
        paths.append(p)
    sheet = Image.new("RGB", (1280 * 2, 720 * 2))
    for k, p in enumerate(paths):
        sheet.paste(Image.open(p), ((k % 2) * 1280, (k // 2) * 720))
    sheet.resize((1280, 720)).save(os.path.join(outdir, "planche.jpg"), quality=90)
    print("\n".join(paths))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
