# scripts/make_audio.py — Dogesh Bhai voice + music + sound effects
"""Daily script-er voiceover (edge-tts) + synthesized music/SFX mix.

3D cartoon video-r jonno audio banay (photo animation na):
- Voice: edge-tts, Hindi/Indian voice, scene onujayi line bole
  (intro 0.3s, dance 3.2s, closeup 11.2s, finale 16.6s — render-er
  scene window-r sathe miliye).
- Music: nijer synthesized cheerful chord loop (C-Am-F-G arpeggio +
  bass), kono copyrighted music na.
- SFX: scene bodlale pop/boing (synthesized sine sweep).
- Voice fail hole (network/package) music+SFX diyei audio hobe,
  silent hobe na. ffmpeg na thakle silent WAV fallback.

Output: dogesh_audio.m4a (20 second, AAC). Env diye bodlano jay:
  DOGESH_AUDIO_OUT=path   DOGESH_DURATION=20
  DOGESH_VOICE=hi-IN-SwaraNeural (ba en-IN-NeerjaNeural)
  DOGESH_NO_VOICE=1       voice chara test
  DOGESH_DATE=YYYY-MM-DD  oi date-er script
"""
import asyncio
import math
import os
import struct
import subprocess
import sys
import tempfile
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from video_scripts import get_script  # noqa: E402

DURATION = float(os.environ.get("DOGESH_DURATION", "20"))
OUTPUT = os.environ.get("DOGESH_AUDIO_OUT", "dogesh_audio.m4a")
VOICE = os.environ.get("DOGESH_VOICE", "hi-IN-SwaraNeural")
SAMPLE_RATE = 44100

# Scene start time (second) — render_dogesh.py scene window onujayi
SCENE_TIMES = {"intro": 0.3, "dance": 3.2, "closeup": 11.2, "finale": 16.6}
SFX_TIMES = [3.0, 11.0, 16.4]  # scene bodlanor muhurto


def voice_lines(script):
    """[(start_second, bolbar line)] — hook intro-te, baki scene line."""
    lines = script["lines"]
    return [
        (SCENE_TIMES["intro"], script["hook"]),
        (SCENE_TIMES["dance"], lines["dance"]),
        (SCENE_TIMES["closeup"], lines["closeup"]),
        (SCENE_TIMES["finale"], lines["finale"] + " Dogesh Bhai!"),
    ]


# ---------- Synthesized music + SFX (stdlib wave, copyright-free) ----------
# Chord progression C - Am - F - G, prottek chord 1 second, loop.
_CHORDS = [
    (261.63, 329.63, 392.00, 130.81),  # C
    (220.00, 261.63, 329.63, 110.00),  # Am
    (174.61, 220.00, 261.63, 87.31),   # F
    (196.00, 246.94, 293.66, 98.00),   # G
]


def synth_music_wav(path, duration=DURATION):
    """Cheerful arpeggio + bass + scene-change pop/boing WAV banay."""
    total = int(duration * SAMPLE_RATE)
    samples = [0.0] * total

    def add_tone(freq, start, length, volume, sweep_to=None):
        s0 = int(start * SAMPLE_RATE)
        n = int(length * SAMPLE_RATE)
        phase = 0.0
        for i in range(n):
            idx = s0 + i
            if idx >= total:
                break
            t = i / SAMPLE_RATE
            f = freq if sweep_to is None else freq + (sweep_to - freq) * (i / n)
            phase += 2 * math.pi * f / SAMPLE_RATE
            envelope = min(1.0, t * 40) * max(0.0, 1.0 - t / length) ** 0.7
            samples[idx] += volume * envelope * math.sin(phase)

    beat = 0.5  # 120 BPM
    step = 0
    t = 0.0
    while t < duration:
        chord = _CHORDS[int(t) % len(_CHORDS)]
        note = chord[step % 3]
        add_tone(note * 2, t, beat * 0.95, 0.16)          # arpeggio melody
        if step % 2 == 0:
            add_tone(chord[3], t, beat * 1.9, 0.20)       # bass
            add_tone(chord[0], t, beat * 1.9, 0.05)       # soft pad root
        step += 1
        t += beat

    for sfx_t in SFX_TIMES:
        if sfx_t < duration:
            add_tone(500, sfx_t, 0.18, 0.30, sweep_to=1100)   # pop up
            add_tone(900, sfx_t + 0.16, 0.22, 0.22, sweep_to=420)  # boing down

    peak = max(1e-6, max(abs(s) for s in samples))
    gain = 0.85 / peak
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        frames = b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, s * gain)) * 32767))
            for s in samples)
        wav.writeframes(frames)
    return path


def silent_wav(path, duration=DURATION):
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(b"\x00\x00" * int(duration * SAMPLE_RATE))
    return path


# ---------- Voiceover (edge-tts, fail hole skip) ----------
async def _tts_line(text, out_path):
    import edge_tts  # pip package; na thakle ImportError -> fallback
    communicate = edge_tts.Communicate(
        text, VOICE, rate="+10%", pitch="+20Hz")
    await communicate.save(out_path)


def make_voice_files(script, workdir):
    """[(start, mp3_path)] — je line fail hobe seta bad, baki thakbe."""
    if os.environ.get("DOGESH_NO_VOICE") == "1":
        print("🔇 DOGESH_NO_VOICE=1 — voice chara audio hocche")
        return []
    made = []
    for i, (start, text) in enumerate(voice_lines(script)):
        out = os.path.join(workdir, f"voice_{i}.mp3")
        try:
            asyncio.run(_tts_line(text, out))
            if os.path.getsize(out) > 1000:
                made.append((start, out))
                print(f"🎙️ voice @{start}s: {text}")
            else:
                print(f"⚠️ voice khali esheche, bad dilam: {text}")
        except Exception as exc:  # network/package jai hok, video atkabe na
            print(f"⚠️ voice fail ({exc.__class__.__name__}): {text} — "
                  "music/SFX diye cholbe")
    return made


# ---------- Mix (ffmpeg) ----------
def mix_audio(music_wav, voice_files, output, duration=DURATION):
    """Music niche, voice upore — AAC m4a output. ffmpeg lagbe."""
    inputs = ["-i", music_wav]
    filters = ["[0:a]volume=0.55[music]"]
    labels = ["[music]"]
    for i, (start, path) in enumerate(voice_files, start=1):
        inputs += ["-i", path]
        delay_ms = int(start * 1000)
        filters.append(
            f"[{i}:a]aresample={SAMPLE_RATE},volume=1.6,"
            f"adelay={delay_ms}|{delay_ms}[v{i}]")
        labels.append(f"[v{i}]")
    filters.append(
        "".join(labels)
        + f"amix=inputs={len(labels)}:duration=longest:normalize=0,"
          f"atrim=0:{duration},alimiter=limit=0.95[out]")
    cmd = (["ffmpeg", "-y", "-v", "error"] + inputs
           + ["-filter_complex", ";".join(filters),
              "-map", "[out]", "-t", str(duration),
              "-c:a", "aac", "-b:a", "160k", output])
    subprocess.run(cmd, check=True)
    return output


def main():
    script = get_script()
    print(f"🎬 Audio: {script['date_label']} — {script['hook']}")
    with tempfile.TemporaryDirectory() as workdir:
        music = synth_music_wav(os.path.join(workdir, "music.wav"))
        voices = make_voice_files(script, workdir)
        try:
            mix_audio(music, voices, OUTPUT)
        except (FileNotFoundError, subprocess.CalledProcessError) as exc:
            print(f"⚠️ ffmpeg mix fail ({exc}) — silent WAV fallback")
            silent_wav(OUTPUT if OUTPUT.endswith(".wav")
                       else OUTPUT.rsplit(".", 1)[0] + ".wav")
            return 0
    size_kb = os.path.getsize(OUTPUT) // 1024
    print(f"✅ {OUTPUT} ready ({size_kb} KB, {DURATION:.0f}s, "
          f"voice line {len(voices)}/4)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
