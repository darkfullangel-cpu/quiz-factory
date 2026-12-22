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
from collections import deque
import cv2
LOOK = 4   # le rectangle noir peut durer 2 ou 3 images de suite : on compare avec les 4 suivantes
lum = lambda f: f[::4, ::4].max(axis=2)
def rectangle(c, p, later):
    """Vrai si un bloc à bords droits devient noir d'un coup puis se rallume dans les 4 images suivantes (bug de rendu)."""
    if ((c < 4) & (p >= 18)).sum() < 60: return False
    for q in later:
        k = cv2.morphologyEx(((c < 4) & (p >= 5) & (q >= 5)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(k, connectivity=8)
        for m in range(1, n):
            x, y, w, h, a = st[m]
            if a < 250 or w < 12 or h < 12: continue
            z = lab[y:y + h, x:x + w] == m; lit = (p[y:y + h, x:x + w] >= 18) & z
            sides = [z[:, 0:2].any(1).mean(), z[:, -2:].any(1).mean(), z[0:2].any(0).mean(), z[-2:].any(0).mean()]
            if lit.sum() >= 60 and a > .45 * w * h and sum(v > .55 for v in sides) >= 2: return True
    return False
buf = deque(); prev = None; i = 0; bad = []
while len(buf) < LOOK + 1:
    f = read()
    if f is None: break
    buf.append((f, lum(f)))
while buf:
    cur = buf.popleft(); f = read()
    if f is not None: buf.append((f, lum(f)))
    if prev is not None and buf and rectangle(cur[1], prev[1], [q for _, q in buf]):
        bad.append(i); cur = prev
    emit(cur[0]); prev = cur; i += 1
for e in encs: e.stdin.close(); e.wait()
print(a.src.split('/')[-1], "images :", i, "| corrigées :", bad)
