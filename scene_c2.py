# PRODUKSI PENUH — Scene C2 (global 217-312, 7.2-10.4 dtk, 96f): S3.
# Close-up Kamu facepalm ("tidak bisa memperbaikinya"), lab meredup, kota gelap.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "c2"
N = 96
FRAMES = os.path.join(BASE, "frames_c2")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
refs = F.lab_room(scene, no_fs, machine=True)
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.35, 0.35, 0), "Kamu")
# facepalm: lengan harus DI DEPAN wajah — geser pivot arm_r ke y -0.12
# (bidang kepala di y -0.015; pivot bawaan di y +0.015 tersembunyi di belakangnya)
_ax, _ay, _az = kamu["arm_r"].location
kamu["arm_r"].location = (_ax, -0.12, _az)
cam, cam_data = C.make_camera(scene, (-0.35, -2.6, 1.95), (math.radians(88), 0, 0), lens=45)
sun = C.lighting(scene, sun_energy=1.1, world_strength=0.35)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# kamera: tarik pelan menjauh dari wajah
cam.keyframe_insert("location", frame=1)
cam.location = (-0.35, -2.9, 1.90)
cam.keyframe_insert("location", frame=N)
# facepalm: tangan kanan naik ke dahi lalu menahan, kepala menunduk
kamu["arm_r"].rotation_euler = (0, math.radians(-20), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_r"].rotation_euler = (0, math.radians(138), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=40)
kamu["arm_r"].rotation_euler = (0, math.radians(132), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=70)
kamu["arm_r"].rotation_euler = (0, math.radians(138), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (math.radians(4), math.radians(-8), math.radians(3))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (math.radians(20), math.radians(-4), math.radians(6))
kamu["head"].keyframe_insert("rotation_euler", frame=45)
kamu["head"].rotation_euler = (math.radians(16), math.radians(-6), math.radians(5))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
# cincin berputar pelan di latar
refs["ring"].rotation_euler = (0, 0, 0)
refs["ring"].keyframe_insert("rotation_euler", frame=1)
refs["ring"].rotation_euler = (0, math.radians(30), 0)
refs["ring"].keyframe_insert("rotation_euler", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
