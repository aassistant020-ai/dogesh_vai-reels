# scripts/make_story_video.py — Dogesh Bhai story Short builder
"""Scene images (Pollinations anon flux, placeholder fallback) + cinematic
Ken Burns zoom/pan + Hindi dialogue TTS (edge-tts, per-character voices)
+ burned captions + soft synthesized music bed -> dogesh_reel.mp4 (720x1280).

Honest limits: this is AI scene-image storytelling with camera movement,
NOT true character animation / lip-sync. Character look may vary slightly
between scenes; prompts repeat the same character description + seed base
to reduce drift.
Usage: python scripts/make_story_video.py [--out dogesh_reel.mp4]
       [--placeholder] [--no-tts] [--scenes N] [--workdir DIR]
"""
import argparse, asyncio, hashlib, math, os, subprocess, sys, textwrap, time, urllib.parse, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story_scripts import CHARACTERS, SETTING, SPEAKER_NAMES, VOICES, story_for_date

W, H, FPS = 720, 1280, 30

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

def fetch_image(path, scene, idx, story_title):
    import requests
    prompt = (f"{CHARACTERS[scene['speaker']]}, {scene['visual']}, {SETTING}")
    seed = int(hashlib.md5(f"{story_title}-{idx}".encode()).hexdigest()[:6], 16)
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + f"?width={W}&height={H}&seed={seed}&model=flux&nologo=true")
    r = None
    for attempt in range(3):  # anon tier rate-limits (402/429): wait + retry
        r = requests.get(url, timeout=120)
        if r.status_code == 200 and len(r.content) >= 20000:
            break
        time.sleep(15 * (attempt + 1))
    if r is None or r.status_code != 200 or len(r.content) < 20000:
        raise RuntimeError(f"Pollinations HTTP {r.status_code if r else '-'}, {len(r.content) if r else 0} bytes")
    open(path, "wb").write(r.content)
    from PIL import Image
    Image.open(path).verify()

def add_caption(src, dst, scene):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.open(src).convert("RGB")
    img = img.crop((0, 0, img.width, int(img.height * 0.93)))  # drop provider watermark strip
    # cover-crop to 720x1280
    scale = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1))
    x, y = (img.width - W) // 2, (img.height - H) // 2
    img = img.crop((x, y, x + W, y + H))
    d = ImageDraw.Draw(img, "RGBA")
    font_paths = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    fp = next((p for p in font_paths if os.path.exists(p)), None)
    name_f = ImageFont.truetype(fp, 34) if fp else ImageFont.load_default()
    cap_f = ImageFont.truetype(fp, 40) if fp else ImageFont.load_default()
    lines = textwrap.wrap(scene["caption"], width=26)[:3]
    box_h = 70 + len(lines) * 52
    d.rounded_rectangle([24, H - box_h - 90, W - 24, H - 90], 24, fill=(0, 0, 0, 165))
    d.text((48, H - box_h - 70), SPEAKER_NAMES[scene["speaker"]],
           font=name_f, fill=(255, 210, 80))
    for i, ln in enumerate(lines):
        d.text((48, H - box_h - 18 + i * 52), ln, font=cap_f, fill=(255, 255, 255))
    img.save(dst, quality=92)

async def tts_one(text, speaker, out):
    import edge_tts
    voice, rate, pitch = VOICES[speaker]
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)

def synth_music(path, seconds):
    """Soft copyright-free chord bed (C-Am-F-G sine pads), low volume."""
    sr = 44100
    chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6],
              [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    frames = bytearray()
    import struct
    for n in range(int(sr * seconds)):
        t = n / sr
        chord = chords[int(t // 2) % 4]
        env = 0.5 + 0.5 * math.sin(2 * math.pi * t / 8)
        v = sum(math.sin(2 * math.pi * f * t) for f in chord) / 3
        s = int(32767 * 0.06 * env * v)
        frames += struct.pack("<hh", s, s)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(bytes(frames))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dogesh_reel.mp4")
    ap.add_argument("--placeholder", action="store_true", help="skip image API")
    ap.add_argument("--no-tts", action="store_true", help="silent dialogue (dry run)")
    ap.add_argument("--scenes", type=int, default=0, help="limit scenes (test)")
    ap.add_argument("--workdir", default="story_work")
    a = ap.parse_args()
    story, day = story_for_date()
    scenes = story["scenes"][:a.scenes] if a.scenes else story["scenes"]
    os.makedirs(a.workdir, exist_ok=True)
    print(f"🎬 {day} {story['title']} — {len(scenes)} scenes")
    clips, audios = [], []
    for i, sc in enumerate(scenes):
        raw = f"{a.workdir}/scene{i}.jpg"; cap = f"{a.workdir}/scene{i}_cap.jpg"
        if a.placeholder:
            placeholder(raw, sc, i); print(f"  scene{i}: placeholder")
        else:
            try:
                fetch_image(raw, sc, i, story["title"]); print(f"  scene{i}: image ok")
            except Exception as e:
                print(f"  scene{i}: image FAILED ({e}) -> placeholder")
                placeholder(raw, sc, i)
        add_caption(raw, cap, sc)
        mp3 = f"{a.workdir}/scene{i}.mp3"
        if a.no_tts:
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                 "-t", "4", mp3])
        else:
            try:
                asyncio.run(tts_one(sc["dialogue_hi"], sc["speaker"], mp3))
            except Exception as e:
                print(f"  scene{i}: TTS FAILED ({e}) -> silence")
                run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                     "-t", "4", mp3])
        dur = max(3.0, duration(mp3) + 0.5)
        clip = f"{a.workdir}/clip{i}.mp4"
        zoom_in = i % 2 == 0
        z = "min(zoom+0.0012,1.18)" if zoom_in else "if(eq(on,1),1.18,max(zoom-0.0012,1.0))"
        run(["ffmpeg", "-y", "-loop", "1", "-i", cap, "-i", mp3,
             "-filter_complex",
             f"[0:v]scale={W*2}:{H*2},zoompan=z='{z}':d={int(dur*FPS)}:"
             f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS},"
             f"fade=t=in:st=0:d=0.3,fade=t=out:st={dur-0.3:.2f}:d=0.3[v];"
             f"[1:a]apad,atrim=0:{dur:.2f}[a]",
             "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", clip])
        clips.append(clip); audios.append(dur)
        print(f"  scene{i}: {sc['speaker']} {dur:.1f}s")
    total = sum(audios)
    lst = f"{a.workdir}/list.txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
    joined = f"{a.workdir}/joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined])
    music = f"{a.workdir}/music.wav"; synth_music(music, total)
    run(["ffmpeg", "-y", "-i", joined, "-i", music,
         "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:weights=1 0.5[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
         "-movflags", "+faststart", a.out])
    print(f"✅ {a.out}: {duration(a.out):.1f}s, {os.path.getsize(a.out)//1024} KB")

if __name__ == "__main__":
    main()
