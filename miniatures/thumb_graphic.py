"""Miniatures YouTube 16:9 en graphisme pur (aucune image de la vidéo) : 4 concepts.
Formes dessinées avec cairo (anticrénelage), textes avec Pillow (Anton, Archivo Black, Montserrat).
Usage : python3 miniatures/thumb_graphic.py <dossier_sortie>"""
import math, os, sys, random
import cairocffi as cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FD = "/usr/share/fonts/truetype/google-fonts/ofl/"
ANTON = FD + "anton/Anton-Regular.ttf"
ARCHIVO = FD + "archivoblack/ArchivoBlack-Regular.ttf"


def F(path, s): return ImageFont.truetype(path, s)


def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def to_pil(s):
    a = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()
    return Image.fromarray(a[:, :, [2, 1, 0, 3]], "RGBA")


def radial_bg(c, inner, outer, cx=W / 2, cy=H / 2, r=1300):
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    g.add_color_stop_rgb(0, *inner); g.add_color_stop_rgb(1, *outer)
    c.set_source(g); c.paint()


def rays(c, cx, cy, n, col, alpha, length=2400, width=0.09):
    c.save()
    for k in range(n):
        a = 2 * math.pi * k / n
        c.move_to(cx, cy)
        c.line_to(cx + length * math.cos(a - width), cy + length * math.sin(a - width))
        c.line_to(cx + length * math.cos(a + width), cy + length * math.sin(a + width))
        c.close_path()
    c.set_source_rgba(*col, alpha); c.fill()
    c.restore()


def glow(img, draw_fn, blur, strength=1):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(g))
    g = g.filter(ImageFilter.GaussianBlur(blur))
    for _ in range(strength):
        img.alpha_composite(g)


def text(img, xy, s, font, fill, stroke=0, sfill=(0, 0, 0), glow_col=None, blur=22, anchor="mm", angle=0):
    if angle:
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        text(layer, xy, s, font, fill, stroke, sfill, glow_col, blur, anchor)
        layer = layer.rotate(angle, center=xy, resample=Image.BICUBIC)
        img.alpha_composite(layer); return
    if glow_col:
        glow(img, lambda d: d.text(xy, s, font=font, fill=glow_col + (255,), anchor=anchor, stroke_width=stroke + 10), blur, 2)
    # ombre portée
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 10, xy[1] + 12), s, font=font, fill=(0, 0, 0, 170), anchor=anchor, stroke_width=stroke)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(img).text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)


def rounded(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def qmark_layer(positions):
    """Points d'interrogation en relief (texte Anton tourné, couleurs vives)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for (x, y, s, ang, col) in positions:
        q = Image.new("RGBA", (int(s * 1.2), int(s * 1.5)), (0, 0, 0, 0))
        d = ImageDraw.Draw(q); f = F(ANTON, s)
        cx, cy = q.width / 2, q.height / 2
        d.text((cx + s * 0.05, cy + s * 0.06), "?", font=f, fill=(0, 0, 0, 150), anchor="mm")
        d.text((cx, cy), "?", font=f, fill=col, anchor="mm", stroke_width=max(3, s // 25), stroke_fill=(255, 255, 255))
        q = q.rotate(ang, resample=Image.BICUBIC, expand=True)
        lay.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2)))
    return lay


def banner(img, box, fill, txt, font, tcol=(255, 255, 255), angle=0, outline=(255, 255, 255)):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 26, fill=fill, outline=outline, width=8)
    d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2 + 4), txt, font=font, fill=tcol, anchor="mm")
    if angle:
        lay = lay.rotate(angle, center=((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), resample=Image.BICUBIC)
    sh = lay.split()[3].point(lambda a: a * 0.6)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0)); shadow.putalpha(sh)
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)), (8, 12))
    img.alpha_composite(lay)


def fitf(path, txt, maxw, start):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); s = start
    while s > 30 and d.textlength(txt, font=F(path, s)) > maxw: s -= 4
    return F(path, s)


# ------------------------------------------------------------------ 1. EXPLOSION DE « ? »
def concept_1():
    s, c = surface()
    radial_bg(c, (0.55, 0.12, 0.85), (0.08, 0.02, 0.2), cx=W * 0.5, cy=H * 0.45)
    rays(c, W * 0.5, H * 0.45, 22, (1, 0.85, 0.3), 0.10)
    img = to_pil(s)
    rnd = random.Random(3)
    cols = [(255, 60, 160), (60, 210, 255), (255, 200, 40), (120, 255, 150), (255, 120, 40)]
    qs = []
    for k in range(16):
        x = rnd.choice([rnd.uniform(60, 520), rnd.uniform(1400, 1860)]); y = rnd.uniform(60, 1020)
        qs.append((x, y, rnd.randint(110, 240), rnd.uniform(-30, 30), cols[k % 5]))
    img.alpha_composite(qmark_layer(qs))
    text(img, (W / 2, 300), "30", F(ANTON, 430), (255, 225, 40), stroke=14, sfill=(40, 5, 60), glow_col=(255, 140, 0))
    text(img, (W / 2, 610), "QUESTIONS", F(ANTON, 230), (255, 255, 255), stroke=12, sfill=(40, 5, 60), glow_col=(255, 50, 200))
    banner(img, (390, 790, 1530, 950), (230, 25, 70, 255), "TU TIENS JUSQU'À LA FINALE ?",
           fitf(ARCHIVO, "TU TIENS JUSQU'À LA FINALE ?", 1060, 78), angle=-2)
    return img


# ------------------------------------------------------------------ 2. LE BUZZER
def concept_2():
    s, c = surface()
    radial_bg(c, (0.12, 0.05, 0.25), (0.01, 0.0, 0.05), cx=520, cy=620, r=1100)
    # projecteur
    c.move_to(520, -100); c.line_to(120, 1100); c.line_to(920, 1100); c.close_path()
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 1, 1, 0.85, 0.35); g.add_color_stop_rgba(1, 1, 1, 0.85, 0.02)
    c.set_source(g); c.fill()
    cx, cy = 520, 760
    # socle
    c.save(); c.translate(cx, cy + 90); c.scale(1, 0.32)
    c.arc(0, 0, 330, 0, 2 * math.pi); c.set_source_rgb(0.12, 0.12, 0.16); c.fill(); c.restore()
    c.rectangle(cx - 330, cy - 10, 660, 100)
    g = cairo.LinearGradient(cx - 330, 0, cx + 330, 0)
    for t, v in ((0, 0.10), (0.35, 0.35), (0.6, 0.2), (1, 0.08)): g.add_color_stop_rgb(t, v, v, v + 0.04)
    c.set_source(g); c.fill()
    c.save(); c.translate(cx, cy - 10); c.scale(1, 0.32)
    c.arc(0, 0, 330, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.3, 0.36); c.fill(); c.restore()
    # dôme rouge
    c.save(); c.translate(cx, cy - 30); c.scale(1, 0.75)
    c.arc(0, 0, 260, math.pi, 2 * math.pi); c.close_path()
    g = cairo.RadialGradient(-80, -170, 20, 0, -60, 330)
    g.add_color_stop_rgb(0, 1, 0.6, 0.6); g.add_color_stop_rgb(0.35, 0.95, 0.08, 0.12); g.add_color_stop_rgb(1, 0.45, 0, 0.03)
    c.set_source(g); c.fill(); c.restore()
    c.save(); c.translate(cx, cy - 30); c.scale(1, 0.32)
    c.arc(0, 0, 260, 0, math.pi); c.set_source_rgb(0.55, 0.02, 0.05); c.fill(); c.restore()
    # étincelles
    rnd = random.Random(5)
    for k in range(40):
        a = rnd.uniform(math.pi * 1.05, math.pi * 1.95); r0 = rnd.uniform(300, 360); r1 = r0 + rnd.uniform(60, 200)
        c.move_to(cx + r0 * math.cos(a), cy - 120 + r0 * math.sin(a) * 0.8)
        c.line_to(cx + r1 * math.cos(a), cy - 120 + r1 * math.sin(a) * 0.8)
        c.set_source_rgba(1, 0.85, 0.3, 0.9); c.set_line_width(rnd.uniform(4, 9)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    img = to_pil(s)
    text(img, (1390, 230), "LE GRAND QUIZ", F(ANTON, 140), (255, 220, 50), stroke=8, sfill=(40, 5, 10), glow_col=(255, 120, 0))
    text(img, (1390, 540), "30/30 ?", F(ANTON, 330), (255, 255, 255), stroke=14, sfill=(60, 0, 10), glow_col=(255, 30, 50))
    banner(img, (960, 790, 1820, 930), (255, 220, 50, 255), "CULTURE G • 30 QUESTIONS",
           fitf(ARCHIVO, "CULTURE G • 30 QUESTIONS", 800, 64), tcol=(30, 10, 40), outline=(30, 10, 40))
    return img


# ------------------------------------------------------------------ 3. LA JAUGE DE SCORE
def concept_3():
    s, c = surface()
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, 0.98, 0.45, 0.1); g.add_color_stop_rgb(0.55, 0.85, 0.1, 0.45); g.add_color_stop_rgb(1, 0.35, 0.05, 0.6)
    c.set_source(g); c.paint()
    rays(c, 640, 700, 18, (1, 1, 1), 0.07)
    cx, cy, R = 640, 760, 360
    segs = [(0.95, 0.15, 0.2), (1, 0.55, 0.1), (1, 0.85, 0.15), (0.3, 0.85, 0.35)]
    c.set_line_width(110)
    for k, col in enumerate(segs):
        a0 = math.pi + k * math.pi / 4 + 0.015; a1 = math.pi + (k + 1) * math.pi / 4 - 0.015
        c.arc(cx, cy, R, a0, a1); c.set_source_rgb(*col); c.stroke()
    c.set_line_width(14); c.arc(cx, cy, R + 70, math.pi, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.9); c.stroke()
    # aiguille vers le maximum
    a = math.pi * 1.9
    c.move_to(cx + 30 * math.cos(a + math.pi / 2), cy + 30 * math.sin(a + math.pi / 2))
    c.line_to(cx + (R + 20) * math.cos(a), cy + (R + 20) * math.sin(a))
    c.line_to(cx + 30 * math.cos(a - math.pi / 2), cy + 30 * math.sin(a - math.pi / 2)); c.close_path()
    c.set_source_rgb(0.1, 0.05, 0.15); c.fill()
    c.arc(cx, cy, 55, 0, 2 * math.pi); c.set_source_rgb(0.1, 0.05, 0.15); c.fill()
    c.arc(cx, cy, 25, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.2); c.fill()
    img = to_pil(s)
    for txt, ang in (("0", math.pi * 1.04), ("30", math.pi * 1.96)):
        text(img, (cx + (R + 150) * math.cos(ang), cy + (R + 120) * math.sin(ang) + 40), txt, F(ANTON, 90), (255, 255, 255), stroke=6, sfill=(40, 5, 40))
    text(img, (cx, cy + 170), "TON SCORE", F(ARCHIVO, 70), (255, 255, 255), stroke=5, sfill=(40, 5, 40))
    text(img, (1450, 260), "TU FAIS", F(ANTON, 200), (255, 255, 255), stroke=12, sfill=(40, 5, 40), glow_col=(255, 255, 120))
    text(img, (1450, 520), "COMBIEN ?", F(ANTON, 230), (255, 230, 50), stroke=12, sfill=(40, 5, 40), glow_col=(255, 120, 0))
    banner(img, (1100, 800, 1860, 940), (30, 10, 50, 255), "30 QUESTIONS DE CULTURE G",
           fitf(ARCHIVO, "30 QUESTIONS DE CULTURE G", 700, 62), angle=2)
    return img


# ------------------------------------------------------------------ 4. LA CARTE QUESTION + CHRONO
def concept_4():
    s, c = surface()
    radial_bg(c, (0.05, 0.35, 0.75), (0.01, 0.03, 0.15), cx=W * 0.35, cy=H * 0.5, r=1400)
    # grille de fond
    c.set_line_width(2); c.set_source_rgba(0.4, 0.8, 1, 0.12)
    for x in range(0, W, 80): c.move_to(x, 0); c.line_to(x, H)
    for y in range(0, H, 80): c.move_to(0, y); c.line_to(W, y)
    c.stroke()
    # carte question
    rounded(c, 90, 120, 1080, 300, 40); c.set_source_rgba(0.12, 0.05, 0.3, 0.95); c.fill_preserve()
    c.set_line_width(10); c.set_source_rgb(0.35, 0.85, 1); c.stroke()
    cols = [(1, 0.3, 0.75), (0.3, 0.75, 1), (1, 0.65, 0.2), (0.35, 1, 0.65)]
    for k in range(4):
        x = 90 + (k % 2) * 560; y = 470 + (k // 2) * 220
        rounded(c, x, y, 520, 180, 36); c.set_source_rgba(0.1, 0.04, 0.25, 0.95); c.fill_preserve()
        c.set_line_width(8); c.set_source_rgb(*cols[k]); c.stroke()
        c.arc(x + 85, y + 90, 55, 0, 2 * math.pi); c.set_source_rgb(*cols[k]); c.fill()
    # chrono
    tx, ty = 1560, 640
    c.arc(tx, ty, 270, 0, 2 * math.pi); c.set_source_rgb(0.08, 0.03, 0.18); c.fill()
    c.set_line_width(42); c.arc(tx, ty, 230, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.8)
    c.set_source_rgb(1, 0.2, 0.25); c.stroke()
    c.set_line_width(42); c.arc(tx, ty, 230, -math.pi / 2 + 2 * math.pi * 0.8, 1.5 * math.pi)
    c.set_source_rgba(1, 1, 1, 0.15); c.stroke()
    img = to_pil(s)
    text(img, (630, 270), "TU CONNAIS LA RÉPONSE ?", fitf(ARCHIVO, "TU CONNAIS LA RÉPONSE ?", 980, 80), (255, 255, 255))
    for k, L in enumerate("ABCD"):
        x = 90 + (k % 2) * 560; y = 470 + (k // 2) * 220
        text(img, (x + 85, y + 92), L, F(ARCHIVO, 64), (255, 255, 255))
        text(img, (x + 330, y + 92), "???", F(ANTON, 110), (255, 255, 255), stroke=4, sfill=(20, 5, 40))
    text(img, (tx, ty + 10), "3", F(ANTON, 300), (255, 255, 255), stroke=10, sfill=(60, 0, 20), glow_col=(255, 40, 60))
    text(img, (tx, 230), "30 QUESTIONS", F(ANTON, 130), (255, 225, 50), stroke=10, sfill=(30, 5, 50), glow_col=(255, 130, 0), angle=4)
    banner(img, (1290, 950, 1830, 1050), (230, 25, 70, 255), "CULTURE G", F(ARCHIVO, 60))
    return img


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    names = ["A_explosion", "B_buzzer", "C_score", "D_chrono"]
    paths = []
    for n, fn in zip(names, (concept_1, concept_2, concept_3, concept_4)):
        p = os.path.join(out, n + ".jpg"); fn().convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=92)
        paths.append(p)
    sheet = Image.new("RGB", (2560, 1440))
    for k, p in enumerate(paths): sheet.paste(Image.open(p), ((k % 2) * 1280, (k // 2) * 720))
    sheet.resize((1280, 720)).save(os.path.join(out, "planche.jpg"), quality=90)
    print("\n".join(paths))
