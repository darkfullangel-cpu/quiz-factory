"""Short Israël (28/12/2026) : découpe la prise Julien en 11 répliques et écrit quiz_israel_v2.json (format pupitre, démarrage direct).
Le reste (outro, mise en page) vient de quiz_hp_v2.json. Usage : python3 specs/israel_build.py"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, "specs")
from batch_fin_build import split_take

M = json.load(open("specs/israel_media.json"))["israel"]
par = [p for p in M["prompt"].split("\n\n") if p.strip()]
LK = ["intro"] + [f"{a}{i}" for i in range(1, 6) for a in "qr"]
assert len(par) == len(LK), len(par)
os.makedirs("voice_israel", exist_ok=True)
fs = [f"voice_israel/{x}.mp3" for x in LK]
P = split_take(M["words"], par, "voice_israel/raw/israel.mp3", fs)

q = json.load(open("quiz_hp_v2.json"))
L = {x: dict(text=t, file=f, **p) for x, t, f, p in zip(LK, par, fs, P)}
L["outro"] = q["voice"]["lines"]["outro"]
q["voice"] = dict(engine="ElevenLabs eleven_v4", voice_name="Julien", voice_id="30MA7zYVNHAmlXqFhk8P", lines=L)
Q = [("Quelle est la monnaie d'Israël ?", ["Dinar", "Shekel", "Livre", "Dirham"], 1, "Le shekel !", "sky"),
     ("Quel lac salé est le point le plus bas de la Terre ?", ["Lac de Tibériade", "Mer Rouge", "Mer Morte", "Mer Caspienne"], 2, "La mer Morte, à plus de 430\u00a0m sous le niveau de la mer !", "royal"),
     ("Quelle actrice israélienne joue Wonder Woman ?", ["Natalie Portman", "Scarlett Johansson", "Margot Robbie", "Gal Gadot"], 3, "Gal Gadot !", "sunset"),
     ("Quelle appli GPS est née en Israël ?", ["Waze", "Google Maps", "Citymapper", "Mappy"], 0, "Waze, rachetée par Google en 2013 !", "gold"),
     ("Quelle ville israélienne est surnommée « la Ville blanche » ?", ["Haïfa", "Eilat", "Tel Aviv", "Nazareth"], 2, "Tel Aviv, pour ses milliers de bâtiments Bauhaus !", "pitch")]
q["questions"] = [dict(q=a, choices=b, answer=c, explain=d, palette=e) for a, b, c, d, e in Q]
q.update(title="Israël : t'es incollable ? 🇮🇱 Quiz Israël", hook=["QUIZ ISRAËL", "5 QUESTIONS"], logo_sub="ISRAËL", decor="israel", format="desk")
json.dump(q, open("quiz_israel_v2.json", "w"), ensure_ascii=False, indent=1)
print({x: round(L[x]["dur"], 2) for x in LK})
