# PRODUKSI PENUH — Scene F1 (global 991-1134, 33.0-37.8 dtk, 144f): S10.
# Kilas balik taman: sahabat berjalan menjauh, Kamu menggapai.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "f1"
N = 144
FRAMES = os.path.join(BASE, "frames_f1")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
F.park_set(scene, no_fs)
friend = F.build_char(scene, no_fs,
                      F.head_mats("head2_friend.png", "torso2_green.png", prefix="shb"),
                      (0.3, 1.2, 0), "Sahabat")
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.7, 0.7, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (0.10, -4.6, 1.60), (math.radians(87), 0, 0), lens=40)
sun = C.lighting(scene, sun_energy=3.0, world_strength=0.8)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# sahabat menjauh ke arah pepohonan (y naik), langkah pelan
friend["root"].location = (0.3, 1.2, 0)
friend["root"].keyframe_insert("location", frame=1)
friend["root"].location = (0.55, 4.6, 0)
friend["root"].keyframe_insert("location", frame=N)
friend["root"].rotation_euler = (0, 0, math.radians(180))
friend["root"].keyframe_insert("rotation_euler", frame=1)
friend["root"].keyframe_insert("rotation_euler", frame=N)
for i, f in enumerate(range(1, N + 1, 18)):
    s = 1 if i % 2 == 0 else -1
    friend["leg_l"].rotation_euler = (0, math.radians(s * 10), 0)
    friend["leg_l"].keyframe_insert("rotation_euler", frame=f)
    friend["leg_r"].rotation_euler = (0, math.radians(-s * 10), 0)
    friend["leg_r"].keyframe_insert("rotation_euler", frame=f)
# Kamu menggapai ke arah sahabat
kamu["arm_r"].rotation_euler = (0, math.radians(-10), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_r"].rotation_euler = (0, math.radians(-78), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=50)
kamu["arm_r"].rotation_euler = (0, math.radians(-70), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, math.radians(-10), math.radians(-2))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (0, math.radians(-16), math.radians(-3))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
kamu["root"].location = (-0.7, 0.7, 0)
kamu["root"].keyframe_insert("location", frame=1)
kamu["root"].location = (-0.55, 0.85, 0)
kamu["root"].keyframe_insert("location", frame=N)
# kamera: dorong pelan
cam.keyframe_insert("location", frame=1)
cam.location = (0.10, -4.1, 1.58)
cam.keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
