"""Ajoute des quiz au site de jeu (docs/) et recale les dates de déblocage.
Usage : python3 specs/site_add.py   (lot du 25 au 31/12 + nouvelles dates des 22, 23 et 24/12)"""
import base64, json, os, subprocess, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "specs"))
from batch_fin import QUIZZES

NAMES = {"gta6b": "GTA 6 (2)", "legendes": "Légendes du foot", "francegeo": "Géographie de la France", "hp": "Harry Potter",
         "records": "Records du monde", "dessins": "Dessins animés", "rapnoms": "Spécial rap FR : vrais noms"}
NEW_DATES = {"rapfr2": "2026-12-22T10:00:00+01:00", "rapus": "2026-12-23T10:00:00+01:00", "reveillon": "2026-12-24T10:00:00+01:00"}


def enc(src, dst, start=None):
    cmd = ["ffmpeg", "-y", "-v", "error"] + (["-ss", f"{start:.3f}"] if start else []) + ["-i", src, "-ac", "1", "-b:a", "64k", dst]
    subprocess.run(cmd, check=True)


def main():
    p = os.path.join(ROOT, "docs/quizzes.json")
    data = json.load(open(p, encoding="utf-8"))
    for e in data:
        if e["k"] in NEW_DATES:
            e["d"] = NEW_DATES[e["k"]]
    have = {e["k"] for e in data}
    for k, spec in QUIZZES.items():
        quiz = json.load(open(os.path.join(ROOT, f"quiz_{k}.json"), encoding="utf-8"))
        V = quiz["voice"]["lines"]
        d = os.path.join(ROOT, "docs/a", k); os.makedirs(d, exist_ok=True)
        enc(os.path.join(ROOT, V["intro"]["file"]), os.path.join(d, "intro.mp3"))
        qs = []
        for i, q in enumerate(quiz["questions"]):
            ql = V[f"q{i + 1}"]
            prefix = ql["text"].split("!")[0]           # « Question une » / « Dernière question, la plus dure »
            n = len(prefix.split())
            start = max(0.0, ql["words"][n][0] - 0.05) if len(ql["words"]) > n else 0.0
            enc(os.path.join(ROOT, ql["file"]), os.path.join(d, f"q{i + 1}.mp3"), start)
            enc(os.path.join(ROOT, V[f"r{i + 1}"]["file"]), os.path.join(d, f"r{i + 1}.mp3"))
            qs.append(dict(q=q["q"], c=q["choices"], a=q["answer"], e=q["explain"], vq=f"a/{k}/q{i + 1}.mp3", vr=f"a/{k}/r{i + 1}.mp3"))
        img = None
        mini = os.path.join(ROOT, f"publish/{k}_miniature.jpg")
        if os.path.exists(mini):
            Image.open(mini).convert("RGB").resize((360, 640), Image.LANCZOS).save(os.path.join(ROOT, f"docs/img/{k}.webp"), quality=82)
            img = f"img/{k}.webp"
        entry = dict(k=k, n=NAMES[k], h=" ".join(spec["hook"]), d=f"{spec['date']}T10:00:00+01:00", img=img,
                     intro=f"a/{k}/intro.mp3", q=base64.b64encode(json.dumps(qs, ensure_ascii=False).encode()).decode())
        data = [e for e in data if e["k"] != k] + [entry]
    data.sort(key=lambda e: e["d"])
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    print([(e["k"], e["d"][:10]) for e in data])


if __name__ == "__main__":
    main()
