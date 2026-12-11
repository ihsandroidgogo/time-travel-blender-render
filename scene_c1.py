# PRODUKSI PENUH — Scene C1 (global 91-216, 3.0-7.2 dtk, 126f): S1b+S2.
# Makro jam dinding berputar mundur + jendela kota retak; Kamu menatap ke atas.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "c1"
N = 126
FRAMES = os.path.join(BASE, "frames_c1")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
# lab tanpa poster/papan/lukisan: jam + jendela jadi hero, tanpa tumpang tindih
refs = F.lab_room(scene, no_fs, machine=True, window=True, clock_hands=True,
                  poster=False, sign=False, painting=False,
                  window_x=1.25, clock_pos=(-0.95, 2.85), clock_size=0.95)
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.50, 0.55, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (0.05, -5.0, 2.26), (math.radians(87), 0, 0), lens=30)
sun = C.lighting(scene, sun_energy=2.8, world_strength=0.7)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# kamera: dorong pelan ke arah dinding
cam.keyframe_insert("location", frame=1)
cam.location = (0.05, -4.5, 2.26)
cam.keyframe_insert("location", frame=N)
# jarum jam berputar MUNDUR (pivot Y) + jarum jam ikut pelan
refs["hand_piv"].rotation_euler = (0, math.radians(40), 0)
refs["hand_piv"].keyframe_insert("rotation_euler", frame=1)
refs["hand_piv"].rotation_euler = (0, math.radians(40 - 150), 0)
refs["hand_piv"].keyframe_insert("rotation_euler", frame=N)
refs["hour"].rotation_euler = (0, 0, 0)
refs["hour"].keyframe_insert("rotation_euler", frame=1)
refs["hour"].rotation_euler = (0, math.radians(-25), 0)
refs["hour"].keyframe_insert("rotation_euler", frame=N)
# cincin mesin berputar pelan
refs["ring"].rotation_euler = (0, 0, 0)
refs["ring"].keyframe_insert("rotation_euler", frame=1)
refs["ring"].rotation_euler = (0, math.radians(45), 0)
refs["ring"].keyframe_insert("rotation_euler", frame=N)
# Kamu menengadah ke jam, napas pelan
kamu["head"].rotation_euler = (math.radians(-14), math.radians(-12), math.radians(-3))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (math.radians(-20), math.radians(-10), math.radians(-2))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
kamu["root"].location = (-0.50, 0.55, 0.0)
kamu["root"].keyframe_insert("location", frame=1)
kamu["root"].location = (-0.50, 0.55, 0.025)
kamu["root"].keyframe_insert("location", frame=N // 2)
kamu["root"].location = (-0.50, 0.55, 0.0)
kamu["root"].keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
