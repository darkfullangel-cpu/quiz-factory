"""Quiz Vilebrequin (29/12/2026)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, "specs")
from batch_fin_build import split_take
N = "\u00a0"
QZ = {
 "vilebrequin": dict(title="Vilebrequin : tu connais vraiment le drama ? 🔧🔥", hook=["VILEBREQUIN", "T'AS SUIVI LE DRAMA ?"], logo_sub="VILEBREQUIN", q=[
  ("Quelle voiture ont-ils transformée en monstre ?", ["Renault Twingo", "Fiat Multipla", "Fiat Panda", "Renault Kangoo"], 1, "Le Multipla, devenu le 1000tipla !", "sunset"),
  ("Combien de chevaux au banc pour le 1000tipla ?", ["1 000", "1 108", "1 500", "1 294"], 3, "1 294 chevaux ! Dans un Multipla !", "gold"),
  ("En quelle année la chaîne s'arrête-t-elle ?", ["2023", "2021", "2022", "2024"], 0, "2023 ! En décembre !", "royal"),
  ("En 2024, quel mois le drama éclate-t-il ?", ["Mars", "Juin", "Août", "Octobre"], 2, "En août, avec la vidéo de Pierre !", "sky"),
  ("Combien de temps dure la réponse de Sylvain ?", ["15 min", "55 min", "25 min", "40 min"], 1, "55 minutes ! Presque un film !", "pitch")]),
}
LK = ["intro"] + [f"{a}{i}" for i in range(1, 6) for a in "qr"]
if __name__ == "__main__":
    M = json.load(open("specs/vile_media.json")); base = json.load(open("quiz_hp_v2.json")); os.makedirs("voice_jan", exist_ok=True)
    for k, z in QZ.items():
        par = [p for p in M[k]["prompt"].split("\n\n") if p.strip()]; assert len(par) == len(LK), len(par); fs = [f"voice_jan/{k}_{x}.mp3" for x in LK]
        L = {x: dict(text=t, file=f, **p) for x, t, f, p in zip(LK, par, fs, split_take(M[k]["words"], par, f"voice_jan/raw/{k}.mp3", fs))}; q = json.loads(json.dumps(base)); L["outro"] = base["voice"]["lines"]["outro"]
        q["voice"] = dict(engine="ElevenLabs eleven_v4", voice_name="Julien", voice_id="30MA7zYVNHAmlXqFhk8P", lines=L)
        q["questions"] = [dict(q=a.replace(" ?", N + "?"), choices=b, answer=c, explain=d.replace(" !", N + "!"), palette=e) for a, b, c, d, e in z["q"]]
        q.update(title=z["title"], hook=z["hook"], logo_sub=z["logo_sub"], decor=k, format="desk"); json.dump(q, open(f"quiz_{k}_v2.json", "w"), ensure_ascii=False, indent=1)
        print(k, {x: round(L[x]["dur"], 2) for x in LK})
