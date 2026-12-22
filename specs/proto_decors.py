import sys, os
sys.path.insert(0, "."); sys.path.insert(0, "specs")
import proto_host as P
from PIL import Image
from engine import decors as D, host2 as H
from engine.render import Renderer
r = Renderer(P.W, P.HH, cache="cache_hq", samples=4); H.install(r, "bordeaux"); tl = P.Direct(r, "B"); os.makedirs("sortie/decors", exist_ok=True); ims = []
for i, k in enumerate(sys.argv[1:] or D.DECORS):
    F = D.apply(tl.frame(4.35), r, k); F["particles"] = F["particles"][:0]; r.render(F)
    im = Image.frombytes("RGB", (P.W, P.HH), r.render(F)).transpose(Image.FLIP_TOP_BOTTOM); im.save(f"sortie/decors/{list(D.DECORS).index(k) + 1} - {D.DECORS[k][5]}.jpg", quality=92); ims.append(im.resize((540, 960))); print(k, flush=True)
s = Image.new("RGB", (1640, 970 * ((len(ims) + 2) // 3))); [s.paste(m, (i % 3 * 550, i // 3 * 970)) for i, m in enumerate(ims)]; s.save("controle/decors.jpg", quality=88)
