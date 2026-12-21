"""QUIZ FACTORY - textures d'interface (panneaux de question, reponses, compteur, logo, ecrans '?')."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import os as _os
_LOCAL_FONT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets", "fonts", "Montserrat[wght].ttf")
_SYS_FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
MONT = _LOCAL_FONT if _os.path.exists(_LOCAL_FONT) else _SYS_FONT


def font(size, weight=800):
    f = ImageFont.truetype(MONT, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def wrap(draw, text, fnt, maxw):
    text = (text.replace(" ?", "\u00a0?").replace(" !", "\u00a0!").replace(" :", "\u00a0:")
            .replace("« ", "«\u00a0").replace(" »", "\u00a0»"))
    words, lines, cur = text.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def glow_layer(size, draw_fn, blur):
    g = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(g))
    return g.filter(ImageFilter.GaussianBlur(blur))


def panel(w, h, border=(90, 220, 255), fill_top=(40, 22, 90), fill_bot=(14, 8, 40), radius=40, bw=6, pad=28, alpha=235):
    """Panneau verre fonce + bordure neon + halo. Retourne image RGBA (avec marge pad pour le halo)."""
    W, H = w + 2 * pad, h + 2 * pad
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    box = (pad, pad, pad + w, pad + h)
    halo = glow_layer((W, H), lambda d: d.rounded_rectangle(box, radius, outline=border + (255,), width=bw * 3), 14)
    img.alpha_composite(halo)
    grad = Image.new("RGBA", (w, h))
    gy = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(fill_top)[None, None, :] * (1 - gy) + np.array(fill_bot)[None, None, :] * gy)
    arr = np.concatenate([np.broadcast_to(arr, (h, w, 3)), np.full((h, w, 1), alpha)], 2).astype(np.uint8)
    grad = Image.fromarray(arr, "RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    # reflet vitre
    sheen = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sheen).polygon([(0, 0), (int(w * 0.55), 0), (int(w * 0.35), int(h * 0.45)), (0, int(h * 0.45))], fill=(255, 255, 255, 22))
    grad.alpha_composite(sheen)
    img.paste(grad, (pad, pad), mask)
    ImageDraw.Draw(img).rounded_rectangle(box, radius, outline=border + (255,), width=bw)
    ImageDraw.Draw(img).rounded_rectangle((pad + bw + 3, pad + bw + 3, pad + w - bw - 3, pad + h - bw - 3), radius - bw, outline=(255, 255, 255, 40), width=2)
    return img


def text_center(img, text, fnt, cx, cy, fill=(255, 255, 255), glow=None, stroke=0, max_w=None, line_gap=1.08):
    d = ImageDraw.Draw(img)
    lines = wrap(d, text, fnt, max_w) if max_w else [text]
    asc, desc = fnt.getmetrics()
    lh = (asc + desc) * line_gap
    y0 = cy - lh * len(lines) / 2
    if glow:
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for i, ln in enumerate(lines):
            gd.text((cx, y0 + i * lh + lh / 2), ln, font=fnt, fill=glow + (255,), anchor="mm", stroke_width=6)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    for i, ln in enumerate(lines):
        d.text((cx, y0 + i * lh + lh / 2), ln, font=fnt, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(10, 5, 30))
    return len(lines)


def question_panel(num, total, text):
    w, h = 960, 380
    img = panel(w, h)
    pad = 28
    f = font(62, 800)
    d = ImageDraw.Draw(img)
    n = len(wrap(d, text, f, w - 90))
    if n > 3:
        f = font(52, 800)
    text_center(img, text, f, pad + w / 2, pad + h / 2 + 22, max_w=w - 90)
    # etiquette "QUESTION 1/3"
    tag = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tag)
    tw = 380
    tx0 = pad + (w - tw) // 2
    td.rounded_rectangle((tx0, 0, tx0 + tw, 66), 33, fill=(255, 60, 190, 255))
    td.text((tx0 + tw / 2, 34), f"QUESTION {num}/{total}", font=font(34, 900), fill=(255, 255, 255), anchor="mm")
    halo = tag.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(halo); img.alpha_composite(tag)
    return img


LETTER_COL = {"A": (255, 90, 200), "B": (80, 200, 255), "C": (255, 190, 60), "D": (140, 255, 140)}


def answer_panel(letter, text, state="normal"):
    """state : normal | correct | dim"""
    w, h = 470, 150
    if state == "correct":
        img = panel(w, h, border=(90, 255, 140), fill_top=(20, 120, 60), fill_bot=(8, 60, 30), radius=34, bw=8)
    elif state == "dim":
        img = panel(w, h, border=(90, 80, 130), fill_top=(25, 18, 50), fill_bot=(12, 8, 28), radius=34, alpha=190)
    else:
        img = panel(w, h, border=(170, 120, 255), radius=34)
    pad = 28
    d = ImageDraw.Draw(img)
    cx, cy, r = pad + 70, pad + h / 2, 44
    lc = (60, 220, 110) if state == "correct" else ((80, 70, 110) if state == "dim" else LETTER_COL[letter])
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=lc + (255,))
    d.text((cx, cy + 2), letter, font=font(52, 900), fill=(255, 255, 255), anchor="mm")
    tcol = (150, 140, 180) if state == "dim" else (255, 255, 255)
    f = font(44, 800)
    maxw = w - 150 - (62 if state == "correct" else 0)
    for sz in (44, 40, 36, 32):
        f = font(sz, 800)
        if d.textlength(text, font=f) <= maxw:
            break
    d.text((cx + r + 22, cy + 2), text, font=f, fill=tcol, anchor="lm")
    if state == "correct":
        d.text((pad + w - 40, cy + 2), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60), fill=(255, 255, 255), anchor="mm")
    return img


def countdown_number(n):
    s = 300
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((40, 40, s - 40, s - 40), fill=(25, 12, 60, 235))
    text_center(img, str(n), font(150, 900), s / 2, s / 2 + 4, glow=(255, 170, 60))
    return img


def logo(sub=None):
    w, h = 900, 380
    img = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    cx = (w + 80) / 2
    text_center(img, "QUIZ", font(170, 900), cx, 140, fill=(255, 255, 255), glow=(255, 70, 200), stroke=4)
    text_center(img, "FACTORY", font(110, 900), cx, 270, fill=(120, 230, 255), glow=(60, 160, 255), stroke=3)
    if sub:
        text_center(img, sub, font(44, 700), cx, 375, fill=(255, 220, 120), glow=(255, 140, 40))
    return img


def title_card(text):
    w, h = 900, 200
    img = panel(w, h, border=(255, 200, 70), fill_top=(90, 30, 110), fill_bot=(30, 10, 60), radius=50)
    text_center(img, text, font(66, 900), 28 + w / 2, 28 + h / 2, max_w=w - 80, glow=(255, 120, 200))
    return img


def big_text(text, size=90, fill=(255, 255, 255), glow=(255, 80, 200), w=1000, h=200, one_line=True):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if one_line:
        d = ImageDraw.Draw(img)
        while size > 50 and d.textlength(text, font=font(size, 900)) > w - 60:
            size -= 4
    text_center(img, text, font(size, 900), w / 2, h / 2, fill=fill, glow=glow, stroke=4, max_w=w - 40)
    return img


def screen_tex(kind, color):
    """Ecrans flottants du decor : '?' lumineux ou motifs."""
    w, h = 512, 320
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c = tuple(color)
    img.alpha_composite(panel(w - 40, h - 40, border=c, fill_top=(30, 20, 70), fill_bot=(8, 6, 25), radius=26, bw=5, pad=20, alpha=170))
    d = ImageDraw.Draw(img)
    if kind == "q":
        text_center(img, "?", font(220, 900), w / 2, h / 2 + 8, fill=(255, 240, 255), glow=c)
    elif kind == "bars":
        for i in range(6):
            bh = [60, 120, 90, 170, 130, 200][i]
            d.rounded_rectangle((80 + i * 60, 250 - bh, 120 + i * 60, 250), 8, fill=c + (230,))
    else:
        for i in range(4):
            d.rounded_rectangle((70, 70 + i * 48, 440 - i * 50, 100 + i * 48), 12, fill=c + (200,))
    return img


def to_array(img):
    """PIL RGBA -> tableau premultiplie, retourne (bytes, w, h)."""
    a = np.asarray(img).astype(np.float32) / 255.0
    a[..., :3] *= a[..., 3:4]
    return (a * 255).astype(np.uint8), img.size


def answer_panel_big(letter, text, state="normal"):
    """Version Grand Quiz (16:9) : case plus grande, texte jusqu'à 54 pt, passe sur 2 lignes au lieu de rétrécir."""
    w, h = 560, 170
    if state == "correct":
        img = panel(w, h, border=(90, 255, 140), fill_top=(20, 120, 60), fill_bot=(8, 60, 30), radius=38, bw=8)
    elif state == "dim":
        img = panel(w, h, border=(90, 80, 130), fill_top=(25, 18, 50), fill_bot=(12, 8, 28), radius=38, alpha=190)
    else:
        img = panel(w, h, border=(170, 120, 255), radius=38)
    pad = 28
    d = ImageDraw.Draw(img)
    cx, cy, r = pad + 74, pad + h / 2, 48
    lc = (60, 220, 110) if state == "correct" else ((80, 70, 110) if state == "dim" else LETTER_COL[letter])
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=lc + (255,))
    d.text((cx, cy + 2), letter, font=font(56, 900), fill=(255, 255, 255), anchor="mm")
    tcol = (150, 140, 180) if state == "dim" else (255, 255, 255)
    x0 = cx + r + 24
    maxw = w + pad - x0 - (70 if state == "correct" else 24)
    for sz in (54, 50, 46):
        f = font(sz, 800)
        if d.textlength(text, font=f) <= maxw:
            d.text((x0, cy + 2), text, font=f, fill=tcol, anchor="lm"); break
    else:
        for sz in (46, 42, 38, 34):
            f = font(sz, 800)
            lines = wrap(d, text, f, maxw)
            if len(lines) <= 2:
                break
        lh = sz * 1.08
        for k, ln in enumerate(lines[:2]):
            d.text((x0, cy + 2 + (k - (len(lines[:2]) - 1) / 2) * lh), ln, font=f, fill=tcol, anchor="lm")
    if state == "correct":
        d.text((pad + w - 40, cy + 2), "✓", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64), fill=(255, 255, 255), anchor="mm")
    return img
