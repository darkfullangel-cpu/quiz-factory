"""Détecte les images isolées contenant un rectangle noir (bug du rendu logiciel) et les remplace par l'image précédente.
Usage : python3 specs/deglitch.py entree.mp4 sortie.mp4  (sans sortie : détection seule)"""
import sys, subprocess, numpy as np
src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else None
W, H = 1080, 1920; N = W*H*3
dec = subprocess.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"], stdout=subprocess.PIPE)
def read():
    b = dec.stdout.read(N)
    return np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == N else None
def dark(f): return f[::4, ::4].max(axis=2) < 3          # pixels quasi noirs (270x480)
enc = None
if dst:
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
        "-i",src,"-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",
        "-c:a","copy","-movflags","+faststart",dst], stdin=subprocess.PIPE)
prev, cur, nxt = None, read(), read(); i = 0; bad = []
while cur is not None:
    out = cur
    if prev is not None and nxt is not None:
        m = dark(cur) & ~dark(prev) & ~dark(nxt)
        if m.sum() > 400:
            bad.append(i); out = prev
    if enc: enc.stdin.write(out.tobytes())
    prev, cur, nxt = out, nxt, read(); i += 1
if enc: enc.stdin.close(); enc.wait()
print(src.split('/')[-1], "images :", i, "| corrigées :", bad)
