"""Grand Quiz n°2 : découpe les prises (voice_gq2/raw) et écrit quiz_gq2.json."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT + "/specs")
from gq2_data import Q, B, L, TAKES, take_keys, VOICE_ID
from batch_fin_build import split_take
M = json.load(open(ROOT + "/specs/gq2_media.json")); lines = {}; order = list(L)
for t in TAKES:
    ks = take_keys(t); fs = [f"voice_gq2/{order.index(k):02d}_{k}.mp3" for k in ks]
    for k, f, p in zip(ks, fs, split_take(M[t]["words"], [L[k] for k in ks], f"{ROOT}/voice_gq2/raw/{t}.mp3", fs)): lines[k] = dict(text=L[k], file=f, **p)
qs = []
def mk(q, tag):
    ty = "tf" if q[1] is None else ("img" if len(q) > 6 else "qcm"); d = dict(q=q[0], choices=q[1] or ["Vrai", "Faux"], answer=q[2], explain=q[3], type=ty, tag=tag)
    if ty == "img": d["img"] = q[6].replace(":", "_")
    return d
qs = [mk(q, f"QUESTION {i + 1}/30") for i, q in enumerate(Q)] + [mk(q, "RATTRAPAGE") for q in B]
MA = [("m1", "MANCHE 1", "L'ÉCHAUFFEMENT", "fete", 1, 8, 5, ["ocean", "intro", "sky", "neon"]), ("m2", "MANCHE 2", "L'IMAGE MYSTÈRE", "electrique", 9, 14, 7, ["neon", "vice", "royal"]),
      ("m3", "MANCHE 3", "VRAI OU FAUX", "rap", 15, 22, 5, ["lagoon", "pitch", "intro", "ice"]), ("m4", "MANCHE 4", "TROUVE L'INTRUS", "voxel", 23, 27, 8, ["sunset", "gold", "vice"]), ("m5", "LA FINALE", "MORT SUBITE", "electrique", 28, 30, 10, ["danger"])]
steps = []
for n, (ln, ti, su, th, a, b, cd, pal) in enumerate(MA):
    steps.append(dict(kind="manche", line=ln, title=ti, sub=su, theme=th, pal=pal[0], dark=ln == "m5"))
    for i in range(a, b + 1):
        if i == 30: steps.append(dict(kind="line", line="pre30", title="QUESTION 30", sub="TU L'ATTENDAIS !"))
        steps.append(dict(kind="q", i=i - 1, ql=f"q{i}", rl=f"r{i}", cd=cd, pal=pal[(i - a) % len(pal)]))
    if n < 4:
        steps.append(dict(kind="bonus_in", line=f"bt{n + 1}", title="RATTRAPAGE", sub="REGAGNE UNE VIE !")); steps.append(dict(kind="bonus", i=30 + n, ql=f"bq{n + 1}", rl=f"br{n + 1}", cd=cd))
quiz = dict(format="lives", title="Tu as 3 vies. Survivras-tu à ces 30 questions ?", hook=["", ""], theme="fete", questions=qs, steps=steps,
    score_grid=[["1 à 10", "ÉCHAUFFÉ"], ["11 à 20", "RÉSISTANT"], ["21 à 29", "SI PROCHE !"], ["30 réussies", "SURVIVANT"]], outro=["TOMBÉ À QUELLE QUESTION ?", "Abonne-toi pour le prochain Grand Quiz !"],
    voice=dict(engine="ElevenLabs eleven_v4", voice_name="Julien", voice_id=VOICE_ID, lines=lines))
json.dump(quiz, open(ROOT + "/quiz_gq2.json", "w"), ensure_ascii=False, indent=1); print(len(lines), round(sum(v["dur"] for v in lines.values())), "s de voix")
