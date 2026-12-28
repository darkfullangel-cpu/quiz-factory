"""QUIZ FACTORY - Grand Quiz « 3 vies » au pupitre (16:9) : présentateur v2, un fond peint par manche."""
import math, random
import numpy as np
from PIL import Image
from . import timeline as TL, ui, host2 as H, decors_long as DL
from .character import T, S as SC
from .timeline import ease
from .timeline_lives import LivesTimeline
from .timeline_desk import OPENW, DOWN, CHINP, ARM, WAVE, L_
from .host2 import G, OPEN, SHOW, CAM, UP, FIST, CLASP, DK_R, DK_F
FOND = {"MANCHE 1": "biblio", "MANCHE 2": "musee", "MANCHE 3": "vraifaux", "MANCHE 4": "intrus", "LA FINALE": "finale"}


class LivesDeskTimeline(LivesTimeline):
    A0 = .15

    def __init__(self, quiz, r, voiced=True):
        self.real = hasattr(r, "props"); self.LY = DL.setup(r) if self.real else {}
        if self.real: H.install(r, "bordeaux")
        super().__init__(quiz, r, voiced)

    def _build(self):
        super()._build(); V, q = self.voice, self.q; O, D = self.outro_start, self.duration
        self.dark_spans = [(a, b, max(e, .88)) for a, b, e in self.dark_spans]; self.theme_spans = [(0., "aucun")]
        # --- fonds
        self.fonds = [(0., "jeu")]; cur = "jeu"
        for t0, t1, k, st in self.segs:
            if k == "manche": cur = FOND[st["title"]]
            self.fonds.append((t0, "or" if k == "bonus_in" else cur))
        self.fonds.append((O, "jeu")); self.fonds.sort(key=lambda x: x[0])
        # --- caméra : plans posés, petits mouvements lents
        W0 = (0, 1.84, 3.5); G0 = (0, 1.52, 0); C = [(0, W0, G0, 45), (self.t_lock, (.05, 1.78, 3.0), G0, 45), (self.t_surv, (0, 1.76, 2.8), G0, 45), (self.intro_end, (.08, 1.76, 2.7), G0, 45), (self.intro_end + .5, W0, (0, 1.56, 0), 45), (self.rules[1] - .1, (0, 1.8, 3.2), G0, 45)]
        for t0, t1, k, st in self.segs: C += [(t0 + .1, (0, 1.86, 3.65), (0, 1.54, 0), 45), (t1, (.06, 1.80, 3.15), G0, 45)]
        for n, b in enumerate(self.blocks):
            s = (-1) ** n; R, E = b["R"], b["E"]; z = 2.62 if b["S"] > self.final_t else 2.74
            C += [(b["S"] + .3, (.12 * s, 1.80, 3.14), G0, 45), (b["C"], (.03 * s, 1.77, 3.0), G0, 45), (b["C"] + b["cd"], (-.04 * s, 1.75, z), (0, 1.53, 0), 45), (R + .45, (-.12 * s, 1.79, 3.1), G0, 45), (E - .2, (-.16 * s, 1.80, 3.18), G0, 45)]
        self.cams = sorted(C + [(O + .1, W0, G0, 45), (O + 2, (0, 1.80, 3.15), G0, 45), (D, (.05, 1.77, 3.0), G0, 45)], key=lambda c: c[0]); self.cams = [(t, (x, y + .03, z * .89), (a, b_ + .045, c), f) for t, (x, y, z), (a, b_, c), f in self.cams]
        # --- parole
        beats = [(st + a, 1. if len(w) > 6 else .6) for st, k, e in self.lines for a, b_, w in V[k]["words"] if len(w) > 3]
        # --- jeu du présentateur : l'interface est à droite de l'écran (sa main gauche)
        rn = random.Random(31); r0, l0, rf, lf = DK_R, L_(DK_R), DK_F, L_(DK_F); lk = lambda y=10: (9, y)
        show = [G(r0, L_(SHOW), look=lk(), brow=.55, turn=6, smile=.55, lean=3), G(r0, L_(UP), look=lk(), brow=.5, turn=5, smile=.5, lean=3), G(OPEN, L_(OPENW), look=lk(6), brow=.55, turn=6, smile=.6, lean=4)]
        talk = [G(OPEN, l0, smile=.55, brow=.35, lean=4), G(OPEN, L_(OPEN), smile=.6, brow=.5, lean=5), G(r0, L_(OPEN), smile=.55, brow=.35, lean=4, tilt=-3), G(OPENW, L_(OPEN), smile=.6, brow=.4, lean=4), G(CAM, l0, smile=.65, brow=.5, lean=6)]
        th = [G(rf, lf, look=(9, 8), brow=.2, brow_d=.6, smile=.3, tilt=5, lean=7, still=1), G(CHINP, L_(ARM), look=(8, 9), brow=.2, brow_d=.7, smile=.3, tilt=6, lean=6, still=1), G(r0, l0, look=(-9, 7), brow=.3, brow_d=-.5, smile=.35, tilt=-5, lean=5, still=1), G(ARM, L_(CHINP), look=(-8, 9), brow=.2, brow_d=-.7, smile=.3, tilt=-6, lean=6, still=1), G(CLASP, L_(CLASP), look=(8, 6), brow=.4, smile=.4, tilt=4, lean=7, still=1)]
        wt = [G(rf, lf, smile=.6, brow=.7, lean=10, still=1), G(CHINP, L_(ARM), smile=.65, brow=.7, brow_d=.4, tilt=4, lean=8, still=1), G(r0, l0, smile=.7, brow=.8, lean=11, shrug=.02, still=1), G(ARM, L_(CHINP), smile=.65, brow=.7, brow_d=-.4, tilt=-4, lean=8, still=1), G(CLASP, L_(CLASP), smile=.6, brow=.9, lean=11, shrug=.03, still=1)]
        cel = [G(FIST, L_(FIST), smile=1., brow=.8, head=-3), G(r0, L_(FIST), smile=1., brow=.7, head=-3, tilt=-3), G(OPENW, L_(OPENW), smile=1., brow=.9, head=-4), G(FIST, l0, smile=1., brow=.7, head=-3, tilt=3), G(CLASP, L_(CLASP), smile=1., brow=.7, head=-2)]
        cam, wide_, stop = G(CAM, l0, smile=.75, brow=.7, lean=7), G(OPENW, L_(OPENW), smile=.95, brow=.8, lean=4), G(CLASP, L_(CLASP), smile=.35, brow=.2, brow_d=.5, lean=9)
        e = [(-1, talk[1]), (0, wide_), (1.2, show[0]), (3.3, talk[3]), (self.t_lock - .6, show[1]), (self.t_lock + .8, stop), (self.t_surv - .1, cam), (self.t_surv + 1.4, G(r0, l0, smile=.8, brow=.8, lean=10))]
        a, z = self.rules; e += [(a, show[2]), (self.t_1 - .1, G(UP, l0, smile=.5, brow=.6, lean=5)), (self.t_1 + 1.3, talk[2]), (self.t_3 - .1, stop), (self.t_go - 1.0, cam), (self.t_go, cel[0])]
        for n, (t0, t1, k, st) in enumerate(self.segs): e += [(t0, wide_ if k != "bonus_in" else cel[2]), (t0 + 1.2, show[n % 3]), (t0 + 2.6, [cam, talk[1], stop][n % 3 if not st.get("dark") else 2])] if t1 - t0 > 3.4 else [(t0, wide_), (t0 + 1.2, cam)]
        o = 0
        for n, b in enumerate(self.blocks):
            S, C_, R, E, P, cd = b["S"], b["C"], b["R"], b["E"], b["panel"], b["cd"]; k = n % 5; e += [(S - .05, cam if n % 2 == 0 else G(OPEN, L_(OPEN), smile=.75, brow=.6, lean=4)), (P + .1, show[n % 3]), (P + 1.35, talk[k])]
            if C_ - P > 3.0: e.append((P + 2.5, talk[(k + 2) % 5]))
            j = (n * 2) % 5; e.append((C_ - .05, th[j])); u = 2.3
            while u < cd - 1.9: j = (j + 1) % 5; e.append((C_ + u, th[j])); u += 2.4
            e.append((C_ + cd - 1.6, wt[j])); e += [(R - .02, G(r0, L_(OPENW), look=(5, 2), brow=1., smile=.95, lean=4, turn=4) if n % 3 else wide_), (R + .85, cel[(n * 2 + 1) % 5]), (R + 1.95, talk[(k + 3) % 5])]
            if E - R > 4.3: e.append((R + 3.3, G(r0, l0, smile=.7, brow=.3, tilt=3 * (-1) ** n, lean=3)))
        e += [(O - .05, wide_), (O + 1.4, G(DOWN, l0, smile=.8, brow=.5, lean=6)), (O + 2.9, show[0]), (O + 4.3, talk[1]), (self.t_sub - .1, cam), (self.t_sub + 1.3, G(DOWN, l0, smile=.85, brow=.6, lean=6))]
        w, j = self.wave_t + .5, 0
        while w < D + .3: e.append((w, G(WAVE(-.42 if j % 2 else .30), l0, smile=1., brow=.7, tilt=3, still=1))); w += .21; j += 1
        self.host = H.Host(e, beats, self.speak_spans, self.syl, D, desk=True, seed=22) if self.real else None

    def _textures(self):
        super()._textures(); r = self.r; sh = np.zeros((256, 512, 4), np.uint8); yy, xx = np.mgrid[0:256, 0:512]; d = np.sqrt(((xx - 256) / 250) ** 2 + ((yy - 128) / 124) ** 2); sh[..., 3] = (np.clip(1 - d, 0, 1) ** 1.4 * 200).astype(np.uint8); r.texture("ombre", Image.fromarray(sh, "RGBA")); r.texture("logo_desk", ui.logo(None))

    def host_x(self, t): return 0.

    def frame(self, t):
        F = super().frame(t); h3 = [p for p in F["props"] if p[0].startswith(("heart", "coeur", "h3"))] or self.hearts3d(t); F["draws"] = self.host.draws(t); F["props"] = [("desk", T(0, .121, .47) @ SC(3.6, 1, 1))] + h3; sh = []
        for n, m, _ in F["draws"]:
            if n.startswith("hand"):
                x, y, z = m[:3, 3] + m[:3, :3] @ np.array([0, -.08, 0]); h = y - 1.128
                if h < .22 and z > .2: k = max(0, 1 - h / .22); sh.append(dict(tex="ombre", pos=(x + .02, 1.1305, z + .01), yaw=0, pitch=-90, w=.30 + .25 * h, gain=1., alpha=.85 * k))
        dk = [dict(tex="ombre", pos=(0, 1.130, .27), yaw=0, pitch=-90, w=.95, gain=1., alpha=.8)] + sh
        i = max(j for j, (a, _) in enumerate(self.fonds) if a <= t); a, n = self.fonds[i]; p = self.fonds[i - 1][1] if i else n; k = ease((t - a) / .5) if p != n else 1.; cz = F["cam"]["pos"][2]
        F["screens"] = (DL.layers(self.LY, p, t, cz) if k < 1 else []) + DL.layers(self.LY, n, t, cz, k) + dk; F["beams"] = []; F["podiums"] = []; F["decor"] = True
        A, B = DL.THEMES[p], DL.THEMES[n]; F["rim1"], F["rim2"], F["key_col"] = [tuple(np.array(x) * (1 - k) + np.array(y) * k) for x, y in zip(A[1:], B[1:])]; return F

    def ui(self, t):
        E = super().ui(t)
        for e in E:
            if e["tex"] == "o3": e["w"] = .60; e["cx"] = .655
        E.append(dict(tex="logo_desk", cx=.066, cy=.925, w=.105, alpha=.92 * min(1, t / .4)))       # logo discret, jamais coupé
        return E
