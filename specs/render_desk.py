"""Rendu d'un Short au pupitre : image calculée en 1440x2560, contrôle de chaque image (recalculée si un bloc noir apparaît),
sorties publish/<clé>.mp4 (1080x1920) et publish/<clé>_yt.mp4 (1440x2560). Usage : render_desk.py <clé> [--stills t...]"""
import sys, os, json, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image
from engine.render import Renderer
from engine.timeline_desk import DeskTimeline
from engine import audio
k = sys.argv[1]; W, H = 1440, 2560; st = "--stills" in sys.argv; quiz = json.load(open(f"quiz_{k}_v2.json"))
if st: W, H = 1080, 1920
r = Renderer(W, H, cache="cache_hq", samples=4); tl = DeskTimeline(quiz, r); print(k, "durée", round(tl.duration, 2), flush=True); again = 0


def frame(t):
    global again; F = tl.frame(t); last = None
    for _ in range(8):
        b = r.render(F); a = np.frombuffer(b, np.uint8).reshape(H, W, 3); n = int((a[::16, ::16].max(2) < 10).sum())
        if n < 12 or (last is not None and abs(n - last) <= 2): return b, a       # propre, ou zone sombre normale (identique deux fois de suite)
        last = n; again += 1
    return b, a


if st:
    ts = [float(x) for x in sys.argv[3:]]; n = len(ts); sh = Image.new("RGB", (360 * n, 640)); frame(1)
    for i, t in enumerate(ts): sh.paste(Image.fromarray(frame(t)[1][::-1]).resize((360, 640), Image.LANCZOS), (360 * i, 0))
    sh.save(f"controle/desk_{k}.jpg", quality=90); sys.exit()
wav = f"sortie/{k}_v2.wav"; audio.build_mix(tl, wav, voice_root=ROOT); X = lambda mr, crf: ["-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", str(crf), "-profile:v", "high", "-pix_fmt", "yuv420p", "-maxrate", f"{mr}M", "-bufsize", f"{mr*2}M", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
A = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart"]; os.makedirs("sortie/v2", exist_ok=True); a1, a2 = f"sortie/v2/{k}.mp4", f"sortie/v2/{k}_yt.mp4"
fc = "[0:v]vflip,split[a][b];[a]scale=1080:1920:flags=lanczos:out_color_matrix=bt709,unsharp=3:3:0.25[x];[b]scale=out_color_matrix=bt709[y]"
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", wav, "-filter_complex", fc, "-map", "[x]", "-map", "1:a"] + X(9, 15) + A + [a1, "-map", "[y]", "-map", "1:a"] + X(11, 16) + A + [a2], stdin=subprocess.PIPE)
N = int(tl.duration * 30); t0 = time.time()
for f in range(N):
    p.stdin.write(frame(f / 30)[0])
    if f % 150 == 0: print(f"image {f}/{N} ({time.time()-t0:.0f} s) recalculées {again}", flush=True)
p.stdin.close(); assert p.wait() == 0
for o in (a1, a2): subprocess.run(["ffmpeg", "-v", "error", "-i", o, "-f", "null", "-"], check=True); os.replace(o, f"publish/{os.path.basename(o)}")
print("===", k, "TERMINÉ", round(time.time() - t0), "s ; images recalculées :", again, flush=True)
