# PRODUKSI PENUH — Scene G2 (global 1615-1641, 53.8-54.7 dtk, 27f): jeda sunyi.
# Kamu menatap cermin, refleksi masih utuh — napas sebelum wajah memudar.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "g2"
N = 27
FRAMES = os.path.join(BASE, "frames_g2")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
refs = F.mirror_room(scene, no_fs, reflection=True, fade_to=1.0, sparkles=True)
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (0.55, 0.45, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (0.10, -4.6, 1.55), (math.radians(87), 0, math.radians(-1)), lens=40)
sun = C.lighting(scene, sun_energy=2.4, world_strength=0.65)
pt_data = bpy.data.lights.new("LampuMeja", 'POINT')
pt_data.energy = 25
pt_data.color = (1.0, 0.85, 0.60)
pt_data.shadow_soft_size = 0.3
pt = bpy.data.objects.new("LampuMeja", pt_data)
scene.collection.objects.link(pt)
pt.location = (-0.88, 1.85, 1.15)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# refleksi UTUH (tanpa fade) selama jeda
for v in refs["refl_vals"]:
    sock = v.outputs[0]
    sock.default_value = 1.0
    sock.keyframe_insert(data_path="default_value", frame=1)
    sock.keyframe_insert(data_path="default_value", frame=N)
F.animate_sparkles(refs["sparkles"], N)
cam.keyframe_insert("location", frame=1)
cam.location = (0.12, -4.2, 1.52)
cam.keyframe_insert("location", frame=N)
kamu["head"].rotation_euler = (0, math.radians(10), math.radians(3))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (0, math.radians(14), math.radians(5))
kamu["head"].keyframe_insert("rotation_euler", frame=N)
kamu["arm_l"].rotation_euler = (0, math.radians(-75), 0)
kamu["arm_l"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_l"].rotation_euler = (0, math.radians(-68), 0)
kamu["arm_l"].keyframe_insert("rotation_euler", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
