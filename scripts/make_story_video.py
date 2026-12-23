# scripts/make_story_video.py — Dogesh Bhai story Short builder v2
"""Realistic AI animal scene images (Pollinations flux/turbo, strong retry;
a scene that still fails reuses the nearest real scene image — gradient
placeholder ONLY for an explicit --placeholder dry run, and zero real
images aborts) + cinematic camera moves (zoom/pan variety) + Hindi
dialogue TTS (edge-tts, per-character voices, retried, abort on failure)
+ ending moral card + music ducked under voice + transition SFX
-> dogesh_reel.mp4 (720x1280, ~50-60s). No burned captions / hook banner
(caption text stays in story_scripts as metadata only).

Honest limits: AI scene-image storytelling with camera movement, NOT true
character animation / lip-sync. Locked character descriptions + style lock
+ fixed seed base reduce look drift between scenes; some variation remains.
No provider watermark is stripped (nologo requested from provider instead).
Usage: python scripts/make_story_video.py [--out dogesh_reel.mp4]
       [--placeholder] [--no-tts] [--scenes N] [--workdir DIR]
"""
import argparse, asyncio, hashlib, math, os, shutil, struct, subprocess, sys, textwrap, time, urllib.parse, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story_scripts import (CHARACTERS, SPEAKER_NAMES, VOICES,
                           estimate_scene_seconds, scene_prompt, story_for_date)

W, H, FPS = 720, 1280, 30
TARGET_SECONDS = 59.0
MORAL_CARD_SECONDS = 4.0

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed: {r.stderr[-800:]}")
    return r

def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", path])
    return float(r.stdout.strip() or 0)

def placeholder(path, scene, idx):
    from PIL import Image, ImageDraw
    hues = [(88, 40, 140), (180, 80, 30), (30, 110, 90), (150, 40, 80)]
    top = hues[idx % len(hues)]
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + 20 * t) for i in range(3)))
    d.ellipse([W//2-180, 320, W//2+180, 680], fill=(245, 200, 120))
    d.text((W//2, 500), SPEAKER_NAMES[scene["speaker"]], fill=(60, 30, 10), anchor="mm")
    img.save(path, quality=90)

def short_scene_prompt(scene):
    """Shorter fallback prompt for the last fetch attempt (long locked
    prompts sometimes time out / get rejected; keep character + setting)."""
    return (f"{CHARACTERS[scene['speaker']]}, {scene['visual']}, "
            "Indian village chai dukaan, photorealistic anthropomorphic "
            "animal in human clothes, vertical 9:16, no humans, no text, "
            "no watermark")

def pick_fallback_image(idx, available):
    """Pure helper: nearest real scene index to reuse for a failed scene.

    `available` = indices that have a real (fetched) image. Nearest wins;
    on a tie the previous scene is preferred over the next. Returns None
    when no other real scene exists (caller must abort, not placeholder).
    """
    candidates = [j for j in available if j != idx]
    if not candidates:
        return None
    return min(candidates, key=lambda j: (abs(j - idx), 0 if j < idx else 1))

def fetch_image(path, scene, idx, story_title):
    """Pollinations image with strong retry: 6 attempts, flux/turbo mix,
    seed varied on later attempts, shorter prompt on the last attempt.
    POLLINATIONS_API_KEY (if set in env) is sent as a Bearer header.
    Raises RuntimeError after all attempts — never writes a placeholder."""
    import requests
    prompt = scene_prompt(scene, idx)
    base = int(hashlib.md5(story_title.encode()).hexdigest()[:6], 16)
    headers = {}
    api_key = os.environ.get("POLLINATIONS_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    models = ["flux", "flux", "turbo", "flux", "turbo", "turbo"]
    last = "-"
    for attempt, model in enumerate(models):
        # First attempts keep the locked seed (style consistency); later
        # attempts vary it so a bad/rate-limited seed slot is escaped.
        seed = base + idx if attempt < 2 else base + idx + attempt * 1009
        use_prompt = short_scene_prompt(scene) if attempt == len(models) - 1 else prompt
        url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(use_prompt)
               + f"?width={W}&height={H}&seed={seed}&model={model}&nologo=true")
        tmp = path + ".tmp"
        try:
            r = requests.get(url, headers=headers or None, timeout=120)
            last = f"HTTP {r.status_code}, {len(r.content)} bytes"
            if r.status_code == 200 and len(r.content) >= 20000:
                with open(tmp, "wb") as fh:
                    fh.write(r.content)
                from PIL import Image
                im = Image.open(tmp); im.verify()
                if Image.open(tmp).width >= 400:
                    os.replace(tmp, path)
                    return
                last = "image too small"
        except Exception as e:
            last = str(e)[:120]
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        print(f"  scene{idx}: image attempt {attempt + 1}/6 ({model}) failed: {last}")
        if attempt < len(models) - 1:
            time.sleep(min(60, 10 * (attempt + 1)))  # anon tier rate-limits (402/429)
    raise RuntimeError(f"Pollinations failed after 6 attempts: {last}")

def _font(size):
    from PIL import ImageFont
    for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

def cover_crop(img):
    scale = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1))
    x, y = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))

def prepare_scene_frame(src, dst):
    """Scene frame for rendering: cover-crop to 720x1280 ONLY.

    No burned caption, no speaker label, no hook banner (Alex: caption
    bad). Caption/hook text stays in story_scripts as metadata for
    title/description/tests; the moral card is the only text overlay.
    """
    from PIL import Image
    cover_crop(Image.open(src).convert("RGB")).save(dst, quality=92)

def moral_card(src, dst, story):
    from PIL import Image, ImageDraw
    img = cover_crop(Image.open(src).convert("RGB"))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, H], fill=(20, 10, 40, 150))
    d.text((W // 2, 330), "SEEKH", font=_font(54), fill=(255, 210, 80), anchor="ma",
           stroke_width=2, stroke_fill=(0, 0, 0))
    y = 440
    for ln in textwrap.wrap(story["moral"], width=22)[:4]:
        d.text((W // 2, y), ln, font=_font(48), fill=(255, 255, 255), anchor="ma",
               stroke_width=2, stroke_fill=(0, 0, 0))
        y += 64
    d.rounded_rectangle([110, y + 50, W - 110, y + 150], 28, fill=(200, 30, 30, 255))
    d.text((W // 2, y + 78), "SUBSCRIBE KARO!", font=_font(42), fill=(255, 255, 255),
           anchor="ma")
    d.text((W // 2, y + 190), "Roz raat 8:30pm nayi kahani", font=_font(34),
           fill=(255, 230, 180), anchor="ma")
    img.save(dst, quality=92)

async def tts_one(text, speaker, out):
    import edge_tts
    voice, rate, pitch = VOICES[speaker]
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)

def synthesize_tts(text, speaker, out, idx=0, attempts=3, sleep_fn=time.sleep):
    """edge-tts with retries; abort (raise) instead of silent dialogue.

    Silent dialogue would publish a broken video, so after `attempts`
    failures this raises RuntimeError and the whole render stops.
    (--no-tts dry runs never call this.)
    """
    last = "-"
    for attempt in range(1, attempts + 1):
        try:
            asyncio.run(tts_one(text, speaker, out))
            if os.path.isfile(out) and os.path.getsize(out) > 0:
                return
            last = "empty audio file"
        except Exception as e:
            last = str(e)[:160]
        print(f"  scene{idx}: TTS attempt {attempt}/{attempts} failed: {last}")
        if attempt < attempts:
            sleep_fn(3 * attempt)
    raise RuntimeError(
        f"scene{idx} TTS failed after {attempts} attempts ({last}) — "
        "silent dialogue diye video banano hobe na, render abort")

def synth_music(path, seconds):
    """Soft copyright-free chord bed (C-Am-F-G sine pads)."""
    sr = 44100
    chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6],
              [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    frames = bytearray()
    for n in range(int(sr * seconds)):
        t = n / sr
        chord = chords[int(t // 2) % 4]
        env = 0.5 + 0.5 * math.sin(2 * math.pi * t / 8)
        v = sum(math.sin(2 * math.pi * f * t) for f in chord) / 3
        s = int(32767 * 0.10 * env * v)
        frames += struct.pack("<hh", s, s)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(bytes(frames))

def synth_sfx(path, starts, total):
    """Soft whoosh at each scene change + bell ding at moral card."""
    sr = 44100
    buf = [0.0] * int(sr * total)
    for st in starts:
        for n in range(int(sr * 0.35)):
            i = int(st * sr) + n
            if i < len(buf):
                t = n / sr
                buf[i] += 0.05 * math.sin(2 * math.pi * (300 + 900 * t) * t) * math.sin(math.pi * t / 0.35)
    ding_at = starts[-1] if starts else 0
    for n in range(int(sr * 1.2)):
        i = int(ding_at * sr) + n
        if i < len(buf):
            t = n / sr
            buf[i] += 0.08 * math.sin(2 * math.pi * 1568 * t) * math.exp(-3 * t)
    frames = b"".join(struct.pack("<hh", int(32767 * max(-1, min(1, v))),
                                   int(32767 * max(-1, min(1, v)))) for v in buf)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(frames)

CAMERA_MOVES = [  # (zoom expr, x expr, y expr) — variety per scene
    ("min(1+0.0016*on,1.22)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),          # push in
    ("if(eq(on,1),1.22,max(1.22-0.0016*on,1.0))", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),  # pull out
    ("1.15", "(iw-iw/zoom)*on/FRAMES", "ih/2-(ih/zoom/2)"),                      # pan right
    ("1.15", "(iw-iw/zoom)*(1-on/FRAMES)", "ih/2-(ih/zoom/2)"),                  # pan left
    ("min(1.05+0.0012*on,1.25)", "iw/2-(iw/zoom/2)", "(ih-ih/zoom)*(1-on/FRAMES)"),  # tilt up
    ("min(1+0.0016*on,1.22)", "(iw-iw/zoom)*0.3", "ih/2-(ih/zoom/2)"),          # push, left third
]

def render_clip(img, audio, dur, idx, out, silent=False):
    frames = max(1, int(dur * FPS))
    z, x, y = CAMERA_MOVES[idx % len(CAMERA_MOVES)]
    x, y = x.replace("FRAMES", str(frames)), y.replace("FRAMES", str(frames))
    audio_in = (["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"] if silent
                else ["-i", audio])
    run(["ffmpeg", "-y", "-loop", "1", "-i", img] + audio_in +
        ["-filter_complex",
         f"[0:v]scale={W*2}:{H*2},zoompan=z='{z}':d={frames}:x='{x}':y='{y}'"
         f":s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.25,"
         f"fade=t=out:st={max(0, dur-0.25):.2f}:d=0.25[v];"
         f"[1:a]aresample=44100,apad,atrim=0:{dur:.2f}[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dogesh_reel.mp4")
    ap.add_argument("--placeholder", action="store_true",
                    help="DRY RUN ONLY: gradient placeholders, skip image API")
    ap.add_argument("--no-tts", action="store_true", help="silent dialogue (dry run)")
    ap.add_argument("--scenes", type=int, default=0, help="limit scenes (test)")
    ap.add_argument("--workdir", default="story_work")
    a = ap.parse_args()
    story, day = story_for_date()
    scenes = story["scenes"][:a.scenes] if a.scenes else story["scenes"]
    os.makedirs(a.workdir, exist_ok=True)
    print(f"🎬 {day} {story['title']} — {len(scenes)} scenes")
    # pass 1: scene images. Gradient placeholder ONLY for explicit
    # --placeholder dry run; a real run never renders a placeholder scene.
    raw_paths = [f"{a.workdir}/scene{i}.jpg" for i in range(len(scenes))]
    real_images = {}   # idx -> raw path, only genuinely fetched images
    failed = []
    if a.placeholder:
        for i, sc in enumerate(scenes):
            placeholder(raw_paths[i], sc, i)
            print(f"  scene{i}: placeholder (--placeholder dry run)")
    else:
        for i, sc in enumerate(scenes):
            try:
                fetch_image(raw_paths[i], sc, i, story["title"])
                real_images[i] = raw_paths[i]
                print(f"  scene{i}: image ok")
                time.sleep(6)  # stay under anon rate limit
            except Exception as e:
                failed.append(i)
                print(f"  scene{i}: image FAILED ({e}) -> second retry pass-e abar try hobe")
        # second retry pass: failed scenes get a full fresh fetch attempt
        # after all other scenes (rate limit may have cleared by now)
        still_failed = []
        for i in failed:
            try:
                fetch_image(raw_paths[i], scenes[i], i, story["title"])
                real_images[i] = raw_paths[i]
                print(f"  scene{i}: image ok (second pass)")
                time.sleep(6)
            except Exception as e:
                still_failed.append(i)
                print(f"  scene{i}: image FAILED again ({e})")
        if not real_images:
            raise RuntimeError(
                "Ekta scene-er-o real image aseni (Pollinations down/rate-limited) "
                "— placeholder video banano hobe na, render abort. Pore abar try koro.")
        # still failing: reuse nearest real scene image, never placeholder
        for i in still_failed:
            src_idx = pick_fallback_image(i, real_images.keys())
            # src_idx cannot be None here: real_images is non-empty and i not in it
            shutil.copyfile(real_images[src_idx], raw_paths[i])
            print(f"  scene{i}: ⚠️ nijer image aseni, scene{src_idx}-er real image "
                  f"reuse hocche (placeholder NA)")
    # pass 2: frames (no caption/hook) + voices, measure dialogue lengths
    items = []
    for i, sc in enumerate(scenes):
        raw = raw_paths[i]; frame = f"{a.workdir}/scene{i}_frame.jpg"
        prepare_scene_frame(raw, frame)
        mp3 = f"{a.workdir}/scene{i}.mp3"
        if a.no_tts:
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                 "-t", f"{estimate_scene_seconds(sc):.1f}", mp3])
        else:
            synthesize_tts(sc["dialogue_hi"], sc["speaker"], mp3, idx=i)
        items.append({"img": frame, "raw": raw, "mp3": mp3, "scene": sc,
                      "voice": duration(mp3)})
    # duration plan: each scene >= voice+1.2s pause and >=6.9s, total ~59-60s
    durs = [max(it["voice"] + 1.2, 6.9) for it in items]
    total_plan = sum(durs) + MORAL_CARD_SECONDS
    if total_plan < TARGET_SECONDS and len(durs) > 2:  # spread extra breathing room
        extra = (TARGET_SECONDS - total_plan) / len(durs)
        durs = [d + extra for d in durs]
    elif total_plan > 60.0:  # trim pauses, never cut dialogue
        over = (total_plan - 60.0) / len(durs)
        durs = [max(it["voice"] + 0.1, d - over) for it, d in zip(items, durs)]
    clips, starts, t = [], [], 0.0
    for i, (it, dur) in enumerate(zip(items, durs)):
        clip = f"{a.workdir}/clip{i}.mp4"
        render_clip(it["img"], it["mp3"], dur, i, clip)
        clips.append(clip); starts.append(t); t += dur
        print(f"  scene{i}: {it['scene']['speaker']} voice {it['voice']:.1f}s clip {dur:.1f}s")
    card = f"{a.workdir}/moral.jpg"
    moral_card(items[-1]["raw"], card, story)
    card_clip = f"{a.workdir}/clip_moral.mp4"
    render_clip(card, None, MORAL_CARD_SECONDS, 1, card_clip, silent=True)
    clips.append(card_clip); starts.append(t); t += MORAL_CARD_SECONDS
    lst = f"{a.workdir}/list.txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
    joined = f"{a.workdir}/joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    total = duration(joined)
    music = f"{a.workdir}/music.wav"; synth_music(music, total)
    sfx = f"{a.workdir}/sfx.wav"; synth_sfx(sfx, starts[1:], total)
    # music sidechain-ducked under dialogue, SFX low, voice loudness-normalised
    run(["ffmpeg", "-y", "-i", joined, "-i", music, "-i", sfx,
         "-filter_complex",
         "[0:a]asplit=2[voice][key];"
         "[1:a][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[ducked];"
         "[voice][ducked][2:a]amix=inputs=3:duration=first:weights=1 0.55 0.7,"
         "loudnorm=I=-14:TP=-1.5[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
         "-movflags", "+faststart", a.out])
    print(f"✅ {a.out}: {duration(a.out):.1f}s, {os.path.getsize(a.out)//1024} KB")
    # thumbnail (never fail the render): reuse first Dogesh scene image
    try:
        from make_thumbnail import make_thumbnail
        hero = next((it["raw"] for it in items if it["scene"]["speaker"] == "dogesh"),
                    items[0]["raw"])
        make_thumbnail(story, hero, "thumbnail.jpg")
        print("🖼️ thumbnail.jpg ready")
    except Exception as e:
        print(f"⚠️ thumbnail banano jayni ({e}) — video thik ache")

if __name__ == "__main__":
    main()
