"""Format « pupitre + démarrage direct » : écrit quiz_<clé>_v2.json à partir des quiz existants et des nouvelles prises."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, "specs")
from batch_fin_build import split_take
M = json.load(open("specs/desk_media.json")); KEYS = ["gta6b", "legendes", "francegeo", "hp", "records", "dessins", "rapnoms"]
TITLES = dict(rapus="QUIZ RAP US", reveillon="QUIZ RÉVEILLON", gta6b="QUIZ GTA 6", legendes="LÉGENDES DU FOOT", francegeo="QUIZ FRANCE", hp="QUIZ HARRY POTTER", records="RECORDS DU MONDE", dessins="DESSINS ANIMÉS", rapnoms="QUIZ RAP FR")
SUBS = dict(rapus="5 QUESTIONS", reveillon="JOUE EN FAMILLE", gta6b="5 QUESTIONS", legendes="LE QUIZ", francegeo="5 QUESTIONS", hp="5 QUESTIONS", records="LE QUIZ", dessins="LE QUIZ", rapnoms="SPÉCIAL NOUVEL AN")
par = lambda k: [p for p in M[k]["prompt"].split("\n\n") if p.strip()]
os.makedirs("voice_desk", exist_ok=True)
J_FIN = json.load(open("specs/fin_media.json"))
intro = dict(zip(KEYS, zip(par("intros"), split_take(M["intros"]["words"], par("intros"), "voice_desk/raw/intros.mp3", [f"voice_desk/intro_{k}.mp3" for k in KEYS]))))
o_ = json.load(open("voice_common/outro_site_julien.json")); outro = dict(text=o_["text"], file="voice_desk/outro.mp3", **split_take(J_FIN["outro"]["words"], [o_["text"]], "voice_fin/raw/outro.mp3", ["voice_desk/outro.mp3"])[0]); LK = ["intro"] + [f"{a}{i}" for i in range(1, 6) for a in "qr"]
for k in ["rapus", "reveillon"] + KEYS:
    q = json.load(open(f"quiz_{k}.json")); L = q["voice"]["lines"]
    if k in KEYS:
        ps = [L[x]["text"] for x in LK]; fs = [f"voice_desk/{k}_{x}.mp3" for x in LK]; F = J_FIN[k]; L = {x: dict(text=t, file=f, **p) for x, t, f, p in zip(LK, ps, fs, split_take(F["words"], ps, f"voice_fin/raw/{k}.mp3", fs))}
        t, p = intro[k]; L["intro"] = dict(text=t, file=f"voice_desk/intro_{k}.mp3", **p)
    else:
        fs = [f"voice_desk/{k}_{x}.mp3" for x in LK]; L = {x: dict(text=t, file=f, **p) for x, t, f, p in zip(LK, par(k), fs, split_take(M[k]["words"], par(k), f"voice_desk/raw/{k}.mp3", fs))}
    L["outro"] = outro; q["voice"] = dict(engine="ElevenLabs eleven_v4", voice_name="Julien", voice_id="30MA7zYVNHAmlXqFhk8P", lines=L)
    q["outro_site_t"] = next(w[0] for w in outro["words"] if w[2].lower().startswith("viens")); q["outro_sub_t"] = next(w[0] for w in outro["words"] if w[2].lower().startswith("abonne"))
    import re
    for x in q["questions"]: x["explain"] = re.sub(r"(?<=\d) (?=\d{3})", "\u00a0", x["explain"]).replace(" m !", "\u00a0m\u00a0!").replace(" km", "\u00a0km")
    q.update(format="desk", decor=k, hook=[TITLES[k], SUBS[k]]); json.dump(q, open(f"quiz_{k}_v2.json", "w"), ensure_ascii=False, indent=1); print(k, round(L["intro"]["dur"], 2), [round(L[x]["dur"], 1) for x in LK[1:]])
