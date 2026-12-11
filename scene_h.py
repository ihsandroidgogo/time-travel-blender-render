# PRODUKSI PENUH — Scene H (global 1732-1857, 57.7-61.9 dtk, 126f): S16b+S17.
# Close-up: Kamu menatap tangannya yang menghilang; refleksi nyaris lenyap.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "h"
N = 126
FRAMES = os.path.join(BASE, "frames_h")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
refs = F.mirror_room(scene, no_fs, reflection=True, fade_to=0.05, sparkles=True)
# lengan kanan memakai material alpha: tangan yang menghilang
arm_fade_mat, arm_fade_val = C.alpha_image_mat("lengan_memudar", os.path.join(C.TEX, "arm.png"))
kamu_mats = (C.image_mat("kar_kepala", os.path.join(C.TEX, "head2_worried.png")),
             C.image_mat("kar_badan", os.path.join(C.TEX, "torso2_hoodie.png")),
             arm_fade_mat,
             C.image_mat("kar_kaki", os.path.join(C.TEX, "leg.png")))
kamu = F.build_char(scene, no_fs, kamu_mats, (0.55, 0.45, 0), "Kamu")
# lengan harus DI DEPAN wajah (bidang kepala di y -0.015; pivot bawaan y +0.015)
_ax, _ay, _az = kamu["arm_r"].location
kamu["arm_r"].location = (_ax, -0.12, _az)
cam, cam_data = C.make_camera(scene, (0.55, -3.6, 1.90), (math.radians(88), 0, 0), lens=45)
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

# refleksi: 0.12 -> 0.05 (nyaris lenyap)
for v in refs["refl_vals"]:
    sock = v.outputs[0]
    sock.default_value = 0.12
    sock.keyframe_insert(data_path="default_value", frame=1)
    sock.default_value = 0.05
    sock.keyframe_insert(data_path="default_value", frame=N)
# lengan kanan memudar: 1.0 -> 0.10
sock = arm_fade_val.outputs[0]
sock.default_value = 1.0
sock.keyframe_insert(data_path="default_value", frame=1)
sock.default_value = 0.45
sock.keyframe_insert(data_path="default_value", frame=N // 2)
sock.default_value = 0.10
sock.keyframe_insert(data_path="default_value", frame=N)
F.animate_sparkles(refs["sparkles"], N)
# tangan kanan terangkat menatap, kepala mengikuti tangan
# (angkat ke depan-atas-kanan: putar X +25 agar tangan ke arah kamera, bukan
#  menyamping keluar frame; -160deg = setara 200deg, interpolasi lebih pendek)
kamu["arm_r"].rotation_euler = (0, math.radians(-30), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=1)
kamu["arm_r"].rotation_euler = (math.radians(25), math.radians(-160), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=45)
kamu["arm_r"].rotation_euler = (math.radians(25), math.radians(-165), 0)
kamu["arm_r"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, math.radians(6), math.radians(2))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].rotation_euler = (0, math.radians(20), math.radians(8))
kamu["head"].keyframe_insert("rotation_euler", frame=60)
kamu["head"].keyframe_insert("rotation_euler", frame=N)
# kamera: dorong pelan ke wajah + tangan
cam.keyframe_insert("location", frame=1)
cam.location = (0.55, -3.3, 1.90)
cam.keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
