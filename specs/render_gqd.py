"""Grand Quiz au pupitre : un morceau (calculé en 2560x1440, réduit en 1080p) ou la piste son.
python specs/render_gqd.py quiz_gq2.json <k> <N> | son"""
import json, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); os.chdir(ROOT); os.makedirs("sortie", exist_ok=True)
from engine.timeline_lives_desk import LivesDeskTimeline
q = json.load(open(sys.argv[1]))
if sys.argv[2] == "son":
    from engine import audio
    class R:
        def texture(self, *a): pass
    tl = LivesDeskTimeline(q, R()); audio.build_mix(tl, "sortie/gqd.wav", voice_root=ROOT); print(tl.duration); sys.exit()
from engine.render import Renderer
W, H = 2560, 1440; k, N = int(sys.argv[2]), int(sys.argv[3]); r = Renderer(W, H, cache="cache_hq", samples=4); tl = LivesDeskTimeline(q, r); n = int(tl.duration * 30); a, b = n * k // N, n * (k + 1) // N; t0 = time.time()
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "vflip,scale=1920:1080:flags=lanczos:out_color_matrix=bt709,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "9", "-pix_fmt", "yuv420p", f"sortie/gqd_{k:02d}.mp4"], stdin=subprocess.PIPE)
for f in range(a, b):
    p.stdin.write(r.render(tl.frame(f / 30)))
    if f % 60 == 0: print(f - a, "/", b - a, round(time.time() - t0), "s", flush=True)
p.stdin.close(); sys.exit(p.wait())
