"""Ajoute à specs/voice_media.json les répliques terminées d'un résultat creative_get_flow_run_status sauvegardé."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch_dec import QUIZZES
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = json.load(open(sys.argv[1]))
d = json.loads(raw[0]["text"]) if isinstance(raw, list) else raw
bytext = {m["prompt"]: m for m in d.get("media", []) if m.get("words")}
p = os.path.join(ROOT, "specs/voice_media.json"); store = json.load(open(p))
for key, q in QUIZZES.items():
    for k, t in q["voice"].items():
        if t in bytext: store.setdefault(key, {})[k] = bytext[t]
json.dump(store, open(p, "w"), ensure_ascii=False)
print("terminées :", len(bytext), "| en attente :", len(d.get("pending", [])))
for k, v in store.items(): print(k, len(v), "/11")
