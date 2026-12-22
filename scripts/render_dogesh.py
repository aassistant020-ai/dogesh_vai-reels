# scripts/render_dogesh.py — Dogesh Bhai daily reel "video machine" v3
#
# Ki ki ache:
# - Protidin alada theme: date diye 7-ta colour theme + message rotate hoy,
#   tai protidin-er reel ek rokom hobe na.
# - Character dance kore: hop, sway, haat nara (wave), lej nara (tail wag),
#   matha bob — sudhu 360 ghora na.
# - Stage podium, neon ring, floating confetti balls, 3D title text.
# - Camera aste aste orbit + dolly kore, character-er dike takiye thake.
# - 9:16 (720x1280), 24fps, 20 second — intro zoom, dance, closeup spin,
#   finale confetti burst; loop-friendly (sesh pose = surur pose).
# - Speed: Eevee samples 64->8, bloom/GTAO/soft-shadow off, halka geometry,
#   tai 3.3x lomba video-o ager cheye druto render hobar kotha.
#
# Env diye test kora jay (workflow-e lage na):
#   DOGESH_DATE=2026-12-25      theme/message oi date-er moto hobe
#   DOGESH_FRAMES=24            kom frame render (quick test)
#   DOGESH_RES_PCT=25           choto resolution (quick test)
#   DOGESH_STILL=30             sudhu oi frame-er PNG render (preview)
#   DOGESH_OUTPUT=/path/x.mp4   output path bodlano
import bpy
import datetime
import math
import os
import sys

# ---------- 0. Date-based daily variation ----------
date_str = os.environ.get("DOGESH_DATE", "")
try:
    today = datetime.date.fromisoformat(date_str) if date_str else datetime.date.today()
except ValueError:
    today = datetime.date.today()
day_index = today.toordinal()

# (theme naam, background, ground/stage, accent/neon, fur)
THEMES = [
    ("Sky Blue",   (0.45, 0.75, 1.00, 1), (0.95, 0.90, 0.80, 1), (1.00, 0.35, 0.35, 1), (0.55, 0.35, 0.15, 1)),
    ("Sunset",     (1.00, 0.62, 0.35, 1), (0.55, 0.30, 0.45, 1), (1.00, 0.85, 0.25, 1), (0.60, 0.38, 0.18, 1)),
    ("Mint",       (0.55, 0.95, 0.80, 1), (0.20, 0.55, 0.45, 1), (1.00, 0.45, 0.65, 1), (0.50, 0.32, 0.14, 1)),
    ("Grape",      (0.55, 0.40, 0.95, 1), (0.30, 0.20, 0.55, 1), (0.35, 1.00, 0.85, 1), (0.58, 0.36, 0.16, 1)),
    ("Sunny",      (1.00, 0.88, 0.40, 1), (0.95, 0.55, 0.25, 1), (0.25, 0.65, 1.00, 1), (0.52, 0.33, 0.15, 1)),
    ("Rose",       (1.00, 0.70, 0.82, 1), (0.75, 0.35, 0.55, 1), (0.45, 0.90, 1.00, 1), (0.56, 0.34, 0.15, 1)),
    ("Night",      (0.12, 0.16, 0.38, 1), (0.20, 0.24, 0.50, 1), (1.00, 0.80, 0.30, 1), (0.62, 0.40, 0.19, 1)),
]
MESSAGES = [
    "Good Morning Bondhura!",
    "Ajker Din Ta Darun Hok!",
    "Hashi Khushi Thako!",
    "Dogesh Bhai Is Back!",
    "Nacho Gao Moja Koro!",
    "Positive Thako, Egiye Jao!",
    "Shubho Sokal Sobai Ke!",
]
theme_name, col_bg, col_stage, col_accent, col_fur = THEMES[day_index % len(THEMES)]
# Daily script (video_scripts.py): hook + scene on-screen line.
# Import fail hole purono message rotation-e fallback.
try:
    _script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _script_dir = os.path.join(os.getcwd(), "scripts")
if _script_dir not in sys.path:
    sys.path.insert(0, _script_dir)
try:
    from video_scripts import get_script
    _script = get_script(today)
    message = _script["hook"]
    scene_lines = _script["lines"]
except Exception as _exc:  # script na peleo render atkabe na
    print(f"⚠️ video_scripts import fail ({_exc}), purono message use hocche")
    message = MESSAGES[day_index % len(MESSAGES)]
    scene_lines = {"intro": message, "dance": "Nacho Nacho!",
                   "closeup": "Dogesh Bhai!", "finale": message}
date_label = today.strftime("%d %b %Y")
print(f"🎬 Theme: {theme_name} | Script: {message} | {date_label}")

FPS = 24
TOTAL_FRAMES = int(os.environ.get("DOGESH_FRAMES", "480"))  # 20 second @24fps
RES_PCT = int(os.environ.get("DOGESH_RES_PCT", "100"))
STILL_FRAME = os.environ.get("DOGESH_STILL", "")

# ---------- 1. Scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- 2. Materials ----------
def make_mat(name, color, roughness=0.85, emission=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    if emission > 0:
        # Blender 4.x: "Emission Color" / "Emission Strength"; purono: "Emission"
        for key in ("Emission Color", "Emission"):
            if key in bsdf.inputs:
                bsdf.inputs[key].default_value = color
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = emission
    return mat

mat_fur = make_mat("Fur", col_fur)
mat_cream = make_mat("Cream", (0.98, 0.90, 0.75, 1))
mat_eye_w = make_mat("EyeWhite", (1, 1, 1, 1), roughness=0.35)
mat_dark = make_mat("Dark", (0.05, 0.05, 0.07, 1), roughness=0.4)
mat_accent = make_mat("Accent", col_accent, roughness=0.5, emission=0.55)
mat_collar = make_mat("Collar", (0.85, 0.10, 0.12, 1), roughness=0.5)
mat_stage = make_mat("Stage", col_stage)
mat_gold = make_mat("Gold", (1.0, 0.78, 0.25, 1), roughness=0.35, emission=0.25)

def finish(obj, mat, smooth=True, bevel=0.0):
    if mat:
        obj.data.materials.append(mat)
    if smooth and obj.type == 'MESH':
        for poly in obj.data.polygons:
            poly.use_smooth = True
    if bevel > 0 and obj.type == 'MESH':
        mod = obj.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 1
    return obj

def sphere(name, radius, loc, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc,
                                         segments=18, ring_count=10)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    return finish(obj, mat)

def cube(name, size, loc, mat, scale=(1, 1, 1), bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=size, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    return finish(obj, mat, smooth=False, bevel=bevel)

# ---------- 3. Character (Dogesh Bhai) ----------
character = []  # pivot-er niche jabe

# Shorir — golgal (sphere), blocky cube na
body = sphere("Body", 0.62, (0, 0, 0.95), mat_fur, scale=(0.95, 0.80, 1.15))
belly = sphere("Belly", 0.45, (0, -0.32, 0.88), mat_cream, scale=(0.85, 0.55, 1.05))
character += [body, belly]

# Matha + mukh
head = sphere("Head", 0.48, (0, -0.05, 1.95), mat_fur, scale=(1.05, 0.92, 0.95))
muzzle = sphere("Muzzle", 0.26, (0, -0.42, 1.82), mat_cream, scale=(1.15, 0.75, 0.75))
nose = sphere("Nose", 0.10, (0, -0.62, 1.92), mat_dark, scale=(1.25, 0.8, 0.8))
tongue = sphere("Tongue", 0.11, (0, -0.55, 1.66), make_mat("Tongue", (1, 0.45, 0.55, 1)),
                scale=(0.9, 0.5, 1.1))
character += [head, muzzle, nose, tongue]

# Chokh (sada + kalo moni + chamak)
for side, x in (("L", -0.19), ("R", 0.19)):
    eye = sphere(f"Eye{side}", 0.115, (x, -0.42, 2.08), mat_eye_w)
    pupil = sphere(f"Pupil{side}", 0.058, (x, -0.52, 2.10), mat_dark)
    glint = sphere(f"Glint{side}", 0.022, (x + 0.025, -0.565, 2.15),
                   make_mat(f"Glint{side}", (1, 1, 1, 1), emission=1.2))
    character += [eye, pupil, glint]

# Kan — lomba, ektu helano
ears = []
for side, x in (("L", -0.34), ("R", 0.34)):
    ear = sphere(f"Ear{side}", 0.20, (x, 0.02, 2.28), mat_fur, scale=(0.62, 0.45, 1.55))
    ear.rotation_euler[1] = math.radians(-14 if x < 0 else 14)
    inner = sphere(f"EarIn{side}", 0.12, (x * 0.92, -0.10, 2.26),
                   make_mat(f"EarPink{side}", (1, 0.65, 0.70, 1)), scale=(0.55, 0.35, 1.35))
    inner.rotation_euler[1] = ear.rotation_euler[1]
    ears.append(ear)
    character += [ear, inner]

# Lal collar + sonali ghonta (signature)
bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.07,
                                 location=(0, -0.02, 1.50),
                                 major_segments=24, minor_segments=8)
collar = finish(bpy.context.object, mat_collar)
collar.name = "Collar"
bell = sphere("Bell", 0.11, (0, -0.40, 1.42), mat_gold)
character += [collar, bell]

# Haat (arm) — kandh theke ghure wave korbe; origin kandhe rakhte empty pivot
arms = {}
for side, x in (("L", -0.58), ("R", 0.58)):
    bpy.ops.object.empty_add(location=(x, 0, 1.28))
    shoulder = bpy.context.object
    shoulder.name = f"Shoulder{side}"
    arm = sphere(f"Arm{side}", 0.17, (x * 1.28, -0.05, 0.95), mat_fur,
                 scale=(0.75, 0.75, 1.9))
    paw = sphere(f"Paw{side}", 0.16, (x * 1.38, -0.08, 0.66), mat_cream)
    bpy.context.view_layer.update()
    for part in (arm, paw):
        part.parent = shoulder
        part.matrix_parent_inverse = shoulder.matrix_world.inverted()
    arms[side] = shoulder
    character.append(shoulder)

# Paa (feet)
for side, x in (("L", -0.30), ("R", 0.30)):
    foot = sphere(f"Foot{side}", 0.21, (x, -0.28, 0.16), mat_cream,
                  scale=(1.0, 1.45, 0.62))
    character.append(foot)

# Lej (tail) — pichone, wag korbe
bpy.ops.object.empty_add(location=(0, 0.48, 0.85))
tail_pivot = bpy.context.object
tail_pivot.name = "TailPivot"
tail = sphere("Tail", 0.15, (0.18, 0.78, 1.18), mat_fur, scale=(0.7, 0.7, 2.1))
tail.rotation_euler[0] = math.radians(-38)
tail_tip = sphere("TailTip", 0.13, (0.30, 0.98, 1.48), mat_cream)
bpy.context.view_layer.update()
for part in (tail, tail_tip):
    part.parent = tail_pivot
    part.matrix_parent_inverse = tail_pivot.matrix_world.inverted()
character.append(tail_pivot)

# ---------- 4. Stage / scene sajano ----------
# Gol podium stage
bpy.ops.mesh.primitive_cylinder_add(radius=1.55, depth=0.22, location=(0, 0, 0.11),
                                    vertices=32)
stage = finish(bpy.context.object, mat_stage)
stage.name = "Stage"
bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.045,
                                 location=(0, 0, 0.22),
                                 major_segments=40, minor_segments=8)
stage_ring = finish(bpy.context.object, mat_accent)
stage_ring.name = "StageRing"

# Mati (boro plane, theme colour-er halka version)
ground_col = tuple(min(1.0, c * 1.25 + 0.08) for c in col_stage[:3]) + (1,)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
ground = finish(bpy.context.object, make_mat("Ground", ground_col), smooth=False)
ground.name = "Ground"

# Picher neon ring (halo) — character-er pichone
bpy.ops.mesh.primitive_torus_add(major_radius=1.45, minor_radius=0.05,
                                 location=(0, 0.85, 1.75),
                                 major_segments=40, minor_segments=8)
halo = finish(bpy.context.object, mat_accent)
halo.name = "Halo"
halo.rotation_euler[0] = math.radians(90)

# Confetti balls — charpase vashe, aste aste otha-nama kore
confetti = []
confetti_cols = [col_accent, (1, 0.85, 0.3, 1), (0.4, 0.9, 1, 1),
                 (1, 0.5, 0.75, 1), (0.6, 1, 0.6, 1)]
for i in range(18):
    ang = i * 2.39996  # golden angle — soman vabe choriye thakbe
    rad = 1.9 + (i % 5) * 0.42
    x, y = math.cos(ang) * rad, math.sin(ang) * rad * 0.55 + 0.6
    z = 0.5 + (i % 7) * 0.48
    ball = sphere(f"Confetti{i}", 0.055 + (i % 3) * 0.03, (x, y, z),
                  make_mat(f"Conf{i}", confetti_cols[i % len(confetti_cols)],
                           roughness=0.4, emission=0.35))
    confetti.append((ball, z, i))

# World background (theme colour)
world = bpy.data.worlds.new("World")
world.use_nodes = True
bg_node = world.node_tree.nodes["Background"]
bg_node.inputs[0].default_value = col_bg
bg_node.inputs[1].default_value = 0.75
scene.world = world

# ---------- 5. 3D Text (title + daily message + date) ----------
def make_text(name, body_text, size, loc, mat):
    bpy.ops.object.text_add(location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body_text
    obj.data.size = size
    obj.data.align_x = 'CENTER'
    obj.data.align_y = 'CENTER'
    obj.data.extrude = 0.02
    obj.data.bevel_depth = 0.004
    obj.rotation_euler[0] = math.radians(90)  # camera-r dike mukh
    obj.data.materials.append(mat)
    return obj

title = make_text("Title", "DOGESH BHAI", 0.44, (0, 0.55, 3.62),
                  make_mat("TitleMat", (1, 1, 1, 1), roughness=0.4, emission=0.35))
# Scene on-screen line: prottek scene-e alada text, hide_render keyframe
# diye somoy moto dekhay/lukay. Lomba line-e font choto jate frame-e dhore.
def _line_size(text):
    return 0.22 if len(text) <= 20 else (0.18 if len(text) <= 26 else 0.15)

scene_texts = {}
for _scene in ("intro", "dance", "closeup", "finale"):
    _line = scene_lines.get(_scene, message)
    scene_texts[_scene] = make_text(f"Line_{_scene}", _line,
                                    _line_size(_line), (0, 0.45, 3.14),
                                    mat_accent)
subtitle = scene_texts["intro"]
date_text = make_text("DateText", date_label, 0.15, (0, -1.18, 0.34),
                      make_mat("DateMat", (1, 1, 1, 1), roughness=0.5, emission=0.2))

# ---------- 6. Alo (lighting) ----------
bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
sun = bpy.context.object
sun.data.energy = 3.2
sun.rotation_euler = (math.radians(48), 0, math.radians(35))

bpy.ops.object.light_add(type='AREA', location=(-4, -4, 6))
fill = bpy.context.object
fill.data.energy = 90
fill.data.size = 5

bpy.ops.object.light_add(type='POINT', location=(0, 3.2, 3.4))
rim = bpy.context.object
rim.data.energy = 60
rim.data.color = col_accent[:3]

# ---------- 7. Camera (orbit + dolly, character-er dike takano) ----------
bpy.ops.object.empty_add(location=(0, 0, 1.55))
cam_target = bpy.context.object
cam_target.name = "CamTarget"

bpy.ops.object.camera_add(location=(-2.2, -6.4, 2.6))
camera = bpy.context.object
camera.data.lens = 38
track = camera.constraints.new('TRACK_TO')
track.target = cam_target
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'
scene.camera = camera

# ---------- 8. Animation ----------
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.render.fps = FPS

# Character pivot — dance (hop + sway + ghora)
bpy.ops.object.empty_add(location=(0, 0, 0.22))
pivot = bpy.context.object
pivot.name = "DancePivot"
bpy.context.view_layer.update()
for obj in character:
    obj.parent = pivot
    obj.matrix_parent_inverse = pivot.matrix_world.inverted()

def key(obj, path, frame):
    obj.keyframe_insert(data_path=path, frame=frame)

beat = FPS // 2  # proti ordho-second-e ek beat (12 frame)
for f in range(1, TOTAL_FRAMES + 1, beat):
    phase = (f - 1) // beat
    up = phase % 2 == 0
    # Hop: ek beat-e upore, porer beat-e niche
    pivot.location.z = 0.22 + (0.16 if up else 0.0)
    # Sway: dan-bam hele nach
    pivot.rotation_euler[1] = math.radians(7 if up else -7)
    # Aste aste ghure abar fire asha (full 360 na — mukh beshirbhag somoy camera-te)
    spin = 360 * max(0.0, min(1.0, ((f - 1) / TOTAL_FRAMES - 0.62) / 0.20)) if TOTAL_FRAMES > 200 else 0
    pivot.rotation_euler[2] = math.radians(16 * math.sin(2 * math.pi * (f - 1) / TOTAL_FRAMES) + spin)
    # Squash & stretch halka
    s = 1.04 if up else 0.97
    pivot.scale = (1.18, 1.18, 1.18 * s)  # character frame-e boro
    key(pivot, "location", f)
    key(pivot, "rotation_euler", f)
    key(pivot, "scale", f)
# Sesh frame-e loop bondho (prothom pose-e fire)
pivot.location.z = 0.22 + 0.16
pivot.rotation_euler[1] = math.radians(7)
pivot.rotation_euler[2] = 0
pivot.scale = (1.18, 1.18, 1.18 * 1.04)
key(pivot, "location", TOTAL_FRAMES)
key(pivot, "rotation_euler", TOTAL_FRAMES)
key(pivot, "scale", TOTAL_FRAMES)

# Haat wave: dan haat upore tule nara, ba haat beat-e otha-nama
for f in range(1, TOTAL_FRAMES + 1, beat):
    phase = (f - 1) // beat
    arms["R"].rotation_euler[1] = math.radians(-150 + (22 if phase % 2 else -22))
    arms["L"].rotation_euler[1] = math.radians(38 if phase % 2 else 8)
    key(arms["R"], "rotation_euler", f)
    key(arms["L"], "rotation_euler", f)

# Lej wag: druto dan-bam
for f in range(1, TOTAL_FRAMES + 1, 6):
    tail_pivot.rotation_euler[2] = math.radians(26 if ((f - 1) // 6) % 2 else -26)
    key(tail_pivot, "rotation_euler", f)

# Kan flop: hop-er sathe
for ear in ears:
    base = ear.rotation_euler[1]
    for f in range(1, TOTAL_FRAMES + 1, beat):
        phase = (f - 1) // beat
        ear.rotation_euler[1] = base + math.radians(9 if phase % 2 else -4)
        key(ear, "rotation_euler", f)

# Halo ring aste ghore, confetti vashe
for f in (1, TOTAL_FRAMES):
    halo.rotation_euler[1] = math.radians(0 if f == 1 else 360)
    key(halo, "rotation_euler", f)
for ball, z0, i in confetti:
    for f in range(1, TOTAL_FRAMES + 1, FPS):
        ball.location.z = z0 + 0.14 * math.sin(2 * math.pi * (f - 1) / (FPS * 2) + i)
        key(ball, "location", f)

# Title halka vashe (float)
for f in range(1, TOTAL_FRAMES + 1, FPS):
    title.location.z = 3.62 + 0.05 * math.sin(2 * math.pi * (f - 1) / (FPS * 2))
    subtitle.location.z = 3.14 + 0.04 * math.sin(2 * math.pi * (f - 1) / (FPS * 2) + 0.6)
    key(title, "location", f)
    key(subtitle, "location", f)

# Camera scene onujayi: intro zoom-in (0-3s) -> dance orbit (3-11s) ->
# closeup (11-16s, character boro) -> finale pull-back (16-20s, loop)
def frac(fr):
    return max(1, min(TOTAL_FRAMES, round(fr * TOTAL_FRAMES)))
cam_keys = [
    (frac(0.00), (-1.6, -7.6, 3.1)),   # intro dur theke
    (frac(0.15), (0.0, -5.4, 2.35)),   # zoom-in, title+character boro
    (frac(0.35), (-2.1, -5.6, 2.5)),   # dance orbit ba
    (frac(0.55), (2.1, -5.6, 2.5)),    # dance orbit dan
    (frac(0.68), (0.7, -3.9, 2.15)),   # closeup — mukh boro
    (frac(0.82), (-0.7, -4.1, 2.2)),   # closeup onno dik
    (frac(0.93), (0.0, -5.9, 2.6)),    # finale pull-back
    (TOTAL_FRAMES, (-1.6, -7.6, 3.1)), # loop: surur jaygay fire
]
for f, loc in cam_keys:
    camera.location = loc
    key(camera, "location", f)
# Title intro-te boro hoye ashe, finale-te abar pop kore
for f, sc in ((1, 0.55), (frac(0.10), 1.12), (frac(0.18), 1.0),
              (frac(0.85), 1.0), (frac(0.93), 1.15), (TOTAL_FRAMES, 0.55)):
    title.scale = (sc, sc, sc)
    subtitle.scale = (sc, sc, sc)
    key(title, "scale", f)
    key(subtitle, "scale", f)
# Scene line visibility: intro 0-15%, dance 15-55%, closeup 55-82%,
# finale 82-100%. hide_render keyframe + constant interpolation jate
# majhkhane fade na hoy.
_scene_windows = {"intro": (1, frac(0.15)), "dance": (frac(0.15), frac(0.55)),
                  "closeup": (frac(0.55), frac(0.82)),
                  "finale": (frac(0.82), TOTAL_FRAMES)}
for _scene, _obj in scene_texts.items():
    _start, _end = _scene_windows[_scene]
    for _f, _hidden in ((1, _start > 1), (_start, False),
                        (_end, _end < TOTAL_FRAMES)):
        _obj.hide_render = _hidden
        _obj.keyframe_insert(data_path="hide_render", frame=_f)
    try:  # Blender 4.4+ layered action-e fcurves nao thakte pare
        for _fc in _obj.animation_data.action.fcurves:
            if _fc.data_path == "hide_render":
                for _kp in _fc.keyframe_points:
                    _kp.interpolation = 'CONSTANT'
    except (AttributeError, TypeError):
        pass
    # Sob scene line subtitle-er motoi vashe + pop kore
    for _f in range(1, TOTAL_FRAMES + 1, FPS):
        _obj.location.z = 3.14 + 0.04 * math.sin(
            2 * math.pi * (_f - 1) / (FPS * 2) + 0.6)
        key(_obj, "location", _f)
# Finale confetti burst: sesh 4 second-e confetti upore uthe choriye pore
for ball, z0, i in confetti:
    ball.location.z = z0 + 1.1
    key(ball, "location", frac(0.88))
    ball.location.z = z0 + 0.25
    key(ball, "location", frac(0.97))

# ---------- 9. Render settings ----------
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'  # Blender 4.2+
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE'       # Blender <= 4.1
eevee = scene.eevee
# Speed: samples 64->8 (sobcheye boro labh), bloom/GTAO/soft-shadow off
for attr, val in (("taa_render_samples", 8), ("use_bloom", False),
                  ("use_gtao", False), ("use_soft_shadows", False),
                  ("shadow_cube_size", '512'), ("use_shadow", True)):
    if hasattr(eevee, attr):
        try:
            setattr(eevee, attr, val)
        except (TypeError, AttributeError):
            pass
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = RES_PCT
scene.render.film_transparent = False
# Colour management: AgX-e rong fade hoye jay, reel-er jonno Standard ujjol
try:
    scene.view_settings.view_transform = 'Standard'
except TypeError:
    pass

def set_media_type(kind):
    """Blender 5+: image_settings.media_type age set na korle
    file_format-e sudhu image format thake, 'FFMPEG' enum pawa jay na.
    Purono Blender-e media_type nei — tokhon chupchap skip."""
    settings = scene.render.image_settings
    if hasattr(settings, "media_type"):
        try:
            settings.media_type = kind  # 'IMAGE' ba 'VIDEO'
        except TypeError:
            pass

if STILL_FRAME:
    set_media_type('IMAGE')
    scene.render.image_settings.file_format = 'PNG'
    still_path = os.environ.get("DOGESH_OUTPUT",
                                os.path.join(os.getcwd(), "dogesh_preview.png"))
    scene.render.filepath = still_path
    scene.frame_set(int(STILL_FRAME))
    try:
        bpy.ops.render.render(write_still=True)
    except Exception as exc:
        print(f"❌ Preview render fail: {exc}", file=sys.stderr)
        sys.exit(1)
    if not os.path.isfile(still_path):
        print(f"❌ Preview pawa jayni: {still_path}", file=sys.stderr)
        sys.exit(1)
    print(f"✅ Preview: {still_path} ({os.path.getsize(still_path)} bytes)")
    sys.exit(0)

set_media_type('VIDEO')  # Blender 5: eta chara 'FFMPEG' enum nei
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'
scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
output_path = os.environ.get("DOGESH_OUTPUT",
                             os.path.join(os.getcwd(), "dogesh_reel.mp4"))
scene.render.filepath = output_path

try:
    bpy.ops.render.render(animation=True)
except Exception as exc:
    # Blender script exception-eo exit 0 dey — tai nije exit 1 kori,
    # na hole workflow bhul kore success bhebe egiye jay.
    print(f"❌ Render fail: {exc}", file=sys.stderr)
    sys.exit(1)
if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
    print(f"❌ Render output pawa jayni: {output_path}", file=sys.stderr)
    sys.exit(1)
print(f"✅ Render sesh: {output_path} ({os.path.getsize(output_path)} bytes) "
      f"| theme={theme_name} frames={TOTAL_FRAMES}")
