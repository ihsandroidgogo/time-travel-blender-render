# PRODUKSI PENUH — Scene E1 (global 616-789, 20.5-26.3 dtk, 174f): S6+S7.
# Kamu menahan sahabat di tepi jalan, mobil melintas; sahabat selamat — pelukan.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "e1"
N = 174
FRAMES = os.path.join(BASE, "frames_e1")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
F.street_set(scene, no_fs)
friend = F.build_char(scene, no_fs,
                      F.head_mats("head2_friend.png", "torso2_green.png", prefix="shb"),
                      (0.85, 1.9, 0), "Sahabat")
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (0.05, 1.9, 0), "Kamu")
car = F.build_car(scene, no_fs, (-7.5, 0.2, 0), rot_z=0, color=(0.15, 0.16, 0.35))
cam, cam_data = C.make_camera(scene, (0.45, -4.4, 1.60), (math.radians(87), 0, 0), lens=40)
sun = C.lighting(scene, sun_energy=3.0, world_strength=0.8)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# --- mobil melintas cepat f40-70, lalu hilang ---
car.location = (-7.5, 0.2, 0)
car.keyframe_insert("location", frame=1)
car.keyframe_insert("location", frame=39)
car.location = (7.5, 0.2, 0)
car.keyframe_insert("location", frame=70)
car.keyframe_insert("location", frame=N)
# --- sahabat: melangkah ke jalan (f1-35), tertahan, lalu berbalik ke Kamu ---
friend["root"].location = (0.85, 1.9, 0)
friend["root"].keyframe_insert("location", frame=1)
friend["root"].location = (0.85, 1.15, 0)
friend["root"].keyframe_insert("location", frame=35)
friend["root"].location = (0.85, 1.35, 0)
friend["root"].keyframe_insert("location", frame=80)
friend["root"].location = (0.90, 1.55, 0)
friend["root"].keyframe_insert("location", frame=N)
friend["root"].rotation_euler = (0, 0, 0)
friend["root"].keyframe_insert("rotation_euler", frame=1)
friend["root"].rotation_euler = (0, 0, math.radians(-55))
friend["root"].keyframe_insert("rotation_euler", frame=130)
friend["root"].keyframe_insert("rotation_euler", frame=N)
friend["leg_l"].rotation_euler = (0, math.radians(14), 0)
friend["leg_l"].keyframe_insert("rotation_euler", frame=1)
friend["leg_l"].rotation_euler = (0, math.radians(-12), 0)
friend["leg_l"].keyframe_insert("rotation_euler", frame=18)
friend["leg_l"].rotation_euler = (0, 0, 0)
friend["leg_l"].keyframe_insert("rotation_euler", frame=40)
friend["leg_l"].keyframe_insert("rotation_euler", frame=N)
friend["head"].rotation_euler = (0, math.radians(4), 0)
friend["head"].keyframe_insert("rotation_euler", frame=1)
friend["head"].rotation_euler = (0, math.radians(-18), math.radians(4))
friend["head"].keyframe_insert("rotation_euler", frame=130)
friend["head"].keyframe_insert("rotation_euler", frame=N)
# sahabat membalas pelukan: lengan kiri meraih ke arah Kamu (f130)
friend["arm_l"].rotation_euler = (0, math.radians(6), 0)
friend["arm_l"].keyframe_insert("rotation_euler", frame=1)
friend["arm_l"].rotation_euler = (0, math.radians(55), 0)
friend["arm_l"].keyframe_insert("rotation_euler", frame=130)
friend["arm_l"].keyframe_insert("rotation_euler", frame=N)
# --- Kamu: meraih + menahan (f1-40), lalu memeluk (f90-N) ---
kamu["root"].location = (0.05, 1.9, 0)
kamu["root"].keyframe_insert("location", frame=1)
kamu["root"].location = (0.30, 1.75, 0)
kamu["root"].keyframe_insert("location", frame=40)
kamu["root"].location = (0.20, 1.62, 0)
kamu["root"].keyframe_insert("location", frame=130)
kamu["root"].keyframe_insert("location", frame=N)
kamu["arm_r"].rotation_euler = (0, math.radians(-30), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_r"].rotation_euler = (0, math.radians(-88), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=35)
kamu["arm_r"].rotation_euler = (0, math.radians(-70), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=80)
kamu["arm_r"].rotation_euler = (0, math.radians(-60), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["arm_l"].rotation_euler = (0, math.radians(8), 0)
kamu["arm_l"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_l"].rotation_euler = (0, math.radians(55), 0)
kamu["arm_l"].keyframe_insert("rotation_euler", frame=130)
kamu["arm_l"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, math.radians(-14), math.radians(-2))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (0, math.radians(-20), math.radians(3))
kamu["head"].keyframe_insert("rotation_euler", frame=100)
kamu["head"].rotation_euler = (0, math.radians(-12), math.radians(5))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
# kamera: dorong pelan
cam.keyframe_insert("location", frame=1)
cam.location = (0.45, -3.9, 1.58)
cam.keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
