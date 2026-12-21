"""Lot du 25 au 31/12/2026 (voix Julien) : découpe chaque prise en 11 répliques et écrit quiz_<clé>.json.

Entrées : specs/fin_media.json ({clé: {prompt, gid, words (ou null), url}}), specs/fin_transcripts.json
({gid: words}) pour les prises sans horodatage, voice_fin/raw/<clé>.mp3.
Usage : python3 specs/batch_fin_build.py
"""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "specs"))
from batch_fin import QUIZZES, KEYS, VOICE_ID, VOICE_NAME, OUTRO

J = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
norm = lambda s: re.sub(r"\s+", "", s)


def is_word(w):
    t = w["text"].strip()
    return w.get("type", "word") == "word" and re.search(r"\w", t) and not re.fullmatch(r"\[.*\]", t)


def cut(src, dst, a, b):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                    "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", "-c:a", "libmp3lame", "-q:a", "2", dst], check=True)


def dur_of(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def split_take(words, paragraphs, src, out_paths):
    ws = [w for w in words if w.get("type", "word") == "word"]
    segs, j = [], 0
    for pl in paragraphs:
        target = norm(pl); acc, grp = "", []
        while j < len(ws) and len(acc) < len(target):
            acc += norm(ws[j]["text"]); grp.append(ws[j]); j += 1
        assert acc == target, (acc, target)
        segs.append(grp)
    total = dur_of(src); res = []
    for n, grp in enumerate(segs):
        real = [w for w in grp if is_word(w)]
        a = real[0]["start"] - 0.06; b = real[-1]["end"] + 0.15
        if n > 0:
            pe = [w for w in segs[n - 1] if is_word(w)][-1]["end"]; a = max(a, (pe + real[0]["start"]) / 2)
        if n + 1 < len(segs):
            ns = [w for w in segs[n + 1] if is_word(w)][0]["start"]; b = min(b, (real[-1]["end"] + ns) / 2)
        a = max(a, 0.0); b = min(b, total)
        cut(src, os.path.join(ROOT, out_paths[n]), a, b)
        res.append(dict(dur=round(b - a, 3), words=[[round(w["start"] - a, 3), round(w["end"] - a, 3), w["text"]] for w in real]))
    return res


def hook2(raw_words):
    """Nombre de mots avant la 2e phrase de l'intro (la ponctuation arrive en jetons séparés)."""
    n = 0
    for w in raw_words:
        t = w["text"].strip()
        if re.fullmatch(r"[?!.]+", t):
            return n
        if is_word(w):
            n += 1
            if re.search(r"[?!.]$", t):
                return n
    return 1


def main():
    media, trs = J("specs/fin_media.json"), J("specs/fin_transcripts.json")
    words_of = lambda m: m["words"] or trs[m["gid"]]
    # conclusion commune
    m = media["outro"]; os.makedirs(os.path.join(ROOT, "voice_common"), exist_ok=True)
    (o,) = split_take(words_of(m), [OUTRO], os.path.join(ROOT, "voice_fin/raw/outro.mp3"), ["voice_common/outro_site_julien.mp3"])
    outro = dict(text=OUTRO, file="voice_common/outro_site_julien.mp3", **o)
    json.dump(outro, open(os.path.join(ROOT, "voice_common/outro_site_julien.json"), "w"), ensure_ascii=False)
    t_site = next(w[0] for w in o["words"] if w[2].lower().startswith("viens"))
    t_sub = next(w[0] for w in o["words"] if w[2].lower().startswith("abonne"))
    for key, q in QUIZZES.items():
        m = media[key]
        paras = [q["voice"][k] for k in KEYS]
        assert [norm(p) for p in m["prompt"].split("\n\n") if p.strip()] == [norm(p) for p in paras], key
        d = f"voice_{key}"; os.makedirs(os.path.join(ROOT, d), exist_ok=True)
        files = [f"{d}/{i:02d}_{k}.mp3" for i, k in enumerate(KEYS)]
        parts = split_take(words_of(m), paras, os.path.join(ROOT, f"voice_fin/raw/{key}.mp3"), files)
        lines = {k: dict(text=q["voice"][k], file=files[i], **parts[i]) for i, k in enumerate(KEYS)}
        lines["outro"] = outro
        qs = [dict(q=t, choices=c, answer=a, explain=e, palette=q["palettes"][i]) for i, (t, c, a, e) in enumerate(q["questions"])]
        quiz = {"title": q["title"], "hook": q["hook"], "theme": q["theme"], "logo_sub": q["logo_sub"], "questions": qs,
                "outro": ["Alors, combien sur 5 ?", "Ton score en commentaire !", "Abonne-toi pour le prochain quiz"],
                "hook2_word": hook2(words_of(m)),
                "outro_site": "Rejoue sur notre site : lien en bio !", "outro_site_t": t_site, "outro_sub_t": t_sub,
                "voice": {"engine": "ElevenLabs eleven_v4", "voice_name": VOICE_NAME, "voice_id": VOICE_ID, "lines": lines}}
        json.dump(quiz, open(os.path.join(ROOT, f"quiz_{key}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(key, "hook2", quiz["hook2_word"], "durées", [round(parts[i]["dur"], 1) for i in range(11)])


if __name__ == "__main__":
    main()
