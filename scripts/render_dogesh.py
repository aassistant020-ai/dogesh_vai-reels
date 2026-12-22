# scripts/render_dogesh.py
import bpy
import math
import os
import sys

# ---------- 1. দৃশ্য রিসেট ----------
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- 2. ম্যাটেরিয়াল ----------
def make_mat(name, color):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat

mat_fur = make_mat("Fur", (0.55, 0.35, 0.15, 1.0))      # বাদামি
mat_eye = make_mat("Eye", (1.0, 1.0, 1.0, 1.0))          # সাদা
mat_nose = make_mat("Nose", (0.05, 0.05, 0.05, 1.0))     # কালো
mat_collar = make_mat("Collar", (0.8, 0.1, 0.1, 1.0))    # লাল

# ---------- 3. চরিত্র তৈরি (ব্লকি স্টাইল) ----------
# শরীর
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.8))
body = bpy.context.object
body.scale = (0.9, 0.6, 1.1)
body.data.materials.append(mat_fur)

# মাথা
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(0, -0.1, 1.8))
head = bpy.context.object
head.scale = (1.0, 0.9, 0.9)
head.data.materials.append(mat_fur)

# কান
for x in (-0.25, 0.25):
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, depth=0.4, location=(x, -0.1, 2.25))
    ear = bpy.context.object
    ear.rotation_euler[0] = math.radians(20)
    ear.data.materials.append(mat_fur)

# চোখ
for x in (-0.15, 0.15):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(x, -0.5, 1.9))
    eye = bpy.context.object
    eye.data.materials.append(mat_eye)

# নাক
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0, -0.55, 1.75))
nose = bpy.context.object
nose.data.materials.append(mat_nose)

# কলার (সিগনেচার লাল কলার)
bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.06, location=(0, -0.1, 1.35))
collar = bpy.context.object
collar.data.materials.append(mat_collar)

# মাটি + ব্যাকগ্রাউন্ড (কালো ফ্রেম এড়াতে)
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
ground = bpy.context.object
ground.data.materials.append(make_mat("Ground", (0.85, 0.8, 0.7, 1.0)))
world = bpy.data.worlds.new("World")
scene_world = world
scene_world.use_nodes = True
scene_world.node_tree.nodes["Background"].inputs[0].default_value = (0.7, 0.85, 1.0, 1.0)
scene_world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
bpy.context.scene.world = world

# ---------- 4. আলো ----------
bpy.ops.object.light_add(type='SUN', location=(5, -5, 10))
key = bpy.context.object
key.data.energy = 3.0
key.rotation_euler = (math.radians(45), 0, math.radians(45))

bpy.ops.object.light_add(type='AREA', location=(-4, -3, 6))
fill = bpy.context.object
fill.data.energy = 60
fill.data.size = 4

# ---------- 5. ক্যামেরা (9:16 ফ্রেমিং) ----------
bpy.ops.object.camera_add(location=(3.5, -6, 2.2))
camera = bpy.context.object
camera.rotation_euler = (math.radians(75), 0, math.radians(28))
bpy.context.scene.camera = camera

# ---------- 6. অ্যানিমেশন: চরিত্রকে ৩৬০° ঘোরানো ----------
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 72        # ৩ সেকেন্ড @ 24fps
scene.render.fps = 24

bpy.ops.object.empty_add(location=(0, 0, 1))
pivot = bpy.context.object

bpy.context.view_layer.update()
for obj in list(bpy.data.objects):
    if obj.type == 'MESH' and obj is not ground:
        obj.parent = pivot
        obj.matrix_parent_inverse = pivot.matrix_world.inverted()

# Z অক্ষে ঘূর্ণন (Y অক্ষে ঘোরালে চরিত্র উল্টে যেত)
pivot.rotation_euler[2] = 0
pivot.keyframe_insert(data_path="rotation_euler", frame=1)
pivot.rotation_euler[2] = math.radians(360)
pivot.keyframe_insert(data_path="rotation_euler", frame=72)

# ---------- 7. রেন্ডার সেটিংস (CPU-বান্ধব) ----------
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'  # Blender 4.2+
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE'       # Blender <= 4.1
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
output_path = os.path.join(os.getcwd(), "dogesh_reel.mp4")
scene.render.filepath = output_path

# ---------- 8. রেন্ডার ----------
bpy.ops.render.render(animation=True)
if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
    print(f"❌ Render output pawa jayni: {output_path}", file=sys.stderr)
    sys.exit(1)
print(f"✅ রেন্ডার সম্পন্ন: {output_path} ({os.path.getsize(output_path)} bytes)")
