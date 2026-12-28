"""QUIZ FACTORY - Grand Quiz « 3 vies » (16:9) : teaser, règles, manches variées, rattrapages, mort subite.
quiz["steps"] : liste de {"kind":"manche"|"q"|"bonus"|"line", ...} jouée dans l'ordre (voir specs/gq2_build.py)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import timeline as TL
from . import timeline_long as TLL
from . import ui, hearts
from .timeline import Timeline, PALETTES, ease, ease_out_back
from .timeline_long import LongTimeline, score_grid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PALETTES["danger"] = dict(wall_a=(1.0, 0.08, 0.12), wall_b=(0.7, 0.02, 0.2), ring1=(1.0, 0.12, 0.15), ring2=(1.0, 0.3, 0.1),
    beams=[(1.0, 0.1, 0.12), (1.0, 0.3, 0.1), (0.9, 0.05, 0.2), (1.0, 0.15, 0.1), (1.0, 0.25, 0.2), (0.9, 0.1, 0.1)],
    rim1=(1.9, 0.25, 0.25), rim2=(1.7, 0.4, 0.2))
PINK, GOLD, RED = (255, 60, 190), (235, 160, 20), (235, 30, 50)


def qpanel(tag, text, col=PINK, h=380, border=(90, 220, 255)):
    w = 960; img = ui.panel(w, h, border=border); d = ImageDraw.Draw(img); small = h < 250
    for sz in ((60, 54, 48, 43) if small else (64, 58, 52)):
        f = ui.font(sz, 800)
        if len(ui.wrap(d, text, f, w - 90)) <= (1 if small else 3): break
    ui.text_center(img, text, f, 28 + w / 2, 28 + h / 2 + (16 if small else 22), max_w=w - 90)
    t = Image.new("RGBA", img.size); td = ImageDraw.Draw(t); tw = 400; x = 28 + (w - tw) // 2
    td.rounded_rectangle((x, 0, x + tw, 66), 33, fill=col + (255,)); td.text((x + tw / 2, 34), tag, font=ui.font(34, 900), fill=(255, 255, 255), anchor="mm")
    img.alpha_composite(t.filter(ImageFilter.GaussianBlur(10))); img.alpha_composite(t); return img


def tf_panel(vrai, state):
    w, h = 560, 260; c = (60, 235, 130) if vrai else (255, 70, 90)
    if state == "dim": img = ui.panel(w, h, border=(90, 80, 130), fill_top=(25, 18, 50), fill_bot=(12, 8, 28), radius=50, alpha=190)
    else: img = ui.panel(w, h, border=c, fill_top=tuple(int(k * .5) for k in c), fill_bot=tuple(int(k * .2) for k in c), radius=50, bw=12 if state == "correct" else 7)
    col = (150, 140, 180) if state == "dim" else (255, 255, 255); d = ImageDraw.Draw(img); cx, cy = 28 + 105, 28 + h / 2
    if vrai: d.line([(cx - 38, cy + 2), (cx - 10, cy + 32), (cx + 42, cy - 34)], fill=col, width=20, joint="curve")
    else:
        for s in (1, -1): d.line([(cx - 34, cy - 34 * s), (cx + 34, cy + 34 * s)], fill=col, width=20)
    d.text((28 + 345, cy), "VRAI" if vrai else "FAUX", font=ui.font(108, 900), fill=col, anchor="mm"); return img


def frame_img(im, border):
    """Écran 1000x600 avec bordure lumineuse."""
    p = 28; out = Image.new("RGBA", (1000 + 2 * p, 600 + 2 * p)); box = (p, p, p + 1000, p + 600)
    out.alpha_composite(ui.glow_layer(out.size, lambda d: d.rounded_rectangle(box, 40, outline=border + (255,), width=20), 14))
    m = Image.new("L", (1000, 600)); ImageDraw.Draw(m).rounded_rectangle((0, 0, 999, 599), 40, fill=255); out.paste(im, (p, p), m)
    ImageDraw.Draw(out).rounded_rectangle(box, 40, outline=border + (255,), width=8); return out


def pill(text, col):
    img = Image.new("RGBA", (560, 120)); d = ImageDraw.Draw(img); d.rounded_rectangle((12, 12, 548, 108), 48, fill=col + (255,), outline=(255, 255, 255, 255), width=5)
    f = ui.font(52, 900); s = 52
    while d.textlength(text, font=f) > 490: s -= 2; f = ui.font(s, 900)
    d.text((280, 60), text, font=f, fill=(255, 255, 255), anchor="mm"); return img


def lock_card():
    img = ui.panel(620, 560, border=(255, 200, 70), fill_top=(90, 30, 110), fill_bot=(30, 10, 60), radius=60); d = ImageDraw.Draw(img); c = 338
    d.arc((c - 95, 70, c + 95, 270), 180, 360, fill=(255, 225, 110), width=34); d.rectangle((c - 95, 168, c - 61, 240), fill=(255, 225, 110)); d.rectangle((c + 61, 168, c + 95, 240), fill=(255, 225, 110))
    d.rounded_rectangle((c - 140, 225, c + 140, 420), 34, fill=(255, 190, 40)); d.ellipse((c - 28, 282, c + 28, 338), fill=(70, 25, 90)); d.polygon([(c - 14, 325), (c + 14, 325), (c + 24, 385), (c - 24, 385)], fill=(70, 25, 90))
    ui.text_center(img, "QUESTION 30", ui.font(78, 900), c, 508, glow=(255, 120, 40)); return img


class LivesTimeline(LongTimeline):
    def __init__(self, quiz, renderer, voiced=True):
        hearts.add_props(renderer); self.allq = quiz["questions"]
        super().__init__(dict(quiz, manches=[{"theme": "electrique"}]), renderer, voiced)

    def wt(self, key, start, word, nth=0, default=1.0):
        """Instant où `word` est prononcé dans la réplique `key`."""
        w = [a for a, b, x in self.voice[key]["words"] if x.lower().strip(" ,.!?").startswith(word)]
        return start + (w[nth] if len(w) > nth else default)

    def _build(self):
        V = self.voice; self.lines, self.poses, self.cams, self.ui_ev, self.sfx, self.blocks = [], [], [], [], [], []
        self.rng = rng = random.Random(22); self.entrance = "walk"; self.stance = 0.118
        self.moves, self.spins, self.jumps, self.ball_windows = [(0.05, 1.35, -1.8, 0.0)], [], [], []
        self.segs, self.theme_spans, self.dark_spans = [], [(0.0, "aucun")], []
        # --- teaser
        a0 = getattr(self, "A0", 0.45); d = V["intro"]["dur"]; self.lines.append((a0, "intro", a0 + d))
        self.t_lock = self.wt("intro", a0, "question", 0, 6) - 0.35; self.t_surv = self.wt("intro", a0, "survivre", 0, 9) - 0.7
        self.intro_end = a0 + d + 0.5; IE = self.intro_end
        self.poses += [(0.0, "idle", .2), (1.2, "present", .35), (3.6, "point_cam", .3), (self.t_lock, "suspense", .3), (self.t_surv, "point_cam", .3)]
        self.cams += [(0.0, (0, 2.6, 6.4), (0, 1.5, 0), 48), (1.3, (.1, 1.8, 3.7), (0, 1.55, 0), 46), (self.t_lock, (-.3, 1.7, 3.2), (0, 1.55, 0), 45), (IE, (.2, 1.7, 2.8), (0, 1.57, 0), 45)]
        self.sfx += [(0.0, "boom"), (.05, "whoosh"), (.3, "sparkle"), (self.t_lock, "boom"), (self.t_surv, "boom"), (self.t_surv, "whoosh")]
        self.dark_spans.append((0.0, IE, 0.62)); self.hook2_t = self.t_surv
        # --- règles
        b0 = IE + 0.35; d = V["rules"]["dur"]; self.lines.append((b0, "rules", b0 + d)); self.rules = (IE, b0 + d + 0.55)
        self.t_h = [b0 + 0.1 + k * 0.28 for k in range(3)]
        self.t_1 = self.wt("rules", b0, "une", 0, 1.6); self.t_3 = self.wt("rules", b0, "trois", 1, 3.6); self.t_go = self.wt("rules", b0, "parti", 0, 6) - 0.25
        self.poses += [(IE, "present", .3), (self.t_1, "explain", .35), (self.t_3, "suspense", .3), (self.t_go - .9, "point_cam", .3), (self.t_go, "celebrate_v", .25)]
        self.jumps.append(self.t_go + .05)
        self.cams += [(IE + .1, (0, 2.0, 4.7), (0, 1.6, 0), 47), (self.rules[1], (.2, 1.8, 3.9), (0, 1.6, 0), 46)]
        self.sfx += [(IE, "whoosh")] + [(t + .3, "boom") for t in self.t_h] + [(self.t_1, "pop"), (self.t_3, "boom"), (self.t_go, "applause")]
        S = self.rules[1]; sides = [(-1.0, 1), (1.0, 1), (0.0, .6), (-.7, 1), (.8, .8)]; self.pal = [(0.0, "danger"), (IE, "intro")]; n = 0; self.final_t = 1e9
        for st in self.q["steps"]:
            k = st["kind"]
            if k in ("manche", "bonus_in", "line"):
                md = V[st["line"]]["dur"]; t0 = S; t1 = t0 + .45 + md + (.5 if k == "manche" else .3)
                if k == "manche": self.theme_spans.append((t0, st["theme"])); self.pal.append((t0, st["pal"]))
                if k == "bonus_in": self.pal.append((t0, "gold")); self.sfx.append((t0 + .15, "sparkle"))
                if st.get("dark"): self.dark_spans.append((t0, None, .58)); self.final_t = t0
                self.lines.append((t0 + .45, st["line"], t0 + .45 + md)); self.segs.append((t0, t1, k, st))
                self.poses += [(t0 + .05, "present", .35), (t0 + .9, "point_cam", .3), (t1 - .5, "idle", .4)]
                self.cams += [(t0, (0, 2.8, 6.4), (0, 1.5, 0), 50), (t0 + .8, (.2, 2.0, 4.5), (0, 1.52, 0), 47)]
                self.sfx += [(t0, "boom"), (t0 + .02, "whoosh")]; S = t1; continue
            i = st["i"]; qq = self.allq[i]; bon = k == "bonus"; CD = st["cd"]; qd, rd = V[st["ql"]]["dur"], V[st["rl"]]["dur"]
            vq = S + .05; pt = S + .5 if not bon else S + .15; na = 2 if qq["type"] == "tf" else 4
            at = [pt + .4 + j * .15 for j in range(na)]; C = max(at[-1] + .55, vq + qd + .1); R = C + CD + .1; vr = R + .15
            E = max(R + 2.7, vr + rd + .4); pal = "gold" if bon else st["pal"]
            if not bon: self.pal.append((S, pal))
            self.blocks.append(dict(i=i, S=S, vq=vq, panel=pt, ans=at, C=C, R=R, vr=vr, E=E, pal=pal, n=30, cd=float(CD), bonus=bon, q=qq, tag=qq["tag"]))
            self.lines += [(vq, st["ql"], C - .05), (vr, st["rl"], E - .2)]
            cel = rng.choice(["celebrate", "celebrate_v"]); (self.spins if rng.random() < .3 else self.jumps).append(R + .75)
            px = self.moves[-1][3]; nx = rng.choice([v for v in (-.22, -.1, 0.0, .12, .22) if abs(v - px) > .15]); self.moves.append((S - .05, S + .75, px, nx))
            self.poses += [(S + .05, rng.choice(["point_up", "present", "point_cam"]), .35), (pt + .9, "explain", .45), (C - .3, "point_cam", .3), (C + .5, rng.choice(["think", "suspense"]), .4)]
            if CD > 6: self.poses += [(C + 3.4, "think", .5)]
            self.poses += [(C + CD - 1.4, "suspense", .4), (R - .05, "point_answer", .22), (R + .75, cel, .3), (R + 2.0, "explain", .5), (E - .35, "idle", .35)]
            sx, _ = sides[n % 5]; n += 1
            self.cams += [(S, (sx * 2, 2.3, 4.6), (0, 1.5, 0), 48), (S + .9, (sx * .5, 1.7, 3.4), (0, 1.53, 0), 46), (C, (sx * .25, 1.65, 3.2), (0, 1.53, 0), 46),
                          (C + CD, (sx * .05, 1.65, 2.6), (0, 1.56, 0), 44), (R + .35, (-sx * .35, 1.62, 3.3), (0, 1.52, 0), 47), (E - .15, (-sx * 1.2, 1.75, 3.8), (0, 1.5, 0), 47)]
            self.sfx += [(S, "whoosh"), (pt, "whoosh_soft")] + [(t, "pop") for t in at] + [(C + j, "tick") for j in range(int(CD))] + [(C + CD - 2, "drumroll"), (R, "ding"), (R + .05, "applause")]
            if S > self.final_t: self.sfx += [(C + j, "heartbeat") for j in range(int(CD))]
            else: self.sfx.append((R + .9, "sparkle" if bon else "lose"))
            S = E
            if bon: self.pal.append((S, "intro"))
        a, _, e = self.dark_spans[-1]; self.dark_spans[-1] = (a, S, e)
        # --- conclusion
        O = self.outro_start = S; self.theme_spans.append((O, "fete")); self.pal.append((O, "intro")); px = self.moves[-1][3]
        if abs(px) > .01: self.moves.append((O - .05, O + .7, px, 0.0))
        od = V["outro"]["dur"]; self.wave_t = O + od - .8; self.lines.append((O + .35, "outro", O + .35 + od))
        self.t_sub = self.wt("outro", O + .35, "abonne", 0, od - 2.5) - .2
        self.poses += [(O, "celebrate_v", .4), (O + 1.6, "point_cam", .35), (O + 3.4, "explain", .4), (self.t_sub, "welcome", .35), (self.wave_t, "wave", .35)]; self.jumps.append(O + .2)
        self.cams += [(O, (0, 2.4, 5.6), (0, 1.5, 0), 48), (O + 1.6, (.3, 1.8, 3.7), (0, 1.55, 0), 46), (O + od + 3, (-.2, 1.9, 4.6), (0, 1.5, 0), 47)]
        self.sfx += [(O, "whoosh"), (O + .1, "boom"), (O + .3, "applause"), (self.t_sub, "pop")]
        self.duration = O + od + 5.0; self.sfx.append((self.duration - 1.4, "outro_hit")); self._finish_lines()

    def _textures(self):
        r = self.r; cols = [(255, 80, 200), (80, 200, 255), (255, 170, 60), (140, 120, 255), (90, 255, 180), (255, 90, 120)]
        for k, kd in enumerate(["q", "q", "bars", "lines", "q", "bars"]): r.texture(f"scr{k}", ui.screen_tex(kd, cols[k]))
        r.texture("logo", ui.logo("LE GRAND QUIZ")); r.texture("lock", lock_card())
        q30 = self.allq[29]["q"]; r.texture("teaser", qpanel("QUESTION 30", q30, RED, border=(255, 90, 90)))
        r.texture("surv", ui.big_text("SURVIVRAS-TU ?", 120, glow=(255, 30, 60), h=230)); r.texture("trente", ui.big_text("30 QUESTIONS • 3 VIES", 76, fill=(255, 225, 60), glow=(255, 60, 30), h=180))
        r.texture("ru0", ui.big_text("3 VIES", 170, glow=(255, 30, 70), h=260)); r.texture("ru1", ui.title_card("1 erreur = −1 vie")); r.texture("ru2", ui.big_text("3 ERREURS : ÉLIMINÉ !", 84, fill=(255, 90, 90), glow=(255, 0, 30), h=200))
        for k in range(1, 11): r.texture(f"cd{k}", ui.countdown_number(k))
        for s in ("on", "off", "gold"): r.texture("h_" + s, hearts.flat(s))
        r.texture("p_lose", pill("FAUX ? −1 VIE", RED)); r.texture("p_win", pill("JUSTE ? +1 VIE", (30, 175, 90))); r.texture("p_out", pill("FAUX ? ÉLIMINÉ !", (190, 10, 30))); r.texture("p_mort", pill("MORT SUBITE", (190, 10, 30))); r.texture("p_vies", pill("COMPTE TES VIES", (90, 50, 190)))
        for j, (t0, t1, k, st) in enumerate(self.segs):
            r.texture(f"st{j}", ui.big_text(st["title"], 130, glow=(255, 150, 30) if k == "bonus_in" else (255, 80, 200), fill=(255, 235, 140) if k == "bonus_in" else (255, 255, 255), h=230))
            r.texture(f"ss{j}", ui.big_text(st["sub"], 84, fill=(255, 225, 60), glow=(255, 60, 30), h=200))
        for b in self.blocks:
            i, qq = b["i"], b["q"]; c = GOLD if b["bonus"] else (RED if b["S"] > self.final_t else PINK); h = 170 if qq["type"] == "img" else 380; bd = (255, 200, 70) if b["bonus"] else (90, 220, 255)
            r.texture(f"q{i}", qpanel(b["tag"], qq["q"], c, h, bd)); r.texture(f"x{i}", qpanel(b["tag"], qq["explain"], c, h, bd)); r.texture(f"qn{i}", ui.big_text(b["tag"], 120, glow=(255, 80, 200), h=220))
            if qq["type"] == "tf":
                for k in (0, 1):
                    for s in ("normal", "correct", "dim"): r.texture(f"tf{k}{s}", tf_panel(k == 0, s))
            else:
                for k, L in enumerate("ABCD"):
                    for s in ("normal", "correct", "dim"): r.texture(f"a{i}{L}{s}", ui.answer_panel_big(L, qq["choices"][k], s))
            if qq["type"] == "img":
                im = Image.open(f"{ROOT}/assets/mystere/{qq['img']}.png").convert("RGBA")
                for k, bl in enumerate((75, 60, 47, 36, 27, 19, 12, 6)): r.texture(f"im{i}_{k}", frame_img(im.filter(ImageFilter.GaussianBlur(bl * (.4 if qq["img"] == "map_152" else 1))), bd))
                r.texture(f"im{i}_r", frame_img(Image.open(f"{ROOT}/assets/mystere/{qq['img']}_r.png").convert("RGBA"), (90, 255, 140)))
        r.texture("grid", score_grid(self.q["score_grid"])); o = self.q["outro"]
        r.texture("o1", ui.big_text(o[0], 96, glow=(255, 80, 200), h=240)); r.texture("o3", ui.big_text(o[1], 60, fill=(255, 235, 140), glow=(255, 120, 40), w=1500, h=200))

    def palette(self, t):
        cur = prev = self.pal[0][1]; ts = 0.0
        for st, nm in self.pal:
            if t >= st: prev, cur, ts = cur, nm, st
        k = ease((t - ts) / .8); A, B = PALETTES[prev], PALETTES[cur]; mix = lambda a, c: tuple(np.array(a) * (1 - k) + np.array(c) * k)
        return {x: ([mix(a, c) for a, c in zip(A[x], B[x])] if x == "beams" else mix(A[x], B[x])) for x in A}

    def frame(self, t):
        b = self._block_at(t); TL.CD = b["cd"] if b else 7.0
        F = super().frame(t); F["props"] = list(F["props"]) + self.hearts3d(t); return F

    def hearts3d(self, t):
        """Coeurs 3D sur le plateau : règles, rattrapages, survivant."""
        P = []; a, z = self.rules
        if a <= t < z + .4:
            out = ease((t - z) / .4)
            for k, th in enumerate(self.t_h):
                u = t - th
                if u < 0: continue
                y = 2.05 + 2.2 * max(0, 1 - u / .35) ** 2 + .16 * abs(math.sin(min(u, 1.2) * 8)) * math.exp(-u * 4) + .03 * math.sin(t * 2 + k) + 2 * out
                x = .72 + k * .66; yaw = 14 * math.sin(t * 1.6 + k)
                lost = (k == 2 and t >= self.t_1) or (t >= self.t_3 + .12 * (2 - k) and t < self.t_go - .15)
                if lost:
                    t_l = self.t_1 if k == 2 and t < self.t_3 else self.t_3 + .12 * (2 - k); o = ease_out_back(min(1, (t - t_l) / .25)); P += hearts.broken(x, y, .1, .26, yaw * .4, 0, "off", 9 * o, .09 * o)
                else: P += hearts.whole(x, y, .1, .26 * (1 + .06 * max(0, math.sin(t * 6))), yaw)
        for t0, t1, k, st in self.segs:
            if k == "bonus_in" and t0 <= t < t1 + .3:
                u = (t - t0) / max(.1, t1 - t0 - .5); s = .3 * ease_out_back(min(1, (t - t0) / .4)) * (1 - ease((t - t1) / .3)); 
                if u < .55: o = 1 - ease(u / .55); P += hearts.broken(1.12, 2.2, .1, s, 10 * math.sin(t * 3), 0, "on", 14 * o, .14 * o)
                else: P += hearts.whole(1.12, 2.2, .1, s * (1 + .08 * math.sin(t * 9)), 200 * max(0, .8 - u), 0, "gold")
        for b in self.blocks:
            if b["bonus"] and b["R"] <= t < b["E"] + .2:
                u = t - b["R"]; P += hearts.whole(-.55, 1.3 + .75 * ease(u / .8), .1, .17 * min(1, u / .3) * (1 - ease((t - b["E"]) / .2)), 360 * ease(u / 1.4), 0, "gold")
        return [(n, m) for n, m in P if abs(m[0, 0]) + abs(m[0, 2]) > 1e-4]

    def ui(self, t):
        E = []; X = .66
        def pop(t0, t1, el, kind="pop"):
            if not t0 <= t < t1 + .3: return
            a = t - t0
            if kind == "flipx": el["rx"] = (1 - ease_out_back(a / .5, 1.4)) * 90; al = min(1., a / .2)
            elif kind == "flipy": k = ease_out_back(a / .45, 2.); el["ry"] = (1 - k) * -100; el["scale"] = el.get("scale", 1) * (.6 + .4 * k); al = min(1., a / .15)
            else: k = ease_out_back(a / .4, 2.2); el["scale"] = el.get("scale", 1.) * (.2 + .8 * k); al = min(1., a / .15)
            if t > t1: o = ease((t - t1) / .3); al *= 1 - o; el["cy"] -= .05 * o
            el["alpha"] = al * el.get("alpha", 1.); E.append(el)
        sh = lambda t0: 2.5 * math.sin(t * 53) * max(0., 1 - (t - t0) / .35) if t >= t0 else 0.
        IE = self.intro_end
        pop(.5, self.t_lock - .1, dict(tex="teaser", cx=X, cy=.42, w=.56, z=.03 * math.sin(t * 1.7)), "flipx")
        pop(self.t_lock, self.t_surv - .15, dict(tex="lock", cx=X, cy=.47, w=.36, rz=sh(self.t_lock)))
        pop(self.t_surv, IE - .2, dict(tex="surv", cx=X, cy=.4, w=.62, rz=sh(self.t_surv), scale=1 + .03 * math.sin(t * 8))); pop(self.t_surv + .35, IE - .2, dict(tex="trente", cx=X, cy=.6, w=.56))
        a, z = self.rules
        pop(self.t_h[0], self.t_1 - .15, dict(tex="ru0", cx=X, cy=.62, w=.55)); pop(self.t_1, self.t_3 - .15, dict(tex="ru1", cx=X, cy=.62, w=.52), "flipx"); pop(self.t_3, z - .1, dict(tex="ru2", cx=X, cy=.62, w=.58, rz=sh(self.t_3)))
        for j, (t0, t1, k, st) in enumerate(self.segs):
            dy = .22 if k == "bonus_in" else 0
            pop(t0 + .1, t1 - .15, dict(tex=f"st{j}", cx=X, cy=.36 + dy, w=.55, rz=sh(t0 + .1))); pop(t0 + .5, t1 - .15, dict(tex=f"ss{j}", cx=X, cy=.54 + dy, w=.52, scale=1 + .03 * math.sin(t * 7)), "flipx")
        for b in self.blocks:
            if not b["S"] - .1 <= t < b["E"] + .4: continue
            i, qq, CD, tp = b["i"], b["q"], b["cd"], b["q"]["type"]
            if not b["bonus"]: pop(b["S"] + .02, b["panel"] - .12, dict(tex=f"qn{i}", cx=X, cy=.3, w=.48))
            qy, xt, end = .118 if tp == "img" else .235, b["R"] + 1.1, b["E"] - .22; zz = .03 * math.sin(t * 1.7)
            if t < xt: pop(b["panel"], end, dict(tex=f"q{i}", cx=X, cy=qy, w=.5, z=zz), "flipx")
            else: pop(xt, end, dict(tex=f"x{i}", cx=X, cy=qy, w=.5, z=zz), "flipx")
            if tp == "img":
                u = 0 if t < b["C"] else (t - b["C"]) / CD * 7.99; k = min(7, int(u)); fr = u - k
                el = dict(tex=f"im{i}_r" if t >= b["R"] else f"im{i}_{k}", cx=X, cy=.41, w=.335, z=zz)
                if t >= b["R"]: el["scale"] = 1 + .1 * math.sin(min((t - b["R"]) / .35, 1) * math.pi)
                pop(b["panel"] + .15, end, el, "flipy")
                if b["C"] <= t < b["R"] and k < 7 and fr > .5: E.append(dict(el, tex=f"im{i}_{k + 1}", alpha=(fr - .5) * 2))
            pos = [(.528, .58), (.808, .58), (.528, .775), (.808, .775)]
            if tp == "img": pos = [(.528, .71), (.808, .71), (.528, .88), (.808, .88)]
            if tp == "tf": pos = [(.515, .65), (.805, .65)]
            for k, p in enumerate(pos):
                s = "normal"; el = dict(cx=p[0], cy=p[1], w=.285 if tp == "tf" else .27, z=.02 * math.sin(t * 2 + k))
                if t >= b["R"]:
                    s = "correct" if k == qq["answer"] else "dim"
                    if s == "correct": d = t - b["R"]; el["scale"] = 1 + .14 * math.sin(min(d / .35, 1) * math.pi) + .03 * math.sin(t * 6) * (d > .35); el["gain"] = 1 + .6 * max(0, 1 - d / .6)
                    else: el["scale"] = .94
                elif t >= b["C"] + CD - 1: el["z"] += .015 * math.sin(t * 40 + k)
                el["tex"] = f"tf{k}{s}" if tp == "tf" else f"a{i}{'ABCD'[k]}{s}"; pop(b["ans"][k], end - .04 * k, el, "flipy")
            if b["C"] <= t < b["C"] + CD:
                u = t - b["C"]; m = int(CD) - int(u); f = u - int(u)
                E.append(dict(tex=f"cd{m}", cx=.955, cy=.4, w=.075, scale=(1 + .25 * max(0, 1 - f / .25)) * min(1, u / .2 + .3), mode=1, prog=1 - u / CD, col=(1., .6, .15) if m > 2 else (1., .2, .2), alpha=1.))
        # compteur de vies (rappel)
        t0 = self.rules[1]
        if t0 <= t < self.outro_start:
            b = self._block_at(t); fin = t >= self.final_t; rv = b and t >= b["R"] + .5; ap = min(1, (t - t0) / .3)
            if not fin:
                for k in range(3):
                    tex, sc = "h_on", 1 + .04 * math.sin(t * 3 + k)
                    if k == 2 and rv:
                        bl = math.sin((t - b["R"]) * 14) > 0; tex = ("h_gold" if bl else "h_on") if b["bonus"] else ("h_off" if bl else "h_on"); sc *= 1.12
                    E.append(dict(tex=tex, cx=.055 + k * .058, cy=.1, w=.068, scale=sc * ap, alpha=ap))
            elif not rv: E.append(dict(tex="p_mort", cx=.12, cy=.09, w=.2, scale=1 + .04 * math.sin(t * 6), alpha=min(1, (t - self.final_t) / .3)))
            if rv:
                u = min(1, (t - b["R"] - .5) / .25); y = .09 if fin else .215
                E.append(dict(tex="p_out" if fin else ("p_win" if b["bonus"] else "p_lose"), cx=.12, cy=y, w=.2, scale=.4 + .6 * ease_out_back(u, 2), alpha=u * min(1, max(0, (b["E"] - t) / .2))))
        O = self.outro_start; D = self.duration + 1
        pop(O + .25, D, dict(tex="o1", cx=X, cy=.13, w=.55)); pop(O + 1.5, D, dict(tex="grid", cx=X, cy=.5, w=.46), "flipx"); pop(self.t_sub, D, dict(tex="o3", cx=X, cy=.87, w=.66, scale=1 + .02 * math.sin(t * 7)))
        return E
