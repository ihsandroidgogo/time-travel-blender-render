# PRODUKSI PENUH — Scene G (global 1384-1614, 46.1-53.8 dtk, 231f): S13+S14+S15.
# Panik: Kamu menekan tombol berulang kali; layar menyala; lalu layar MERAH
# "JANGAN UBAH MASA LALU." muncul (f180), lampu berkedip.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "g"
N = 231
MSG = 180
FRAMES = os.path.join(BASE, "frames_g")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
lab = F.lab_room(scene, no_fs, machine=True)
# layar merah di depan layar hijau (skala 0 sampai f180, lalu penuh)
M_RED = C.image_mat("layar_merah", os.path.join(C.TEX, "screen_red.png"))
red = C.tex_plane(scene, "LayarMerah", (0.55, 0.555, 1.40), 0.68, 0.28, M_RED, no_fs=no_fs)
red.rotation_euler = (math.radians(90 - 28), 0, 0)
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.50, 0.35, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (0.20, -5.5, 1.62), (math.radians(87), 0, math.radians(1)), lens=40)
sun = C.lighting(scene, sun_energy=2.8, world_strength=0.7)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# --- layar merah muncul tiba-tiba ---
red.scale = (0.01, 0.01, 1)
red.keyframe_insert("scale", frame=1)
red.keyframe_insert("scale", frame=MSG - 1)
red.scale = (1, 1, 1)
red.keyframe_insert("scale", frame=MSG)
red.keyframe_insert("scale", frame=N)
# --- kamera: medium, lalu dorong ke konsol saat pesan muncul ---
cam.keyframe_insert("location", frame=1)
cam.location = (0.10, -4.5, 1.60)
cam.keyframe_insert("location", frame=MSG - 1)
cam.location = (0.55, -2.7, 1.52)
cam.keyframe_insert("location", frame=N)
# --- cincin berputar cepat + tuas bergetar ---
lab["ring"].rotation_euler = (0, 0, 0)
lab["ring"].keyframe_insert("rotation_euler", frame=1)
lab["ring"].rotation_euler = (0, math.radians(200), 0)
lab["ring"].keyframe_insert("rotation_euler", frame=N)
for f, ang in ((1, -25), (40, 12), (80, -25), (120, 12), (160, -25), (N, 12)):
    lab["lever"].rotation_euler = (math.radians(ang), 0, 0)
    lab["lever"].keyframe_insert("rotation_euler", frame=f)
# --- lampu berkedip sebelum pesan ---
for f, e in ((1, 2.8), (140, 2.8), (155, 1.6), (168, 2.8), (178, 1.4), (MSG, 2.8), (N, 2.8)):
    sun.data.energy = e
    sun.data.keyframe_insert("energy", frame=f)
# --- Kamu panik: tangan kanan memukul tombol berulang, kepala menggeleng ---
for i, f in enumerate(range(1, N + 1, 12)):
    a = -38 if i % 2 == 0 else -72
    kamu["arm_r"].rotation_euler = (0, math.radians(a), 0)
    kamu["arm_r"].keyframe_insert("rotation_euler", frame=f)
    kamu["head"].rotation_euler = (0, math.radians(-10), math.radians(-5 if i % 2 == 0 else 5))
    kamu["head"].keyframe_insert("rotation_euler", frame=f)
kamu["arm_r"].rotation_euler = (0, math.radians(-55), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, math.radians(-8), math.radians(0))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
kamu["root"].location = (-0.50, 0.35, 0.0)
kamu["root"].keyframe_insert("location", frame=1)
kamu["root"].location = (-0.50, 0.35, 0.04)
kamu["root"].keyframe_insert("location", frame=60)
kamu["root"].location = (-0.50, 0.35, 0.0)
kamu["root"].keyframe_insert("location", frame=120)
kamu["root"].location = (-0.50, 0.35, 0.04)
kamu["root"].keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
