"""QUIZ FACTORY - musique et effets sonores generes par synthese (100 % originaux, libres de droits),
mixage avec la voix off si presente, normalisation a -14 LUFS."""
import os
import subprocess
import numpy as np

SR = 48000


def env(n, a=0.005, d=0.2, sr=SR):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    # filtre un pole vectorise par blocs (scipy indisponible : on passe par lfilter maison)
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def saw(f, t):
    return 2 * (t * f - np.floor(0.5 + t * f))


# ------------------------------------------------------------------ effets
def sfx(kind, seed=0):
    r = np.random.default_rng(seed)
    if kind in ("whoosh", "whoosh_soft"):
        n = int(0.55 * SR); t = np.arange(n) / SR
        x = noise(n, seed)
        from scipy.signal import butter, sosfilt
        out = np.zeros(n)
        for i in range(0, n, 1024):
            fc = 300 + 5000 * np.sin(np.pi * i / n) ** 2
            sos = butter(2, [max(fc * 0.5, 80), min(fc * 1.5, 20000)], btype="band", fs=SR, output="sos")
            out[i:i + 1024] = sosfilt(sos, x[i:i + 1024])
        e = np.sin(np.pi * t / t[-1]) ** 2
        return out * e * (0.5 if kind == "whoosh" else 0.25)
    if kind == "boom":
        n = int(1.0 * SR); t = np.arange(n) / SR
        f = 40 + 80 * np.exp(-t * 14)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
        x += lowpass(noise(n, seed), 1200) * np.exp(-t * 30) * 0.6
        return x * 0.9
    if kind == "riser":
        n = int(0.9 * SR); t = np.arange(n) / SR
        f = 200 + 1600 * (t / t[-1]) ** 2
        x = saw(1, np.cumsum(f) / SR) * 0.15 + lowpass(noise(n, seed), 4000) * 0.3
        return x * (t / t[-1]) ** 2 * 0.6
    if kind == "pop":
        n = int(0.12 * SR); t = np.arange(n) / SR
        f = 500 + 700 * np.exp(-t * 40)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.04) * 0.5
    if kind == "tick":
        n = int(0.09 * SR); t = np.arange(n) / SR
        x = (np.sin(2 * np.pi * 1900 * t) + 0.5 * np.sin(2 * np.pi * 3100 * t)) * env(n, 0.001, 0.018)
        x += np.sin(2 * np.pi * 180 * t) * env(n, 0.001, 0.03) * 0.6
        return x * 0.55
    if kind == "drumroll":
        n = int(2.1 * SR); t = np.arange(n) / SR
        out = np.zeros(n)
        tt = 0.0
        while tt < 2.0:
            i = int(tt * SR); m = int(0.06 * SR)
            hit = lowpass(noise(m, int(tt * 1000)), 5000) * env(m, 0.001, 0.025)
            out[i:i + m] += hit[:max(0, min(m, n - i))] * (0.3 + 0.7 * tt / 2.0)
            tt += 0.11 - 0.07 * (tt / 2.0)
        return out * 0.45
    if kind == "ding":
        n = int(2.0 * SR); t = np.arange(n) / SR
        x = np.zeros(n)
        for f, a, d in ((1046.5, 1, 1.2), (1318.5, 0.7, 1.0), (1568, 0.6, 0.9), (2093, 0.3, 0.6), (523.25, 0.5, 1.4)):
            x += a * np.sin(2 * np.pi * f * t) * env(n, 0.002, d)
        # petit arpege de victoire
        for k, f in enumerate((783.99, 1046.5, 1318.5, 1568)):
            i = int((0.08 + k * 0.07) * SR); m = n - i
            x[i:] += 0.35 * np.sin(2 * np.pi * f * t[:m]) * env(m, 0.002, 0.25)
        return x * 0.28
    if kind == "applause":
        n = int(2.6 * SR); out = np.zeros(n)
        for k in range(420):
            i = int(r.uniform(0, 2.3) * SR); m = int(0.03 * SR)
            c = lowpass(noise(m, k + seed * 1000), r.uniform(2000, 6000)) * env(m, 0.001, 0.008)
            out[i:i + m] += c[:max(0, min(m, n - i))] * r.uniform(0.3, 1)
        t = np.arange(n) / SR
        return out * np.minimum(1, t / 0.15) * np.exp(-t / 1.3) * 0.5
    if kind == "sparkle":
        n = int(1.4 * SR); out = np.zeros(n); t = np.arange(n) / SR
        for k in range(24):
            i = int(r.uniform(0, 1.2) * SR); m = int(0.15 * SR)
            f = r.uniform(2500, 6000)
            out[i:i + m] += (np.sin(2 * np.pi * f * t[:m]) * env(m, 0.001, 0.04))[:max(0, min(m, n - i))] * 0.25
        return out
    if kind == "heartbeat":
        n = int(0.7 * SR); t = np.arange(n) / SR; x = np.zeros(n)
        for t0, a in ((0.0, 1.0), (0.24, 0.7)):
            m = n - int(t0 * SR); tk = t[:m]
            x[n - m:] += a * np.sin(2 * np.pi * np.cumsum(48 + 40 * np.exp(-tk * 30)) / SR) * np.exp(-tk * 13)
        return x * 0.9
    if kind == "lose":
        n = int(0.5 * SR); t = np.arange(n) / SR
        f = 420 * 2 ** (-t * 1.6)
        return lowpass(saw(1, np.cumsum(f) / SR), 1500) * env(n, 0.004, 0.16) * 0.3
    if kind == "outro_hit":
        n = int(2.2 * SR); t = np.arange(n) / SR
        x = sfx("boom") [:n] if len(sfx("boom")) >= n else np.pad(sfx("boom"), (0, n - len(sfx("boom"))))
        for f in (261.6, 329.6, 392.0, 523.3):
            x += 0.18 * saw(f, t) * env(n, 0.005, 0.8)
        return lowpass(x, 6000) * 0.8
    raise ValueError(kind)


# ------------------------------------------------------------------ musique
def music(duration, quiet_spans, bpm=124):
    """Boucle electro-pop originale : kick, clap, charleston, basse, nappes, arpege."""
    n = int(duration * SR); t = np.arange(n) / SR
    beat = 60 / bpm
    out = np.zeros(n)
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G
    mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
    nbeats = int(duration / beat) + 1
    kick = None
    for b in range(nbeats):
        i = int(b * beat * SR)
        bar = b // 4
        chord = prog[bar % 4]
        # kick
        m = int(0.35 * SR)
        tk = np.arange(m) / SR
        k = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-tk * 35)) / SR) * np.exp(-tk * 9)
        out[i:i + m] += k[:max(0, min(m, n - i))] * 0.55
        # clap sur 2 et 4
        if b % 2 == 1:
            m = int(0.15 * SR)
            c = lowpass(noise(m, b), 3500) * env(m, 0.001, 0.035)
            out[i:i + m] += c[:max(0, min(m, n - i))] * 0.35
        # charleston en contretemps
        j = int((b + 0.5) * beat * SR); m = int(0.05 * SR)
        h = noise(m, b + 99); h = h - lowpass(h, 7000)
        out[j:j + m] += (h * env(m, 0.001, 0.012))[:max(0, min(m, n - j))] * 0.18
        # basse (croches)
        for s in range(2):
            j = int((b + s * 0.5) * beat * SR); m = int(beat * 0.45 * SR)
            tb = np.arange(m) / SR
            f = mtof(chord[0] - 24)
            bs = (saw(f, tb) * 0.5 + np.sin(2 * np.pi * f * tb)) * env(m, 0.004, 0.18)
            out[j:j + m] += lowpass(bs, 900)[:max(0, min(m, n - j))] * 0.32
        # arpege (doubles croches)
        for s in range(4):
            j = int((b + s * 0.25) * beat * SR); m = int(beat * 0.24 * SR)
            ta = np.arange(m) / SR
            note = chord[(b * 4 + s) % 3] + 12 + (12 if (b * 4 + s) % 8 == 7 else 0)
            f = mtof(note)
            a = (saw(f, ta) * 0.4 + np.sin(2 * np.pi * f * 2 * ta) * 0.2) * env(m, 0.002, 0.06)
            out[j:j + m] += lowpass(a, 3500)[:max(0, min(m, n - j))] * 0.12
    # nappes
    pad = np.zeros(n)
    bar_len = 4 * beat
    for bi in range(int(duration / bar_len) + 1):
        i = int(bi * bar_len * SR); m = int(bar_len * SR)
        tp = np.arange(m) / SR
        chord = prog[bi % 4]
        s = sum(saw(mtof(c) * (1 + d), tp) for c in chord for d in (-0.003, 0.003))
        e = np.minimum(1, tp / 0.3) * np.minimum(1, (bar_len - tp) / 0.3)
        pad[i:i + m] += (s * e)[:max(0, min(m, n - i))]
    out += lowpass(pad, 1400) * 0.035
    # automatisation : musique etouffee et plus basse pendant les comptes a rebours
    filt = lowpass(lowpass(out, 500), 500)
    w = np.zeros(n)
    for a, b in quiet_spans:
        i0, i1 = int(a * SR), int(b * SR)
        r = int(0.25 * SR)
        seg = np.ones(max(0, i1 - i0))
        if len(seg) > 2 * r:
            seg[:r] = np.linspace(0, 1, r); seg[-r:] = np.linspace(1, 0, r)
        w[i0:i0 + len(seg)] = np.maximum(w[i0:i0 + len(seg)], seg[:max(0, min(len(seg), n - i0))])
    mixd = out * (1 - w) + filt * w * 0.8
    # intro en fondu, fin en fondu
    mixd *= np.minimum(1, t / 0.6) * np.minimum(1, (duration - t) / 1.2)
    return mixd


def load_audio(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).astype(np.float64)


def build_mix(tl, out_wav, voice_root=None):
    import pyloudnorm as pyln
    import soundfile as sf
    dur = tl.duration
    n = int(dur * SR) + SR
    quiet = [(b["C"], b["R"]) for b in tl.blocks]
    mus = np.zeros(n); m = music(dur, quiet); mus[:len(m)] = m
    fx = np.zeros(n)
    cache = {}
    for i, (t0, kind) in enumerate(tl.sfx):
        if kind not in cache:
            cache[kind] = sfx(kind, seed=len(cache))
        x = cache[kind]
        if kind == "tick":
            # dernier tic plus aigu
            pass
        j = int(t0 * SR)
        fx[j:j + len(x)] += x[:max(0, min(len(x), n - j))]
    voice = np.zeros(n)
    has_voice = False
    if voice_root:
        for st, key, _end in tl.lines:
            f = os.path.join(voice_root, tl.voice[key]["file"])
            if os.path.exists(f):
                v = load_audio(f); j = int(st * SR)
                try:
                    import pyloudnorm as _pl
                    lv = _pl.Meter(SR).integrated_loudness(v)
                    v = v * 10 ** ((-18.0 - lv) / 20)   # meme niveau pour toutes les repliques
                except Exception:
                    pass
                voice[j:j + len(v)] += v[:max(0, min(len(v), n - j))]
                has_voice = True
    meter = pyln.Meter(SR)
    if has_voice:
        from scipy.signal import butter, sosfilt
        # voix : presence (+3 dB vers 3 kHz), coupe-bas, niveau de reference
        hp = butter(2, 90, btype="high", fs=SR, output="sos")
        bp = butter(2, [2000, 5000], btype="band", fs=SR, output="sos")
        voice = sosfilt(hp, voice)
        voice = voice + 0.4 * sosfilt(bp, voice)
        # compression douce : rapproche les syllabes faibles des fortes
        env = np.abs(voice)
        from scipy.signal import lfilter
        a1 = np.exp(-1 / (0.01 * SR)); env = lfilter([1 - a1], [1, -a1], env)
        thr = np.percentile(env[env > 1e-4], 70) if np.any(env > 1e-4) else 1.0
        gain = np.where(env > thr, (thr / np.maximum(env, 1e-9)) ** 0.5, 1.0)
        voice = voice * gain
        # masque des moments de parole (fenetres exactes des repliques)
        spk = np.zeros(n)
        for st, key, _end in tl.lines:
            i0 = int(max(0, st - 0.12) * SR); i1 = int((st + tl.voice[key]["dur"] + 0.15) * SR)
            spk[i0:i1] = 1.0
        a2 = np.exp(-1 / (0.08 * SR)); spk = lfilter([1 - a2], [1, -a2], spk)
        spk = lfilter([1 - a2], [1, -a2], spk[::-1])[::-1]; spk = np.clip(spk * 1.3, 0, 1)
        # niveaux relatifs (LUFS) : voix nettement devant
        def lufs(x):
            try:
                return meter.integrated_loudness(x)
            except Exception:
                return -70.0
        vmask = np.abs(voice) > 1e-5
        v_l = lufs(voice[spk > 0.5]) if np.any(spk > 0.5) else lufs(voice)
        voice = voice * 10 ** ((-14.0 - v_l) / 20)
        mus = mus * 10 ** ((-30.0 - lufs(mus)) / 20)
        fx = fx * 10 ** ((-21.0 - lufs(fx)) / 20) if np.any(fx) else fx
        duck_m = 1 - spk * (1 - 10 ** (-14 / 20))   # musique -14 dB sous la voix
        duck_f = 1 - spk * (1 - 10 ** (-14 / 20))   # effets -14 dB sous la voix
        mix = mus * duck_m + fx * duck_f + voice
    else:
        mix = mus * 0.8 + fx * 0.9
    meter = pyln.Meter(SR)
    loud = meter.integrated_loudness(mix)
    mix = pyln.normalize.loudness(mix, loud, -17.0)  # mono -17 = stereo -14 LUFS
    # limiteur doux (-1 dBFS)
    lim = 10 ** (-1 / 20)
    mix = np.tanh(mix / lim) * lim
    st = np.stack([mix, mix], 1).astype(np.float32)
    sf.write(out_wav, st, SR)
    return has_voice
