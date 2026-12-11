# PRODUKSI PENUH — Scene E2 (global 790-990, 26.3-33.0 dtk, 201f): S8+S9.
# f1-60: kilat mesin waktu (close konsol). CUT f61: rumah kosong — Kamu masuk,
# ibu & ayah menatap asing. Rumah dibangun di x+12 agar tidak menumpuk lab.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "e2"
N = 201
CUT = 61
FRAMES = os.path.join(BASE, "frames_e2")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
lab = F.lab_room(scene, no_fs, machine=True)
_before = set(bpy.data.objects)
house = F.house_set(scene, no_fs, photo_fade=False, dim=True)
F.shift_new_objects(_before, 12.0)  # rumah di x+12, berdampingan dengan lab
HX = 12.0
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-0.8 + HX, 1.0, 0), "Kamu")
ibu = F.build_char(scene, no_fs,
                   F.head_mats("head2_family.png", "torso2_grey.png", prefix="ibu"),
                   (0.75 + HX, 1.85, 0), "Ibu")
ayah = F.build_char(scene, no_fs,
                    F.head_mats("head2_family.png", "torso2_grey.png", prefix="ayah"),
                   (1.45 + HX, 1.85, 0), "Ayah")
cam, cam_data = C.make_camera(scene, (0.55, -1.4, 1.55), (math.radians(87), 0, 0), lens=45)
sun = C.lighting(scene, sun_energy=3.0, world_strength=0.7)
# matahari: terang saat kilat mesin (f1-60), redup di rumah kosong (f61-N)
sun.data.energy = 3.0
sun.data.keyframe_insert("energy", frame=1)
sun.data.keyframe_insert("energy", frame=60)
sun.data.energy = 1.3
sun.data.keyframe_insert("energy", frame=CUT)
sun.data.keyframe_insert("energy", frame=N)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30

# --- kamera: close konsol (f1-60), CUT ke rumah (f61-N) ---
cam.location = (0.55, -1.4, 1.55)
cam.keyframe_insert("location", frame=1)
cam.keyframe_insert("location", frame=60)
cam.location = (0.45 + HX, -5.6, 1.60)
cam.keyframe_insert("location", frame=CUT)
cam.location = (0.45 + HX, -5.6, 1.55)
cam.keyframe_insert("location", frame=N)
# --- mesin: cincin menyala cepat di bagian kilat ---
lab["ring"].rotation_euler = (0, 0, 0)
lab["ring"].keyframe_insert("rotation_euler", frame=1)
lab["ring"].rotation_euler = (0, math.radians(150), 0)
lab["ring"].keyframe_insert("rotation_euler", frame=60)
lab["ring"].keyframe_insert("rotation_euler", frame=N)
lab["bar"].scale = (0.15, 1, 1)
lab["bar"].keyframe_insert("scale", frame=1)
lab["bar"].scale = (1.0, 1, 1)
lab["bar"].keyframe_insert("scale", frame=60)
lab["bar"].keyframe_insert("scale", frame=N)
# --- Kamu masuk rumah (f61-130), berhenti, menatap keluarga ---
kamu["root"].location = (-0.8 + HX, 1.0, 0)
kamu["root"].keyframe_insert("location", frame=CUT)
kamu["root"].location = (-0.4 + HX, 1.0, 0)
kamu["root"].keyframe_insert("location", frame=130)
kamu["root"].keyframe_insert("location", frame=N)
for i, f in enumerate(range(CUT, 131, 14)):
    s = 1 if i % 2 == 0 else -1
    kamu["leg_l"].rotation_euler = (0, math.radians(s * 14), 0)
    kamu["leg_l"].keyframe_insert("rotation_euler", frame=f)
    kamu["leg_r"].rotation_euler = (0, math.radians(-s * 14), 0)
    kamu["leg_r"].keyframe_insert("rotation_euler", frame=f)
kamu["leg_l"].rotation_euler = (0, 0, 0)
kamu["leg_l"].keyframe_insert("rotation_euler", frame=140)
kamu["leg_r"].rotation_euler = (0, 0, 0)
kamu["leg_r"].keyframe_insert("rotation_euler", frame=140)
kamu["head"].rotation_euler = (0, math.radians(-6), 0)
kamu["head"].keyframe_insert("rotation_euler", frame=CUT)
kamu["head"].rotation_euler = (0, math.radians(14), math.radians(3))
kamu["head"].keyframe_insert("rotation_euler", frame=150)
kamu["head"].keyframe_insert("rotation_euler", frame=N)
# --- ibu & ayah: diam, lalu kepala menoleh ke arah Kamu (f140-170) ---
for ch, gaze in ((ibu, 18), (ayah, -14)):
    ch["head"].rotation_euler = (0, math.radians(-gaze), 0)
    ch["head"].keyframe_insert("rotation_euler", frame=CUT)
    ch["head"].rotation_euler = (0, math.radians(gaze), math.radians(2))
    ch["head"].keyframe_insert("rotation_euler", frame=170)
    ch["head"].keyframe_insert("rotation_euler", frame=N)
    ch["arm_l"].rotation_euler = (0, math.radians(6), 0)
    ch["arm_l"].keyframe_insert("rotation_euler", frame=CUT)
    ch["arm_r"].rotation_euler = (0, math.radians(-6), 0)
    ch["arm_r"].keyframe_insert("rotation_euler", frame=CUT)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
