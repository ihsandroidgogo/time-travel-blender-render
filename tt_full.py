# tt_full.py — builder bersama produksi PENUH Time Travel Blender 3D.
# Fondasi: tt_common.py + scene_a_v2.py / scene_b_v2.py (tes v2).
# Perbaikan v3 yang dibakukan di sini: jambul besar (tekstur v3), poster lab
# tidak lagi terpotong tepi (x -1.28, buku dipindah ke kanan poster), kalender
# kamar cermin tidak lagi terpotong (x -1.05), lukisan diturunkan sedikit.
import bpy
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt_common as C

BASE = C.BASE
TEX = C.TEX


def valid_png(p):
    try:
        if not os.path.exists(p) or os.path.getsize(p) < 20000:
            return False
        with open(p, "rb") as f:
            return f.read(8) == b"\x89PNG\r\n\x1a\n"
    except Exception:
        return False


def render_chunks(scene, FRAMES, N, tag, still_frame=None):
    """Still QA (tengah shot) + render N frame per potongan 15, resume idempotent."""
    os.makedirs(FRAMES, exist_ok=True)
    sf = still_frame if still_frame else max(1, N // 2)
    out_dir = os.path.join(BASE, f"out_{tag}")
    os.makedirs(out_dir, exist_ok=True)
    scene.frame_set(sf)
    scene.render.filepath = os.path.join(out_dir, "still.png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"WAKTU_STILL_DETIK {time.time() - t0:.2f}")
    scene.render.filepath = os.path.join(FRAMES, "f_")
    t_all = time.time()
    rendered = 0
    for start in range(1, N + 1, 15):
        end = min(start + 14, N)
        files = [os.path.join(FRAMES, f"f_{i:04d}.png") for i in range(start, end + 1)]
        if all(valid_png(f) for f in files):
            print(f"POTONGAN {start}-{end} sudah ada, dilewati")
            continue
        scene.frame_start = start
        scene.frame_end = end
        tc = time.time()
        bpy.ops.render.render(animation=True)
        rendered += (end - start + 1)
        print(f"POTONGAN {start}-{end} selesai {time.time() - tc:.1f} dtk")
    t_anim = time.time() - t_all
    print(f"WAKTU_ANIM{N}_DETIK {t_anim:.2f}")
    if rendered:
        print(f"WAKTU_PER_FRAME_DETIK {t_anim / rendered:.3f} (dari {rendered} frame dirender)")
    return rendered


def build_char(scene, no_fs, mats, root_loc, tag):
    """Karakter 2.5D v2/v3 (struktur sama persis dengan tt_common.build_character,
    ditambah pivot pinggul agar kaki bisa diayun saat berjalan + tag nama unik
    supaya beberapa karakter bisa hidup dalam satu scene)."""
    M_HEAD, M_TORSO, M_ARM, M_LEG = mats
    char = C.empty(scene, f"{tag}Root", root_loc)
    leg_l_piv = C.empty(scene, f"{tag}PinggulKiri", (-0.13, 0.03, 1.05), parent=char)
    C.tex_plane(scene, f"{tag}KakiKiri", (0, 0, -0.525), 0.20, 1.05, M_LEG,
                parent=leg_l_piv, no_fs=no_fs)
    leg_r_piv = C.empty(scene, f"{tag}PinggulKanan", (0.13, 0.03, 1.05), parent=char)
    C.tex_plane(scene, f"{tag}KakiKanan", (0, 0, -0.525), 0.20, 1.05, M_LEG,
                parent=leg_r_piv, no_fs=no_fs)
    arm_l_piv = C.empty(scene, f"{tag}BahuKiri", (-0.30, 0.015, 1.62), parent=char)
    C.tex_plane(scene, f"{tag}LenganKiri", (0, 0, -0.36), 0.21, 0.72, M_ARM,
                parent=arm_l_piv, no_fs=no_fs)
    arm_r_piv = C.empty(scene, f"{tag}BahuKanan", (0.30, 0.015, 1.62), parent=char)
    C.tex_plane(scene, f"{tag}LenganKanan", (0, 0, -0.36), 0.21, 0.72, M_ARM,
                parent=arm_r_piv, no_fs=no_fs)
    C.tex_plane(scene, f"{tag}Badan", (0, 0.0, 1.34), 0.68, 0.78, M_TORSO,
                parent=char, no_fs=no_fs)
    head_piv = C.empty(scene, f"{tag}LeherPivot", (0, -0.015, 1.72), parent=char)
    C.tex_plane(scene, f"{tag}Kepala", (0, 0, 0.37), 0.78, 0.82, M_HEAD,
                parent=head_piv, no_fs=no_fs)
    C.blob_shadow(scene, f"{tag}Blob", (root_loc[0], root_loc[1], 0.006), (0.42, 0.30))
    return {"root": char, "head": head_piv, "arm_l": arm_l_piv, "arm_r": arm_r_piv,
            "leg_l": leg_l_piv, "leg_r": leg_r_piv}


def head_mats(head="head2_worried.png", torso="torso2_hoodie.png",
              arm="arm.png", leg="leg.png", prefix="kar"):
    return (C.image_mat(f"{prefix}_kepala", os.path.join(TEX, head)),
            C.image_mat(f"{prefix}_badan", os.path.join(TEX, torso)),
            C.image_mat(f"{prefix}_lengan", os.path.join(TEX, arm)),
            C.image_mat(f"{prefix}_kaki", os.path.join(TEX, leg)))


def glossy_mat(name, color, metallic=0.55, roughness=0.28):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def tree(scene, no_fs, loc, s=1.0):
    trunk = C.toon_mat(f"batang_{loc[0]:.1f}_{loc[1]:.1f}", (0.30, 0.20, 0.12), (0.20, 0.13, 0.08))
    leaf = C.toon_mat(f"daun_{loc[0]:.1f}_{loc[1]:.1f}", (0.25, 0.55, 0.30), (0.15, 0.38, 0.20))
    C.cyl(scene, "BatangPohon", (loc[0], loc[1], 0.7 * s), 0.09 * s, 1.4 * s, trunk)
    for dx, dy, dz, r in ((0, 0, 1.65, 0.55), (-0.3, 0.1, 1.35, 0.4), (0.3, -0.1, 1.4, 0.42)):
        bpy.ops.mesh.primitive_uv_sphere_add(location=(loc[0] + dx * s, loc[1] + dy * s, dz * s))
        lf = bpy.context.active_object
        lf.name = "DaunPohon"
        lf.scale = (r * s, r * s, r * s)
        lf.data.materials.append(leaf)


def lamp_post(scene, no_fs, loc, h=2.6):
    dark = C.toon_mat("logam_lampu", (0.25, 0.26, 0.30), (0.14, 0.15, 0.18))
    glow = C.glow_mat("lampu_jalan", (1.0, 0.85, 0.55), 2.5)
    C.cyl(scene, "TiangLampu", (loc[0], loc[1], h / 2), 0.035, h, dark)
    bpy.ops.mesh.primitive_uv_sphere_add(location=(loc[0], loc[1], h + 0.08))
    b = bpy.context.active_object
    b.name = "BohlamJalan"
    b.scale = (0.11, 0.11, 0.11)
    b.data.materials.append(glow)
    no_fs.objects.link(b)


def bench(scene, loc, rot_z=0):
    wood = C.toon_mat("kayu_bangku", (0.55, 0.38, 0.20), (0.40, 0.27, 0.13))
    wood_d = C.toon_mat("kayu_bangku_gelap", (0.42, 0.28, 0.15), (0.30, 0.19, 0.10))
    root = C.empty(scene, "BangkuRoot", loc)
    root.rotation_euler = (0, 0, math.radians(rot_z))
    def part(name, l, s, m, bev=0.008):
        o = C.box(scene, name, l, s, m, bev=bev)
        o.parent = root
        return o
    part("BangkuDuduk", (0, 0, 0.45), (0.9, 0.28, 0.04), wood)
    part("BangkuSandar", (0, 0.13, 0.75), (0.9, 0.03, 0.35), wood)
    for dx in (-0.4, 0.4):
        part(f"BangkuKaki{dx}", (dx, 0, 0.22), (0.04, 0.26, 0.44), wood_d)
    return root


def build_car(scene, no_fs, root_loc, rot_z=0, color=(0.78, 0.05, 0.07)):
    """Mobil sport ala K6 v2 (box/cylinder/bevel + cat metalik), diputar rot_z."""
    RED_CAR = glossy_mat("cat_mobil", color, metallic=0.55, roughness=0.28)
    GLASS = glossy_mat("kaca_mobil", (0.06, 0.09, 0.15), metallic=0.9, roughness=0.06)
    TIRE = C.flat_mat("ban_mobil", (0.05, 0.05, 0.06))
    SILVER = glossy_mat("velg_mobil", (0.75, 0.77, 0.80), metallic=0.9, roughness=0.25)
    DARK_M = C.toon_mat("logam_mobil", (0.25, 0.26, 0.30), (0.14, 0.15, 0.18))
    GLOW_HL = C.glow_mat("lampu_depan_mobil", (1.0, 0.95, 0.75), 3.0)
    GLOW_TL = C.glow_mat("lampu_belakang_mobil", (0.95, 0.10, 0.10), 1.8)
    car_root = C.empty(scene, "MobilRoot", root_loc)
    car_root.rotation_euler = (0, 0, math.radians(rot_z))

    def part(obj):
        obj.parent = car_root
        return obj

    part(C.box(scene, "BodiBawah", (0, 0, 0.55), (1.6, 0.7, 0.275), RED_CAR, bev=0.06))
    part(C.box(scene, "Hidung", (1.62, 0, 0.50), (0.175, 0.675, 0.2), RED_CAR, bev=0.05))
    part(C.box(scene, "KapDepan", (1.15, 0, 0.82), (0.45, 0.65, 0.11), RED_CAR, bev=0.05))
    part(C.box(scene, "KabinKaca", (-0.25, 0, 0.86), (0.70, 0.52, 0.16), GLASS, bev=0.05,
               rot=(0, math.radians(7), 0)))
    part(C.box(scene, "Atap", (-0.25, 0, 1.06), (0.65, 0.48, 0.03), RED_CAR, bev=0.01,
               rot=(0, math.radians(7), 0)))
    part(C.box(scene, "DekBelakang", (-1.35, 0, 0.72), (0.4, 0.65, 0.15), RED_CAR, bev=0.05))
    part(C.box(scene, "RokSamping", (0, 0, 0.30), (1.3, 0.71, 0.06), DARK_M, bev=0.01))
    for sy in (-0.40, 0.40):
        part(C.box(scene, f"SpoilerTiang{sy}", (-1.62, sy, 0.95), (0.025, 0.025, 0.125), DARK_M, bev=0.004))
    part(C.box(scene, "SpoilerSayap", (-1.65, 0, 1.10), (0.06, 0.65, 0.015), RED_CAR, bev=0.004))
    for sy in (-0.42, 0.42):
        hl = part(C.box(scene, f"LampuDepan{sy}", (1.82, sy, 0.62), (0.02, 0.14, 0.06), GLOW_HL, bev=0.004))
        no_fs.objects.link(hl)
        tl = part(C.box(scene, f"LampuBelakang{sy}", (-1.78, sy, 0.66), (0.02, 0.14, 0.05), GLOW_TL, bev=0.004))
        no_fs.objects.link(tl)
    part(C.box(scene, "Grille", (1.81, 0, 0.42), (0.015, 0.35, 0.07), DARK_M, bev=0.003))
    for sy in (-0.72, 0.72):
        part(C.box(scene, f"Spion{sy}", (0.45, sy, 0.90), (0.05, 0.03, 0.06), RED_CAR, bev=0.004))
    for wx in (-1.05, 1.05):
        for wy in (-0.68, 0.68):
            part(C.torus(scene, f"Ban{wx}{wy}", (wx, wy, 0.44), 0.33, 0.11, TIRE,
                         rot=(math.radians(90), 0, 0)))
            part(C.cyl(scene, f"Velg{wx}{wy}", (wx, wy, 0.44), 0.18, 0.06, SILVER,
                       rot=(math.radians(90), 0, 0)))
    return car_root


def lab_room(scene, no_fs, machine=True, screen_tex="screen.png", window=False,
             clock_hands=False, poster=True, sign=True, painting=True,
             window_x=1.95, clock_pos=(-1.55, 2.95), clock_size=1.05):
    """Ruang lab + mesin waktu dari scene_a_v2 (dengan perbaikan v3: poster
    utuh di frame, rak buku pindah ke kanan poster). Opsional: jendela langit
    retak (C1/C2), jam dinding + jarum (C1). Mengembalikan ref animasi."""
    WALL = C.toon_tex_mat("dinding_krem", C.wall_setup, (0.93, 0.88, 0.76), (0.72, 0.66, 0.54), 0.42)
    WALL_D = C.flat_mat("dinding_bawah", (0.62, 0.52, 0.38))
    FLOOR = C.toon_tex_mat("lantai_kayu", C.wood_floor_setup, (0.66, 0.42, 0.20), (0.42, 0.26, 0.12), 0.42)
    METAL_D = C.toon_mat("logam_gelap", (0.32, 0.34, 0.40), (0.18, 0.19, 0.23))
    METAL = C.toon_mat("logam_sedang", (0.55, 0.57, 0.62), (0.34, 0.36, 0.40))
    COPPER = C.toon_mat("tembaga", (0.88, 0.48, 0.16), (0.60, 0.30, 0.08))
    WOOD = C.toon_mat("kayu_meja", (0.55, 0.38, 0.20), (0.40, 0.27, 0.13))
    GOLD = C.toon_mat("kuningan", (0.95, 0.72, 0.20), (0.72, 0.52, 0.12))
    RED = C.toon_mat("merah_tuas", (0.78, 0.16, 0.12), (0.55, 0.10, 0.08))
    GLOW_G = C.glow_mat("hijau_layar", (0.25, 0.95, 0.55), 2.2)
    GLOW_C = C.glow_mat("cyan_cincin", (0.35, 0.85, 1.0), 2.0)
    GLOW_W = C.glow_mat("lampu_hangat", (1.0, 0.85, 0.55), 2.5)
    BTN_R = C.glow_mat("tombol_merah", (0.95, 0.15, 0.12), 1.6)
    BTN_Y = C.glow_mat("tombol_kuning", (0.98, 0.80, 0.15), 1.6)
    BTN_G = C.glow_mat("tombol_hijau", (0.20, 0.90, 0.35), 1.6)
    BTN_B = C.glow_mat("tombol_biru", (0.25, 0.55, 0.98), 1.6)
    M_SCREEN = C.image_mat("layar_mesin", os.path.join(TEX, screen_tex))
    M_SKY = C.image_mat_opaque("langit", os.path.join(TEX, "sky.png"))
    M_SIGN = C.image_mat("papan_lab", os.path.join(TEX, "sign_lab.png"))
    M_CLOCKDIG = C.image_mat("jam_digital", os.path.join(TEX, "clock_digital.png"))
    M_POSTER = C.image_mat("poster_blueprint", os.path.join(TEX, "poster_blueprint.png"))
    M_PIC = C.image_mat("lukisan", os.path.join(TEX, "picture_landscape.png"))
    M_CLOCK = C.image_mat("jam_dinding", os.path.join(TEX, "clock.png"))

    C.plane(scene, "Lantai", (0, 0, 0), 16, FLOOR)
    C.plane(scene, "DindingBelakang", (0, 2.4, 2.2), 12, WALL, rot=(math.radians(90), 0, 0))
    C.plane(scene, "DindingKiri", (-3.4, 0, 2.2), 12, WALL_D, rot=(math.radians(90), 0, math.radians(90)))
    C.plane(scene, "DindingKanan", (3.8, 0, 2.2), 12, WALL_D, rot=(math.radians(90), 0, math.radians(-90)))
    C.box(scene, "Skirting", (0, 2.38, 0.12), (6, 0.05, 0.12), WOOD)
    C.box(scene, "Wainscot", (0, 2.385, 0.75), (6, 0.02, 0.05), WOOD)
    if sign:
        C.tex_plane(scene, "PapanLab", (-1.05, 2.36, 3.25), 0.95, 0.34, M_SIGN, no_fs=no_fs)
    C.tex_plane(scene, "JamDigital", (0.72, 2.36, 3.42), 1.45, 0.24, M_CLOCKDIG, no_fs=no_fs)
    # v3: poster digeser kanan + dikecilkan supaya utuh di frame (v2 terpotong kiri)
    if poster:
        C.tex_plane(scene, "PosterBlueprint", (-1.28, 2.36, 2.58), 0.78, 0.98, M_POSTER, no_fs=no_fs)
    if painting:
        C.tex_plane(scene, "Lukisan", (1.30, 2.36, 2.72), 0.72, 0.54, M_PIC, no_fs=no_fs)
    # v3: rak buku pindah ke kanan poster (dulu menutupi poster)
    C.box(scene, "RakBuku", (-0.62, 2.30, 1.95), (0.45, 0.04, 0.03), WOOD, bev=0.008)
    for i, (bx, bc) in enumerate(((-0.82, (0.62, 0.20, 0.18)), (-0.72, (0.25, 0.45, 0.70)),
                                  (-0.62, (0.25, 0.55, 0.35)), (-0.52, (0.85, 0.65, 0.20)),
                                  (-0.42, (0.55, 0.35, 0.65)))):
        C.box(scene, f"Buku{i}", (bx, 2.30, 2.16), (0.045, 0.03, 0.17),
              C.toon_mat(f"buku{i}", bc, tuple(v * 0.7 for v in bc)), bev=0.003)
    C.box(scene, "MejaKonsol", (-1.40, 1.55, 0.40), (0.45, 0.28, 0.40), METAL, bev=0.015)
    C.box(scene, "KonsolLayarKecil", (-1.40, 1.42, 0.88), (0.42, 0.03, 0.30), METAL_D, bev=0.008)
    scr2 = C.tex_plane(scene, "LayarKecil", (-1.40, 1.40, 0.90), 0.36, 0.24, M_SCREEN, no_fs=no_fs)
    scr2.rotation_euler = (math.radians(90 - 12), 0, 0)
    C.cyl(scene, "PipaKanan", (1.88, 2.28, 1.55), 0.045, 3.0, METAL_D)
    C.cyl(scene, "KabelLampu", (0.2, 0.0, 3.9), 0.012, 0.9, METAL_D)
    C.cyl(scene, "KapLampu", (0.2, 0.0, 3.35), 0.28, 0.22, COPPER)
    bulb = C.cyl(scene, "Bohlam", (0.2, 0.0, 3.22), 0.07, 0.10, GLOW_W)
    no_fs.objects.link(bulb)

    refs = {}
    if window:
        # jendela langit retak di dinding kanan (kota retak — S2)
        WX = window_x
        C.tex_plane(scene, "JendelaLangit", (WX, 2.36, 2.55), 1.15, 1.45, M_SKY, no_fs=no_fs)
        C.box(scene, "JendelaAtas", (WX, 2.34, 3.30), (1.25, 0.03, 0.05), WOOD, bev=0.006)
        C.box(scene, "JendelaBawah", (WX, 2.34, 1.80), (1.25, 0.03, 0.05), WOOD, bev=0.006)
        C.box(scene, "JendelaKiri", (WX - 0.60, 2.34, 2.55), (0.05, 0.03, 1.55), WOOD, bev=0.006)
        C.box(scene, "JendelaKanan", (WX + 0.60, 2.34, 2.55), (0.05, 0.03, 1.55), WOOD, bev=0.006)
        C.box(scene, "JendelaTengah", (WX, 2.34, 2.55), (0.04, 0.02, 1.45), WOOD, bev=0.004)
        crack = C.flat_mat("retak", (0.05, 0.05, 0.08))
        for i, (dx, cz, rz) in enumerate(((-0.15, 2.90, 35), (0.15, 2.60, -50), (0.0, 2.30, 80),
                                          (0.30, 2.95, 10), (-0.25, 2.40, -25))):
            C.box(scene, f"Retak{i}", (WX + dx, 2.33, cz), (0.012, 0.008, 0.42), crack,
                  rot=(0, 0, math.radians(rz)), bev=0.001)
    if clock_hands:
        # jam dinding besar + jarum geometri (berputar mundur di C1)
        CX, CZ = clock_pos
        C.tex_plane(scene, "JamDinding", (CX, 2.36, CZ), clock_size, clock_size, M_CLOCK, no_fs=no_fs)
        hand_piv = C.empty(scene, "JarumPivot", (CX, 2.33, CZ))
        hour = C.box(scene, "JarumJam", (0, 0, 0.14), (0.02, 0.012, 0.30),
                     C.flat_mat("jarum_jam", (0.05, 0.05, 0.08)), bev=0.002)
        hour.parent = hand_piv
        minute = C.box(scene, "JarumMenit", (0, 0, 0.22), (0.015, 0.012, 0.44),
                       C.flat_mat("jarum_menit", (0.05, 0.05, 0.08)), bev=0.002)
        minute.parent = hand_piv
        refs["hand_piv"] = hand_piv
        refs["hour"] = hour
        refs["minute"] = minute

    if not machine:
        return refs
    MX, MY = 0.55, 0.70
    C.cyl(scene, "MesinPlatform", (MX, MY, 0.06), 0.80, 0.12, METAL_D)
    C.torus(scene, "PlatformRim", (MX, MY, 0.12), 0.78, 0.035, COPPER)
    ring_h = C.torus(scene, "CincinBahaya", (MX, MY, 0.015), 0.98, 0.028,
                     C.flat_mat("kuning_bahaya", (0.95, 0.75, 0.10)), rot=(math.radians(90), 0, 0))
    no_fs.objects.link(ring_h)
    C.box(scene, "KonsolBadan", (MX, MY, 0.62), (0.42, 0.28, 0.52), METAL, bev=0.02)
    C.box(scene, "KonsolDasar", (MX, MY, 0.10), (0.48, 0.34, 0.06), METAL_D, bev=0.01)
    C.box(scene, "KonsolPanel", (MX, MY - 0.02, 1.26), (0.40, 0.24, 0.05), METAL_D,
          rot=(math.radians(-28), 0, 0), bev=0.015)
    scr = C.tex_plane(scene, "LayarMesin", (MX, MY - 0.135, 1.40), 0.68, 0.28, M_SCREEN, no_fs=no_fs)
    scr.rotation_euler = (math.radians(90 - 28), 0, 0)
    refs["screen"] = scr
    bar = C.box(scene, "ProgressBar", (MX - 0.20, MY - 0.16, 1.30), (0.10, 0.012, 0.02), GLOW_G, bev=0.004)
    bar.rotation_euler = (math.radians(90 - 28), 0, 0)
    no_fs.objects.link(bar)
    refs["bar"] = bar
    bar_bg = C.box(scene, "ProgressBg", (MX, MY - 0.155, 1.295), (0.39, 0.008, 0.018), METAL_D, bev=0.003)
    bar_bg.rotation_euler = (math.radians(90 - 28), 0, 0)
    btn_mats = [BTN_R, BTN_Y, BTN_G, BTN_B]
    for r in range(2):
        for c in range(4):
            b = C.cyl(scene, f"Tombol{r}{c}", (MX - 0.30 + c * 0.20, MY - 0.10, 1.02 + r * 0.14),
                      0.032, 0.03, btn_mats[(r * 4 + c) % 4], rot=(math.radians(62), 0, 0))
            no_fs.objects.link(b)
    for dx in (-0.25, 0.25):
        C.cyl(scene, f"Dial{dx}", (MX + dx, MY - 0.29, 0.75), 0.09, 0.02, GOLD, rot=(math.radians(90), 0, 0))
        C.box(scene, f"DialJarum{dx}", (MX + dx, MY - 0.305, 0.79), (0.008, 0.008, 0.05), RED, bev=0.002)
    for i in range(3):
        C.box(scene, f"Vent{i}", (MX + 0.485, MY - 0.1 + i * 0.12, 0.55), (0.008, 0.05, 0.10), METAL_D, bev=0.002)
    lever_piv = C.empty(scene, "TuasPivot", (MX + 0.30, MY - 0.28, 1.05))
    C.cyl(scene, "TuasDasar", (MX + 0.30, MY - 0.28, 1.05), 0.07, 0.04, METAL_D)
    lever_stick = C.cyl(scene, "TuasBatang", (0, 0, 0.14), 0.018, 0.28, METAL)
    lever_stick.parent = lever_piv
    bpy.ops.mesh.primitive_uv_sphere_add(location=(0, 0, 0.30))
    ball = bpy.context.active_object
    ball.name = "TuasBola"
    ball.scale = (0.055, 0.055, 0.055)
    ball.data.materials.append(RED)
    ball.parent = lever_piv
    refs["lever"] = lever_piv
    ring_root = C.empty(scene, "CincinRoot", (MX, MY + 0.05, 1.30))
    ring = C.torus(scene, "CincinTembaga", (0, 0, 0), 0.72, 0.07, COPPER, rot=(math.radians(90), 0, 0))
    ring.parent = ring_root
    ring_glow = C.torus(scene, "CincinGlow", (0, -0.06, 0), 0.78, 0.02, GLOW_C, rot=(math.radians(90), 0, 0))
    ring_glow.parent = ring_root
    no_fs.objects.link(ring_glow)
    refs["ring"] = ring_root
    for cx, cz in ((0.15, 0.0), (-0.15, 0.05)):
        bpy.ops.curve.primitive_bezier_curve_add(location=(MX + cx, MY + 0.28, 0.25))
        cur = bpy.context.active_object
        cur.name = f"Kabel{cx}"
        cur.data.bevel_depth = 0.028
        cur.data.bevel_resolution = 3
        pts = cur.data.splines[0].bezier_points
        pts[0].co = (0, 0, 0)
        pts[0].handle_left = (0, 0.1, 0.1)
        pts[0].handle_right = (0, -0.1, -0.05)
        pts[1].co = (0.25 + cx, 0.55, -0.22)
        pts[1].handle_left = (0.1, 0.4, -0.1)
        pts[1].handle_right = (0.35, 0.7, -0.25)
        cur.data.materials.append(METAL_D)
    C.box(scene, "Steker", (MX + 0.35, MY + 0.85, 0.05), (0.08, 0.05, 0.05), METAL_D, bev=0.008)
    return refs


def street_set(scene, no_fs):
    """Jalan kota siang: aspal + trotoar + rumah + pohon + lampu + langit."""
    def asphalt_setup(nt, coord, diff):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 3.0
        noise.inputs["Detail"].default_value = 2.5
        noise.inputs["Roughness"].default_value = 0.7
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.10, 0.11, 0.14, 1)
        ramp.color_ramp.elements[1].color = (0.20, 0.21, 0.25, 1)
        nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], diff.inputs["Color"])
    GROUND = C.toon_tex_mat("aspal", asphalt_setup, (0.20, 0.21, 0.25), (0.10, 0.11, 0.14), 0.42)
    WALK = C.toon_mat("trotoar", (0.75, 0.72, 0.66), (0.55, 0.52, 0.46))
    GRASS = C.toon_mat("rumput", (0.35, 0.60, 0.30), (0.22, 0.42, 0.20))
    M_SKY = C.image_mat_opaque("langit_jalan", os.path.join(TEX, "sky.png"))
    C.plane(scene, "Aspal", (0, 0, 0), 20, GROUND)
    # trotoar = strip tipis di tepi jalan (BUKAN plane 20x20 — itu menutupi aspal)
    C.box(scene, "Trotoar", (0, 2.4, 0.015), (10, 0.9, 0.015), WALK, bev=0)
    # rumput = strip di depan rumah (y 3.3..5.9)
    C.box(scene, "RumputDepan", (0, 4.6, 0.012), (10, 1.3, 0.012), GRASS, bev=0)
    C.tex_plane(scene, "LangitLatar", (0, 9.5, 3.2), 16, 6.5, M_SKY, no_fs=no_fs)
    for i in range(9):
        C.box(scene, f"Marka{i}", (-8 + i * 2.0, 0, 0.015), (0.35, 0.06, 0.005),
              C.flat_mat("marka", (0.95, 0.95, 0.90)), bev=0.001)
    # rumah-rumah di seberang jalan
    for hx, hc in ((-3.2, (0.75, 0.55, 0.40)), (0.2, (0.55, 0.65, 0.75)), (3.4, (0.80, 0.65, 0.50))):
        C.box(scene, f"Rumah{hx}", (hx, 4.6, 1.1), (1.1, 0.9, 1.1),
              C.toon_mat(f"rumah{hx}", hc, tuple(v * 0.7 for v in hc)), bev=0.03)
        C.box(scene, f"AtapRumah{hx}", (hx, 4.6, 1.83), (1.05, 0.85, 0.35),
              C.toon_mat(f"atap{hx}", (0.55, 0.25, 0.20), (0.40, 0.18, 0.14)),
              rot=(0, 0, math.radians(0)), bev=0.03)
        C.box(scene, f"JendelaRumah{hx}", (hx, 3.68, 1.3), (0.04, 0.28, 0.28),
              C.flat_mat(f"jendela{hx}", (0.65, 0.80, 0.90)), bev=0.005)
    tree(scene, no_fs, (-2.2, 3.4), 1.1)
    tree(scene, no_fs, (2.4, 3.6), 0.9)
    lamp_post(scene, no_fs, (-1.2, 1.6))
    lamp_post(scene, no_fs, (1.8, 1.7))


def house_set(scene, no_fs, photo_fade=False, dim=False):
    """Ruang keluarga: sofa + meja + foto keluarga di dinding + lampu.
    photo_fade=True -> foto memakai material alpha yang bisa dianimasikan."""
    WALL = C.toon_tex_mat("dinding_rumah", C.wall_setup, (0.93, 0.88, 0.76), (0.72, 0.66, 0.54), 0.42)
    FLOOR = C.toon_tex_mat("lantai_rumah", C.wood_floor_setup, (0.66, 0.42, 0.20), (0.42, 0.26, 0.12), 0.42)
    WOOD = C.toon_mat("kayu_rumah", (0.55, 0.38, 0.20), (0.40, 0.27, 0.13))
    WOOD_D = C.toon_mat("kayu_rumah_gelap", (0.42, 0.28, 0.15), (0.30, 0.19, 0.10))
    SOFA = C.toon_mat("sofa", (0.55, 0.35, 0.55), (0.40, 0.25, 0.40))
    GOLD = C.toon_mat("kuningan_rumah", (0.95, 0.72, 0.20), (0.72, 0.52, 0.12))
    GLOW_W = C.glow_mat("lampu_rumah", (1.0, 0.85, 0.55), 2.5)
    C.plane(scene, "Lantai", (0, 0, 0), 16, FLOOR)
    C.plane(scene, "DindingBelakang", (0, 2.4, 2.2), 12, WALL, rot=(math.radians(90), 0, 0))
    C.plane(scene, "DindingKiri", (-3.4, 0, 2.2), 12, WALL, rot=(math.radians(90), 0, math.radians(90)))
    C.box(scene, "Skirting", (0, 2.38, 0.12), (6, 0.05, 0.12), WOOD)
    rug = bpy.ops.mesh.primitive_circle_add(location=(0.1, 0.9, 0.005), radius=1.0, fill_type='NGON')
    rug_o = bpy.context.active_object
    rug_o.name = "KarpetRumah"
    rug_o.scale = (1.2, 0.9, 1.0)
    rug_o.data.materials.append(C.toon_mat("karpet_rumah", (0.55, 0.30, 0.45), (0.40, 0.22, 0.33)))
    # sofa
    C.box(scene, "SofaDasar", (-0.6, 1.9, 0.45), (0.95, 0.45, 0.45), SOFA, bev=0.05)
    C.box(scene, "SofaSandar", (-0.6, 2.15, 0.85), (0.95, 0.18, 0.45), SOFA, bev=0.05)
    for dx in (-0.95, 0.95):
        C.box(scene, f"SofaTangan{dx}", (-0.6 + dx * 0.95, 1.9, 0.65), (0.12, 0.45, 0.25), SOFA, bev=0.04)
    C.box(scene, "BantalSofa", (-0.9, 1.85, 0.75), (0.30, 0.12, 0.28),
          C.toon_mat("bantal", (0.85, 0.65, 0.25), (0.65, 0.50, 0.18)), bev=0.03)
    # meja kopi + cangkir
    C.box(scene, "MejaKopi", (0.35, 0.9, 0.30), (0.45, 0.25, 0.30), WOOD, bev=0.01)
    C.cyl(scene, "Cangkir", (0.25, 0.9, 0.48), 0.04, 0.09,
          C.toon_mat("cangkir", (0.85, 0.85, 0.80), (0.60, 0.60, 0.58)))
    # foto keluarga berbingkai emas di dinding
    if photo_fade:
        M_PHOTO, photo_val = C.alpha_image_mat("foto_keluarga", os.path.join(TEX, "family_photo.png"))
    else:
        M_PHOTO = C.image_mat("foto_keluarga", os.path.join(TEX, "family_photo.png"))
        photo_val = None
    C.tex_plane(scene, "FotoKeluarga", (0.55, 2.36, 2.75), 0.95, 0.71, M_PHOTO, no_fs=no_fs)
    C.box(scene, "BingkaiFotoAtas", (0.55, 2.34, 3.13), (1.0, 0.03, 0.04), GOLD, bev=0.006)
    C.box(scene, "BingkaiFotoBawah", (0.55, 2.34, 2.37), (1.0, 0.03, 0.04), GOLD, bev=0.006)
    C.box(scene, "BingkaiFotoKiri", (0.04, 2.34, 2.75), (0.04, 0.03, 0.80), GOLD, bev=0.006)
    C.box(scene, "BingkaiFotoKanan", (1.06, 2.34, 2.75), (0.04, 0.03, 0.80), GOLD, bev=0.006)
    # lukisan + tanaman + lampu lantai
    M_PIC = C.image_mat("lukisan_rumah", os.path.join(TEX, "picture_landscape.png"))
    C.tex_plane(scene, "LukisanRumah", (-1.55, 2.36, 2.80), 0.72, 0.54, M_PIC, no_fs=no_fs)
    C.cyl(scene, "PotRumah", (1.55, 1.6, 0.22), 0.16, 0.40,
          C.toon_mat("pot_rumah", (0.65, 0.30, 0.20), (0.45, 0.20, 0.13)))
    bpy.ops.mesh.primitive_uv_sphere_add(location=(1.55, 1.6, 0.55))
    lf = bpy.context.active_object
    lf.name = "DaunRumah"
    lf.scale = (0.20, 0.20, 0.24)
    lf.data.materials.append(C.toon_mat("daun_rumah", (0.25, 0.55, 0.30), (0.15, 0.38, 0.20)))
    C.cyl(scene, "LampuLantaiTiang", (-1.85, 1.7, 0.8), 0.03, 1.6, WOOD_D)
    C.cyl(scene, "LampuLantaiKap", (-1.85, 1.7, 1.65), 0.16, 0.18,
          C.toon_mat("kap_rumah", (0.95, 0.80, 0.55), (0.75, 0.60, 0.40)))
    lb = C.cyl(scene, "LampuLantaiBohlam", (-1.85, 1.7, 1.58), 0.05, 0.07, GLOW_W)
    no_fs.objects.link(lb)
    return {"photo_val": photo_val}


def park_set(scene, no_fs):
    """Taman: rumput + jalan setapak + bangku + pohon + lampu taman + langit."""
    GRASS = C.toon_mat("rumput_taman", (0.35, 0.60, 0.30), (0.22, 0.42, 0.20))
    PATH = C.toon_mat("jalan_taman", (0.78, 0.72, 0.60), (0.58, 0.52, 0.42))
    M_SKY = C.image_mat_opaque("langit_taman", os.path.join(TEX, "sky.png"))
    C.plane(scene, "Rumput", (0, 0, 0), 20, GRASS)
    # jalan = strip sempit (BUKAN plane 12x12 — itu menutupi rumput & membuat
    # foreground kosong); strip 1.2x6 dari depan ke arah bangku
    C.box(scene, "JalanSetapak", (0, 1.0, 0.015), (1.2, 6, 0.015), PATH, bev=0)
    C.tex_plane(scene, "LangitTaman", (0, 9.5, 3.2), 16, 6.5, M_SKY, no_fs=no_fs)
    bench(scene, (-1.3, 2.6, 0), rot_z=180)
    bench(scene, (1.6, 3.2, 0), rot_z=160)
    tree(scene, no_fs, (-2.6, 3.8), 1.3)
    tree(scene, no_fs, (2.8, 4.2), 1.1)
    tree(scene, no_fs, (0.4, 5.0), 1.4)
    lamp_post(scene, no_fs, (-0.9, 0.4))
    lamp_post(scene, no_fs, (1.1, 0.5))
    for i, (fx, fy, fc) in enumerate(((-0.5, 2.2, (0.9, 0.3, 0.4)), (0.7, 2.9, (0.95, 0.75, 0.25)),
                                     (1.9, 2.0, (0.9, 0.5, 0.7)), (-1.9, 1.4, (0.95, 0.75, 0.25)))):
        bpy.ops.mesh.primitive_uv_sphere_add(location=(fx, fy, 0.12))
        fl = bpy.context.active_object
        fl.name = f"Bunga{i}"
        fl.scale = (0.07, 0.07, 0.07)
        fl.data.materials.append(C.flat_mat(f"bunga{i}", fc))


def mirror_room(scene, no_fs, reflection=True, fade_to=0.12, sparkles=True):
    """Kamar cermin dari scene_b_v2 (dengan perbaikan v3: kalender utuh,
    lukisan diturunkan). Refleksi memudar 1.0 -> fade_to selama shot."""
    WALL = C.toon_tex_mat("dinding_krem", C.wall_setup, (0.93, 0.88, 0.76), (0.72, 0.66, 0.54), 0.42)
    WALL_D = C.flat_mat("dinding_bawah", (0.62, 0.52, 0.38))
    FLOOR = C.toon_tex_mat("lantai_kayu", C.wood_floor_setup, (0.66, 0.42, 0.20), (0.42, 0.26, 0.12), 0.42)
    WOOD = C.toon_mat("kayu_meja", (0.55, 0.38, 0.20), (0.40, 0.27, 0.13))
    WOOD_D = C.toon_mat("kayu_gelap", (0.42, 0.28, 0.15), (0.30, 0.19, 0.10))
    GOLD = C.toon_mat("kuningan", (0.95, 0.72, 0.20), (0.72, 0.52, 0.12))
    GLOW_W = C.glow_mat("lampu_hangat", (1.0, 0.85, 0.55), 2.5)
    GLOW_S = C.glow_mat("glow_sparkle", (0.75, 0.95, 1.0), 3.0)
    M_HEAD = C.image_mat("kar_kepala", os.path.join(TEX, "head2_worried.png"))
    M_TORSO = C.image_mat("kar_badan", os.path.join(TEX, "torso2_hoodie.png"))
    M_ARM = C.image_mat("kar_lengan", os.path.join(TEX, "arm.png"))
    M_LEG = C.image_mat("kar_kaki", os.path.join(TEX, "leg.png"))
    M_SPARK = C.image_mat("sparkle", os.path.join(TEX, "sparkle.png"))
    for _n in M_SPARK.node_tree.nodes:
        if _n.type == 'EMISSION':
            _n.inputs["Strength"].default_value = 2.5
    M_PIC = C.image_mat("lukisan", os.path.join(TEX, "picture_landscape.png"))
    M_CAL = C.image_mat("kalender", os.path.join(TEX, "calendar.png"))
    glass = bpy.data.materials.new("kaca_cermin")
    glass.use_nodes = True
    glass.blend_method = 'BLEND'
    bsdf = glass.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.80, 0.88, 0.95, 1)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.25
    bsdf.inputs["Alpha"].default_value = 0.15
    C.plane(scene, "Lantai", (0, 0, 0), 16, FLOOR)
    C.plane(scene, "DindingBelakang", (0, 2.4, 2.2), 12, WALL, rot=(math.radians(90), 0, 0))
    C.plane(scene, "DindingKiri", (-3.2, 0, 2.2), 12, WALL_D, rot=(math.radians(90), 0, math.radians(90)))
    C.box(scene, "Skirting", (0, 2.38, 0.12), (6, 0.05, 0.12), WOOD)
    rug = bpy.ops.mesh.primitive_circle_add(location=(0.1, 0.6, 0.005), radius=1.0, fill_type='NGON')
    rug_o = bpy.context.active_object
    rug_o.name = "Karpet"
    rug_o.scale = (1.1, 0.8, 1.0)
    rug_o.data.materials.append(C.toon_mat("karpet_merah", (0.62, 0.20, 0.18), (0.45, 0.14, 0.12)))
    # v3: lukisan diturunkan (bingkai atas v2 terpotong tepi frame)
    C.tex_plane(scene, "LukisanDinding", (1.28, 2.36, 2.92), 0.85, 0.64, M_PIC, no_fs=no_fs)
    C.box(scene, "BingkaiLukisAtas", (1.28, 2.34, 3.27), (0.90, 0.03, 0.04), GOLD, bev=0.006)
    C.box(scene, "BingkaiLukisBawah", (1.28, 2.34, 2.57), (0.90, 0.03, 0.04), GOLD, bev=0.006)
    # v3: kalender digeser kanan supaya utuh di frame (v2 "DECE" terpotong)
    C.tex_plane(scene, "Kalender", (-1.05, 2.36, 2.95), 0.55, 0.69, M_CAL, no_fs=no_fs)
    C.box(scene, "RakBukuB", (1.50, 2.30, 2.10), (0.50, 0.04, 0.03), WOOD, bev=0.008)
    for i, (bx, bc) in enumerate(((1.33, (0.62, 0.20, 0.18)), (1.43, (0.25, 0.45, 0.70)),
                                  (1.53, (0.85, 0.65, 0.20)), (1.63, (0.25, 0.55, 0.35)))):
        C.box(scene, f"BukuB{i}", (bx, 2.30, 2.28), (0.045, 0.03, 0.16),
              C.toon_mat(f"bukuB{i}", bc, tuple(v * 0.7 for v in bc)), bev=0.003)
    C.cyl(scene, "PotTanaman", (1.38, 1.05, 0.22), 0.16, 0.40,
          C.toon_mat("pot_merah", (0.65, 0.30, 0.20), (0.45, 0.20, 0.13)))
    for dx, dz in ((0, 0.55), (-0.10, 0.48), (0.10, 0.48)):
        bpy.ops.mesh.primitive_uv_sphere_add(location=(1.38 + dx, 1.05, dz))
        lf = bpy.context.active_object
        lf.name = f"Daun{dx}"
        lf.scale = (0.12, 0.12, 0.16)
        lf.data.materials.append(C.toon_mat(f"daun{dx}", (0.25, 0.55, 0.30), (0.15, 0.38, 0.20)))
    MX, MY = -0.35, 2.05
    C.box(scene, "RiasAtas", (MX, MY, 0.72), (0.75, 0.26, 0.04), WOOD, bev=0.01)
    C.box(scene, "RiasLaci", (MX, MY - 0.02, 0.58), (0.62, 0.22, 0.10), WOOD_D, bev=0.008)
    for dx in (-0.30, 0.30):
        C.box(scene, f"RiasKenop{dx}", (MX + dx, MY - 0.14, 0.58), (0.02, 0.02, 0.02), GOLD, bev=0.004)
    for dx in (-0.68, 0.68):
        C.box(scene, f"RiasKaki{dx}", (MX + dx, MY, 0.34), (0.035, 0.035, 0.34), WOOD_D, bev=0.005)
    C.box(scene, "CerminBingkaiAtas", (MX, 2.32, 2.54), (0.75, 0.03, 0.05), GOLD, bev=0.008)
    C.box(scene, "CerminBingkaiBawah", (MX, 2.32, 0.98), (0.75, 0.03, 0.05), GOLD, bev=0.008)
    C.box(scene, "CerminBingkaiKiri", (MX - 0.72, 2.32, 1.76), (0.05, 0.03, 0.80), GOLD, bev=0.008)
    C.box(scene, "CerminBingkaiKanan", (MX + 0.72, 2.32, 1.76), (0.05, 0.03, 0.80), GOLD, bev=0.008)
    C.plane(scene, "KacaCermin", (MX, 2.30, 1.76), 1.42, glass, rot=(math.radians(90), 0, 0))
    C.cyl(scene, "LampuRiasKaki", (-0.88, 2.05, 0.88), 0.03, 0.28, GOLD)
    C.cyl(scene, "LampuRiasKap", (-0.88, 2.05, 1.06), 0.14, 0.12, C.toon_mat("kap_lampu", (0.95, 0.80, 0.55), (0.75, 0.60, 0.40)))
    lamp_bulb = C.cyl(scene, "LampuRiasBohlam", (-0.88, 2.05, 1.00), 0.045, 0.07, GLOW_W)
    no_fs.objects.link(lamp_bulb)
    C.cyl(scene, "Botol1", (0.25, 2.05, 0.82), 0.035, 0.16, C.toon_mat("botol_hijau", (0.25, 0.55, 0.35), (0.15, 0.38, 0.22)))
    C.cyl(scene, "Botol2", (0.38, 2.05, 0.80), 0.03, 0.12, C.toon_mat("botol_biru", (0.30, 0.45, 0.75), (0.20, 0.32, 0.55)))
    C.box(scene, "Sisir", (0.05, 2.05, 0.76), (0.09, 0.02, 0.015), GOLD, bev=0.003)
    refs = {"mx": MX}
    if reflection:
        refl_mats = []
        refl_vals = []
        for tex_name in ("head2_worried.png", "torso2_hoodie.png", "arm_plain.png", "leg.png"):
            m, v = C.alpha_image_mat(f"refl_{tex_name}", os.path.join(TEX, tex_name))
            refl_mats.append(m)
            refl_vals.append(v)
        R_HEAD, R_TORSO, R_ARM, R_LEG = refl_mats
        refl = C.empty(scene, "RefleksiRoot", (MX, 2.36, 0))
        refl.scale = (-1, 1, 1)
        C.tex_plane(scene, "R_KakiKiri", (-0.13, 0.03, 0.525), 0.20, 1.05, R_LEG, parent=refl, no_fs=no_fs)
        C.tex_plane(scene, "R_KakiKanan", (0.13, 0.03, 0.525), 0.20, 1.05, R_LEG, parent=refl, no_fs=no_fs)
        r_arm_l = C.empty(scene, "R_BahuKiri", (-0.30, 0.015, 1.62), parent=refl)
        C.tex_plane(scene, "R_LenganKiri", (0, 0, -0.36), 0.21, 0.72, R_ARM, parent=r_arm_l, no_fs=no_fs)
        r_arm_r = C.empty(scene, "R_BahuKanan", (0.30, 0.015, 1.62), parent=refl)
        C.tex_plane(scene, "R_LenganKanan", (0, 0, -0.36), 0.21, 0.72, R_ARM, parent=r_arm_r, no_fs=no_fs)
        C.tex_plane(scene, "R_Badan", (0, 0.0, 1.34), 0.68, 0.78, R_TORSO, parent=refl, no_fs=no_fs)
        r_head = C.empty(scene, "R_LeherPivot", (0, -0.015, 1.72), parent=refl)
        C.tex_plane(scene, "R_Kepala", (0, 0, 0.37), 0.78, 0.82, R_HEAD, parent=r_head, no_fs=no_fs)
        refs["refl_vals"] = refl_vals
        refs["fade_to"] = fade_to
    sp_list = []
    if sparkles:
        SPARK_POS = [(-1.18, 2.68), (-0.75, 2.72), (-0.35, 2.70), (0.08, 2.62),
                     (-1.20, 2.10), (-1.20, 1.45), (0.45, 2.35), (0.45, 1.60), (0.12, 1.22),
                     (-0.95, 2.30), (0.30, 2.05), (-1.35, 1.85)]
        for i, (sx, sz) in enumerate(SPARK_POS):
            sp = C.tex_plane(scene, f"Sparkle{i}", (sx, 2.28, sz), 0.27, 0.27, M_SPARK, no_fs=no_fs)
            sp_list.append((sp, i * 0.7))
    refs["sparkles"] = sp_list
    return refs


def animate_sparkles(sp_list, N):
    for sp, ph in sp_list:
        for f, dz, sc in ((1, 0.0, 0.6), (max(2, N // 3), 0.12, 1.0),
                          (max(3, 2 * N // 3), 0.24, 0.7), (N, 0.36, 1.1)):
            sp.location = (0, 0, dz)
            sp.scale = (sc, sc, 1)
            sp.keyframe_insert("location", frame=f)
            sp.keyframe_insert("scale", frame=f)


def animate_fade(vals, N, fade_to, steps=((1, 1.0), (0.33, 0.55), (0.66, 0.25), (1.0, None))):
    for v in vals:
        sock = v.outputs[0]
        for frac, val in steps:
            f = max(1, min(N, int(round(frac * N)) if frac < 1 else N))
            sock.default_value = fade_to if val is None else val
            sock.keyframe_insert(data_path="default_value", frame=f)


def run_scene(scene, no_fs, FRAMES, N, tag, PROBE, TIMING):
    """Pola v2: simpan .blend, lalu TIMING (3 frame) / PROBE (1 still 25%) /
    atau render penuh per potongan 15 + resume."""
    os.makedirs(FRAMES, exist_ok=True)
    C.render_setup(scene, no_fs, probe=PROBE)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, f"timetravel_{tag}.blend"))
    print(f"SCENE_{tag.upper()}_SIAP objek:", len(bpy.data.objects))
    if TIMING:
        scene.frame_start = max(1, N // 2 - 1)
        scene.frame_end = min(N, N // 2 + 1)
        scene.render.filepath = os.path.join(FRAMES, "t_")
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        t_anim = time.time() - t0
        print(f"WAKTU_TIMING3_DETIK {t_anim:.2f}")
        print(f"WAKTU_PER_FRAME_DETIK {t_anim / 3:.3f}")
    elif PROBE:
        out_dir = os.path.join(BASE, f"out_{tag}")
        os.makedirs(out_dir, exist_ok=True)
        scene.frame_set(max(1, N // 2))
        scene.render.filepath = os.path.join(out_dir, "probe_still.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"WAKTU_PROBE_DETIK {time.time() - t0:.2f}")
    else:
        render_chunks(scene, FRAMES, N, tag)


def shift_new_objects(before, dx):
    """Geser semua objek yang dibuat setelah `before` (set bpy.data.objects)
    sejauh dx di sumbu X — untuk menaruh dua set (lab + rumah, taman + rumah)
    berdampingan dalam satu scene tanpa tumpang tindih."""
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        o.location.x += dx
    return new
