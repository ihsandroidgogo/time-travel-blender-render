# PRODUKSI PENUH — Scene F2 (global 1135-1383, 37.8-46.1 dtk, 249f): S11+S12.
# f1-120: taman — ibu & ayah saling membelakangi (tak pernah bertemu).
# CUT f121: rumah — foto keluarga di dinding memudar + ruangan meredup.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "f2"
N = 249
CUT = 121
FRAMES = os.path.join(BASE, "frames_f2")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
F.park_set(scene, no_fs)
_before = set(bpy.data.objects)
house = F.house_set(scene, no_fs, photo_fade=True, dim=True)
F.shift_new_objects(_before, 12.0)  # rumah di x+12
HX = 12.0
ibu = F.build_char(scene, no_fs,
                   F.head_mats("head2_family.png", "torso2_grey.png", prefix="ibu"),
                   (-0.40, 2.2, 0), "Ibu")
ayah = F.build_char(scene, no_fs,
                    F.head_mats("head2_family.png", "torso2_grey.png", prefix="ayah"),
                    (0.40, 2.2, 0), "Ayah")
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.4 + HX, 1.0, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (0.0, -4.6, 1.60), (math.radians(87), 0, 0), lens=40)
sun = C.lighting(scene, sun_energy=3.0, world_strength=0.8)
# matahari meredup di bagian foto memudar
sun.data.energy = 3.0
sun.data.keyframe_insert("energy", frame=1)
sun.data.keyframe_insert("energy", frame=CUT)
sun.data.energy = 1.0
sun.data.keyframe_insert("energy", frame=N)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# --- kamera: taman (f1-120), CUT ke rumah (f121-N), tarik menjauh ---
cam.location = (0.0, -4.6, 1.60)
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("location", frame=CUT - 1)
cam.location = (0.30 + HX, -4.4, 1.60)
cam.keyframe_insert("location", frame=CUT)
cam.location = (0.30 + HX, -5.2, 1.80)
cam.keyframe_insert("location", frame=N)
# --- ibu & ayah saling membelakangi, kepala menoleh menjauh ---
ibu["root"].rotation_euler = (0, 0, math.radians(-90))
ibu["root"].keyframe_insert("rotation_euler", frame=1)
ibu["root"].keyframe_insert("rotation_euler", frame=CUT - 1)
ayah["root"].rotation_euler = (0, 0, math.radians(90))
ayah["root"].keyframe_insert("rotation_euler", frame=1)
ayah["root"].keyframe_insert("rotation_euler", frame=CUT - 1)
ibu["head"].rotation_euler = (0, math.radians(-14), 0)
ibu["head"].keyframe_insert("rotation_euler", frame=1)
ibu["head"].rotation_euler = (0, math.radians(-24), 0)
ibu["head"].keyframe_insert("rotation_euler", frame=CUT - 1)
ayah["head"].rotation_euler = (0, math.radians(14), 0)
ayah["head"].keyframe_insert("rotation_euler", frame=1)
ayah["head"].rotation_euler = (0, math.radians(24), 0)
ayah["head"].keyframe_insert("rotation_euler", frame=CUT - 1)
# --- foto keluarga memudar (f121-N): keyframe langsung di frame global ---
pv = house["photo_val"].outputs[0]
pv.default_value = 1.0
pv.keyframe_insert(data_path="default_value", frame=CUT)
pv.default_value = 0.5
pv.keyframe_insert(data_path="default_value", frame=CUT + 64)
pv.default_value = 0.12
pv.keyframe_insert(data_path="default_value", frame=N)
# --- Kamu menatap foto, kepala menunduk ---
kamu["head"].rotation_euler = (math.radians(-6), math.radians(8), 0)
kamu["head"].keyframe_insert("rotation_euler", frame=CUT)
kamu["head"].rotation_euler = (math.radians(14), math.radians(6), math.radians(3))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
kamu["root"].location = (-0.4 + HX, 1.0, 0)
kamu["root"].keyframe_insert("location", frame=CUT)
kamu["root"].keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
