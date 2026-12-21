"""Grand Quiz n°1 : découpe les prises de voix en répliques et écrit quiz_gq1.json.

Entrées : specs/gq1_lines.json (clé, texte), specs/gq1_media.json (prises + horodatages),
specs/gq1_transcripts.json (horodatages des deux longues prises), voice_gq1/raw/*.mp3.
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
LINES = J("specs/gq1_lines.json")
MEDIA = {m["key"]: m for m in J("specs/gq1_media.json")}
TR = {t["generation_id"]: t for t in J("specs/gq1_transcripts.json")}
OUT = os.path.join(ROOT, "voice_gq1")
KEYMAP = {"INTRO": "intro", "FIN": "outro"}


def key_of(k):
    return KEYMAP.get(k, k.lower())


def norm(s):
    return re.sub(r"\s+", "", s)


def is_word(w):
    t = w["text"].strip()
    return w.get("type", "word") == "word" and re.search(r"\w", t) and not re.fullmatch(r"\[.*\]", t)


def rel_words(ws, t0):
    return [[round(w["start"] - t0, 3), round(w["end"] - t0, 3), w["text"]] for w in ws if is_word(w)]


def cut(src, dst, a, b):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                    "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse", "-c:a", "libmp3lame", "-q:a", "2", dst],
                   check=True)


def dur_of(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = {}
    order = [k for k, _ in LINES]
    # 1) répliques générées une par une : copie directe
    for idx, (k, text) in enumerate(LINES):
        if k in MEDIA:
            m = MEDIA[k]
            f = f"voice_gq1/{idx:02d}_{key_of(k)}.mp3"
            subprocess.run(["cp", os.path.join(OUT, "raw", k + ".mp3"), os.path.join(ROOT, f)], check=True)
            lines[key_of(k)] = dict(text=text, file=f, dur=m["dur"], words=rel_words(m["words"], 0.0))
    # 2) longues prises : découpe sur les horodatages, réplique par réplique
    for part in ("PARTA", "PARTB"):
        m = MEDIA[part]
        ws = TR[next(g for g, t in TR.items() if m["gid"] in t["source"]["url"])]["words"]
        ws = [w for w in ws if w.get("type", "word") == "word"]
        prompt_lines = [p for p in m["prompt"].split("\n\n") if p.strip()]
        start_idx = next(i for i, (k, t) in enumerate(LINES) if norm(t) == norm(re.sub(r"^\[\w+\]\s*", "", prompt_lines[0])))
        segs, j = [], 0
        for n, pl in enumerate(prompt_lines):
            target = norm(pl); acc, grp = "", []
            while j < len(ws) and len(acc) < len(target):
                acc += norm(ws[j]["text"]); grp.append(ws[j]); j += 1
            assert acc == target, (part, n, acc, target)
            segs.append(grp)
        src = os.path.join(OUT, "raw", part + ".mp3")
        total = dur_of(src)
        for n, grp in enumerate(segs):
            real = [w for w in grp if is_word(w)]
            a = real[0]["start"] - 0.06
            b = real[-1]["end"] + 0.15
            if n > 0:
                prev_end = [w for w in segs[n - 1] if is_word(w)][-1]["end"]
                a = max(a, (prev_end + real[0]["start"]) / 2)
            if n + 1 < len(segs):
                nxt = [w for w in segs[n + 1] if is_word(w)][0]["start"]
                b = min(b, (real[-1]["end"] + nxt) / 2)
            b = min(b, total)
            idx = start_idx + n
            k, text = LINES[idx]
            f = f"voice_gq1/{idx:02d}_{key_of(k)}.mp3"
            cut(src, os.path.join(ROOT, f), a, b)
            lines[key_of(k)] = dict(text=text, file=f, dur=round(b - a, 3), words=rel_words(grp, a))
    missing = [key_of(k) for k in order if key_of(k) not in lines]
    assert not missing, missing
    spec = J("specs/gq1_spec.json")
    spec["voice"] = {"engine": "ElevenLabs eleven_v4", "voice_name": "Grégory - Dynamic",
                     "voice_id": "ctilxqiD5xHFsAqEwjvS", "lines": lines}
    json.dump(spec, open(os.path.join(ROOT, "quiz_gq1.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("répliques :", len(lines), "| durée voix :", round(sum(v["dur"] for v in lines.values()), 1), "s")


if __name__ == "__main__":
    main()
