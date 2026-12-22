"""Essais du présentateur v2 et du démarrage direct (11 s). Usage : python3 specs/proto_host.py A|B|C [--stills t...]"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from engine import timeline as TL, ui, host2 as H, audio
from engine.timeline import Timeline, ease
from engine.character import T, Ry, S
from engine.host2 import G, MIC, OPEN, OPEN_L, SHOW, CAM, UP, CHIN, PROP, FIST, CLASP, DK_R, DK_F, REST, mir
V0, W, HH = .12, 1080, 1920
VAR = dict(A=dict(outfit="violet", title="1 - Debout avec micro"), B=dict(outfit="bordeaux", title="2 - Derriere le pupitre", desk=True), C=dict(outfit="sweat", title="3 - Style youtubeur"))
raw = json.load(open("specs/proto_words.json")); word = [w for w in raw if any(c.isalnum() for c in w["text"]) and w["text"][0] != "["]
ws = lambda a, b, o: [[round(w["start"] - o, 3), round(w["end"] - o, 3), w["text"]] for w in word if a <= w["start"] < b]
if not os.path.exists("voice_proto/q.mp3"):
    for n, a, b in (("intro", 0.15, 1.40), ("q", 1.40, 4.95), ("r", 5.05, 6.16)): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "voice_proto/raw/mc.mp3", "-ss", str(a), "-to", str(b), "-af", "afade=t=in:d=0.02", f"voice_proto/{n}.mp3"], check=True)
lines = dict(intro=dict(file="voice_proto/intro.mp3", dur=1.25, words=ws(0.15, 1.4, .15)), q1=dict(file="voice_proto/q.mp3", dur=3.55, words=ws(1.4, 5, 1.4)), r1=dict(file="voice_proto/r.mp3", dur=1.11, words=ws(5.05, 7, 5.05)))
quiz = dict(title="Quiz Minecraft", hook=["QUIZ MINECRAFT", " "], theme="voxel", logo_sub="MINECRAFT", outro=[" ", " ", " "], voice=dict(lines=lines),
            questions=[dict(q="Quelle créature verte explose quand elle s'approche ?", choices=["Zombie", "Creeper", "Slime", "Enderman"], answer=1, explain="Le Creeper !", palette="pitch")])


class Direct(Timeline):
    def __init__(self, r, k): self.k = k; self.v = VAR[k]; super().__init__(quiz, r, True, True)
    def _build(self):
        self.entrance = "none"; self.stance = .12; self.moves = self.spins = self.jumps = self.ball_windows = []; self.wave_t = 99; self.poses = []
        Q = V0 + 1.25; self.intro_end = Q; self.hook2_t = 99; C = Q + 3.55 + .05; R = C + 3.1; self.duration = R + 3.0; self.outro_start = self.duration + 5
        self.blocks = [dict(i=0, S=Q, vq=Q, panel=Q + .55, ans=[Q + 1.5 + j * .16 for j in range(4)], C=C, R=R, vr=R + .1, E=self.duration + 3, pal="pitch")]; self.Q, self.C, self.R = Q, C, R
        self.lines = [(V0, "intro", 9), (Q, "q1", 9), (R + .1, "r1", 99)]
        self.sfx = [(0, "boom"), (0, "whoosh"), (Q + .5, "whoosh")] + [(Q + 1.5 + j * .16, "pop") for j in range(4)] + [(C + j, "tick") for j in range(3)] + [(C + 1, "drumroll"), (R, "ding"), (R + .05, "applause")]
        z = self.v.get("desk"); y = .06 if z else 0
        if self.k == "C": self.cams = [(0, (.10, 1.72, 2.9), (0, 1.60, 0), 44), (Q, (.0, 1.66, 2.55), (0, 1.55, 0), 44), (C + 3, (-.05, 1.66, 2.35), (0, 1.56, 0), 43), (self.duration, (.05, 1.68, 2.6), (0, 1.55, 0), 44)]
        elif z: self.cams = [(0, (.18, 1.82, 3.3), (0, 1.52, 0), 45), (Q, (.0, 1.76, 2.95), (0, 1.50, 0), 45), (C + 3, (-.05, 1.74, 2.7), (0, 1.52, 0), 44), (self.duration, (.08, 1.78, 3.0), (0, 1.50, 0), 45)]
        else: self.cams = [(0, (.15, 1.75, 3.6), (0, 1.45, 0), 46), (Q, (.05, 1.66, 3.05), (0, 1.50, 0), 46), (C + 3, (0, 1.64, 2.7), (0, 1.53, 0), 44), (self.duration, (.1, 1.68, 3.1), (0, 1.48, 0), 46)]
        self.syl = []; self.speak_spans = []; self.word_starts = []; self.blinks = [99]; beats = []
        for st, key, end in self.lines:
            self.speak_spans.append((st, st + lines[key]["dur"]))
            for a, b, w in lines[key]["words"]:
                n = TL.syllables(w)
                for j in range(n): self.syl.append((st + a + (b - a) * j / n, st + a + (b - a) * (j + 1) / n, .5 + .35 * ((len(w) * 7 + j * 3) % 5) / 4))
                if len(w) > 3: beats.append((st + a, 1. if len(w) > 6 else .6))
        up, side = (-7, 11), (9, 8); e = []
        if self.k == "A":
            rest = REST(-1)
            e = [(-1, G(OPEN, MIC, smile=.8, brow=.6)), (0.0, G(OPEN, MIC, smile=.95, brow=.7, lean=2)), (Q - .1, G(CAM, MIC, smile=.7, brow=.5, lean=3)), (Q + .75, G(UP, MIC, look=up, brow=.5, turn=-4, smile=.5)), (Q + 1.75, G(OPEN, MIC, smile=.55, brow=.35)),
                 (C - .1, G(CAM, MIC, smile=.7, brow=.6, tilt=-4, lean=3)), (C + .75, G(rest, MIC, look=side, brow=.2, brow_d=.5, smile=.3, tilt=5)), (C + 1.9, G(rest, MIC, smile=.6, brow=.6, lean=2)), (self.R - .02, G(OPEN, MIC, brow=.9, smile=.9, lean=2)), (self.R + .8, G(FIST, MIC, smile=1., brow=.7, crouch=.02, head=-3)), (self.R + 1.8, G(OPEN, MIC, smile=.8, brow=.3, tilt=3))]
        elif z:
            l0, l1 = mir(DK_R), mir(DK_F); sl = mir(OPEN)
            e = [(-1, G(DK_R, l0, smile=.8, brow=.5)), (0.0, G(OPEN, sl, smile=.95, brow=.7, lean=5)), (Q - .1, G(CAM, l0, smile=.7, brow=.5, lean=6)), (Q + .75, G(UP, l0, look=up, brow=.5, turn=-5, smile=.5, lean=3)), (Q + 1.75, G(OPEN, l0, smile=.55, brow=.35, lean=4)), (Q + 2.75, G(OPEN, sl, smile=.6, brow=.5, lean=5)),
                 (C - .05, G(DK_F, l1, smile=.65, brow=.6, lean=8, still=1)), (C + .8, G(DK_F, l1, look=side, brow=.2, brow_d=.6, smile=.3, tilt=5, lean=7, still=1)), (C + 1.9, G(DK_F, l1, smile=.6, brow=.7, lean=10, still=1)), (self.R - .02, G(SHOW, l0, brow=.9, smile=.95, lean=3)), (self.R + .8, G(FIST, mir(FIST), smile=1., brow=.8, lean=0, head=-3)), (self.R + 1.8, G(OPEN, l0, smile=.8, brow=.3, tilt=3, lean=4))]
        else:
            sl = mir(OPEN)
            e = [(-1, G(OPEN, sl, smile=.8, brow=.6)), (0.0, G(OPEN, sl, smile=1., brow=.8, lean=4)), (Q - .1, G(CAM, mir(CLASP), smile=.75, brow=.5, lean=4)), (Q + .75, G(SHOW, OPEN_L, look=up, brow=.6, turn=-5, smile=.55)), (Q + 1.7, G(OPEN, sl, smile=.6, brow=.4, lean=3)), (Q + 2.7, G(CLASP, mir(CLASP), smile=.6, brow=.5, lean=4)),
                 (C - .05, G(CHIN, mir(PROP), look=side, brow=.2, brow_d=.7, smile=.3, tilt=6, still=1)), (C + 1.6, G(CHIN, mir(PROP), smile=.65, brow=.7, brow_d=.4, tilt=4, lean=4, still=1)), (self.R - .02, G(OPEN, sl, brow=1., smile=.95, lean=2)), (self.R + .8, G(FIST, mir(FIST), smile=1., brow=.8, crouch=.02, head=-3)), (self.R + 1.8, G(CAM, OPEN_L, smile=.85, brow=.4, tilt=4))]
        e = [(max(-1, t - .06), p) for t, p in e]; self.host = H.Host(e, beats, self.speak_spans, self.syl, self.duration, desk=bool(z))
    def _textures(self):
        super()._textures()
        for k in ("q0", "x0"): self.r.textures.pop(k)[0].release()
        q = quiz["questions"][0]; self.r.texture("q0", ui.question_panel(1, 5, q["q"])); self.r.texture("x0", ui.question_panel(1, 5, q["explain"]))
    def host_x(self, t): return 0.
    def frame(self, t):
        F = super().frame(t); F["draws"] = self.host.draws(t); F["key_col"] = (1.0, .95, .92)
        if self.v.get("desk"):
            F["props"] = list(F["props"]) + [("desk", T(0, .121, .47))]; F["screens"] = F["screens"] + [dict(tex="logo", pos=(0, .83, .665), yaw=0, w=.5, gain=1.0)]
        return F
    def ui(self, t):
        E = [e for e in super().ui(t) if e["tex"] not in ("hook2", "o1", "o2", "o3", "logo")]
        for e in E:
            if e["tex"] == "hook1": e["cy"] = .17
        return E


if __name__ == "__main__":
    k = sys.argv[1]; from engine.render import Renderer
    r = Renderer(W, HH, cache="cache_hq", samples=4); H.install(r, VAR[k]["outfit"]); tl = Direct(r, k); print(k, tl.duration)
    img = lambda t: Image.frombytes("RGB", (W, HH), r.render(tl.frame(t))).transpose(Image.FLIP_TOP_BOTTOM)
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[3:]]; sh = Image.new("RGB", (360 * len(ts), 640)); [sh.paste(img(t).resize((360, 640)), (360 * i, 0)) for i, t in enumerate(ts)]; sh.save(f"controle/proto_{k}.jpg", quality=88); sys.exit()
    out = f"sortie/proto_{k}.mp4"; audio.build_mix(tl, f"sortie/proto_{k}.wav", voice_root=".")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", "30", "-i", "-", "-i", f"sortie/proto_{k}.wav", "-vf", "vflip", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(int(tl.duration * 30)): p.stdin.write(r.render(tl.frame(f / 30)))
    p.stdin.close(); p.wait(); print("OK", out)
