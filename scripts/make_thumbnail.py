# scripts/make_thumbnail.py — Dogesh Bhai Shorts thumbnail (1280x720)
"""Bright YouTube thumbnail: Dogesh hero scene as background (chai dukaan),
big 3-4 word Roman/Hindi hook text on the left, red DOGESH BHAI banner.
Reuses an already-rendered scene image (no extra image API call, so the
daily run is not slowed / rate-limited). Drawn fallback if no image.
Usage: python scripts/make_thumbnail.py [--out thumbnail.jpg] [--image scene.jpg]
"""
import argparse, os, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story_scripts import story_for_date

TW, TH = 1280, 720

def _font(size):
    from PIL import ImageFont
    for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

def hook_words(story):
    """3-4 big words from the story title, e.g. 'CHAI DUKAAN KA SACH'."""
    words = story["title"].replace("-", " ").split()
    return " ".join(words[:4]).upper()

def _cover(img, w, h):
    scale = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1))
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))

def _fallback_bg():
    """Drawn chai-dukaan-ish backdrop: warm sky, stall awning, ground."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (TW, TH))
    d = ImageDraw.Draw(img)
    for y in range(TH):
        t = y / TH
        d.line([(0, y), (TW, y)], fill=(int(255 - 90 * t), int(170 - 70 * t), int(60 + 40 * t)))
    d.rectangle([0, 540, TW, TH], fill=(120, 75, 40))            # ground
    d.polygon([(700, 180), (1260, 180), (1200, 300), (760, 300)], fill=(180, 40, 40))  # awning
    d.rectangle([790, 300, 1170, 560], fill=(150, 95, 55))       # stall
    d.ellipse([880, 330, 1080, 530], fill=(245, 200, 120))      # hero glow
    d.text((980, 430), "🐶", font=_font(120), anchor="mm")
    return img

def make_thumbnail(story, image_path=None, out="thumbnail.jpg"):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    if image_path and os.path.isfile(image_path) and os.path.getsize(image_path) > 5000:
        try:
            src = Image.open(image_path).convert("RGB")
            img = _cover(src, TW, TH).filter(ImageFilter.GaussianBlur(18))
            hero = src.resize((int(src.width * TH / src.height), TH))
            img.paste(hero, (TW - hero.width, 0))  # full Dogesh, right side
        except Exception:
            img = _fallback_bg()
    else:
        img = _fallback_bg()
    img = ImageEnhance.Color(img).enhance(1.25)
    img = ImageEnhance.Brightness(img).enhance(1.05)
    # darken left side so big text pops, hero stays bright on the right
    shade = Image.new("L", (TW, TH), 0)
    sd = ImageDraw.Draw(shade)
    for x in range(760):
        sd.line([(x, 0), (x, TH)], fill=int(190 * (1 - x / 760)))
    img = Image.composite(Image.new("RGB", (TW, TH), (10, 5, 30)), img, shade)
    d = ImageDraw.Draw(img, "RGBA")
    # red banner
    d.rounded_rectangle([36, 36, 470, 116], 20, fill=(200, 25, 25, 255))
    d.text((253, 76), "DOGESH BHAI", font=_font(52), fill=(255, 255, 255),
           anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
    # big hook text, auto-fit 2-3 lines
    lines = textwrap.wrap(hook_words(story), width=12)[:3]
    size = 118 if max(len(ln) for ln in lines) <= 10 else 96
    y = 170
    for i, ln in enumerate(lines):
        d.text((44, y), ln, font=_font(size), fill=(255, 215, 40) if i % 2 == 0 else (255, 255, 255),
               stroke_width=6, stroke_fill=(0, 0, 0))
        y += size + 14
    # bottom strip
    d.rounded_rectangle([36, TH - 104, 620, TH - 36], 18, fill=(0, 0, 0, 190))
    d.text((56, TH - 88), "Hindi Moral Kahani", font=_font(44), fill=(255, 255, 255))
    img.save(out, quality=90)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="thumbnail.jpg")
    ap.add_argument("--image", default="")
    a = ap.parse_args()
    story, day = story_for_date()
    make_thumbnail(story, a.image or None, a.out)
    print(f"🖼️ {a.out}: {story['title']} ({day})")
