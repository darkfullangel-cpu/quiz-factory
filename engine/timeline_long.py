"""QUIZ FACTORY - format long horizontal (16:9) : « Le Grand Quiz ».

Reprend tout le moteur des Shorts (presentateur, plateau, decors, effets, synchro labiale)
mais organise la video en manches, avec transitions, finale et grille des scores.
Le presentateur est cadre a gauche, la question et les reponses a droite.

Le quiz JSON contient en plus :
  "manches": [{"title": "MANCHE 1", "sub": "ÉCHAUFFEMENT", "theme": "fete", "line": "m1",
               "q": [0, 9], "after": "t1", "after_text": "PLUS DE 8 ? TU ES CHAUD !"}, ...]
  (q = premiere et derniere question, incluses ; "dark": true pour la finale)
"""
import math
import numpy as np
from PIL import Image, ImageDraw

from . import timeline as TL
from . import ui
from .timeline import Timeline, ease, ease_out_back, ease_out

TL.CD = 7.0          # 7 s de reflexion : on joue souvent a plusieurs devant la tele
CD = TL.CD
CAM_SHIFT = 0.30     # decalage lateral de la camera (x distance) : presentateur a gauche


def score_grid(rows):
    w, h = 900, 120 * len(rows) + 40
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cols = [(120, 200, 255), (120, 255, 170), (255, 200, 80), (255, 90, 200)]
    f1, f2 = ui.font(56), ui.font(56, 700)
    for k, (rng, label) in enumerate(rows):
        y = 20 + k * 120
        c = cols[k % len(cols)]
        d.rounded_rectangle((10, y, w - 10, y + 100), 30, fill=(20, 10, 50, 225), outline=c + (255,), width=6)
        d.text((50, y + 50), rng, font=f1, fill=(255, 255, 255), anchor="lm")
        d.text((w - 50, y + 50), label, font=f2, fill=c, anchor="rm")
    return img


class LongTimeline(Timeline):
    def __init__(self, quiz, renderer, voiced=True):
        self.manches = quiz["manches"]
        super().__init__(quiz, renderer, compact=True, voiced=voiced)

    # ----------------------------------------------------------- decoupage
    def _build(self):
        V = self.voice
        import random
        self.lines, self.poses, self.cams, self.ui_ev, self.sfx, self.blocks = [], [], [], [], [], []
        self.rng = random.Random(sum(ord(c) * (i + 1) for i, c in enumerate(self.q.get("title", "quiz"))))
        rng = self.rng
        self.entrance = "walk"
        self.stance = rng.uniform(0.105, 0.13)
        self.moves, self.spins, self.jumps, self.ball_windows = [], [], [], []
        self.moves.append((0.05, 1.35, -1.8, 0.0))
        self.segs = []            # (t0, t1, kind, data) : manches, transitions
        self.theme_spans = []     # (t0, theme)
        self.dark_spans = []      # (t0, t1, exposition)
        # INTRO
        idur = V["intro"]["dur"]
        self.lines.append((0.5, "intro", 0.5 + idur))
        self.poses += [(0.0, "idle", 0.2), (1.4, "welcome", 0.3), (4.0, "explain", 0.4), (7.5, "point_cam", 0.3),
                       (10.0, "present", 0.4), (0.5 + idur - 0.6, "celebrate_v", 0.3)]
        self.cams += [(0.0, (0.0, 2.6, 6.4), (0, 1.5, 0), 48), (1.4, (0.1, 1.85, 4.0), (0, 1.55, 0), 46),
                      (6.0, (-0.4, 1.75, 3.4), (0, 1.55, 0), 45), (0.5 + idur, (0.3, 1.8, 3.6), (0, 1.55, 0), 46)]
        self.sfx += [(0.0, "boom"), (0.05, "whoosh"), (0.25, "sparkle"), (0.5 + idur - 0.5, "applause")]
        iw = V["intro"]["words"]; k2 = self.q.get("hook2_word", 4)
        self.hook2_t = 0.5 + iw[k2][0] - 0.05 if len(iw) > k2 else 2.0
        self.jumps.append(0.5 + idur - 0.45)
        self.intro_end = 0.5 + idur + 0.4
        self.theme_spans.append((0.0, self.manches[0]["theme"]))
        S = self.intro_end
        sides = [(-1.0, 1.0), (1.0, 1.0), (0.0, 0.6), (-0.7, 1.0), (0.8, 0.8)]
        n_q = len(self.q["questions"])
        for mi, M in enumerate(self.manches):
            # --- annonce de la manche
            md = V[M["line"]]["dur"]
            t0 = S
            self.theme_spans.append((t0, M["theme"]))
            self.lines.append((t0 + 0.6, M["line"], t0 + 0.6 + md))
            t1 = t0 + 0.6 + md + 0.5
            self.segs.append((t0, t1, "manche", mi))
            if M.get("dark"):
                self.dark_spans.append((t0, None, 0.55))
            self.poses += [(t0 + 0.05, "present", 0.35), (t0 + 0.9, "point_cam", 0.3), (t1 - 0.6, "idle", 0.4)]
            self.cams += [(t0, (0.0, 3.0, 7.0), (0, 1.5, 0), 50), (t0 + 0.8, (0.2, 2.1, 4.8), (0, 1.5, 0), 47)]
            self.sfx += [(t0, "boom"), (t0 + 0.02, "whoosh"), (t0 + 0.3, "sparkle")]
            S = t1
            # --- questions
            q0, q1 = M["q"]
            for i in range(q0, q1 + 1):
                qq = self.q["questions"][i]
                qk, rk = f"q{i + 1}", f"r{i + 1}"
                qd, rd = V[qk]["dur"], V[rk]["dur"]
                vq = S + 0.05
                panel_t = S + 0.55
                ans_t = [panel_t + 0.45 + k * 0.18 for k in range(4)]
                C = max(ans_t[-1] + 0.75, vq + qd + 0.15)
                R = C + CD + 0.15
                vr = R + 0.2
                E = max(R + 3.4, vr + rd + 0.45)
                b = dict(i=i, S=S, vq=vq, panel=panel_t, ans=ans_t, C=C, R=R, vr=vr, E=E, pal=qq["palette"], n=n_q)
                self.blocks.append(b)
                self.lines += [(vq, qk, C - 0.1), (vr, rk, E - 0.3)]
                point_v = rng.choice(["point_up", "present", "point_cam"])
                cel_v = rng.choice(["celebrate", "celebrate_v", "celebrate_spin", "celebrate_jump"])
                cel_pose = {"celebrate": "celebrate", "celebrate_v": "celebrate_v", "celebrate_spin": "celebrate",
                            "celebrate_jump": "celebrate_v"}[cel_v]
                if cel_v == "celebrate_spin":
                    self.spins.append(R + 0.75)
                else:
                    self.jumps.append(R + 0.75)
                prev_x = self.moves[-1][3] if self.moves else 0.0
                new_x = rng.choice([v for v in (-0.22, -0.1, 0.0, 0.12, 0.22) if abs(v - prev_x) > 0.15])
                self.moves.append((S - 0.05, S + 0.75, prev_x, new_x))
                wait = rng.choice(["think", "suspense"])
                self.poses += [(S + 0.05, point_v, 0.35), (panel_t + 0.9, "explain", 0.45),
                               (ans_t[-1] - 0.1, "point_cam", 0.3), (C + 0.5, wait, 0.4), (C + 3.2, "think", 0.5),
                               (C + CD - 1.6, "suspense", 0.45),
                               (R - 0.05, "point_answer", 0.22), (R + 0.75, cel_pose, 0.3), (R + 2.2, "explain", 0.5),
                               (E - 0.4, "idle", 0.4)]
                sx, h = sides[i % len(sides)]
                self.cams += [(S, (sx * 2.0, 2.3, 4.6), (0, 1.5, 0), 48),
                              (S + 0.9, (sx * 0.5, 1.7, 3.4), (0, 1.53, 0), 46),
                              (C, (sx * 0.25, 1.65, 3.2), (0, 1.53, 0), 46),
                              (C + CD, (sx * 0.05, 1.65, 2.7), (0, 1.56, 0), 44),
                              (R + 0.35, (-sx * 0.35, 1.62, 3.3), (0, 1.52, 0), 47),
                              (E - 0.2, (-sx * 1.2, 1.75, 3.8), (0, 1.5, 0), 47)]
                self.sfx += [(S, "whoosh"), (S + 0.05, "boom"), (panel_t, "whoosh")]
                self.sfx += [(t, "pop") for t in ans_t]
                self.sfx += [(C + k, "tick") for k in range(int(CD))]
                self.sfx += [(C + CD - 2.0, "drumroll"), (R, "ding"), (R + 0.05, "applause"), (R + 1.2, "whoosh_soft")]
                S = E
            # --- transition apres la manche
            if M.get("after"):
                ad = V[M["after"]]["dur"]
                t0 = S
                self.lines.append((t0 + 0.3, M["after"], t0 + 0.3 + ad))
                t1 = t0 + 0.3 + ad + 0.6
                self.segs.append((t0, t1, "after", mi))
                self.poses += [(t0, "welcome", 0.35), (t0 + 1.4, "celebrate_v", 0.3), (t0 + 2.4, "explain", 0.4),
                               (t1 - 0.5, "idle", 0.4)]
                self.jumps.append(t0 + 1.5)
                self.cams += [(t0, (0.0, 2.4, 5.6), (0, 1.5, 0), 48), (t0 + 1.0, (0.3, 1.8, 3.8), (0, 1.55, 0), 46)]
                self.sfx += [(t0, "whoosh"), (t0 + 0.1, "applause")]
                S = t1
        if self.dark_spans and self.dark_spans[-1][1] is None:
            a, _, e = self.dark_spans[-1]; self.dark_spans[-1] = (a, S, e)
        # OUTRO
        O = S
        self.theme_spans.append((O, self.manches[0]["theme"]))
        if self.moves and abs(self.moves[-1][3]) > 0.01:
            self.moves.append((O - 0.05, O + 0.7, self.moves[-1][3], 0.0))
        self.outro_start = O
        od = V["outro"]["dur"]
        self.wave_t = O + od - 1.0
        self.lines.append((O + 0.35, "outro", O + 0.35 + od))
        self.poses += [(O, "celebrate_v", 0.4), (O + 1.6, "welcome", 0.35), (O + 3.4, "explain", 0.4),
                       (O + 9.0, "celebrate", 0.35), (O + 11.0, "point_cam", 0.35), (O + od - 1.2, "wave", 0.35)]
        self.jumps.append(O + 9.1)
        self.cams += [(O, (0.0, 2.4, 5.6), (0, 1.5, 0), 48), (O + 1.6, (0.3, 1.8, 3.6), (0, 1.55, 0), 46),
                      (O + od - 1.0, (-0.2, 1.9, 4.6), (0, 1.5, 0), 47)]
        self.sfx += [(O, "whoosh"), (O + 0.1, "boom"), (O + 0.3, "applause"), (O + 9.0, "applause")]
        self.duration = O + od + 2.2
        self.sfx.append((self.duration - 1.2, "outro_hit"))
        self._finish_lines()

    def _finish_lines(self):
        """Syllabes (bouche), accents de parole, clignements : meme logique que les Shorts."""
        V = self.voice
        self.syl = []
        for st, key, end in self.lines:
            for (a, b, w) in V[key]["words"]:
                if st + b > end:
                    continue
                n = TL.syllables(w)
                for k in range(n):
                    s0 = st + a + (b - a) * k / n
                    s1 = st + a + (b - a) * (k + 1) / n
                    self.syl.append((s0, max(s1, s0 + 0.06), 0.55 + 0.4 * ((hash(w) >> k) % 7) / 6.0))
        self.word_starts = [st + a for st, key, end in self.lines for (a, b, w) in V[key]["words"] if len(w) > 3 and st + b <= end]
        self.speak_spans = [(st, min(end, st + V[key]["dur"])) for st, key, end in self.lines]
        rng = np.random.default_rng(7)
        self.blinks, t = [], 0.8
        while t < self.duration:
            self.blinks.append(t); t += rng.uniform(2.2, 4.5)

    def _textures(self):
        super()._textures()
        r = self.r
        for k in range(1, int(CD) + 1):
            r.texture(f"cd{k}", ui.countdown_number(k))
        for mi, M in enumerate(self.manches):
            r.texture(f"mt{mi}", ui.big_text(M["title"], 130, glow=(255, 80, 200), h=230))
            r.texture(f"ms{mi}", ui.big_text(M["sub"], 92, fill=(255, 225, 60), glow=(255, 60, 30), h=200))
            if M.get("after_text"):
                r.texture(f"ma{mi}", ui.title_card(M["after_text"]))
        r.texture("grid", score_grid(self.q["score_grid"]))
        # cases de reponse plus grandes (texte jusqu'a 54 pt, deux lignes si besoin)
        for i, qq in enumerate(self.q["questions"]):
            for k, L in enumerate("ABCD"):
                for st in ("normal", "correct", "dim"):
                    old = getattr(r, "textures", {}).pop(f"a{i}{L}{st}", None)
                    if old is not None:
                        old[0].release()
                    r.texture(f"a{i}{L}{st}", ui.answer_panel_big(L, qq["choices"][k], st))

    # ----------------------------------------------------------- utilitaires
    def theme_at(self, t):
        th = self.theme_spans[0][1]
        for t0, name in self.theme_spans:
            if t >= t0:
                th = name
        return th

    def exposure(self, t):
        e = 1.0
        for a, b, v in self.dark_spans:
            if a <= t < b:
                k = ease((t - a) / 0.8) * (1 - ease((t - b + 0.8) / 0.8))
                # la lumiere revient un peu pendant les revelations de la finale
                for bb in self.blocks:
                    if bb["R"] <= t < bb["E"]:
                        k *= 0.4
                e = 1.0 - (1.0 - v) * k
        return e

    def camera(self, t):
        c = super().camera(t)
        pos, tg = np.array(c["pos"]), np.array(c["target"])
        dist = float(np.linalg.norm(pos - tg))
        off = np.array([CAM_SHIFT * dist, 0.0, 0.0])
        return dict(pos=tuple(pos + off), target=tuple(tg + off), fov=c["fov"])

    def frame(self, t):
        self.theme = self.theme_at(t)
        F = super().frame(t)
        F["exposure"] = self.exposure(t)
        return F

    # ----------------------------------------------------------- interface (cote droit de l'ecran)
    def ui(self, t):
        E = []
        X = 0.66  # centre de la zone d'interface

        def pop(t0, t1, el, kind="pop"):
            if not (t0 <= t < t1 + 0.35):
                return
            a = (t - t0)
            if kind == "flipx":
                k = ease_out_back(a / 0.5, 1.4)
                el["rx"] = (1 - k) * 90; el["alpha"] = min(1.0, a / 0.2)
            elif kind == "flipy":
                k = ease_out_back(a / 0.45, 2.0)
                el["ry"] = (1 - k) * -100; el["scale"] = 0.6 + 0.4 * k; el["alpha"] = min(1.0, a / 0.15)
            else:
                k = ease_out_back(a / 0.4, 2.2)
                el["scale"] = el.get("scale", 1.0) * (0.2 + 0.8 * k); el["alpha"] = min(1.0, a / 0.15)
            if t > t1:
                o = ease((t - t1) / 0.3)
                el["alpha"] = el.get("alpha", 1) * (1 - o)
                el["cy"] = el["cy"] - 0.05 * o
            E.append(el)

        shake = lambda t0: 2.5 * math.sin(t * 53) * max(0.0, 1 - (t - t0) / 0.35) if t >= t0 else 0.0
        ie = self.intro_end - 0.3
        pop(0.1, ie, dict(tex="hook1", cx=X, cy=0.3, w=0.6, rz=shake(0.1)), "pop")
        pop(self.hook2_t, ie, dict(tex="hook2", cx=X, cy=0.48, w=0.58, rz=shake(self.hook2_t),
                                   scale=1 + 0.04 * math.sin(t * 9)), "pop")
        pop(1.0, ie, dict(tex="logo", cx=X, cy=0.75, w=0.32), "pop")
        for (t0, t1, kind, mi) in self.segs:
            if kind == "manche":
                pop(t0 + 0.1, t1 - 0.2, dict(tex=f"mt{mi}", cx=X, cy=0.36, w=0.55, rz=shake(t0 + 0.1)), "pop")
                pop(t0 + 0.6, t1 - 0.2, dict(tex=f"ms{mi}", cx=X, cy=0.54, w=0.5,
                                             scale=1 + 0.03 * math.sin(t * 7)), "flipx")
            elif self.manches[mi].get("after_text"):
                pop(t0 + 0.3, t1 - 0.2, dict(tex=f"ma{mi}", cx=X, cy=0.45, w=0.52,
                                             scale=1 + 0.03 * math.sin(t * 6)), "flipx")
        for b in self.blocks:
            i = b["i"]
            if not (b["S"] - 0.1 <= t < b["E"] + 0.4):
                continue
            pop(b["S"] + 0.05, b["panel"] - 0.15, dict(tex=f"qn{i}", cx=X, cy=0.22, w=0.48), "pop")
            xt = b["R"] + 1.5
            if t < xt:
                pop(b["panel"], b["E"] - 0.25, dict(tex=f"q{i}", cx=X, cy=0.23, w=0.5, z=0.03 * math.sin(t * 1.7)), "flipx")
            else:
                pop(xt, b["E"] - 0.25, dict(tex=f"x{i}", cx=X, cy=0.23, w=0.5, z=0.03 * math.sin(t * 1.7)), "flipx")
            pos = [(0.528, 0.58), (0.808, 0.58), (0.528, 0.775), (0.808, 0.775)]
            ans = self.q["questions"][i]["answer"]
            for k, L in enumerate("ABCD"):
                st = "normal"
                el = dict(cx=pos[k][0], cy=pos[k][1], w=0.27, z=0.02 * math.sin(t * 2 + k))
                if t >= b["R"]:
                    st = "correct" if k == ans else "dim"
                    if k == ans:
                        d = t - b["R"]
                        el["scale"] = 1.0 + 0.14 * math.sin(min(d / 0.35, 1) * math.pi) + 0.03 * math.sin(t * 6) * (d > 0.35)
                        el["gain"] = 1.0 + 0.6 * max(0, 1 - d / 0.6)
                    else:
                        el["scale"] = 0.94
                elif t >= b["C"] + CD - 1.0:
                    el["z"] += 0.015 * math.sin(t * 40 + k)
                el["tex"] = f"a{i}{L}{st}"
                pop(b["ans"][k], b["E"] - 0.25 - 0.05 * k, el, "flipy")
            if b["C"] <= t < b["C"] + CD:
                el_t = t - b["C"]
                n = int(CD) - int(el_t)
                frac = el_t - int(el_t)
                sc = 1.0 + 0.25 * max(0, 1 - frac / 0.25)
                col = (1.0, 0.6, 0.15) if n > 2 else (1.0, 0.2, 0.2)
                E.append(dict(tex=f"cd{n}", cx=0.955, cy=0.4, w=0.075, scale=sc * min(1, (t - b["C"]) / 0.2 + 0.3),
                              mode=1, prog=1 - el_t / CD, col=col, alpha=1.0))
        # outro : score, grille, site, abonnement
        O = self.outro_start
        od = self.voice["outro"]["dur"]
        pop(O + 0.25, self.duration + 1, dict(tex="o1", cx=X, cy=0.13, w=0.55), "pop")
        pop(O + 2.2, O + 0.35 + self.q.get("outro_site_t", od - 5.5) - 0.3, dict(tex="grid", cx=X, cy=0.52, w=0.46), "flipx")
        ts = O + 0.35 + self.q.get("outro_site_t", od - 5.5)
        pop(ts, self.duration + 1, dict(tex="o4", cx=X, cy=0.55, w=0.52, scale=1 + 0.03 * math.sin(t * 6)), "flipx")
        pop(ts + 0.8, self.duration + 1, dict(tex="o3", cx=X, cy=0.74, w=0.52, scale=1 + 0.05 * math.sin(t * 7)), "pop")
        pop(self.duration - 1.6, self.duration + 1, dict(tex="logo", cx=X, cy=0.9, w=0.22), "pop")
        return E
