"""Refait uniquement la piste audio d'une video deja rendue (sans recalculer les images)."""
import json, subprocess, sys
from engine.timeline import Timeline
from engine import audio
class _R:
    def texture(self, *a): pass
quiz = json.load(open(sys.argv[1], encoding="utf-8"))
video, out = sys.argv[2], sys.argv[3]
tl = Timeline(quiz, _R(), compact=True, voiced=True)
audio.build_mix(tl, "remix.wav", voice_root=".")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", "remix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest", out], check=True)
print("OK", out)
