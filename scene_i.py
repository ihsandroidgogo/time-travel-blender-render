# PRODUKSI PENUH — Scene I (global 1858-1992, 61.9-66.4 dtk, 135f): S18 CTA.
# Mesin waktu + Kamu menatap kamera (senyum tipis), tarik menjauh, tahan akhir.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "i"
N = 135
FRAMES = os.path.join(BASE, "frames_i")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
refs = F.lab_room(scene, no_fs, machine=True)
kamu = F.build_char(scene, no_fs, F.head_mats("head2_normal.png", "torso2_hoodie.png"),
                    (-0.15, 0.50, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (0.10, -4.2, 1.60), (math.radians(87), 0, 0), lens=40)
sun = C.lighting(scene, sun_energy=2.8, world_strength=0.7)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# kamera: tarik menjauh lalu TAHAN (f105-N diam)
cam.keyframe_insert("location", frame=1)
cam.location = (0.20, -5.4, 1.65)
cam.keyframe_insert("location", frame=105)
cam.keyframe_insert("location", frame=N)
# cincin berputar pelan
refs["ring"].rotation_euler = (0, 0, 0)
refs["ring"].keyframe_insert("rotation_euler", frame=1)
refs["ring"].rotation_euler = (0, math.radians(60), 0)
refs["ring"].keyframe_insert("rotation_euler", frame=N)
# Kamu: lambaian kecil menyapa penonton, lalu tangan turun
kamu["arm_r"].rotation_euler = (0, math.radians(-30), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_r"].rotation_euler = (0, math.radians(-95), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=40)
kamu["arm_r"].rotation_euler = (0, math.radians(-75), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=70)
kamu["arm_r"].rotation_euler = (0, math.radians(-30), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=105)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, 0, 0)
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (0, math.radians(-4), math.radians(2))
kamu["head"].keyframe_insert("rotation_euler", frame=60)
kamu["head"].rotation_euler = (0, 0, 0)
kamu["head"].keyframe_insert("rotation_euler", frame=N)
kamu["root"].location = (-0.15, 0.50, 0.0)
kamu["root"].keyframe_insert("location", frame=1)
kamu["root"].location = (-0.15, 0.50, 0.02)
kamu["root"].keyframe_insert("location", frame=60)
kamu["root"].location = (-0.15, 0.50, 0.0)
kamu["root"].keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
