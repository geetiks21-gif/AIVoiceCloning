"""Core engine for VoiceClone Studio: cloning, pause tidy-up, studio enhancement and captions."""
import os
import re
import shutil
import subprocess
import tempfile

import numpy as np
import soundfile as sf

STUDIO_CHAIN = (
    "highpass=f=90,"
    "anlmdn=s=6:p=0.002:r=0.006,"
    "afftdn=nr=14:nf=-42:tn=1,"
    "agate=threshold=0.015:ratio=3:attack=4:release=150:range=0.12,"
    "equalizer=f=280:t=q:w=1.0:g=-3.5,"
    "equalizer=f=3400:t=q:w=1.2:g=3.5,"
    "highshelf=f=9000:g=3,"
    "deesser=i=0.45:m=0.5:f=0.5,"
    "acompressor=threshold=-22dB:ratio=3.5:attack=6:release=90:makeup=3,"
    "loudnorm=I=-14:TP=-1.5:LRA=7"
)
LIGHT_CHAIN = "highpass=f=80,afftdn=nr=10:nf=-40,loudnorm=I=-16:TP=-1.5"

_model = None


def pick_device():
    import torch
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def get_model():
    """Load Chatterbox once (downloads ~2 GB from Hugging Face on first run)."""
    global _model
    if _model is None:
        from chatterbox.tts import ChatterboxTTS
        _model = ChatterboxTTS.from_pretrained(device=pick_device())
    return _model


def have_ffmpeg():
    return shutil.which("ffmpeg") is not None


def ffmpeg_filter(src, dst, chain, sr=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-af", chain, "-ac", "1"]
    if sr:
        cmd += ["-ar", str(sr)]
    subprocess.run(cmd + [dst], check=True)


def enhance_file(src, dst, strength="studio"):
    """Studio-style cleanup: noise removal, gate, de-mud, presence, de-ess, compression, loudness."""
    if not have_ffmpeg():
        raise RuntimeError("ffmpeg is not installed — see README for the one-line install.")
    ffmpeg_filter(src, dst, STUDIO_CHAIN if strength == "studio" else LIGHT_CHAIN, sr=48000)
    return dst


def split_sentences(text, max_chars=260):
    text = re.sub(r"\s+", " ", text.strip())
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for p in parts:
        while len(p) > max_chars:  # very long sentence: split at a comma near the limit
            cut = p.rfind(",", 0, max_chars)
            cut = cut if cut > 40 else max_chars
            out.append(p[: cut + 1].strip())
            p = p[cut + 1:].strip()
        if p:
            out.append(p)
    return out


def apply_pronunciations(text, rules):
    """rules: lines like  Geetika = Geethikaa  (spoken spelling only; captions keep the original)."""
    for line in (rules or "").splitlines():
        if "=" in line:
            a, b = [x.strip() for x in line.split("=", 1)]
            if a and b:
                text = re.sub(rf"\b{re.escape(a)}\b", b, text)
    return text


def tidy_pauses(x, sr, max_gap=0.22):
    """Trim leading/trailing silence and shorten long pauses inside a line."""
    hop = int(sr * 0.02)
    if len(x) < hop * 3:
        return x
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    th = e.max() * 0.05
    on = e > th
    idx = np.where(on)[0]
    if len(idx) == 0:
        return x
    a, b = idx[0], idx[-1]
    keep, j, mg = [], a, int(max_gap / 0.02)
    while j <= b:
        if on[j]:
            keep.append(j)
            j += 1
        else:
            k = j
            while k <= b and not on[k]:
                k += 1
            keep.extend(range(j, j + min(k - j, mg)))
            j = k
    chunks = [x[k * hop:(k + 1) * hop] for k in keep] + [x[(b + 1) * hop:(b + 3) * hop]]
    return np.concatenate(chunks)


def srt_time(t):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def build_srt(entries):
    lines = []
    for n, (txt, a, b) in enumerate(entries, 1):
        lines += [str(n), f"{srt_time(a)} --> {srt_time(b)}", txt, ""]
    return "\n".join(lines)


def clone_and_speak(reference, script, energy=0.7, pace=0.4, pronunciations="",
                    clean_reference=True, tidy=True, studio=True, gap=0.25, progress=None):
    """Generate the script in the reference voice. Returns (wav_path, srt_text, seconds)."""
    if not script or not script.strip():
        raise ValueError("Please type a script.")
    work = tempfile.mkdtemp(prefix="vcs_")
    ref = reference
    if clean_reference and have_ffmpeg():
        ref = os.path.join(work, "ref_clean.wav")
        ffmpeg_filter(reference, ref, LIGHT_CHAIN, sr=24000)
    model = get_model()
    sr = model.sr
    sentences = split_sentences(script)
    pieces, captions, t = [], [], 0.15
    pieces.append(np.zeros(int(0.15 * sr)))
    for i, sent in enumerate(sentences):
        if progress:
            progress((i, len(sentences)), desc=f"Line {i + 1} of {len(sentences)}")
        spoken = apply_pronunciations(sent, pronunciations)
        wav = model.generate(spoken, audio_prompt_path=ref, exaggeration=float(energy), cfg_weight=float(pace))
        y = wav.squeeze(0).detach().cpu().numpy().astype(np.float32)
        if tidy:
            y = tidy_pauses(y, sr)
        captions.append((sent, t, t + len(y) / sr))
        pieces += [y, np.zeros(int(gap * sr))]
        t += len(y) / sr + gap
    audio = np.concatenate(pieces + [np.zeros(int(0.4 * sr))])
    raw = os.path.join(work, "voice_raw.wav")
    sf.write(raw, audio, sr)
    out = raw
    if studio and have_ffmpeg():
        out = os.path.join(work, "voice_studio.wav")
        enhance_file(raw, out, "studio")
    return out, build_srt(captions), round(len(audio) / sr, 1)
