# Helper bersama tes Blender Time Travel — adaptasi pola monalisa_25d (terbukti),
# ditambah: bayangan lembut EEVEE (ON), tekstur prosedural detail di lantai/dinding,
# material toon-bertekstur, dan kaca semi-transparan untuk cermin.
import bpy
import math
import os

BASE = os.path.expanduser("~/workspace/siberuang-clips/blender-timetravel")
TEX = os.path.join(BASE, "textures")


def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for item in list(coll):
            coll.remove(item)
    scene = bpy.context.scene
    no_fs = bpy.data.collections.new("TanpaFreestyle")
    scene.collection.children.link(no_fs)
    return scene, no_fs


def toon_mat(name, lit, shadow, threshold=0.38):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1, 1, 1, 1)
    diff.inputs["Roughness"].default_value = 1.0
    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*shadow, 1.0)
    ramp.color_ramp.elements[1].position = threshold
    ramp.color_ramp.elements[1].color = (*lit, 1.0)
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])
    nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def toon_tex_mat(name, tex_setup, lit, shadow, threshold=0.38):
    """Toon 2-tone dengan warna diffuse dari tekstur prosedural (detail)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Roughness"].default_value = 1.0
    coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_setup(nt, coord, diff)
    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = 'CONSTANT'
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*shadow, 1.0)
    ramp.color_ramp.elements[1].position = threshold
    ramp.color_ramp.elements[1].color = (*lit, 1.0)
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])
    nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def wood_floor_setup(nt, coord, diff):
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Color1"].default_value = (0.66, 0.42, 0.20, 1)
    brick.inputs["Color2"].default_value = (0.55, 0.33, 0.15, 1)
    brick.inputs["Mortar"].default_value = (0.16, 0.10, 0.05, 1)
    brick.inputs["Scale"].default_value = 1.4
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Brick Width"].default_value = 1.6
    brick.inputs["Row Height"].default_value = 0.22
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Roughness"].default_value = 0.8
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.35
    nt.links.new(coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs[1])
    nt.links.new(noise.outputs["Fac"], mix.inputs[2])
    nt.links.new(mix.outputs["Color"], diff.inputs["Color"])


def wall_setup(nt, coord, diff):
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.5
    noise.inputs["Detail"].default_value = 2.5
    noise.inputs["Roughness"].default_value = 0.7
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.82, 0.76, 0.64, 1)
    ramp.color_ramp.elements[1].color = (0.93, 0.88, 0.76, 1)
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], diff.inputs["Color"])


def flat_mat(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1.0)
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def glow_mat(name, color, strength=2.0):
    return flat_mat(name, color) if strength == 1.0 else _glow(name, color, strength)


def _glow(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1.0)
    emit.inputs["Strength"].default_value = strength
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def blob_mat():
    m = bpy.data.materials.new("bayangan_blob")
    m.use_nodes = True
    m.blend_method = 'BLEND'
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.03, 1)
    bsdf.inputs["Alpha"].default_value = 0.30
    bsdf.inputs["Roughness"].default_value = 1.0
    return m


def image_mat(name, path):
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'sRGB'
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = 'BLEND'
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = 'Linear'
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def image_mat_opaque(name, path):
    """Bidang bertekstur OPAQUE (emission saja, tanpa transparent-mix).
    WAJIB untuk bidang latar besar (langit): image_mat BLEND di-sort EEVEE
    berdasarkan origin objek — dan tex_plane memanggang lokasi ke (0,0,0)
    sehingga langit (origin di titik dunia 0,0,0) ter-sort LEBIH DEKAT dari
    karakter lalu menimpa/menghapus mereka di transparent pass (terbukti di
    F1: kepala Kamu hilang). sky.png memang opaque (RGB, tanpa alpha),
    jadi tampilan identik, hanya sorting yang benar."""
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'sRGB'
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = 'OPAQUE'
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = 'Linear'
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def alpha_image_mat(name, path):
    """Bidang bertekstur dengan alpha material yang bisa dianimasikan (untuk refleksi memudar)."""
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = 'sRGB'
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = 'BLEND'
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = 'Linear'
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    math_mul = nt.nodes.new("ShaderNodeMath")
    math_mul.operation = 'MULTIPLY'
    val = nt.nodes.new("ShaderNodeValue")
    val.outputs[0].default_value = 1.0
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], math_mul.inputs[0])
    nt.links.new(val.outputs[0], math_mul.inputs[1])
    nt.links.new(math_mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m, val


def bevel(o, w=0.008, seg=2):
    mod = o.modifiers.new("Bevel", 'BEVEL')
    mod.width = w
    mod.segments = seg
    return o


def box(scene, name, loc, scale, material, rot=(0, 0, 0), bev=0.006):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bev:
        bevel(o, bev)
    if material:
        o.data.materials.append(material)
    return o


def cyl(scene, name, loc, radius, depth, material, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot,
                                        radius=radius, depth=depth, vertices=verts)
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    return o


def plane(scene, name, loc, size, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot, size=size)
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.append(material)
    return o


def torus(scene, name, loc, major, minor, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot,
                                     major_radius=major, minor_radius=minor)
    o = bpy.context.active_object
    o.name = name
    for p in o.data.polygons:
        p.use_smooth = True
    if material:
        o.data.materials.append(material)
    return o


def blob_shadow(scene, name, loc, scale):
    bpy.ops.mesh.primitive_circle_add(location=loc, radius=1.0, fill_type='NGON')
    o = bpy.context.active_object
    o.name = name
    o.scale = (scale[0], scale[1], 1.0)
    o.data.materials.append(blob_mat())
    return o


def tex_plane(scene, name, loc, w, h, material, parent=None, no_fs=None):
    bpy.ops.mesh.primitive_plane_add(location=loc, rotation=(math.radians(90), 0, 0), size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    if material:
        o.data.materials.append(material)
    if parent:
        o.parent = parent
    if no_fs is not None:
        no_fs.objects.link(o)
    return o


def empty(scene, name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


def make_camera(scene, loc, rot, lens=38):
    cam_data = bpy.data.cameras.new("Kamera")
    cam = bpy.data.objects.new("Kamera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam_data.lens = lens
    cam.location = loc
    cam.rotation_euler = rot
    return cam, cam_data


def lighting(scene, sun_energy=2.8, world_strength=0.7, sun_rot=(55, -18, -28)):
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (1.0, 0.97, 0.90, 1.0)
    bg.inputs["Strength"].default_value = world_strength
    sun_data = bpy.data.lights.new("SunToon", 'SUN')
    sun_data.energy = sun_energy
    sun_data.color = (1.0, 0.96, 0.88)
    sun_data.use_shadow = True
    sun_data.shadow_soft_size = 0.6
    sun = bpy.data.objects.new("SunToon", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(sun_rot[0]), math.radians(sun_rot[1]), math.radians(sun_rot[2]))
    return sun


def render_setup(scene, no_fs, probe=False):
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    eevee = scene.eevee
    eevee.taa_render_samples = 4
    eevee.use_gtao = False
    eevee.use_soft_shadows = True
    eevee.use_shadows = True
    eevee.use_bloom = True
    eevee.bloom_threshold = 1.2
    eevee.bloom_intensity = 0.25
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 25 if probe else 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.use_file_extension = True
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.render.use_freestyle = True
    view_layer = scene.view_layers[0]
    view_layer.use_freestyle = True
    fs = view_layer.freestyle_settings
    fs.mode = 'EDITOR'
    lineset = fs.linesets.active
    if lineset is None:
        lineset = fs.linesets.new("Tinta")
    lineset.select_silhouette = True
    lineset.select_crease = True
    lineset.select_border = True
    lineset.select_material_boundary = False
    lineset.select_contour = True
    lineset.select_external_contour = True
    lineset.select_by_collection = True
    lineset.collection = no_fs
    lineset.collection_negation = 'EXCLUSIVE'
    linestyle = lineset.linestyle
    linestyle.color = (0.02, 0.02, 0.03)
    linestyle.thickness = 4.0
    linestyle.alpha = 1.0
    linestyle.use_chaining = True


def build_character(scene, no_fs, mats, root_loc, head_tex="head_worried.png"):
    """Karakter 2.5D lapisan bidang bertekstur (pola monalisa_25d)."""
    M_HEAD, M_TORSO, M_ARM, M_LEG = mats
    char = empty(scene, "KamuRoot", root_loc)
    tex_plane(scene, "KakiKiri", (-0.13, 0.03, 0.525), 0.20, 1.05, M_LEG, parent=char, no_fs=no_fs)
    tex_plane(scene, "KakiKanan", (0.13, 0.03, 0.525), 0.20, 1.05, M_LEG, parent=char, no_fs=no_fs)
    arm_l_piv = empty(scene, "BahuKiri", (-0.30, 0.015, 1.62), parent=char)
    tex_plane(scene, "LenganKiri", (0, 0, -0.36), 0.21, 0.72, M_ARM, parent=arm_l_piv, no_fs=no_fs)
    arm_r_piv = empty(scene, "BahuKanan", (0.30, 0.015, 1.62), parent=char)
    tex_plane(scene, "LenganKanan", (0, 0, -0.36), 0.21, 0.72, M_ARM, parent=arm_r_piv, no_fs=no_fs)
    tex_plane(scene, "Badan", (0, 0.0, 1.34), 0.68, 0.78, M_TORSO, parent=char, no_fs=no_fs)
    head_piv = empty(scene, "LeherPivot", (0, -0.015, 1.72), parent=char)
    tex_plane(scene, "Kepala", (0, 0, 0.37), 0.78, 0.82, M_HEAD, parent=head_piv, no_fs=no_fs)
    blob_shadow(scene, "BlobKarakter", (root_loc[0], root_loc[1], 0.006), (0.42, 0.30))
    return char, head_piv, arm_l_piv, arm_r_piv
