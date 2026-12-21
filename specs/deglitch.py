"""Passe finale unique (une seule réencodage) :
- remplace les images isolées à rectangle noir (bug du rendu logiciel) par l'image précédente ;
- ajoute la miniature en première image (0,5 s) si --cover est donné ;
- netteté (unsharp) + léger contraste, encodage haute qualité pour que les réseaux recompressent mieux ;
- option --yt : sort aussi une version 1440x2560 pour YouTube (YouTube utilise alors un meilleur codec).
Usage : python3 specs/deglitch.py entree.mp4 [sortie.mp4] [--cover mini.jpg] [--yt sortie_1440.mp4]"""
import sys, subprocess, argparse, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst", nargs="?")
ap.add_argument("--cover"); ap.add_argument("--yt"); ap.add_argument("--wh", default="1080x1920"); a = ap.parse_args()
W, H = map(int, a.wh.split("x")); N = W*H*3; FPS = 30; COVER_FR = 15
dec = subprocess.Popen(["ffmpeg","-v","error","-i",a.src,"-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE)
def read():
    b = dec.stdout.read(N)
    return np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == N else None
def dark(f): return f[::4, ::4].max(axis=2) < 3
VF = "unsharp=5:5:0.55:3:3:0.0,eq=contrast=1.04:saturation=1.06"
# débit plafonné : fichiers < 100 Mo (limite GitHub) tout en restant bien au-dessus de ce que les réseaux gardent
def X264(maxrate): return ["-c:v","libx264","-preset","faster","-tune","animation","-crf","15","-profile:v","high","-pix_fmt","yuv420p",
        "-maxrate",maxrate,"-bufsize",str(int(maxrate[:-1])*2)+"M","-r",str(FPS)]
encs = []
if a.dst or a.yt:
    delay = COVER_FR * 1000 // FPS if a.cover else 0
    af = ["-af", f"adelay={delay}:all=1"] if delay else []
    def enc(out, vf, maxrate):
        return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-i",a.src,"-map","0:v","-map","1:a","-vf",vf] + X264(maxrate) + af + ["-c:a","aac","-b:a","192k","-ar","48000",
            "-movflags","+faststart","-shortest", out], stdin=subprocess.PIPE)
    if a.dst: encs.append(enc(a.dst, VF, "9M"))
    if a.yt: encs.append(enc(a.yt, VF + (",scale=1440:2560:flags=lanczos" if H > W else ",scale=2560:1440:flags=lanczos"), "11M" if H > W else "16M"))
def emit(fr):
    for e in encs: e.stdin.write(fr.tobytes())
if a.cover and encs:
    cv = np.asarray(Image.open(a.cover).convert("RGB").resize((W, H), Image.LANCZOS), np.uint8)
    for _ in range(COVER_FR): emit(cv)
prev, cur, nxt = None, read(), read(); i = 0; bad = []
while cur is not None:
    out = cur
    if prev is not None and nxt is not None:
        m = dark(cur) & ~dark(prev) & ~dark(nxt)
        if m.sum() > 400:
            bad.append(i); out = prev
    emit(out)
    prev, cur, nxt = out, nxt, read(); i += 1
for e in encs: e.stdin.close(); e.wait()
print(a.src.split('/')[-1], "images :", i, "| corrigées :", bad)
