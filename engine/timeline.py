import os
"""QUIZ FACTORY - realisation automatique : decoupage, camera, jeu du presentateur,
synchro labiale (sur les timings de mots de la voix), interface animee, effets."""
import math
import re
import numpy as np
from .character import T, Ry
from . import ui

FPS = 30
CD = 3.0  # duree du compte a rebours (s)

# --------------------------------------------------------------- palettes par question
PALETTES = {
    "intro": dict(wall_a=(0.65, 0.2, 1.0), wall_b=(0.1, 0.55, 1.0), ring1=(0.3, 0.8, 1.0), ring2=(1.0, 0.3, 0.85),
                  beams=[(0.55, 0.3, 1.0), (0.2, 0.65, 1.0), (1.0, 0.3, 0.8), (1.0, 0.55, 0.2), (0.7, 0.7, 1.0), (0.3, 0.9, 1.0)],
                  rim1=(0.3, 0.8, 1.6), rim2=(1.6, 0.4, 1.2)),
    "neon": dict(wall_a=(1.0, 0.2, 0.75), wall_b=(0.25, 0.3, 1.0), ring1=(1.0, 0.35, 0.85), ring2=(0.3, 0.8, 1.0),
                 beams=[(1.0, 0.3, 0.8), (0.3, 0.4, 1.0), (0.8, 0.3, 1.0), (0.3, 0.8, 1.0), (1.0, 0.5, 0.9), (0.5, 0.4, 1.0)],
                 rim1=(0.4, 0.6, 1.8), rim2=(1.8, 0.35, 1.1)),
    "ocean": dict(wall_a=(0.1, 0.9, 0.8), wall_b=(0.15, 0.4, 1.0), ring1=(0.2, 1.0, 0.75), ring2=(0.3, 0.6, 1.0),
                  beams=[(0.2, 1.0, 0.8), (0.2, 0.5, 1.0), (0.4, 0.9, 1.0), (0.1, 0.8, 0.6), (0.6, 0.9, 1.0), (0.3, 0.6, 1.0)],
                  rim1=(0.2, 1.4, 1.3), rim2=(0.5, 0.6, 1.8)),
    "ice": dict(wall_a=(0.55, 0.85, 1.0), wall_b=(0.35, 0.4, 1.0), ring1=(0.6, 0.9, 1.0), ring2=(0.4, 0.55, 1.0),
                beams=[(0.7, 0.9, 1.0), (0.4, 0.6, 1.0), (0.9, 0.95, 1.0), (0.5, 0.8, 1.0), (0.6, 0.6, 1.0), (0.8, 0.9, 1.0)],
                rim1=(0.8, 1.3, 1.9), rim2=(0.6, 0.7, 1.8)),
    "pitch": dict(wall_a=(0.2, 1.0, 0.35), wall_b=(0.95, 0.95, 1.0), ring1=(0.3, 1.0, 0.45), ring2=(0.9, 0.95, 1.0),
                  beams=[(0.3, 1.0, 0.45), (0.9, 0.95, 1.0), (0.4, 0.9, 0.5), (0.7, 1.0, 0.7), (1.0, 1.0, 1.0), (0.3, 0.8, 0.4)],
                  rim1=(0.5, 1.6, 0.7), rim2=(1.3, 1.3, 1.5)),
    "royal": dict(wall_a=(0.95, 0.95, 1.0), wall_b=(0.55, 0.3, 1.0), ring1=(0.9, 0.9, 1.0), ring2=(0.6, 0.35, 1.0),
                  beams=[(1.0, 1.0, 1.0), (0.6, 0.35, 1.0), (0.85, 0.8, 1.0), (1.0, 0.85, 0.4), (0.7, 0.5, 1.0), (0.9, 0.9, 1.0)],
                  rim1=(1.4, 1.4, 1.7), rim2=(1.0, 0.5, 1.8)),
    "sky": dict(wall_a=(0.45, 0.8, 1.0), wall_b=(1.0, 0.85, 0.3), ring1=(0.5, 0.85, 1.0), ring2=(1.0, 0.85, 0.35),
                beams=[(0.5, 0.85, 1.0), (1.0, 0.85, 0.35), (0.7, 0.9, 1.0), (0.4, 0.7, 1.0), (1.0, 0.95, 0.6), (0.6, 0.8, 1.0)],
                rim1=(0.7, 1.3, 1.9), rim2=(1.7, 1.2, 0.4)),
    "gold": dict(wall_a=(1.0, 0.6, 0.15), wall_b=(0.9, 0.25, 0.5), ring1=(1.0, 0.7, 0.25), ring2=(1.0, 0.35, 0.55),
                 beams=[(1.0, 0.65, 0.25), (1.0, 0.4, 0.5), (1.0, 0.8, 0.4), (0.9, 0.4, 0.2), (1.0, 0.6, 0.6), (0.8, 0.5, 1.0)],
                 rim1=(1.7, 0.9, 0.4), rim2=(1.3, 0.4, 1.2)),
    "sunset": dict(wall_a=(1.0, 0.35, 0.55), wall_b=(1.0, 0.6, 0.2), ring1=(1.0, 0.4, 0.6), ring2=(1.0, 0.7, 0.3),
                   beams=[(1.0, 0.4, 0.6), (1.0, 0.65, 0.25), (1.0, 0.3, 0.8), (0.9, 0.5, 1.0), (1.0, 0.8, 0.4), (1.0, 0.45, 0.45)],
                   rim1=(1.8, 0.6, 0.9), rim2=(1.7, 1.0, 0.4)),
    "vice": dict(wall_a=(1.0, 0.2, 0.7), wall_b=(0.1, 0.9, 1.0), ring1=(1.0, 0.3, 0.75), ring2=(0.2, 0.95, 1.0),
                 beams=[(1.0, 0.3, 0.75), (0.2, 0.95, 1.0), (0.9, 0.4, 1.0), (0.3, 1.0, 0.85), (1.0, 0.5, 0.8), (0.4, 0.8, 1.0)],
                 rim1=(1.8, 0.4, 1.2), rim2=(0.3, 1.6, 1.8)),
    "lagoon": dict(wall_a=(0.1, 1.0, 0.85), wall_b=(1.0, 0.35, 0.6), ring1=(0.2, 1.0, 0.85), ring2=(1.0, 0.4, 0.65),
                   beams=[(0.2, 1.0, 0.85), (1.0, 0.4, 0.65), (0.4, 0.9, 1.0), (0.2, 0.8, 0.7), (1.0, 0.6, 0.8), (0.3, 1.0, 1.0)],
                   rim1=(0.3, 1.7, 1.4), rim2=(1.7, 0.5, 0.9)),
}

# --------------------------------------------------------------- poses du presentateur
BASE = dict(R_fwd=10, R_side=9, R_elbow=22, R_twist=0, R_wx=8, R_wz=0, R_wy=0, R_hand="open",
            L_fwd=22, L_side=12, L_elbow=112, L_twist=10, L_wx=-15, L_wz=0, L_wy=0, L_hand="mic",
            spine_x=0, spine_y=0, spine_z=0, head_x=-2, head_y=0, head_z=0,
            smile=0.55, brow_L=0.0, brow_R=0.0, brow_ang=0.0, mic_tilt=-10, look_up=0.0, crouch=0.02)


def P(**kw):
    d = dict(BASE); d.update(kw); return d


POSES = {
    "idle": P(),
    "welcome": P(R_fwd=35, R_side=58, R_elbow=28, R_twist=-30, R_wx=-10, R_wz=25, smile=1.0, brow_L=0.7, brow_R=0.7,
                 spine_x=-3, head_x=-6, head_z=4),
    "point_up": P(R_fwd=150, R_side=18, R_elbow=12, R_twist=0, R_wx=-10, R_hand="point", head_x=-14, head_y=-8,
                  spine_x=-4, spine_y=-6, smile=0.7, brow_L=0.6, brow_R=0.6, look_up=1.0),
    "point_cam": P(R_fwd=82, R_side=12, R_elbow=14, R_wx=-8, R_hand="point", spine_x=5, head_x=2, head_z=-5,
                   smile=0.85, brow_L=0.8, brow_R=0.2, brow_ang=4),
    "think": P(crouch=0.035, R_fwd=66, R_side=-24, R_elbow=138, R_twist=20, R_wx=35, R_hand="fist", head_z=8, head_x=4, head_y=8,
               smile=0.15, brow_L=0.9, brow_R=-0.3, brow_ang=6, spine_z=-3),
    "suspense": P(crouch=0.075, R_fwd=40, R_side=22, R_elbow=70, R_twist=40, R_wx=-20, R_hand="open", spine_x=9, head_x=6,
                  smile=0.35, brow_L=1.0, brow_R=1.0, L_fwd=18),
    "point_answer": P(crouch=0.045, R_fwd=58, R_side=32, R_elbow=6, R_wx=-6, R_hand="point", spine_x=6, head_x=10, head_y=-6,
                      smile=0.8, brow_L=0.5, brow_R=0.5),
    "celebrate": P(R_fwd=24, R_side=82, R_elbow=118, R_twist=88, R_wx=0, R_hand="fist", L_fwd=40, L_elbow=95,
                   head_x=-10, head_z=-4, smile=1.0, brow_L=1.0, brow_R=1.0, spine_x=-5),
    "explain": P(R_fwd=42, R_side=26, R_elbow=55, R_twist=-35, R_wz=30, R_wx=-12, R_hand="open", smile=0.75,
                 brow_L=0.3, brow_R=0.3, head_z=-3),
    "celebrate_v": P(R_fwd=25, R_side=150, R_elbow=15, R_twist=0, R_hand="fist", L_fwd=25, L_side=140, L_elbow=25,
                     L_twist=0, head_x=-12, smile=1.0, brow_L=1.0, brow_R=1.0, spine_x=-6, crouch=0.0),
    "present": P(R_fwd=95, R_side=45, R_elbow=25, R_twist=-40, R_wz=35, R_wx=-15, R_hand="open", head_y=-10, head_x=-8,
                 look_up=0.6, smile=0.8, brow_L=0.5, brow_R=0.5, spine_y=-8),
    "wave": P(R_fwd=22, R_side=76, R_elbow=95, R_twist=88, R_hand="open", R_wx=0, smile=1.0, brow_L=0.7, brow_R=0.7,
              head_z=5, head_x=-4),
}
NUM = [k for k, v in BASE.items() if not isinstance(v, str)]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out_back(x, s=1.7):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + x * x * ((s + 1) * x + s)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def noise(t, seed):
    return (math.sin(t * 1.3 + seed) * 0.5 + math.sin(t * 2.17 + seed * 2.3) * 0.3 + math.sin(t * 0.61 + seed * 4.1) * 0.2)


def syllables(word):
    return max(1, len(re.findall(r"[aeiouyàâéèêëîïôûùœæ]+", word.lower())))


class Timeline:
    def __init__(self, quiz, renderer, compact=True, voiced=False):
        from .props import theme_of
        self.theme = theme_of(quiz)
        self.compact = compact
        self.voiced = voiced
        self.q = quiz
        self.r = renderer
        self.voice = quiz["voice"]["lines"]
        self._build()
        self._textures()

    # ----------------------------------------------------------- decoupage
    def _build(self):
        V = self.voice
        self.lines = []      # (start, key)
        self.poses = []      # (time, pose, transition)
        self.cams = []       # (time, pos, target, fov)
        self.ui_ev = []
        self.sfx = []
        self.blocks = []
        # VARIANTES : chaque video a son propre jeu de scene (graine = titre du quiz)
        import random
        self.rng = random.Random(sum(ord(c) * (i + 1) for i, c in enumerate(self.q.get("title", "quiz"))))
        rng = self.rng
        self.entrance = self.q.get("entrance") or rng.choice(["rise", "walk", "drop"])
        self.stance = rng.uniform(0.105, 0.13)
        self.moves = []          # (t0, t1, x0, x1) deplacements du presentateur
        self.spins = []          # instants des tours sur lui-meme
        self.jumps = []          # instants des sauts de joie
        self.ball_windows = []   # moments ou il pose le pied sur le ballon
        if self.entrance == "walk":
            self.moves.append((0.05, 1.35, -1.8, 0.0))
        # INTRO : accroche choc, 3,5 s
        if self.compact:
            idur = V["intro"]["dur"]
            self.lines.append((0.5, "intro", 0.5 + idur if self.voiced else 3.4))
            self.poses += [(0.0, "idle", 0.2), (0.7, "point_cam", 0.25), (2.3, "welcome", 0.3)]
            self.cams += [(0.0, (0.0, 2.2, 5.2), (0, 1.5, 0), 48), (0.9, (0.15, 1.72, 2.6), (0, 1.62, 0), 44),
                          (3.6, (0.4, 1.8, 3.4), (0, 1.55, 0), 46)]
            self.sfx += [(0.0, "boom"), (0.05, "whoosh"), (0.25, "sparkle"), ] + ([] if self.voiced else [(0.95, "boom"), (0.95, "whoosh")])
            iw = V["intro"]["words"]; k2 = self.q.get("hook2_word", 4)
            self.hook2_t = (0.5 + iw[k2][0] - 0.05) if (self.voiced and len(iw) > k2) else 0.95
            self.intro_end = max(3.6, 0.5 + idur + 0.25) if self.voiced else 3.6
        else:
            self.lines.append((1.0, "intro", 1.0 + V["intro"]["dur"]))
            self.poses += [(0.0, "idle", 0.3), (1.05, "welcome", 0.35), (2.4, "explain", 0.5), (4.6, "point_cam", 0.35),
                           (6.25, "celebrate", 0.3), (7.4, "idle", 0.5)]
            self.cams += [(0.0, (0.0, 3.4, 9.0), (0, 1.4, 0), 50), (1.6, (0.4, 2.1, 6.2), (0, 1.45, 0), 48),
                          (4.4, (-0.3, 1.75, 3.4), (0, 1.55, 0), 46), (6.2, (0.2, 1.6, 2.9), (0, 1.6, 0), 46),
                          (7.8, (0.9, 1.9, 4.2), (0, 1.5, 0), 48)]
            self.sfx += [(0.0, "boom"), (0.05, "whoosh"), (0.25, "sparkle"), (0.95, "boom")]
            self.intro_end = 8.4
        S = self.intro_end
        qstart_word = {0: 3, 1: 5, 2: 5, 3: 5}
        sides = [(-1.0, 1.0), (1.0, 1.0), (0.0, 0.6), (-0.7, 1.0), (0.8, 0.8)]
        for i, qq in enumerate(self.q["questions"]):
            qk, rk = f"q{i + 1}", f"r{i + 1}"
            qd, rd = V[qk]["dur"], V[rk]["dur"]
            if self.compact:
                # rythme rapide (version sans voix) : la question arrive tout de suite
                vq = S + 0.05
                panel_t = S + 0.55
                ans_t = [panel_t + 0.45 + k * 0.18 for k in range(4)]
                C = ans_t[-1] + 0.75
                if self.voiced:
                    C = max(C, vq + qd + 0.15)
                R = C + CD + 0.15
                vr = R + 0.2
                E = max(R + 3.6, vr + rd + 0.45) if self.voiced else R + 4.2
            else:
                vq = S + 0.45
                words = V[qk]["words"]
                panel_t = vq + words[qstart_word[i]][0] - 0.2
                C = vq + qd + 0.35
                R = C + CD + 0.15
                vr = R + 0.25
                E = vr + rd + 0.55
                ans_t = [max(panel_t + 0.45, vq + qd - 0.9) + k * 0.2 for k in range(4)]
            b = dict(i=i, S=S, vq=vq, panel=panel_t, ans=ans_t, C=C, R=R, vr=vr, E=E, pal=qq["palette"])
            self.blocks.append(b)
            self.lines += [(vq, qk, C - 0.1), (vr, rk, E - 0.3)]
            point_v = rng.choice(["point_up", "present"])
            cel_v = rng.choice(["celebrate", "celebrate_v", "celebrate_spin", "celebrate_jump"])
            cel_pose = {"celebrate": "celebrate", "celebrate_v": "celebrate_v", "celebrate_spin": "celebrate",
                        "celebrate_jump": "celebrate_v"}[cel_v]
            if cel_v == "celebrate_spin":
                self.spins.append(R + 0.75)
            else:
                self.jumps.append(R + 0.75)
            # deplacement : il change de place sur le plateau entre les questions
            prev_x = self.moves[-1][3] if self.moves else 0.0
            new_x = rng.choice([v for v in (-0.22, -0.1, 0.0, 0.12, 0.22) if abs(v - prev_x) > 0.15])
            self.moves.append((S - 0.05, S + 0.75, prev_x, new_x))
            self.poses += [(S + 0.05, point_v, 0.35), (panel_t + 0.9, "explain", 0.45),
                           (ans_t[-1] - 0.1, "point_cam", 0.3), (C + 0.5, "think", 0.4), (C + 1.8, "suspense", 0.45),
                           (R - 0.05, "point_answer", 0.22), (R + 0.75, cel_pose, 0.3), (R + 2.3, "explain", 0.5),
                           (E - 0.4, "idle", 0.4)]
            if new_x >= -0.02 and E - R > 3.4:
                self.ball_windows.append((R + 2.4, E - 0.45))
            sx, h = sides[i % len(sides)]
            self.cams += [(S, (sx * 2.2, 2.3, 4.2), (0, 1.5, 0), 48),
                          (S + 0.9, (sx * 0.5, 1.62, 3.1), (0, 1.53, 0), 46),
                          (C, (sx * 0.25, 1.6, 2.9), (0, 1.53, 0), 46),
                          (C + CD, (sx * 0.05, 1.62, 2.35), (0, 1.56, 0), 44),
                          (R + 0.35, (-sx * 0.35, 1.58, 3.0), (0, 1.52, 0), 47),
                          (E - 0.2, (-sx * 1.2, 1.7, 3.5), (0, 1.5, 0), 47)]
            self.sfx += [(S, "whoosh"), (S + 0.05, "boom"), (panel_t, "whoosh")]
            self.sfx += [(t, "pop") for t in ans_t]
            self.sfx += [(C + k, "tick") for k in range(int(CD))]
            self.sfx += [(C + CD - 2.0, "drumroll"), (R, "ding"), (R + 0.05, "applause"), (R + 1.2, "whoosh_soft")]
            S = E
        # OUTRO
        O = S
        if self.moves and abs(self.moves[-1][3]) > 0.01:
            self.moves.append((O - 0.05, O + 0.7, self.moves[-1][3], 0.0))
        self.outro_start = O
        self.wave_t = O + (6.4 if self.q.get("outro_site") else 3.4)
        od = V["outro"]["dur"]
        self.lines.append((O + 0.35, "outro", O + 0.35 + od))
        if self.q.get("outro_site"):
            self.poses += [(O, "welcome", 0.4), (O + 1.8, "point_cam", 0.35), (O + 3.3, "welcome", 0.35),
                           (O + 5.6, "point_cam", 0.3), (O + 6.4, "wave", 0.35)]
        else:
            self.poses += [(O, "welcome", 0.4), (O + 1.8, "point_cam", 0.35), (O + 3.4, "wave", 0.35)]
        self.cams += [(O, (0.0, 2.3, 5.2), (0, 1.5, 0), 48), (O + 1.6, (0.3, 1.7, 3.2), (0, 1.55, 0), 46),
                      (O + od + 1.4, (-0.2, 1.9, 4.4), (0, 1.5, 0), 47)]
        self.sfx += [(O, "whoosh"), (O + 0.1, "boom"), (O + 1.9, "pop"), (O + 3.4, "pop"), (O + 0.3, "applause")]
        self.duration = O + od + 1.7
        self.sfx.append((self.duration - 1.2, "outro_hit"))
        # pre-calcule les syllabes pour la bouche
        self.syl = []
        for st, key, end in self.lines:
            for (a, b, w) in V[key]["words"]:
                if st + b > end:
                    continue
                n = syllables(w)
                for k in range(n):
                    s0 = st + a + (b - a) * k / n
                    s1 = st + a + (b - a) * (k + 1) / n
                    self.syl.append((s0, max(s1, s0 + 0.06), 0.55 + 0.4 * ((hash(w) >> k) % 7) / 6.0))
        self.word_starts = [st + a for st, key, end in self.lines for (a, b, w) in V[key]["words"] if len(w) > 3 and st + b <= end]
        self.speak_spans = [(st, min(end, st + V[key]["dur"])) for st, key, end in self.lines]
        # clignements
        rng = np.random.default_rng(7)
        self.blinks, t = [], 0.8
        while t < self.duration:
            self.blinks.append(t); t += rng.uniform(2.2, 4.5)

    def _textures(self):
        r = self.r
        cols = [(255, 80, 200), (80, 200, 255), (255, 170, 60), (140, 120, 255), (90, 255, 180), (255, 90, 120)]
        kinds = ["q", "q", "bars", "lines", "q", "bars"]
        for k in range(6):
            r.texture(f"scr{k}", ui.screen_tex(kinds[k], cols[k]))
        sub = self.q.get("logo_sub") or {"football": "FOOTBALL", "foot": "FOOTBALL", "soccer": "FOOTBALL", "gta 6": "JEUX VIDÉO", "gta": "JEUX VIDÉO", "miami": "JEUX VIDÉO"}.get(str(self.q.get("theme", "")).lower(), "CULTURE G")
        r.texture("logo", ui.logo(sub))
        h1, h2 = self.q["hook"]
        r.texture("hook1", ui.big_text(h1, 100, fill=(255, 255, 255), glow=(255, 40, 60), h=220))
        r.texture("hook2", ui.big_text(h2, 94, fill=(255, 225, 60), glow=(255, 60, 30), h=220))
        n = len(self.q["questions"])
        for i, qq in enumerate(self.q["questions"]):
            r.texture(f"q{i}", ui.question_panel(i + 1, n, qq["q"]))
            r.texture(f"x{i}", ui.question_panel(i + 1, n, qq["explain"]))
            r.texture(f"qn{i}", ui.big_text(f"QUESTION {i + 1}", 120, glow=(255, 80, 200), h=220))
            for k, L in enumerate("ABCD"):
                for st in ("normal", "correct", "dim"):
                    r.texture(f"a{i}{L}{st}", ui.answer_panel(L, qq["choices"][k], st))
        for k in range(1, 6):
            r.texture(f"cd{k}", ui.countdown_number(k))
        o = self.q["outro"]
        r.texture("o1", ui.big_text(o[0], 96, glow=(255, 80, 200), h=240))
        r.texture("o2", ui.title_card(o[1]))
        r.texture("o3", ui.big_text(o[2], 50, fill=(255, 235, 140), glow=(255, 120, 40), h=200))
        if self.q.get("outro_site"):
            r.texture("o4", ui.title_card(self.q["outro_site"]))

    # ----------------------------------------------------------- utilitaires
    def _block_at(self, t):
        for b in self.blocks:
            if b["S"] <= t < b["E"]:
                return b
        return None

    def palette(self, t):
        names = [(0.0, "intro")] + [(b["S"], b["pal"]) for b in self.blocks] + [(self.outro_start, "intro")]
        cur, prev, ts = names[0][1], names[0][1], 0.0
        for st, nm in names:
            if t >= st:
                prev, cur, ts = cur, nm, st
        k = ease((t - ts) / 0.8)
        A, B = PALETTES[prev], PALETTES[cur]
        out = {}
        for key in A:
            if key == "beams":
                out[key] = [tuple(np.array(a) * (1 - k) + np.array(c) * k) for a, c in zip(A[key], B[key])]
            else:
                out[key] = tuple(np.array(A[key]) * (1 - k) + np.array(B[key]) * k)
        return out

    def pose(self, t):
        evs = self.poses
        cur = dict(POSES["idle"])
        prev = dict(cur)
        for (te, name, tr) in evs:
            if t >= te:
                target = POSES[name]
                k = ease((t - te) / tr)
                base = cur
                cur = {kk: (base[kk] * (1 - k) + target[kk] * k if kk in NUM else (target[kk] if k > 0.45 else base[kk]))
                       for kk in base}
        p = cur
        # -- couches procedurales : respiration, balancement, micro-mouvements
        p["spine_x"] += 1.2 * math.sin(t * 2 * math.pi / 3.6)
        p["sway"] = 1.0 * math.sin(t * 0.9)
        p["head_y"] += 5 * noise(t * 0.8, 1.0)
        p["head_z"] += 2.5 * noise(t * 0.9, 2.0)
        p["head_x"] += 2.0 * noise(t * 1.1, 3.0)
        p["L_fwd"] += 3 * noise(t * 0.7, 5.0)
        # -- accents de parole : hochements et gestes sur les mots
        pulse = 0.0
        for ws in self.word_starts:
            d = t - ws
            if -0.05 < d < 0.45:
                pulse = max(pulse, math.sin(min(max(d / 0.45, 0), 1) * math.pi))
        speaking = any(a <= t <= b for a, b in self.speak_spans)
        p["head_x"] += 3.5 * pulse
        p["brow_L"] += 0.35 * pulse; p["brow_R"] += 0.35 * pulse
        p["R_elbow"] += 9 * pulse * (1 if speaking else 0)
        p["R_wz"] += 8 * pulse
        p["hair_bounce"] = pulse
        # -- bouche
        op = 0.0
        for (s0, s1, amp) in self.syl:
            if s0 - 0.03 <= t <= s1 + 0.05:
                x = (t - s0 + 0.03) / (s1 - s0 + 0.08)
                op = max(op, amp * math.sin(min(max(x, 0), 1) * math.pi) ** 0.8)
        p["mouth_open"] = op
        # -- clignements
        bl = 0.0
        for b in self.blinks:
            d = t - b
            if 0 <= d < 0.16:
                bl = math.sin(d / 0.16 * math.pi)
        p["blink"] = bl
        # -- regard : vers la camera (compense la tete), vers le haut quand il montre la question
        p["eye_x"] = -0.35 * p["head_y"]
        p["eye_y"] = 0.35 * p["head_x"] + 10 * p.get("look_up", 0)
        # -- vague de la main (outro)
        if t > self.wave_t:
            p["R_wz"] += 22 * math.sin(t * 9.0)
            p["R_elbow"] += 10 * math.sin(t * 9.0 + 0.5)
        self._legs(t, p)
        return p

    # ----------------------------------------------------------- jambes et deplacements
    def host_x(self, t):
        x = 0.0
        for (t0, t1, x0, x1) in self.moves:
            if t >= t0:
                x = x0 + (x1 - x0) * ease((t - t0) / (t1 - t0))
        return x

    def foot_on_ball(self, t):
        return any(a <= t <= b for a, b in self.ball_windows)

    def _legs(self, t, p):
        w = self.stance
        hx = self.host_x(t)
        p["root_x"] = hx
        p["root_y"] = 0.0
        yaw = 0.0
        # pieds : par defaut sous les hanches
        fL = [hx + w, 0.03, 0.0, 0.0]   # x, z, lift, pitch  (gauche = +x)
        fR = [hx - w, 0.01, 0.0, 0.0]
        # pas : le pied du cote du deplacement part en premier, l'autre suit
        for (t0, t1, x0, x1) in self.moves:
            if not (t0 <= t <= t1 + 0.05) or abs(x1 - x0) < 1e-3:
                continue
            n = max(1, int(math.ceil(abs(x1 - x0) / 0.32)))
            u = min(max((t - t0) / (t1 - t0), 0), 1) * n
            k = min(int(u), n - 1); f = u - k
            seg0 = x0 + (x1 - x0) * k / n; seg1 = x0 + (x1 - x0) * (k + 1) / n
            lead, trail = (fL, fR) if x1 > x0 else (fR, fL)
            off_l = w if lead is fL else -w; off_t = w if trail is fL else -w
            a = ease(f / 0.6); b = ease((f - 0.4) / 0.6)
            lead[0] = seg0 + (seg1 - seg0) * a + off_l
            lead[2] = 0.08 * math.sin(math.pi * min(max(f / 0.6, 0), 1))
            trail[0] = seg0 + (seg1 - seg0) * b + off_t
            trail[2] = 0.07 * math.sin(math.pi * min(max((f - 0.4) / 0.6, 0), 1))
            if t0 < 1.6 and self.entrance == "walk":
                yaw = 35 * (1 - ease((t - t1 + 0.4) / 0.4))
        # transfert du poids au repos
        moving = any(t0 <= t <= t1 for (t0, t1, _, _) in self.moves)
        p["pelvis_x"] = (0.0 if moving else 0.026) * math.sin(0.8 * t + 1.3)
        p["crouch"] = p.get("crouch", 0.02) + 0.006 * math.sin(t * 2 * math.pi / 3.6)
        # tic-tac du pied pendant le compte a rebours
        for b in self.blocks:
            if b["C"] <= t < b["R"] - 0.1:
                tap = max(0.0, math.sin(2 * math.pi * 2.0 * (t - b["C"])))
                fR[2] += 0.03 * tap; fR[3] = 18 * tap
        # sauts de joie (flexion, impulsion, reception)
        for tj in self.jumps:
            d = t - tj
            if 0 <= d < 0.16:
                p["crouch"] += 0.09 * math.sin(d / 0.16 * math.pi / 2)
            elif 0.16 <= d < 0.62:
                e = (d - 0.16) / 0.46
                p["root_y"] = 0.2 * math.sin(e * math.pi); p["crouch"] = 0.0
                fL[2] = fR[2] = 0.05 * math.sin(e * math.pi)
            elif 0.62 <= d < 0.85:
                p["crouch"] += 0.07 * math.sin((d - 0.62) / 0.23 * math.pi)
        # tour sur lui-meme
        for ts in self.spins:
            d = t - ts
            if 0 <= d < 0.75:
                yaw = 360 * ease(d / 0.75)
                p["root_y"] = 0.06 * math.sin(d / 0.75 * math.pi)
                fL[2] = 0.05 * max(0, math.sin(d / 0.75 * math.pi * 3)); fR[2] = 0.05 * max(0, -math.sin(d / 0.75 * math.pi * 3))
        # rebond en rythme a la fin
        if t > self.wave_t:
            p["crouch"] += 0.025 * abs(math.sin(t * 4.5))
        # pied sur le ballon (theme foot)
        if self.theme == "football":
            from .props import BALL_HOME, BALL_R
            for (a, b2) in self.ball_windows:
                if a - 0.35 <= t <= b2 + 0.35:
                    k = ease((t - (a - 0.35)) / 0.35) * (1 - ease((t - b2) / 0.35))
                    fL[0] = fL[0] * (1 - k) + BALL_HOME[0] * k
                    fL[1] = fL[1] * (1 - k) + (BALL_HOME[1] - 0.04) * k
                    fL[2] = fL[2] * (1 - k) + (2 * BALL_R + 0.005) * k + 0.08 * math.sin(math.pi * k) * (k < 0.999)
                    p["pelvis_x"] += -0.02 * k
        # entrees
        if self.entrance == "rise" and t < 1.3:
            p["root_y"] = -1.9 * (1 - ease_out(t / 0.65))
            fL[2] = fR[2] = p["root_y"]
        elif self.entrance == "drop" and t < 1.0:
            if t < 0.45:
                p["root_y"] = 2.4 * (1 - (t / 0.45) ** 2); fL[2] = fR[2] = p["root_y"]
            else:
                p["crouch"] += 0.13 * math.sin(min((t - 0.45) / 0.45, 1) * math.pi)
        # rotation des pieds avec le corps (tours, entree en marchant)
        if abs(yaw) > 0.01:
            a = math.radians(yaw)
            for f, sx in ((fL, 1), (fR, -1)):
                ox, oz = f[0] - hx, f[1]
                f[0] = hx + ox * math.cos(a) + oz * math.sin(a)
                f[1] = -ox * math.sin(a) + oz * math.cos(a)
        p["yaw"] = yaw
        for name, f in (("fL", fL), ("fR", fR)):
            p[name + "_x"], p[name + "_z"], p[name + "_lift"], p[name + "_pitch"] = f
            p[name + "_yaw"] = 0.0

    def camera(self, t):
        cams = self.cams
        i = 0
        while i + 1 < len(cams) and cams[i + 1][0] <= t:
            i += 1
        if i + 1 < len(cams):
            t0, p0, g0, f0 = cams[i]; t1, p1, g1, f1 = cams[i + 1]
            dur = t1 - t0
            # mouvement rapide au debut de chaque bloc, plus lent ensuite
            k = ease((t - t0) / dur) if dur < 2.0 else ease_out((t - t0) / dur) * 0.15 + ease((t - t0) / dur) * 0.85
        else:
            t0, p0, g0, f0 = cams[i]; p1, g1, f1 = p0, g0, f0; k = 0
        pos = np.array(p0) * (1 - k) + np.array(p1) * k
        tg = np.array(g0) * (1 - k) + np.array(g1) * k
        fov = f0 * (1 - k) + f1 * k
        hx = self.host_x(t) * 0.7
        pos = pos + np.array([hx, 0.1, 0]); tg = tg + np.array([hx, 0.1, 0])
        # camera "a l'epaule" legere
        if getattr(self, 'steady', False): return dict(pos=tuple(pos), target=tuple(tg), fov=float(fov))
        pos = pos + np.array([noise(t * 0.5, 11) * 0.03, noise(t * 0.6, 12) * 0.02, 0])
        tg = tg + np.array([noise(t * 0.4, 13) * 0.015, noise(t * 0.5, 14) * 0.012, 0])
        # secousse a la revelation
        for b in self.blocks:
            d = t - b["R"]
            if 0 <= d < 0.5:
                a = (1 - d / 0.5) ** 2 * 0.04
                pos = pos + np.array([math.sin(t * 61) * a, math.sin(t * 47) * a, 0])
                fov -= 3.0 * math.sin(min(d / 0.25, 1) * math.pi / 2) * (1 - d / 0.5)
        return dict(pos=tuple(pos), target=tuple(tg), fov=float(fov))

    # ----------------------------------------------------------- interface
    def ui(self, t):
        E = []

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

        # intro
        ie = self.intro_end - 0.3
        shake = lambda t0: 2.5 * math.sin(t * 53) * max(0.0, 1 - (t - t0) / 0.35) if t >= t0 else 0.0
        pop(0.1, ie, dict(tex="hook1", cx=0.5, cy=0.13, w=0.95, rz=shake(0.1)), "pop")
        h2t = self.hook2_t
        pop(h2t, ie, dict(tex="hook2", cx=0.5, cy=0.235, w=0.9, rz=shake(h2t),
                          scale=1 + 0.04 * math.sin(t * 9) * (t > 1.4)), "pop")
        for b in self.blocks:
            i = b["i"]
            if not (b["S"] - 0.1 <= t < b["E"] + 0.4):
                continue
            # "QUESTION n"
            pop(b["S"] + 0.05, b["panel"] - 0.15, dict(tex=f"qn{i}", cx=0.5, cy=0.2, w=0.9), "pop")
            # panneau question puis explication
            xt = b["R"] + 1.5
            if t < xt:
                pop(b["panel"], b["E"] - 0.25, dict(tex=f"q{i}", cx=0.5, cy=0.175, w=0.92, z=0.03 * math.sin(t * 1.7)), "flipx")
            else:
                el = dict(tex=f"x{i}", cx=0.5, cy=0.175, w=0.92, z=0.03 * math.sin(t * 1.7))
                pop(xt, b["E"] - 0.25, el, "flipx")
            # reponses (grille 2x2)
            pos = [(0.27, 0.665), (0.73, 0.665), (0.27, 0.765), (0.73, 0.765)]
            ans = self.q["questions"][i]["answer"]
            for k, L in enumerate("ABCD"):
                st = "normal"
                el = dict(cx=pos[k][0], cy=pos[k][1], w=0.47, z=0.02 * math.sin(t * 2 + k))
                if t >= b["R"]:
                    st = "correct" if k == ans else "dim"
                    if k == ans:
                        d = t - b["R"]
                        el["scale"] = 1.0 + 0.14 * math.sin(min(d / 0.35, 1) * math.pi) + 0.03 * math.sin(t * 6) * (d > 0.35)
                        el["gain"] = 1.0 + 0.6 * max(0, 1 - d / 0.6)
                    else:
                        el["scale"] = 0.94
                elif t >= b["C"] + CD - 1.0:
                    el["z"] += 0.015 * math.sin(t * 40 + k)  # tremblement de suspense
                el["tex"] = f"a{i}{L}{st}"
                pop(b["ans"][k], b["E"] - 0.25 - 0.05 * k, el, "flipy")
            # compte a rebours
            if b["C"] <= t < b["C"] + CD:
                el_t = t - b["C"]
                n = int(CD) - int(el_t)
                frac = el_t - int(el_t)
                sc = 1.0 + 0.25 * max(0, 1 - frac / 0.25)
                col = (1.0, 0.6, 0.15) if n > 1 else (1.0, 0.2, 0.2)
                E.append(dict(tex=f"cd{n}", cx=0.83, cy=0.385, w=0.24, scale=sc * min(1, (t - b["C"]) / 0.2 + 0.3),
                              mode=1, prog=1 - el_t / CD, col=col, alpha=1.0))
        # outro
        O = self.outro_start
        pop(O + 0.25, self.duration + 1, dict(tex="o1", cx=0.5, cy=0.15, w=0.95), "pop")
        if self.q.get("outro_site"):
            # « Dis-le en commentaire » puis « viens battre les autres joueurs sur notre site : lien en bio »
            ts = O + 0.35 + self.q.get("outro_site_t", 2.9)
            tb = O + 0.35 + self.q.get("outro_sub_t", 6.15)
            pop(O + 1.85, ts - 0.3, dict(tex="o2", cx=0.5, cy=0.68, w=0.86), "flipx")
            pop(ts, self.duration + 1, dict(tex="o4", cx=0.5, cy=0.68, w=0.9, scale=1 + 0.03 * math.sin(t * 6)), "flipx")
            pop(tb, self.duration + 1, dict(tex="o3", cx=0.5, cy=0.785, w=0.9, scale=1 + 0.05 * math.sin(t * 7)), "pop")
        else:
            pop(O + 1.85, self.duration + 1, dict(tex="o2", cx=0.5, cy=0.68, w=0.86), "flipx")
            pop(O + 3.4, self.duration + 1, dict(tex="o3", cx=0.5, cy=0.78, w=0.9, scale=1 + 0.05 * math.sin(t * 7)), "pop")
        pop(self.duration - 1.2, self.duration + 1, dict(tex="logo", cx=0.5, cy=0.29, w=0.5), "pop")
        return E

    # ----------------------------------------------------------- particules
    def particles(self, t, pal):
        tris = []
        bursts = [(b["R"], 260) for b in self.blocks] + [(self.outro_start + 0.2, 320), (0.0, 160)]
        if os.environ.get("QF_NET") == "tiktok": bursts = [(t0, n // 3) for t0, n in bursts]          # TikTok : 3 fois moins de confettis, plus faciles à compresser
        palc = [np.array(c) * 1.6 for c in pal["beams"]] + [np.array((1.6, 1.4, 0.4)), np.array((1.5, 1.5, 1.5))]
        for bi, (t0, n) in enumerate(bursts):
            d = t - t0
            if not (0 <= d < 4.0):
                continue
            rng = np.random.default_rng(100 + bi)
            ang = rng.uniform(0, 2 * np.pi, n)
            rad = rng.uniform(0.2, 1.6, n)
            vy = rng.uniform(2.5, 5.5, n)
            if bi == len(bursts) - 1:  # etincelles de l'entree : montent du plateau
                x = np.cos(ang) * rad * 0.6; z = np.sin(ang) * rad * 0.6
                y = 0.15 + vy * d * 0.7
                size = 0.025 * (1 - d / 4.0)
            else:
                x = np.cos(ang) * rad * (1 + d * 0.6); z = np.sin(ang) * rad * (1 + d * 0.6) * 0.6 + 0.3
                y = 2.0 + vy * d * 0.55 - 2.9 * d * d * 0.5
                y = np.maximum(y, 0.13)
                size = 0.04 * np.clip(1.2 - d / 4.0, 0, 1)
            rot = rng.uniform(0, 6.28, n) + d * rng.uniform(4, 12, n)
            cols = [palc[k % len(palc)] for k in rng.integers(0, len(palc), n)]
            for k in range(n):
                c, s = math.cos(rot[k]), math.sin(rot[k])
                ux = np.array([c, s * 0.5, s]) * size
                uy = np.array([-s * 0.5, c, 0.3]) * size * 0.6
                p0 = np.array([x[k], y[k], z[k]])
                q = [p0 - ux - uy, p0 + ux - uy, p0 + ux + uy, p0 - ux + uy]
                cc = cols[k] * (0.6 + 0.4 * abs(math.sin(rot[k] * 2)))
                for v in (q[0], q[1], q[2], q[0], q[2], q[3]):
                    tris.append(np.concatenate([v, cc]))
        return np.array(tris, np.float32) if tris else np.zeros((0, 6), np.float32)

    # ----------------------------------------------------------- image complete
    def frame(self, t):
        pal = self.palette(t)
        b = self._block_at(t)
        count, count_col, pulse, flash, sflash = 0.0, (1.0, 0.55, 0.1), 0.0, 0.0, 0.0
        if b and b["C"] <= t < b["C"] + CD:
            count = (t - b["C"]) / CD
            count_col = (1.0, 0.55, 0.1) if count < 0.6 else (1.0, 0.15, 0.15)
        for bb in self.blocks:
            d = t - bb["R"]
            if 0 <= d < 0.6:
                pulse = 1 - d / 0.6
                flash = 0.6 * (1 - d / 0.6)
            d2 = t - bb["S"]
            if 0 <= d2 < 0.25:
                sflash = 0.5 * (1 - d2 / 0.25)
        if 0.0 <= t < 0.3:
            sflash = max(sflash, 0.5 * (1 - t / 0.3))
        h2t = self.hook2_t
        if h2t <= t < h2t + 0.25:
            sflash = max(sflash, 0.35 * (1 - (t - h2t) / 0.25))
        d3 = t - self.outro_start
        if 0 <= d3 < 0.25:
            sflash = max(sflash, 0.4 * (1 - d3 / 0.25))
        # faisceaux : balayage, convergent sur le presentateur pendant le compte a rebours
        beams = []
        conv = 0.0
        if b:
            if b["C"] <= t < b["R"]:
                conv = ease((t - b["C"]) / 1.0)
            elif b["R"] <= t < b["R"] + 1.0:
                conv = 1 - ease((t - b["R"]) / 1.0)
        apexes = [(-4.5, 7.2, -3.0), (4.5, 7.2, -3.0), (-2.0, 7.5, -4.0), (2.0, 7.5, -4.0), (-5.5, 6.5, 0.5), (5.5, 6.5, 0.5)]
        for k, ap in enumerate(apexes):
            sw = math.sin(t * (0.5 + 0.13 * k) + k * 1.7)
            tx = ap[0] * 0.35 + sw * 1.6
            tz = 0.6 * math.cos(t * 0.4 + k)
            tx = tx * (1 - conv) + (0.12 * (k - 2.5)) * conv
            tz = tz * (1 - conv) + 0.2 * conv
            c = np.array(pal["beams"][k]) * (1.0 + 0.8 * pulse)
            if b and b["C"] + CD - 1.5 <= t < b["R"]:
                c = c * (0.75 + 0.25 * math.sin(t * 25 + k))  # stroboscope de suspense
            beams.append(dict(apex=ap, target=(tx, 0.0, tz), rad=0.75 + 0.25 * conv, col=tuple(c)))
        scr_pos = [(-3.3, 2.5, -2.4, 45), (-1.7, 3.3, -3.3, 22), (0.0, 3.6, -3.8, 0), (1.7, 3.3, -3.3, -22),
                   (3.3, 2.5, -2.4, -45), (-2.6, 1.55, -3.1, 32), (2.6, 1.55, -3.1, -32)]
        screens = []
        for k, (x, y, z, yaw) in enumerate(scr_pos):
            screens.append(dict(tex=f"scr{(k + (b['i'] if b else 0)) % 6}", pos=(x, y + 0.08 * math.sin(t * 1.1 + k), z),
                                yaw=yaw + 4 * math.sin(t * 0.6 + k), pitch=3 * math.sin(t * 0.8 + k * 2), w=1.35,
                                gain=1.4 + 0.8 * pulse))
        F = dict(time=t, cam=self.camera(t), pose=self.pose(t), host_pos=(0, 0, 0),
                 wall_a=pal["wall_a"], wall_b=pal["wall_b"], ring1=pal["ring1"], ring2=pal["ring2"],
                 rim1=pal["rim1"], rim2=pal["rim2"], key_dir=(-0.3, -0.6, -0.7), key_col=(0.95, 0.9, 1.0),
                 count=count, count_col=count_col, pulse=pulse, flash=flash, screen_flash=sflash,
                 podiums=[T(-2.9, 0, -1.6) @ Ry(30), T(2.9, 0, -1.6) @ Ry(-30), T(-3.7, 0, 0.3), T(3.7, 0, 0.3)],
                 screens=screens, beams=beams, particles=self.particles(t, pal), ui=self.ui(t))
        from .props import FRAMES
        F["props"] = FRAMES[self.theme](t, self) if self.theme in FRAMES else []
        F["pitch"] = 1.0 if self.theme == "football" else 0.0
        F["host_pos"] = (self.host_x(t), 0, 0)
        return F
