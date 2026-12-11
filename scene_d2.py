# PRODUKSI PENUH — Scene D2 (global 436-615, 14.5-20.5 dtk, 180f): S5.
# Jalan kota: sahabat berjalan ke arah kecelakaan, Kamu berlari mengejar.
import bpy
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C
import tt_full as F

BASE = C.BASE
TAG = "d2"
N = 180
FRAMES = os.path.join(BASE, "frames_d2")
PROBE = os.environ.get("PROBE") == "1"
TIMING = os.environ.get("TIMING") == "1"

scene, no_fs = C.clear_scene()
F.street_set(scene, no_fs)
friend = F.build_char(scene, no_fs,
                      F.head_mats("head2_friend.png", "torso2_green.png", prefix="shb"),
                      (-2.5, 2.0, 0), "Sahabat")
kamu = F.build_char(scene, no_fs, F.head_mats("head2_worried.png", "torso2_hoodie.png"),
                    (-4.2, 1.6, 0), "Kamu")
cam, cam_data = C.make_camera(scene, (-2.2, -4.6, 1.60), (math.radians(87), 0, 0), lens=40)
sun = C.lighting(scene, sun_energy=3.0, world_strength=0.8)

scene.frame_start = 1
scene.frame_end = N
scene.render.fps = 30


def walk_keys(ch, x0, x1, amp, bob, n_steps=6):
    """Jalan/lari: root bergerak x0->x1, kaki ayun bergantian, badan membobok."""
    ch["root"].location = (x0, ch["root"].location[1], 0.0)
    ch["root"].keyframe_insert("location", frame=1)
    ch["root"].location = (x1, ch["root"].location[1], 0.0)
    ch["root"].keyframe_insert("location", frame=N)
    for i in range(n_steps + 1):
        f = 1 + i * (N - 1) // n_steps
        s = 1 if i % 2 == 0 else -1
        ch["leg_l"].rotation_euler = (0, math.radians(s * amp), 0)
        ch["leg_l"].keyframe_insert("rotation_euler", frame=f)
        ch["leg_r"].rotation_euler = (0, math.radians(-s * amp), 0)
        ch["leg_r"].keyframe_insert("rotation_euler", frame=f)
        ch["arm_l"].rotation_euler = (0, math.radians(-s * amp * 0.7), 0)
        ch["arm_l"].keyframe_insert("rotation_euler", frame=f)
        ch["arm_r"].rotation_euler = (0, math.radians(s * amp * 0.7), 0)
        ch["arm_r"].keyframe_insert("rotation_euler", frame=f)
        ch["root"].location = ((x0 + (x1 - x0) * i / n_steps),
                               ch["root"].location[1], bob if i % 2 else 0.0)
        ch["root"].keyframe_insert("location", frame=f)


walk_keys(friend, -2.5, 1.0, 12, 0.03)
walk_keys(kamu, -4.2, 0.2, 22, 0.06)
# kepala: sahabat menatap lurus (tak sadar), Kamu menatap sahabat
friend["head"].rotation_euler = (0, math.radians(4), 0)
friend["head"].keyframe_insert("rotation_euler", frame=1)
friend["head"].keyframe_insert("rotation_euler", frame=N)
kamu["head"].rotation_euler = (0, math.radians(-16), math.radians(-2))
kamu["head"].keyframe_insert("rotation_euler", frame=1)
kamu["head"].keyframe_insert("rotation_euler", frame=N)
# kamera mengikuti dari belakang-samping
cam.keyframe_insert("location", frame=1)
cam.location = (-0.2, -4.6, 1.60)
cam.keyframe_insert("location", frame=N)

F.run_scene(scene, no_fs, FRAMES, N, TAG, PROBE, TIMING)
