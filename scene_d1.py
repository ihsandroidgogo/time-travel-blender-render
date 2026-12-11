# PRODUKSI PENUH — Scene D1 (global 313-435, 10.4-14.5 dtk, 123f): S4.
# Mesin waktu + halaman kalender "10 TAHUN LALU" beterbangan mundur.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "d1"
N = 123
FRAMES = os.path.join(BASE, "frames_d1")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
refs = F.lab_room(scene, no_fs, machine=True)
M_PAGE = C.image_mat("halaman_kalender", os.path.join(C.TEX, "page_10tahun.png"))


def page_plane(scene, name, loc, w, h, material, rz0, no_fs):
    """Bidang halaman TANPA transform_apply: location/rotation tetap menjadi
    transform objek, sehingga keyframe location/rotation bersifat ABSOLUT dan
    berputar di tempat. tex_plane memanggang transform ke verteks (loc jadi
    (0,0,0)) sehingga keyframe absolut malah menjadi delta ganda dan halaman
    terlempar ke belakang dinding (tak terlihat) — bug yang diperbaiki di sini."""
    bpy.ops.mesh.primitive_plane_add(
        location=loc, rotation=(math.radians(90), 0, math.radians(rz0)), size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    if material:
        o.data.materials.append(material)
    if no_fs is not None:
        no_fs.objects.link(o)
    return o


kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.50, 0.35, 0), "Kamu")
# 6 halaman beterbangan: jatuh + berputar + melayang
pages = []
for i, (px, pz, rz0) in enumerate(((0.9, 2.6, 15), (0.2, 2.9, -30), (1.3, 2.2, 40),
                                   (-0.1, 2.4, -60), (1.0, 3.1, 70), (0.5, 2.0, -15))):
    pg = page_plane(scene, f"Halaman{i}", (px, 0.9, pz), 0.42, 0.52, M_PAGE, rz0, no_fs)
    pages.append((pg, px, pz, rz0))
cam, cam_data = C.make_camera(scene, (0.20, -5.5, 1.62), (math.radians(87), 0, math.radians(1)), lens=40)
sun = C.lighting(scene, sun_energy=2.8, world_strength=0.7)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

cam.keyframe_insert("location", frame=1)
cam.location = (-0.10, -4.5, 1.60)
cam.keyframe_insert("location", frame=N)
refs["ring"].rotation_euler = (0, 0, 0)
refs["ring"].keyframe_insert("rotation_euler", frame=1)
refs["ring"].rotation_euler = (0, math.radians(120), 0)
refs["ring"].keyframe_insert("rotation_euler", frame=N)
refs["lever"].rotation_euler = (math.radians(-25), 0, 0)
refs["lever"].keyframe_insert("rotation_euler", frame=1)
refs["lever"].rotation_euler = (math.radians(12), 0, 0)
refs["lever"].keyframe_insert("rotation_euler", frame=60)
refs["lever"].keyframe_insert("rotation_euler", frame=N)
refs["bar"].scale = (0.15, 1, 1)
refs["bar"].keyframe_insert("scale", frame=1)
refs["bar"].scale = (0.95, 1, 1)
refs["bar"].keyframe_insert("scale", frame=N)
for pg, px, pz, rz0 in pages:
    pg.keyframe_insert("location", frame=1)
    pg.keyframe_insert("rotation_euler", frame=1)
    pg.location = (px - 0.25, 0.55, pz - 1.1)
    pg.rotation_euler = (math.radians(90 + 25), 0, math.radians(rz0 + 140))
    pg.keyframe_insert("location", frame=N // 2)
    pg.keyframe_insert("rotation_euler", frame=N // 2)
    pg.location = (px - 0.45, 0.30, max(0.35, pz - 1.9))
    pg.rotation_euler = (math.radians(90 - 10), 0, math.radians(rz0 + 260))
    pg.keyframe_insert("location", frame=N)
    pg.keyframe_insert("rotation_euler", frame=N)
# Kamu menjangkau mesin, menahan napas
kamu["arm_r"].rotation_euler = (0, math.radians(-50), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_r"].rotation_euler = (0, math.radians(-68), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N // 2)
kamu["arm_r"].rotation_euler = (0, math.radians(-55), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, math.radians(-10), math.radians(-3))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (0, math.radians(-14), math.radians(-2))
kamu["head"].keyframe_insert("rotation_euler", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
