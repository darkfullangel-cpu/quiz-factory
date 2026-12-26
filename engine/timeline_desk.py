"""QUIZ FACTORY - Shorts « au pupitre » : démarrage direct, présentateur v2, fond peint animé selon le thème."""
import math, os, random
import numpy as np
from PIL import Image, ImageFilter
from . import timeline as TL, ui, host2 as H, decors
from .timeline import Timeline, ease, ease_out_back
from .character import T
from .host2 import G, OPEN, SHOW, CAM, UP, FIST, CLASP, DK_R, DK_F, mir
TIKTOK = os.environ.get("QF_NET") == "tiktok"; V0 = .12; CD = 3.0; MIN_DUR = 62.5
L_ = mir
OPENW = ((-.36, .27, .27), (-.62, .22, .72), (.10, .97, -.1), "open")                       # paume ouverte, bras écarté
DOWN = ((-.19, .26, .40), (.05, -.72, .69), (.9, -.1, -.1), "point")                          # montre le bas (commentaires)
CHINP = ((-.085, .44, .235), (.30, .90, -.22), (.25, -.15, -.95), "fist")
ARM = ((-.06, .135, .36), (.97, -.03, .22), (0, -1, 0), "open")                              # avant-bras posé en travers
WAVE = lambda s: ((-.33, .50, .23), (s, 1, .10), (.12, .05, 1), "open")


class DeskTimeline(Timeline):
    def __init__(self, quiz, r, voiced=True):
        TL.CD = CD; self.layers = decors.setup(r, quiz["decor"]) if hasattr(r, "props") else []
        if hasattr(r, "props"): H.install(r, quiz.get("outfit", "bordeaux"))
        super().__init__(quiz, r, True, True); self.theme = None

    def _build(self):
        V, q = self.voice, self.q; rn = random.Random(q["decor"]); self.entrance = "none"; self.stance = .12; self.moves = self.spins = self.jumps = self.ball_windows = []; self.wave_t = 1e9; self.poses = []; self.word_starts = []; self.blinks = [1e9]
        def plan(pad):
            S = V0 + V["intro"]["dur"] + .08; B = []
            for i, qq in enumerate(q["questions"]):
                qd, rd = V[f"q{i+1}"]["dur"], V[f"r{i+1}"]["dur"]; P = S + .55; at = [P + .42 + j * .16 for j in range(4)]; C = max(at[-1] + .55, S + .05 + qd + .12); R = C + CD + .12
                E = max(R + 3.0, R + .15 + rd + .45) + pad; B.append(dict(i=i, S=S, vq=S + .05, panel=P, ans=at, C=C, R=R, vr=R + .15, E=E, pal=qq["palette"])); S = E
            return B, S, S + V["outro"]["dur"] + 1.7
        B, O, D = plan(0)
        if D < MIN_DUR: B, O, D = plan((MIN_DUR - D) / 5)
        self.blocks, self.outro_start, self.duration = B, O, D; self.intro_end = B[0]["S"]; self.hook2_t = .55
        self.lines = [(V0, "intro", 99)] + [x for b in B for x in ((b["vq"], f"q{b['i']+1}", b["C"]), (b["vr"], f"r{b['i']+1}", b["E"]))] + [(O + .3, "outro", D)]
        self.sfx = [(0, "boom"), (0, "whoosh"), (.2, "sparkle")]
        for b in B: S, C, R = b["S"], b["C"], b["R"]; self.sfx += [(S, "whoosh"), (b["panel"], "whoosh_soft")] + [(a, "pop") for a in b["ans"]] + [(C + j, "tick") for j in range(3)] + [(C + 1, "drumroll"), (R, "ding"), (R + .05, "applause")]
        self.sfx += [(O, "whoosh"), (O + .1, "boom"), (O + .2, "applause"), (O + .35 + q["outro_site_t"], "pop"), (O + .35 + q["outro_sub_t"], "pop"), (D - 1.2, "outro_hit")]
        # --- caméra
        self.cams = [(0, (.22, 1.84, 3.45), (0, 1.52, 0), 45)]
        for b in B:
            s = (-1) ** b["i"]; self.cams += [(b["S"], (.14 * s, 1.79, 3.08), (0, 1.50, 0), 45), (b["C"], (.02 * s, 1.76, 2.92), (0, 1.505, 0), 45), (b["C"] + CD, (-.05 * s, 1.74, 2.66), (0, 1.525, 0), 44), (b["R"] + .45, (-.13 * s, 1.78, 3.02), (0, 1.50, 0), 45), (b["E"] - .25, (-.18 * s, 1.80, 3.12), (0, 1.50, 0), 45)]
        self.cams += [(O + .6, (0, 1.80, 3.12), (0, 1.50, 0), 45), (D, (.06, 1.76, 2.92), (0, 1.51, 0), 45)]
        self.steady = TIKTOK
        if TIKTOK:                                                                    # TikTok compresse très fort : plans fixes, un seul resserrement vif au compte à rebours
            P0, P1, G0 = (0, 1.78, 3.02), (0, 1.75, 2.74), (0, 1.505, 0); c = [(0, P0, G0, 45)]
            for b in B: c += [(b["C"] - .1, P0, G0, 45), (b["C"] + .35, P1, G0, 45), (b["R"] - .05, P1, G0, 45), (b["R"] + .4, P0, G0, 45)]
            self.cams = c + [(D, P0, G0, 45)]
        # --- parole
        self.syl, self.speak_spans, beats = [], [], []
        for st, k, end in self.lines:
            self.speak_spans.append((st, st + V[k]["dur"]))
            for a, b_, w in V[k]["words"]:
                n = TL.syllables(w)
                for j in range(n): self.syl.append((st + a + (b_ - a) * j / n, st + a + (b_ - a) * (j + 1) / n, .5 + .36 * ((len(w) * 7 + j * 3) % 5) / 4))
                if len(w) > 3: beats.append((st + a, 1. if len(w) > 6 else .6))
        # --- jeu du présentateur
        r0, l0, rf, lf = DK_R, L_(DK_R), DK_F, L_(DK_F); up = lambda s: (-7 * s, 11); e = [(-1, G(OPEN, L_(OPEN), smile=.8, brow=.6)), (0, G(OPENW, L_(OPENW), smile=1., brow=.8, lean=4))]
        asks = [lambda s: G(UP, l0, look=up(1), brow=.5, turn=-5, smile=.5, lean=3), lambda s: G(r0, L_(SHOW), look=up(-1), brow=.55, turn=5, smile=.55, lean=3), lambda s: G(SHOW, l0, look=up(1), brow=.55, turn=-5, smile=.55, lean=3), lambda s: G(r0, L_(UP), look=up(-1), brow=.5, turn=5, smile=.5, lean=3), lambda s: G(CAM, l0, brow=.8, smile=.5, lean=8)]
        talks = [G(OPEN, l0, smile=.55, brow=.35, lean=4), G(OPEN, L_(OPEN), smile=.6, brow=.5, lean=5), G(r0, L_(OPEN), smile=.55, brow=.35, lean=4, tilt=-3), G(OPENW, L_(OPEN), smile=.6, brow=.4, lean=4), G(CAM, l0, smile=.65, brow=.5, lean=6)]
        think = [(G(rf, lf, look=(9, 8), brow=.2, brow_d=.6, smile=.3, tilt=5, lean=7, still=1), G(rf, lf, smile=.6, brow=.7, lean=10, still=1)), (G(CHINP, L_(ARM), look=(8, 9), brow=.2, brow_d=.7, smile=.3, tilt=6, lean=6, still=1), G(CHINP, L_(ARM), smile=.65, brow=.7, brow_d=.4, tilt=4, lean=8, still=1)),
                 (G(r0, l0, look=(-9, 7), brow=.3, brow_d=-.5, smile=.35, tilt=-5, lean=5, still=1), G(r0, l0, smile=.7, brow=.8, lean=11, shrug=.02, still=1)), (G(ARM, L_(CHINP), look=(-8, 9), brow=.2, brow_d=-.7, smile=.3, tilt=-6, lean=6, still=1), G(ARM, L_(CHINP), smile=.65, brow=.7, brow_d=-.4, tilt=-4, lean=8, still=1)), (G(CLASP, L_(CLASP), look=(8, 6), brow=.4, smile=.4, tilt=4, lean=7, still=1), G(CLASP, L_(CLASP), smile=.6, brow=.9, lean=11, shrug=.03, still=1))]
        cel = [G(FIST, L_(FIST), smile=1., brow=.8, head=-3), G(r0, L_(FIST), smile=1., brow=.7, head=-3, tilt=-3), G(OPENW, L_(OPENW), smile=1., brow=.9, head=-4), G(FIST, l0, smile=1., brow=.7, head=-3, tilt=3), G(CLASP, L_(CLASP), smile=1., brow=.7, head=-2)]
        o = rn.randrange(5)
        for b in B:
            i = b["i"]; S, C, R, E, P = b["S"], b["C"], b["R"], b["E"], b["panel"]; a = q["questions"][i]["answer"]; k = (i + o) % 5; t1, t2 = talks[k], talks[(k + 2) % 5]
            e += [(S - .08, G(CAM, l0, smile=.75, brow=.6, lean=5) if i % 2 == 0 else G(OPEN, L_(OPEN), smile=.75, brow=.6, lean=4)), (P + .15, asks[k](1)), (P + 1.25, t1)]
            if C - P > 2.8: e.append((P + 2.3, t2))
            th = think[(i + o + 1) % 5]; e += [(C - .05, th[0]), (C + 1.75, th[1])]
            show = G(OPENW, l0, brow=1., smile=.95, lean=4, turn=-4) if a % 2 == 0 else G(r0, L_(OPENW), brow=1., smile=.95, lean=4, turn=4)
            e += [(R - .02, show), (R + .95, cel[(i * 2 + o) % 5]), (R + 2.05, talks[(k + 1) % 5])]
            if E - R > 4.1: e.append((R + 3.2, G(r0, l0, smile=.7, brow=.3, tilt=3 * (-1) ** i, lean=3)))
        ts, tb = O + .3 + q["outro_site_t"], O + .3 + q["outro_sub_t"]
        e += [(O - .05, G(OPENW, L_(OPENW), smile=.9, brow=.8, lean=4)), (O + 1.35, G(DOWN, l0, smile=.8, brow=.5, lean=6)), (ts - .25, G(CAM, l0, smile=.85, brow=.6, lean=7)), (ts + 1.1, G(OPEN, L_(OPEN), smile=.8, brow=.5, lean=5)), (ts + 2.2, G(DOWN, l0, smile=.85, brow=.6, lean=6)), (tb - .2, G(CAM, l0, smile=1., brow=.7, lean=5))]
        w = O + .3 + V["outro"]["dur"] - .15; j = 0
        while w < D + .3: e.append((w, G(WAVE(-.42 if j % 2 else .30), l0, smile=1., brow=.7, tilt=3, still=1))); w += .21; j += 1
        self.host = H.Host(e, beats, self.speak_spans, self.syl, D, desk=True, seed=len(q["title"]))

    def _textures(self):
        super()._textures(); r = self.r
        sh = np.zeros((256, 512, 4), np.uint8); yy, xx = np.mgrid[0:256, 0:512]; d = np.sqrt(((xx - 256) / 250) ** 2 + ((yy - 128) / 124) ** 2); sh[..., 3] = (np.clip(1 - d, 0, 1) ** 1.4 * 200).astype(np.uint8); r.texture("ombre", Image.fromarray(sh, "RGBA")); r.texture("logo_desk", ui.logo(None))

    def host_x(self, t): return 0.
    def frame(self, t):
        F = super().frame(t); F["draws"] = self.host.draws(t); F["props"] = [("desk", T(0, .121, .47))]; sh = []
        for n, m, _ in F["draws"]:                                               # ombres douces des mains sur le pupitre
            if n.startswith("hand"):
                x, y, z = m[:3, 3] + m[:3, :3] @ np.array([0, -.08, 0]); h = y - 1.128
                if h < .22 and z > .2: k = max(0, 1 - h / .22); sh.append(dict(tex="ombre", pos=(x + .02, 1.1305, z + .01), yaw=0, pitch=-90, w=.30 + .25 * h, gain=1., alpha=.85 * k))
        F["screens_desk"] = [dict(tex="ombre", pos=(0, 1.130, .27), yaw=0, pitch=-90, w=.95, gain=1., alpha=.8)] + sh + [dict(tex="logo_desk", pos=(0, .84, .665), yaw=0, w=.52, gain=1.4)]
        return decors.apply9(F, self.layers, self.q["decor"], t)

    def ui(self, t):
        E = [e for e in super().ui(t) if e["tex"] != "logo"]
        for e in E:
            if e["tex"] == "hook1": e["cy"] = .145
            if e["tex"] == "hook2": e["cy"] = .225; e["w"] = .70
        return E
