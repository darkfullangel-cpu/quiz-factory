"""Outils de production par lot : job de récupération des voix et fichier quiz JSON."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch_dec import QUIZZES
KEYS = ["intro", "q1", "r1", "q2", "r2", "q3", "r3", "q4", "r4", "q5", "r5"]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def media():
    return json.load(open(os.path.join(ROOT, "specs/voice_media.json")))

def fetch_job(keys, name):
    m = media(); files = []
    for key in keys:
        for i, k in enumerate(KEYS):
            if k in m.get(key, {}) and not os.path.exists(os.path.join(ROOT, f"voice_{key}/{i:02d}_{k}.mp3")):
                files.append({"name": f"{i:02d}_{k}.mp3", "url": m[key][k]["url"], "out": f"voice_{key}"})
    # un job par dossier
    by = {}
    for f in files: by.setdefault(f.pop("out"), []).append(f)
    out = []
    for d, fs in by.items():
        p = os.path.join(ROOT, f"jobs/fetch/{name}_{d}.json")
        json.dump({"out_dir": d, "files": fs}, open(p, "w"), indent=1); out.append(p)
    return out

def words_of(mm):
    return [[round(w["start"], 3), round(w["end"], 3), w["text"]] for w in mm["words"]
            if w.get("type", "word") == "word" and re.search(r"\w", w["text"])]

def hook2(mm):
    n = 0
    for w in mm["words"]:
        t = w["text"].strip()
        if re.fullmatch(r"[?!.]+", t): return n
        if re.search(r"\w", t):
            n += 1
            if re.search(r"[?!.]$", t): return n
    return 1

def build_quiz(key):
    q = QUIZZES[key]; m = media()[key]
    for i, k in enumerate(KEYS):
        f = os.path.join(ROOT, f"voice_{key}/{i:02d}_{k}.mp3")
        if not os.path.exists(f): raise SystemExit(f"voix manquante : {f}")
    gta = json.load(open(os.path.join(ROOT, "quiz_gta6.json")))
    lines = {}
    for i, k in enumerate(KEYS):
        mm = m[k]
        lines[k] = {"text": mm["prompt"], "file": f"voice_{key}/{i:02d}_{k}.mp3", "dur": mm["duration_secs"], "words": words_of(mm)}
    lines["outro"] = json.load(open(os.path.join(ROOT, "voice_common/outro_site.json")))  # conclusion commune avec le lien du site (16/12/2026)
    qs = [dict(q=t, choices=c, answer=a, explain=e, palette=q["palettes"][i]) for i, (t, c, a, e) in enumerate(q["questions"])]
    quiz = {"title": q["title"], "hook": q["hook"], "theme": q["theme"], "logo_sub": q["logo_sub"], "questions": qs,
            "outro": ["Alors, combien sur 5 ?", "Ton score en commentaire !", "Abonne-toi pour le prochain quiz"],
            "hook2_word": hook2(m["intro"]),
            "outro_site": "Rejoue sur notre site : lien en bio !", "outro_site_t": 2.9, "outro_sub_t": 6.15,
            "voice": {"engine": "ElevenLabs eleven_v4", "voice_name": "Grégory - Dynamic", "voice_id": "ctilxqiD5xHFsAqEwjvS", "lines": lines}}
    p = os.path.join(ROOT, f"quiz_{key}.json")
    json.dump(quiz, open(p, "w"), ensure_ascii=False, indent=1)
    return p, quiz["hook2_word"]

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fetch": print(fetch_job(sys.argv[3:], sys.argv[2]))
    if cmd == "quiz": print(build_quiz(sys.argv[2]))
