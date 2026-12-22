"""QUIZ FACTORY - production d'une video de quiz a partir d'un fichier JSON.

Usage :
  python make_video.py quiz_demo.json --out sortie/quiz.mp4            (video complete)
  python make_video.py quiz_demo.json --stills 3.0 12.5 20.0          (planche d'images de controle)
  python make_video.py quiz_demo.json --out x.mp4 --no-voice           (sans voix off)
"""
import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image

from engine.render import Renderer
from engine.timeline import Timeline, FPS
from engine import audio

W, H = 1080, 1920


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quiz")
    ap.add_argument("--out", default="sortie/quiz.mp4")
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--long", action="store_true", help="format long horizontal 16:9 (Grand Quiz)")
    a = ap.parse_args()
    global W, H
    if a.long:
        W, H = 1920, 1080
    here = os.path.dirname(os.path.abspath(__file__))
    quiz = json.load(open(a.quiz, encoding="utf-8"))
    r = Renderer(W, H, cache=os.path.join(here, "cache_hq" if float(os.environ.get("QF_MESH_FINE", "0.6")) < 1 else "cache"),
                 samples=int(os.environ.get("QF_SAMPLES", "4")))
    if a.long:
        if quiz.get("format") == "lives":
            from engine.timeline_lives import LivesTimeline as LongTimeline
        else:
            from engine.timeline_long import LongTimeline
        tl = LongTimeline(quiz, r, voiced=not a.no_voice)
    else:
        tl = Timeline(quiz, r, compact=True, voiced=not a.no_voice)
    print(f"duree : {tl.duration:.2f} s")

    if a.stills is not None:
        ims = []
        for t in a.stills:
            buf = r.render(tl.frame(t))
            ims.append(Image.frombytes("RGB", (W, H), buf).transpose(Image.FLIP_TOP_BOTTOM))
        n = len(ims); cols = min(n, 4 if not a.long else 2); rows = (n + cols - 1) // cols
        sheet = Image.new("RGB", (cols * W // 3, rows * H // 3))
        for i, im in enumerate(ims):
            sheet.paste(im.resize((W // 3, H // 3)), ((i % cols) * W // 3, (i // cols) * H // 3))
        os.makedirs("controle", exist_ok=True)
        sheet.save("controle/planche.jpg", quality=88)
        print("controle/planche.jpg")
        return

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    end = a.end or tl.duration
    # 1) piste audio (musique + effets + voix si disponible)
    wav = os.path.splitext(a.out)[0] + "_mix.wav"
    voice_dir = None if a.no_voice else here
    audio.build_mix(tl, wav, voice_root=voice_dir)
    # 2) images -> ffmpeg
    tmp = os.path.splitext(a.out)[0] + "_video.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-vf", "vflip", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n0, n1 = int(a.start * FPS), int(end * FPS)
    t0 = time.time()
    for f in range(n0, n1):
        p.stdin.write(r.render(tl.frame(f / FPS)))
        if f % 150 == 0:
            el = time.time() - t0
            print(f"image {f}/{n1}  ({el:.0f} s)", flush=True)
    p.stdin.close(); p.wait()
    # 3) assemblage final
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-ss", str(a.start), "-t", str(end - a.start), "-i", wav,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", a.out], check=True)
    os.remove(tmp)
    print("OK ->", a.out, f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
