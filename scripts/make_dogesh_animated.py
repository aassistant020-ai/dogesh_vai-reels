#!/usr/bin/env python3
"""Dogesh animated pipeline (Alex approved style 2026-12-23): poshak pora
poshu character, gram chai dukaan, Hindi dialogue moral, character ACT kore
(walk/talk/gesture) - photo slideshow NA. Caption chara.
720x1280 vertical, 60s. Voice: edge-tts Hindi primary, Muse tts local
fallback, gTTS sesh fallback. Thumbnail+title+description auto.
"""
import argparse, json, math, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 720, 1280, 24, 60.0
FONT = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"

TITLE = "Dogesh Bhai 🐶 Barish Mein Chotu Ki Madad | Hindi Kahani #Shorts"
DESCRIPTION = ("Barish mein bheega Chotu Khargosh chai dukaan aaya, Bhainsa Bhai "
               "ne use dhakka diya. Dogesh Bhai ne kya kiya? Dekho poori kahani!\n"
               "Seekh: Taqat ka matlab kamzor ko dabana nahi, uski madad karna hai.\n"
               "Roz nayi Hindi moral kahani ke liye subscribe karo! 🐶\n"
               "#DogeshBhai #HindiKahani #MoralStory #Cartoon #Shorts")
TAGS = ["dogesh bhai", "hindi kahani", "moral story", "cartoon kahani",
        "animal cartoon", "chai dukaan", "shorts"]
MORAL = "ताकत का मतलब कमज़ोर की मदद करना है"

# (start, end, scene, speaker, hindi line)
LINES = [
 (0, 6, "road", "narr", "झमझम बारिश! डॉगेश भाई गाँव की गली से चाय की दुकान की ओर चला।"),
 (6, 12, "chai", "kachua", "आओ डॉगेश बेटा! बैठो, गरम चाय पियो। बारिश बहुत तेज़ है।"),
 (12, 18, "chai", "dogesh", "कछुआ दादा, आपकी चाय से सारी थकान दूर हो जाती है!"),
 (18, 24, "chai", "chotu", "दादा... मैं पूरी तरह भीग गया। स्कूल से घर कैसे जाऊँ?"),
 (24, 30, "chai", "kachua", "चिंता मत करो छोटू। पहले गरम दूध पियो, फिर घर छोड़ देंगे।"),
 (30, 36, "chai", "bhainsa", "हटो यहाँ से! ये दुकान मेरी है, पहले मुझे पैसे दो!"),
 (36, 42, "chai", "dogesh", "भैंसा भाई! छोटू बच्चा है। ताकत दिखानी है तो कमज़ोर की मदद करो!"),
 (42, 48, "chai", "bhainsa", "मुझे... माफ़ करना। मैं गुस्से में था। छोटू, तुम ठीक हो ना?"),
 (48, 54, "road2", "narr", "बारिश थमी। डॉगेश भाई ने छोटू को छाता दिया और घर तक छोड़ा।"),
 (54, 60, "road2", "chotu", "धन्यवाद डॉगेश भाई! आप सच में सबसे अच्छे हो!"),
]

LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def lfont(sz):
    try:
        return ImageFont.truetype(LATIN, sz)
    except Exception:
        return font(sz)

def font(sz, bold=True):
    try:
        return ImageFont.truetype(FONT if bold else FONT_R, sz)
    except Exception:
        return ImageFont.load_default()

def lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))

# ---------------- backgrounds (vertical painted village) ----------------
def _sky(d, top, bot, h=760):
    for y in range(h):
        t = y / h
        d.line([(0, y), (W, y)],
               fill=tuple(int(lerp(top[i], bot[i], t)) for i in range(3)))

def _clouds(d, t, dark=True):
    rng = random.Random(7)
    for i in range(7):
        x = (rng.randint(-80, W) + t * (10 + i * 3)) % (W + 240) - 120
        y = rng.randint(20, 190); r = rng.randint(45, 90)
        c = (86, 96, 116) if dark else (225, 232, 240)
        for dx, dy, rr in [(0, 0, r), (-r, 12, r * .7), (r, 10, r * .75)]:
            d.ellipse([x + dx - rr, y + dy - rr * .45, x + dx + rr,
                       y + dy + rr * .45], fill=c)

def _tree(d, x, y, s, t, seed=1):
    sway = math.sin(t * 1.6 + seed) * 6 * s
    d.polygon([(x - 16*s, y), (x + 16*s, y), (x + 7*s + sway*.3, y - 190*s),
               (x - 7*s + sway*.3, y - 190*s)], fill=(92, 64, 40))
    rng = random.Random(seed)
    for _ in range(24):
        a = rng.uniform(0, 6.28); rr = rng.uniform(20, 100) * s
        cx = x + math.cos(a) * rr + sway
        cy = y - 235*s + math.sin(a) * rr * .55
        r = rng.uniform(28, 52) * s
        d.ellipse([cx-r, cy-r*.8, cx+r, cy+r*.8],
                  fill=rng.choice([(46,110,52),(58,128,60),(38,96,48)]))

def _house(d, x, y, s, wall=(196,164,120), roof=(150,74,52)):
    d.rectangle([x, y-190*s, x+300*s, y], fill=wall, outline=(120,92,60), width=3)
    d.polygon([(x-35*s, y-190*s), (x+335*s, y-190*s), (x+260*s, y-290*s),
               (x+40*s, y-290*s)], fill=roof, outline=(110,54,38))
    d.rectangle([x+120*s, y-140*s, x+185*s, y], fill=(96,62,36))
    for wx in (x+35*s, x+220*s):
        d.rectangle([wx, y-150*s, wx+55*s, y-80*s], fill=(255,196,92),
                    outline=(90,64,36), width=3)

def _ground(d):
    d.rectangle([0, 760, W, H], fill=(86, 128, 66))
    d.polygon([(150, H), (590, H), (470, 780), (280, 780)], fill=(156, 122, 84))
    rng = random.Random(3)
    for _ in range(12):
        x, y = rng.randint(30, W-140), rng.randint(900, 1220)
        d.ellipse([x, y, x+rng.randint(60, 140), y+16], fill=(140, 165, 185))

def bg_road(t, clearing=False):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    if clearing:
        _sky(d, (110, 168, 220), (215, 235, 240)); _clouds(d, t, dark=False)
        d.ellipse([560, 60, 660, 160], fill=(255, 220, 100))
    else:
        _sky(d, (66, 82, 108), (148, 158, 168)); _clouds(d, t)
    d.rectangle([0, 720, W, 790], fill=(70, 108, 62))
    _house(d, 20, 800, 0.9); _house(d, 430, 790, 0.8, wall=(205, 178, 138))
    _tree(d, 640, 820, 0.9, t, 2); _tree(d, 90, 840, 0.7, t, 3)
    _ground(d)
    return im

def bg_chai(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im, "RGBA")
    _sky(d, (62, 78, 102), (140, 150, 160)); _clouds(d, t)
    d.rectangle([0, 720, W, 790], fill=(68, 104, 60))
    _tree(d, 660, 810, 0.85, t, 5); _house(d, -60, 790, 0.7)
    _ground(d)
    x, y = 70, 1010                      # chai stall
    d.rectangle([x, y-330, x+580, y], fill=(172, 132, 88),
                outline=(110, 82, 50), width=4)
    d.polygon([(x-40, y-330), (x+620, y-330), (x+530, y-440), (x+50, y-440)],
              fill=(128, 96, 70), outline=(96, 70, 48))
    for i in range(9):
        d.line([(x-30+i*72, y-334), (x+58+i*58, y-436)],
               fill=(108, 80, 58), width=4)
    d.rectangle([x+40, y-300, x+540, y-150], fill=(96, 66, 40),
                outline=(70, 48, 28), width=4)
    d.rectangle([x+20, y-150, x+560, y-122], fill=(140, 102, 62))
    d.ellipse([x+90, y-205, x+165, y-152], fill=(180, 185, 195),
              outline=(110, 115, 125), width=3)          # kettle
    steam = math.sin(t * 3) * 4
    for i in range(3):
        sx = x + 118 + i*14 + steam * (i - 1)
        d.arc([sx-10, y-262-i*16, sx+14, y-224-i*16], 300, 140,
              fill=(230, 235, 240), width=4)
    for i, c in enumerate([(220,90,70),(240,180,80),(120,180,110),(90,150,220)]):
        jx = x + 330 + i * 52
        d.rectangle([jx, y-196, jx+38, y-150], fill=c, outline=(90,70,50), width=2)
    fl = 0.85 + 0.15 * math.sin(t * 11) * math.sin(t * 5.3)   # lantern
    lx, ly = x + 290, y - 262
    d.line([(lx, y-330), (lx, ly-24)], fill=(60, 45, 30), width=3)
    glow = int(30 * fl)
    d.ellipse([lx-glow, ly-glow, lx+glow, ly+glow], fill=(255, 214, 130, 45))
    d.ellipse([lx-17, ly-24, lx+17, ly+24], fill=(255, 190, 80),
              outline=(150, 100, 40), width=3)
    d.rectangle([x+60, y-70, x+520, y-50], fill=(120, 86, 52))  # bench
    d.rectangle([x+130, y-425, x+450, y-372], fill=(250, 240, 210),
                outline=(140, 100, 60), width=3)                # sign
    d.text((x+290, y-398), "कछुआ चाय दुकान", font=font(34),
           fill=(160, 60, 40), anchor="mm")
    return im.convert("RGB")

BGS = {"road": lambda t: bg_road(t), "road2": lambda t: bg_road(t, True),
       "chai": bg_chai}

# ---------------- articulated animal characters ----------------
def limb(d, x, y, ang, length, width, color):
    ex, ey = x + math.sin(ang) * length, y + math.cos(ang) * length
    d.line([(x, y), (ex, ey)], fill=color, width=max(2, int(width)))
    d.ellipse([ex-width/2, ey-width/2, ex+width/2, ey+width/2], fill=color)
    return ex, ey

def _mouth(d, mx, my, s, mode, t, rate=16):
    if mode in ("talk", "angry"):
        mo = (0.5 + 0.5 * math.sin(t * rate)) * 14*s + 3*s
        d.ellipse([mx-11*s, my-mo/2, mx+11*s, my+mo/2], fill=(140, 66, 58))
    else:
        d.arc([mx-13*s, my-8*s, mx+13*s, my+10*s], 15, 165,
              fill=(120, 70, 55), width=max(2, int(4*s)))

def _arm(d, x, y, s, t, mode, face, color, paw):
    if mode == "wave":
        ax, ay = limb(d, x, y, 2.6*face + math.sin(t*9)*0.35, 96*s, 24*s, color)
    elif mode in ("talk", "angry"):
        a = (0.95 + math.sin(t*5)*0.3) * face
        if mode == "angry":
            a = (1.25 + math.sin(t*7)*0.18) * face
        ax, ay = limb(d, x, y, a, 96*s, 24*s, color)
    elif mode == "walk":
        ax, ay = limb(d, x, y, -math.sin(t*7)*0.6*face, 96*s, 24*s, color)
    else:
        ax, ay = limb(d, x, y, 0.12*face, 96*s, 24*s, color)
    d.ellipse([ax-14*s, ay-14*s, ax+14*s, ay+14*s], fill=paw)
    return ax, ay

def dogesh(d, x, y, s, t, mode, face=1):
    """Hero dog: white suit, sunglasses, gold chain, red collar bell."""
    bob = abs(math.sin(t*7))*8*s if mode == "walk" else math.sin(t*2.2)*2*s
    hip, sh = y - 125*s - bob, y - 218*s - bob
    swing = math.sin(t*7)*0.75 if mode == "walk" else 0.06
    tail = math.sin(t*6)*0.5
    limb(d, x-30*s*face, hip-10*s, (-0.9+tail)*face, 80*s, 18*s, (150, 102, 62))
    fx, fy = limb(d, x-20*s, hip, -swing*face, 118*s, 27*s, (232, 232, 238))
    d.ellipse([fx-22*s, fy-10*s, fx+26*s, fy+9*s], fill=(40, 36, 40))
    limb(d, x-6*s, sh+16*s, swing*0.8*face, 94*s, 23*s, (225, 225, 232))
    d.polygon([(x-44*s, sh), (x+44*s, sh), (x+38*s, hip+10*s), (x-38*s, hip+10*s)],
              fill=(246, 246, 250), outline=(190, 190, 200))
    d.polygon([(x-16*s, sh), (x+18*s, sh), (x+8*s, hip-30*s), (x-6*s, hip-30*s)],
              fill=(210, 48, 48))                                   # shirt
    d.rectangle([x-40*s, hip-6*s, x+40*s, hip+12*s], fill=(52, 44, 40))
    d.rectangle([x-12*s, hip-4*s, x+12*s, hip+10*s], fill=(232, 196, 110))
    for i in range(7):                                              # gold chain
        a = math.pi * (0.15 + 0.7 * i / 6)
        cx, cy = x + math.cos(a)*30*s, sh + 18*s + math.sin(a)*42*s
        d.ellipse([cx-7*s, cy-7*s, cx+7*s, cy+7*s], fill=(245, 200, 70),
                  outline=(180, 140, 40), width=2)
    nx, ny = limb(d, x+20*s, hip, swing*face, 118*s, 29*s, (246, 246, 250))
    d.ellipse([nx-24*s, ny-11*s, nx+29*s, ny+10*s], fill=(40, 36, 40))
    _arm(d, x+34*s*face, sh+16*s, s, t, mode, face, (246,246,250), (170,120,78))
    hx, hy = x + 5*s*face, sh - 56*s + (math.sin(t*6)*3*s if mode == "talk" else 0)
    flop = math.sin(t*7)*6*s if mode == "walk" else 0
    d.ellipse([hx-58*s, hy-52*s+flop, hx-24*s, hy+38*s+flop], fill=(128, 84, 50))
    d.ellipse([hx+24*s, hy-52*s-flop, hx+58*s, hy+38*s-flop], fill=(128, 84, 50))
    d.ellipse([hx-46*s, hy-50*s, hx+46*s, hy+50*s], fill=(178, 128, 82),
              outline=(140, 98, 60), width=2)
    d.ellipse([hx-6*s, hy+8*s, hx+44*s*face if face > 0 else hx+6*s, hy+44*s],
              fill=(232, 196, 156))                                 # muzzle
    d.ellipse([hx+26*s*face-10*s, hy+10*s, hx+26*s*face+10*s, hy+26*s],
              fill=(36, 30, 30))                                    # nose
    _mouth(d, hx+18*s*face, hy+36*s, s, mode, t)
    d.rectangle([hx-48*s, hy-26*s, hx+48*s, hy+2*s], fill=(22, 22, 28))  # shades
    d.rectangle([hx-44*s, hy-22*s, hx-6*s, hy-2*s], fill=(52, 58, 72))
    d.rectangle([hx+6*s, hy-22*s, hx+44*s, hy-2*s], fill=(52, 58, 72))
    d.rectangle([hx-40*s, hy+44*s, hx+40*s, hy+58*s], fill=(205, 44, 44))
    d.ellipse([hx-11*s, hy+54*s, hx+11*s, hy+76*s], fill=(245, 200, 70),
              outline=(180, 140, 40), width=2)                      # bell

def kachua(d, x, y, s, t, mode, face=-1):
    """Old turtle chaiwala: shell, kurta, glasses, white beard."""
    bob = math.sin(t*1.8)*1.5*s
    hip, sh = y - 108*s - bob, y - 198*s - bob
    d.ellipse([x-78*s, sh-6*s, x+30*s, hip+44*s], fill=(74, 122, 66),
              outline=(52, 92, 48), width=3)                        # shell
    for dx, dy in [(-52, 30), (-24, 66), (-56, 96)]:
        d.ellipse([x+dx*s-20*s, sh+dy*s-18*s, x+dx*s+20*s, sh+dy*s+18*s],
                  outline=(52, 92, 48), width=3)
    fx, fy = limb(d, x-18*s, hip+20*s, -0.1*face, 88*s, 25*s, (226, 220, 204))
    d.ellipse([fx-20*s, fy-9*s, fx+24*s, fy+8*s], fill=(120, 160, 110))
    d.polygon([(x-40*s, sh), (x+44*s, sh), (x+50*s, hip+38*s), (x-44*s, hip+38*s)],
              fill=(238, 232, 216), outline=(196, 188, 168))        # kurta
    nx, ny = limb(d, x+24*s, hip+30*s, 0.12*face, 78*s, 26*s, (232, 226, 210))
    d.ellipse([nx-22*s, ny-10*s, nx+27*s, ny+9*s], fill=(130, 172, 118))
    _arm(d, x+36*s*face, sh+14*s, s, t, mode, face, (238,232,216), (130,172,118))
    hx, hy = x + 6*s*face, sh - 50*s + (math.sin(t*5)*3*s if mode == "talk" else 0)
    d.ellipse([hx-42*s, hy-46*s, hx+42*s, hy+46*s], fill=(140, 182, 126),
              outline=(104, 146, 96), width=2)
    d.pieslice([hx-44*s, hy-52*s, hx+44*s, hy+12*s], 180, 360,
               fill=(240, 240, 240))                                # white hair
    d.pieslice([hx-34*s, hy-2*s, hx+36*s, hy+80*s], 0, 180,
               fill=(242, 242, 242))                                # beard
    for exx in (hx+16*s*face, hx-16*s*face):
        d.ellipse([exx-15*s, hy-17*s, exx+15*s, hy+13*s],
                  outline=(70, 60, 50), width=max(2, int(3*s)))
        d.ellipse([exx-5*s, hy-7*s, exx+5*s, hy+7*s], fill=(36, 32, 28))
    _mouth(d, hx+12*s*face, hy+26*s, s, mode, t, rate=12)

def chotu(d, x, y, s, t, mode, face=1):
    """Rabbit school kid: long ears, blue uniform, school bag."""
    hop = abs(math.sin(t*8))*16*s if mode == "walk" else math.sin(t*2.4)*2*s
    hip, sh = y - 82*s - hop, y - 152*s - hop
    swing = math.sin(t*8)*0.6 if mode == "walk" else 0.05
    d.rounded_rectangle([x-52*s, sh+4*s, x-14*s, hip+14*s], 12*s,
                        fill=(220, 70, 70), outline=(170, 48, 48), width=3)
    fx, fy = limb(d, x-16*s, hip, -swing*face, 78*s, 22*s, (70, 92, 160))
    d.ellipse([fx-24*s, fy-9*s, fx+28*s, fy+8*s], fill=(245, 245, 248))
    d.polygon([(x-36*s, sh), (x+36*s, sh), (x+32*s, hip+8*s), (x-32*s, hip+8*s)],
              fill=(86, 128, 205), outline=(62, 98, 168))           # uniform
    d.polygon([(x-12*s, sh), (x+14*s, sh), (x+2*s, hip-16*s)], fill=(246,246,250))
    nx, ny = limb(d, x+16*s, hip, swing*face, 78*s, 24*s, (70, 92, 160))
    d.ellipse([nx-26*s, ny-10*s, nx+30*s, ny+9*s], fill=(245, 245, 248))
    _arm(d, x+28*s*face, sh+12*s, s*0.85, t, mode, face, (86,128,205),
         (245,245,248))
    hx, hy = x + 4*s*face, sh - 42*s + (math.sin(t*7)*3*s if mode == "talk" else 0)
    flop = math.sin(t*8)*8*s if mode == "walk" else math.sin(t*2)*3*s
    for ex, fl in [(hx-20*s, flop), (hx+18*s, -flop)]:              # ears
        d.ellipse([ex-13*s, hy-128*s+fl, ex+13*s, hy-30*s+fl],
                  fill=(245, 245, 248), outline=(200, 200, 210), width=2)
        d.ellipse([ex-6*s, hy-112*s+fl, ex+6*s, hy-44*s+fl], fill=(248, 178, 196))
    d.ellipse([hx-40*s, hy-42*s, hx+40*s, hy+42*s], fill=(248, 248, 250),
              outline=(205, 205, 215), width=2)
    for exx in (hx+15*s*face, hx-15*s*face):
        d.ellipse([exx-6*s, hy-10*s, exx+6*s, hy+8*s], fill=(40, 34, 36))
    d.polygon([(hx+8*s*face, hy+10*s), (hx+22*s*face, hy+10*s),
               (hx+15*s*face, hy+20*s)], fill=(248, 140, 165))      # nose
    _mouth(d, hx+14*s*face, hy+28*s, s*0.9, mode, t, rate=18)
    d.rectangle([hx+6*s, hy+30*s, hx+22*s, hy+44*s], fill=(255, 255, 255),
                outline=(200, 200, 205), width=2)                   # buck teeth

def bhainsa(d, x, y, s, t, mode, face=-1):
    """Buffalo villain: big horns, black vest, gold earring."""
    bob = abs(math.sin(t*5.5))*6*s if mode == "walk" else math.sin(t*2)*2*s
    hip, sh = y - 132*s - bob, y - 236*s - bob
    swing = math.sin(t*5.5)*0.55 if mode == "walk" else 0.05
    fx, fy = limb(d, x-24*s, hip, -swing*face, 126*s, 32*s, (74, 70, 84))
    d.ellipse([fx-24*s, fy-11*s, fx+30*s, fy+10*s], fill=(44, 40, 48))
    limb(d, x-8*s, sh+18*s, swing*0.7*face, 102*s, 28*s, (62, 58, 72))
    d.polygon([(x-56*s, sh), (x+56*s, sh), (x+48*s, hip+12*s), (x-48*s, hip+12*s)],
              fill=(52, 50, 62), outline=(36, 34, 44))              # vest
    d.polygon([(x-20*s, sh), (x+22*s, sh), (x+12*s, hip), (x-12*s, hip)],
              fill=(150, 96, 84))                                   # chest
    d.rectangle([x-50*s, hip-8*s, x+50*s, hip+14*s], fill=(96, 64, 40))
    nx, ny = limb(d, x+24*s, hip, swing*face, 126*s, 34*s, (84, 80, 96))
    d.ellipse([nx-26*s, ny-12*s, nx+33*s, ny+11*s], fill=(44, 40, 48))
    _arm(d, x+44*s*face, sh+18*s, s*1.05, t, mode, face, (52,50,62),
         (96, 90, 104))
    hx, hy = x + 6*s*face, sh - 62*s + (math.sin(t*6)*3*s if mode == "talk" else 0)
    for side in (-1, 1):                                            # horns
        d.arc([hx+side*38*s-52*s, hy-66*s, hx+side*38*s+52*s, hy+30*s],
              200 if side < 0 else 290, 340 if side < 0 else 70,
              fill=(232, 222, 200), width=max(4, int(13*s)))
    d.ellipse([hx-52*s, hy-54*s, hx+52*s, hy+56*s], fill=(96, 90, 104),
              outline=(70, 64, 78), width=2)
    d.ellipse([hx-34*s, hy+16*s, hx+38*s, hy+58*s], fill=(150, 132, 140))
    for nx_ in (hx-14*s, hx+16*s):
        d.ellipse([nx_-8*s, hy+30*s, nx_+8*s, hy+46*s], fill=(84, 66, 74))
    ring = hx - 50*s*face                                           # earring
    d.ellipse([ring-9*s, hy+22*s, ring+9*s, hy+44*s],
              outline=(245, 200, 70), width=max(2, int(4*s)))
    for exx in (hx+19*s*face, hx-19*s*face):
        d.ellipse([exx-7*s, hy-16*s, exx+7*s, hy+2*s], fill=(30, 26, 28))
        brow = -14*s if mode == "angry" else -24*s
        d.line([(exx-14*s, hy+brow), (exx+14*s, hy+brow + (8*s if mode == "angry" else 0))],
               fill=(40, 36, 44), width=max(2, int(5*s)))
    _mouth(d, hx+2*s, hy+52*s, s, mode, t, rate=13)

CHARS = {"dogesh": dogesh, "kachua": kachua, "chotu": chotu, "bhainsa": bhainsa}

def rain(d, t):
    rng = random.Random(int(t * FPS))
    for _ in range(210):
        x, y = rng.randint(-30, W), rng.randint(0, H)
        d.line([(x, y), (x-7, y+26)], fill=(185, 205, 225), width=2)

def frame(t, lines=LINES, dur=DUR):
    seg = next((L for L in lines if L[0] <= t < L[1]), lines[-1])
    start, end, scene, speaker, _ = seg
    p = (t - start) / max(end - start, 0.01)
    im = BGS[scene](t)
    d = ImageDraw.Draw(im, "RGBA")
    gy = 1185
    idx = lines.index(seg)
    def mode(who):
        return "talk" if speaker == who else "idle"
    if idx == 0:        # Dogesh walk in rain
        dogesh(d, lerp(60, 400, p), gy, 1.35, t, "walk", 1)
        if 2.2 < t < 2.45:
            d.rectangle([0, 0, W, H], fill=(255, 255, 240, 100))
    elif idx in (1, 2):  # chai: kachua + dogesh talk
        kachua(d, 520, gy, 1.25, t, mode("kachua"), -1)
        dogesh(d, lerp(90, 215, min(p*3, 1)) if idx == 1 else 215,
               gy, 1.35, t, "walk" if idx == 1 and p < 0.33 else mode("dogesh"), 1)
    elif idx in (3, 4):  # chotu arrives wet
        kachua(d, 540, gy, 1.25, t, mode("kachua"), -1)
        dogesh(d, 170, gy, 1.3, t, "idle", 1)
        chotu(d, lerp(60, 350, min(p*2.2, 1)) if idx == 3 else 350,
              gy, 1.15, t, "walk" if idx == 3 and p < 0.45 else mode("chotu"), 1)
    elif idx in (5, 6, 7):  # bhainsa villain confrontation
        kachua(d, 640, gy, 1.0, t, "idle", -1)
        chotu(d, 330, gy, 1.05, t, "idle", 1)
        dogesh(d, 140, gy, 1.32, t,
               "talk" if speaker == "dogesh" else "idle", 1)
        bx = lerp(780, 505, min(p*2.4, 1)) if idx == 5 else 505
        bhainsa(d, bx, gy, 1.28, t,
                "walk" if idx == 5 and p < 0.42 else
                "angry" if idx == 5 else mode("bhainsa"), -1)
    else:               # road2 clearing: dogesh + chotu walk, wave end
        kachua(d, 130, gy, 1.2, t, "wave" if idx == 9 else "idle", 1)
        dogesh(d, lerp(300, 470, p), gy, 1.35, t, "walk", 1)
        chotu(d, lerp(430, 600, p), gy, 1.15, t,
              "talk" if speaker == "chotu" and p < 0.5 else "walk", 1)
    if scene in ("road", "chai"):
        rain(d, t)
    if t > dur - 4.0:   # moral card (caption na, seekh card)
        label = "सीख: " + MORAL
        f = font(30)
        tw = d.textlength(label, font=f)
        if tw > W - 50:
            f = font(25); tw = d.textlength(label, font=f)
        d.rounded_rectangle([(W-tw)/2-22, 84, (W+tw)/2+22, 168], 20,
                            fill=(20, 26, 40, 220))
        d.text((W/2, 126), label, font=f, fill=(255, 224, 140), anchor="mm")
    return im

# ---------------- thumbnail + meta ----------------
def make_thumbnail(path):
    im = Image.new("RGB", (1280, 720)); d = ImageDraw.Draw(im, "RGBA")
    for y in range(720):
        tt = y / 720
        d.line([(0, y), (1280, y)],
               fill=(int(lerp(250, 240, tt)), int(lerp(180, 110, tt)),
                     int(lerp(60, 40, tt))))
    d.rectangle([0, 560, 1280, 720], fill=(96, 64, 40))
    d.rounded_rectangle([36, 36, 520, 120], 18, fill=(205, 44, 44))
    d.text((278, 78), "DOGESH BHAI", font=lfont(52), fill=(255, 255, 255),
           anchor="mm")
    for i, txt in enumerate(["BARISH MEIN", "CHOTU KI MADAD"]):
        d.text((52, 190 + i*118), txt, font=lfont(70), fill=(255, 255, 255),
               stroke_width=8, stroke_fill=(60, 30, 20))
    d.text((52, 640), "Hindi Moral Kahani", font=lfont(44),
           fill=(255, 240, 190), stroke_width=4, stroke_fill=(60, 30, 20))
    dogesh(d, 1010, 700, 1.9, 1.0, "wave", -1)
    chotu(d, 795, 700, 1.35, 1.0, "idle", 1)
    im.save(path, quality=90)
    return path

def write_meta(meta_dir):
    os.makedirs(meta_dir, exist_ok=True)
    meta = {"title": TITLE, "description": DESCRIPTION, "tags": TAGS,
            "moral": MORAL}
    with open(os.path.join(meta_dir, "dogesh_meta.json"), "w",
              encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    with open(os.path.join(meta_dir, "title.txt"), "w", encoding="utf-8") as f:
        f.write(TITLE + "\n")
    with open(os.path.join(meta_dir, "description.txt"), "w",
              encoding="utf-8") as f:
        f.write(DESCRIPTION + "\n")
    return meta

# ---------------- audio ----------------
EDGE = {"dogesh": ("hi-IN-MadhurNeural", "+6%", "+4Hz"),
        "kachua": ("hi-IN-MadhurNeural", "-14%", "-20Hz"),
        "chotu": ("hi-IN-SwaraNeural", "+12%", "+24Hz"),
        "bhainsa": ("hi-IN-MadhurNeural", "-6%", "-30Hz"),
        "narr": ("hi-IN-SwaraNeural", "-4%", "-4Hz")}
MUSE = {"dogesh": ("avocado_v2:ronan", "105"),
        "kachua": ("avocado_v2:TruthTeller", "88"),
        "chotu": ("avocado_v2:marisol", "112"),
        "bhainsa": ("avocado_v2:briggs", "92"),
        "narr": ("avocado_v2:miles", "98")}

def synth_voice(work, lines=LINES):
    clips = []
    for i, (start, end, scene, speaker, text) in enumerate(lines):
        raw = os.path.join(work, f"line{i}.mp3")
        ok = os.path.exists(raw) and os.path.getsize(raw) > 3000
        if not ok:
            v, rate, pitch = EDGE[speaker]
            try:
                subprocess.run([sys.executable, "-m", "edge_tts", "--voice", v,
                                "--rate", rate, "--pitch", pitch, "--text", text,
                                "--write-media", raw],
                               check=True, timeout=60, capture_output=True)
                ok = os.path.getsize(raw) > 3000
                if ok:
                    print(f"voice line{i}: edge-tts {v}")
            except Exception:
                ok = False
        if not ok and os.path.exists("/opt/hatch/bin/tts"):
            voice, speed = MUSE[speaker]
            try:
                subprocess.run(["/opt/hatch/bin/tts", "speak", "--language", "hi",
                                "--voice", voice, "--speed", speed,
                                "--output", raw, "--text", text],
                               check=True, timeout=120, capture_output=True)
                ok = os.path.getsize(raw) > 3000
                if ok:
                    print(f"voice line{i}: muse-tts {voice}")
            except Exception as e:
                print("WARN muse tts", str(e)[:150]); ok = False
        if not ok:
            from gtts import gTTS
            gTTS(text, lang="hi").save(raw)
            print(f"voice line{i}: gTTS fallback")
        slot = end - start - 0.3
        dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", raw]))
        tempo = max(0.85, min(1.45, dur / slot))
        out = os.path.join(work, f"line{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                        f"atempo={tempo:.3f}", "-ar", "44100", out], check=True)
        clips.append((start, out))
    return clips

def build_audio(work, clips, dur=DUR):
    rain_wav = os.path.join(work, "rain.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", f"anoisesrc=color=pink:amplitude=0.5:duration={dur}",
                    "-af", f"lowpass=f=900,volume=0.12,"
                           f"afade=t=out:st={dur-12}:d=12",
                    "-ar", "44100", rain_wav], check=True)
    music = os.path.join(work, "music.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-i", f"sine=frequency=293.7:duration={dur}",
                    "-f", "lavfi", "-i", f"sine=frequency=370:duration={dur}",
                    "-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
                    "-filter_complex",
                    "[0][1][2]amix=inputs=3,tremolo=f=0.4:d=0.6,volume=0.05,"
                    f"afade=t=in:d=3,afade=t=out:st={dur-6}:d=6[m]",
                    "-map", "[m]", "-ar", "44100", music], check=True)
    inputs, filt = [], []
    for i, (start, path) in enumerate(clips):
        inputs += ["-i", path]
        filt.append(f"[{i}]adelay={int(start*1000)}|{int(start*1000)}[v{i}]")
    inputs += ["-i", rain_wav, "-i", music]
    n = len(clips)
    filt.append("".join(f"[v{i}]" for i in range(n)) +
                f"amix=inputs={n}:normalize=0[voice]")
    filt.append(f"[voice][{n}][{n+1}]amix=inputs=3:normalize=0,"
                "loudnorm=I=-15:TP=-2[a]")
    out = os.path.join(work, "audio.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
                   ["-filter_complex", ";".join(filt), "-map", "[a]",
                    "-t", str(dur), "-ar", "44100", out], check=True)
    return out

def render(out, work=None):
    work = work or tempfile.mkdtemp(prefix="dogesh_anim_")
    os.makedirs(work, exist_ok=True)
    audio = build_audio(work, synth_voice(work))
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", audio,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         "-preset", "veryfast", "-c:a", "aac", "-b:a", "160k",
         "-t", str(DUR), "-shortest", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        proc.stdin.write(frame(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg render fail ({proc.returncode})")
    print("done", out)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dogesh-animated-sample.mp4")
    ap.add_argument("--thumbnail", default="dogesh-animated-thumbnail.jpg")
    ap.add_argument("--meta-dir", default=".")
    ap.add_argument("--work", default=None)
    ap.add_argument("--dry-plan", action="store_true")
    a = ap.parse_args()
    print(f"story lines={len(LINES)} dur={DUR:.0f}s title={TITLE}")
    write_meta(a.meta_dir)
    make_thumbnail(a.thumbnail)
    if a.dry_plan:
        print("dry-plan ok, render skip")
        return
    render(a.out, work=a.work)

if __name__ == "__main__":
    main()
