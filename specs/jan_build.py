"""Lot du 01 au 04/01/2027 (Harry Potter hard, Géo hard, Minecraft hardcore, Menace Santana) : découpe les prises de Julien et écrit quiz_<clé>_v2.json."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, "specs")
from batch_fin_build import split_take
N = "\u00a0"
QZ = {
 "hphard": dict(title="Harry Potter version HARD : personne n'a la 5 ⚡", hook=["HARRY POTTER HARD", "PERSONNE N'A LA 5"], logo_sub="HARRY POTTER", q=[
  ("De quelle voie part le Poudlard Express ?", ["7 ½", "9 ¾", "8 ¼", "10 ½"], 1, "Voie 9 ¾, bien sûr !", "royal"),
  ("À quel poste joue Harry au Quidditch ?", ["Batteur", "Gardien", "Poursuiveur", "Attrapeur"], 3, "Attrapeur, comme son nom l'indique !", "sunset"),
  ("Comment s'appelle l'elfe de la famille Black ?", ["Kreattur", "Dobby", "Winky", "Gripsec"], 0, "Kreattur, et il n'est pas commode !", "pitch"),
  ("Quelle créature tire les diligences de Poudlard ?", ["Hippogriffe", "Licorne", "Sombral", "Centaure"], 2, "Le Sombral ! Il faut avoir vu la mort pour le voir !", "sky"),
  ("En quel bois est la baguette de Harry ?", ["Chêne", "Houx", "If", "Saule"], 1, "En houx, avec une plume de phénix !", "gold")]),
 "geohard": dict(title="Géo version HARD : tu vas rater la 5 🌍", hook=["GÉO VERSION HARD", "TROP FACILE ? ON VA VOIR"], logo_sub="GÉO HARD", q=[
  ("Quelle est la capitale du Maroc ?", ["Casablanca", "Fès", "Rabat", "Tanger"], 2, "Rabat ! Et pas Casablanca !", "sunset"),
  ("Quel est le pays le plus peuplé du monde ?", ["Chine", "Inde", "États-Unis", "Indonésie"], 1, "L'Inde ! Elle a dépassé la Chine !", "gold"),
  ("Quel fleuve traverse Budapest ?", ["Danube", "Rhin", "Vistule", "Elbe"], 0, "Le beau Danube !", "sky"),
  ("Quel est le plus petit pays d'Afrique ?", ["Gambie", "Comores", "Maurice", "Seychelles"], 3, "Les Seychelles !", "pitch"),
  ("Quelle est la capitale de la Birmanie ?", ["Rangoun", "Mandalay", "Naypyidaw", "Vientiane"], 2, "Naypyidaw ! Rangoun, c'était avant !", "royal")]),
 "mchard": dict(title="Minecraft HARDCORE : seuls les vrais ont 5/5 ⛏️", hook=["MINECRAFT HARDCORE", "SEULS LES VRAIS ONT 5/5"], logo_sub="HARDCORE", q=[
  ("Quel animal fait fuir les Creepers ?", ["Le loup", "Le renard", "La poule", "Le chat"], 3, "Le chat ! Ils en ont une peur bleue !", "pitch"),
  ("Combien de blocs forment le portail de l'End ?", ["8", "12", "10", "16"], 1, "12 blocs, et un œil dans chacun !", "royal"),
  ("Combien de fragments pour un lingot de Netherite ?", ["4", "1", "2", "9"], 0, "4 fragments, et 4 lingots d'or !", "gold"),
  ("Vers quelle couche miner le diamant depuis la 1.18 ?", ["11", "0", "-59", "64"], 2, "-59 ! La couche 11, c'est fini !", "sky"),
  ("Quel était le tout premier nom de Minecraft ?", ["Block World", "Cave Game", "Infiniminer", "Mine Story"], 1, "Cave Game, le jeu de la grotte !", "sunset")]),
 "menace": dict(title="T'es un vrai fan de Menace Santana ? 🎭", hook=["MENACE SANTANA", "SEULS LES FANS ONT LA 5"], logo_sub="MENACE SANTANA", q=[
  ("Que porte-t-il pour cacher son visage ?", ["Un casque", "Une capuche", "Un masque", "Un foulard"], 2, "Un masque ! Personne ne connaît son visage !", "sunset"),
  ("De quelle banlieue vient-il ?", ["Lyon", "Paris", "Marseille", "Lille"], 0, "Lyon ! De Rillieux-la-Pape !", "royal"),
  ("Complète sa série : « Freestyle… » ?", ["Virus", "Vaccin", "Masque", "Covid"], 3, "Freestyle Covid !", "pitch"),
  ("Quel projet a-t-il sorti en 2025 ?", ["Casper", "Vilain", "Noir", "Skiboy"], 1, "Vilain !", "gold"),
  ("Quel est le titre de son projet de 2021 ?", ["« ? »", "« # »", "« ! »", "« & »"], 2, "Un simple point d'exclamation !", "sky")]),
}
LK = ["intro"] + [f"{a}{i}" for i in range(1, 6) for a in "qr"]
if __name__ == "__main__":
    M = json.load(open("specs/jan_media.json")); base = json.load(open("quiz_hp_v2.json")); os.makedirs("voice_jan", exist_ok=True)
    for k, z in QZ.items():
        par = [p for p in M[k]["prompt"].split("\n\n") if p.strip()]; assert len(par) == len(LK), len(par); fs = [f"voice_jan/{k}_{x}.mp3" for x in LK]
        L = {x: dict(text=t, file=f, **p) for x, t, f, p in zip(LK, par, fs, split_take(M[k]["words"], par, f"voice_jan/raw/{k}.mp3", fs))}; q = json.loads(json.dumps(base)); L["outro"] = base["voice"]["lines"]["outro"]
        q["voice"] = dict(engine="ElevenLabs eleven_v4", voice_name="Julien", voice_id="30MA7zYVNHAmlXqFhk8P", lines=L)
        q["questions"] = [dict(q=a.replace(" ?", N + "?"), choices=b, answer=c, explain=d.replace(" !", N + "!"), palette=e) for a, b, c, d, e in z["q"]]
        q.update(title=z["title"], hook=z["hook"], logo_sub=z["logo_sub"], decor=k, format="desk"); json.dump(q, open(f"quiz_{k}_v2.json", "w"), ensure_ascii=False, indent=1)
        print(k, {x: round(L[x]["dur"], 2) for x in LK})
