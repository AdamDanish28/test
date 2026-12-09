import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import garment

PAIR = {2: 1, 3: 12, 4: 10, 5: 11, 6: 7, 13: 8, 9: 9}


def reset(res=(1280, 720), samples=48, fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.volume_bounces = 0
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.fps = fps
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = 'PNG'
    sc.render.threads_mode = 'AUTO'
    w = bpy.data.worlds.new('World'); sc.world = w
    return sc


def fabric_material(name, tex_path, interior=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    N.clear()
    out = N.new('ShaderNodeOutputMaterial')
    bsdf = N.new('ShaderNodeBsdfPrincipled')
    img = N.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(tex_path)
    img.interpolation = 'Cubic'
    img.extension = 'EXTEND'
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    L.new(uv.outputs['UV'], img.inputs['Vector'])
    # knit micro-structure: fine wave + noise bump
    tc = N.new('ShaderNodeTexCoord')
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wave = N.new('ShaderNodeTexWave'); wave.inputs['Scale'].default_value = 900
    wave.inputs['Distortion'].default_value = 2.0; wave.inputs['Detail'].default_value = 1.0
    noise = N.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 1400; noise.inputs['Detail'].default_value = 2
    L.new(mp.outputs['Vector'], wave.inputs['Vector']); L.new(mp.outputs['Vector'], noise.inputs['Vector'])
    mx = N.new('ShaderNodeMath'); mx.operation = 'ADD'
    L.new(wave.outputs['Fac'], mx.inputs[0]); L.new(noise.outputs['Fac'], mx.inputs[1])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.18; bump.inputs['Distance'].default_value = 0.0006
    L.new(mx.outputs['Value'], bump.inputs['Height'])
    L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    # mockups have baked lighting: flatten it a little, keep the colours
    hsv = N.new('ShaderNodeHueSaturation')
    hsv.inputs['Value'].default_value = 0.92; hsv.inputs['Saturation'].default_value = 1.08
    L.new(img.outputs['Color'], hsv.inputs['Color'])
    # interior (back faces) darker
    geo = N.new('ShaderNodeNewGeometry')
    dark = N.new('ShaderNodeMix'); dark.data_type = 'RGBA'
    dark.inputs['B'].default_value = (0.03, 0.03, 0.03, 1)
    L.new(geo.outputs['Backfacing'], dark.inputs['Factor'])
    L.new(hsv.outputs['Color'], dark.inputs['A'])
    # Mix node RGBA inputs are indexed; set via names A/B for colour sockets
    L.new(dark.outputs['Result'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.62
    bsdf.inputs['Sheen Weight'].default_value = 0.3
    bsdf.inputs['Sheen Roughness'].default_value = 0.4
    bsdf.inputs['Specular IOR Level'].default_value = 0.35
    L.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return mat


def make_garment(front, back=None, name='shirt', step=11, loc=(0, 0, 1.0), rot=(0, 0, 0), cloth=True,
                 wind_free=1.0, height=0.74):
    back = back or PAIR.get(front, front)
    V, F, UVc, M, FL = garment.build(f'{HERE}/../cut/{front}.png', f'{HERE}/../cut/{back}.png', height, step)
    me = bpy.data.meshes.new(name)
    # x right, y up (image) -> blender: x right, z up, y depth (front faces -y toward camera)
    Vb = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
    me.from_pydata(Vb.tolist(), [], F.tolist())
    me.update()
    uvl = me.uv_layers.new(name='UVMap')
    uvl.data.foreach_set('uv', UVc.reshape(-1))
    me.polygons.foreach_set('material_index', M)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(fabric_material(f'{name}_front', f'{HERE}/tex/{front}.png'))
    ob.data.materials.append(fabric_material(f'{name}_back', f'{HERE}/tex/{back}.png'))
    ob.location = loc; ob.rotation_euler = rot
    vg = ob.vertex_groups.new(name='pin')
    # pin weight = shape-holding strength (ghost mannequin), lower where it should flutter
    if cloth:
        cm = ob.modifiers.new('Cloth', 'CLOTH')
        s = cm.settings
        s.quality = 6
        s.mass = 0.01
        s.air_damping = 0.3
        s.tension_stiffness = 5; s.compression_stiffness = 5; s.shear_stiffness = 2; s.bending_stiffness = 0.05
        s.vertex_group_mass = 'pin'
        s.pin_stiffness = 1
        cm.collision_settings.use_collision = False
        cm.collision_settings.use_self_collision = False
        s.effector_weights.gravity = 0.3
        # shape-holding goal: firm body, soft hem/sleeves (they ripple in the wind and spring back)
        for i, fl in enumerate(FL):
            w01 = 1.0 - fl * wind_free
            vg.add([i], 0.065 + 0.2 * w01, 'REPLACE')
    sub = ob.modifiers.new('Sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    sol = ob.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.0025; sol.offset = 1
    return ob


def wind(strength=2500, loc=(-3, -2, 1.2), rot=(0, math.radians(70), math.radians(-60)), noise=3.0, f0=1, f1=400, seed=1,
         gust=0.6):
    """gusting wind: strength + direction keyframed with smooth randomness, turbulence drifting through"""
    import random
    rnd = random.Random(seed)
    bpy.ops.object.effector_add(type='WIND', location=loc, rotation=rot)
    w = bpy.context.object; w.field.noise = noise
    for f in range(f0, f1 + 9, 8):
        w.field.strength = strength * (1 - gust + gust * 2 * rnd.random())
        w.field.keyframe_insert('strength', frame=f)
        w.rotation_euler = (rot[0] + rnd.uniform(-0.25, 0.25), rot[1] + rnd.uniform(-0.25, 0.25), rot[2] + rnd.uniform(-0.3, 0.3))
        w.keyframe_insert('rotation_euler', frame=f)
    bpy.ops.object.effector_add(type='TURBULENCE', location=(-1.5, 0, 1.0))
    t = bpy.context.object; t.field.strength = strength * 0.5; t.field.size = 0.3; t.field.noise = 0.0
    t.keyframe_insert('location', frame=f0)
    t.location = (-1.5 + (f1 - f0) * 0.012, 0.3, 1.3); t.keyframe_insert('location', frame=f1)
    return w, t


def bake(ob, f0, f1):
    sc = bpy.context.scene
    cm = ob.modifiers.get('Cloth')
    if not cm: return
    pc = cm.point_cache
    pc.frame_start = f0; pc.frame_end = f1
    with bpy.context.temp_override(scene=sc, active_object=ob, point_cache=pc):
        bpy.ops.ptcache.bake(bake=True)


def area(name, loc, rot, energy, size=1.0, color=(1, 1, 1), shape='RECTANGLE', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.shape = shape
    l.size = size; l.size_y = size_y or size
    o = bpy.data.objects.new(name, l); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def camera(lens=50, dof=None, fstop=2.0):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = 36
    if dof is not None:
        c.dof.use_dof = True; c.dof.focus_distance = dof; c.dof.aperture_fstop = fstop
    o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def key_cam(cam, frame, loc, target, lens=None, focus=None):
    cam.location = loc; look_at(cam, target)
    cam.keyframe_insert('location', frame=frame); cam.keyframe_insert('rotation_euler', frame=frame)
    if lens: cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=frame)
    if focus is not None:
        cam.data.dof.focus_distance = focus; cam.data.dof.keyframe_insert('focus_distance', frame=frame)


def smooth_keys(obj, interp='BEZIER'):
    for o in [obj, getattr(obj, 'data', None)]:
        ad = getattr(o, 'animation_data', None)
        if not ad or not ad.action: continue
        for fc in getattr(ad.action, 'fcurves', []):
            for k in fc.keyframe_points:
                k.interpolation = interp


# ------------------------------------------------------------- environments
def world_color(col=(0.005, 0.005, 0.006), strength=1.0):
    w = bpy.context.scene.world; w.use_nodes = True
    bg = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else None
    if bg is None:
        N = w.node_tree.nodes; N.clear()
        o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground')
        w.node_tree.links.new(bg.outputs[0], o.inputs[0])
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength


def world_sky(sun_elev=4, sun_rot=0, strength=0.6, altitude=0, air=1.0, dust=1.0, ozone=1.0, ground=(1.4, 0.9, 0.6)):
    w = bpy.context.scene.world; w.use_nodes = True
    N = w.node_tree.nodes; N.clear(); Lk = w.node_tree.links
    o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); sky = N.new('ShaderNodeTexSky')
    for t in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try: sky.sky_type = t; break
        except Exception: pass
    sky.sun_elevation = math.radians(sun_elev); sky.sun_rotation = math.radians(sun_rot)
    for attr, v in (('altitude', altitude), ('air_density', air), ('aerosol_density', dust), ('dust_density', dust), ('ozone_density', ozone)):
        if hasattr(sky, attr): setattr(sky, attr, v)
    bg.inputs[1].default_value = strength
    # below the horizon: hazy ground colour instead of black
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ')
    Lk.new(tc.outputs['Generated'], sep.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = -0.04
    Lk.new(sep.outputs['Z'], mr.inputs['Value'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    Lk.new(mr.outputs['Result'], mix.inputs['Factor'])
    Lk.new(sky.outputs[0], mix.inputs['A'])
    mix.inputs['B'].default_value = (*ground, 1)
    Lk.new(mix.outputs['Result'], bg.inputs[0])
    Lk.new(bg.outputs[0], o.inputs[0])
    return sky


def simple_mat(name, color, rough=0.5, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    return m


def plane(name, size, loc=(0, 0, 0), mat=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    o = bpy.context.object; o.name = name
    if mat: o.data.materials.append(mat)
    return o


def studio(accent=(1.0, 0.75, 0.45)):
    world_color((0.004, 0.004, 0.005), 1)
    floor = plane('floor', 40, (0, 0, 0), simple_mat('floor', (0.012, 0.012, 0.013), rough=0.28, spec=0.6))
    # cyclorama backdrop
    bpy.ops.mesh.primitive_cylinder_add(radius=9, depth=12, location=(0, 0, 6), vertices=96)
    bd = bpy.context.object; bd.name = 'cyc'
    m = simple_mat('cyc', (0.02, 0.02, 0.022), rough=0.9); bd.data.materials.append(m)
    bd.modifiers.new('n', 'SOLIDIFY')
    # key, rim, rim, top
    area('key', (-1.6, -2.2, 2.2), Euler((math.radians(60), 0, math.radians(-35))), 260, 1.6, (1, 0.96, 0.9))
    area('rimL', (-1.6, 1.4, 1.6), Euler((math.radians(-70), math.radians(-40), 0)), 150, 0.5, accent, size_y=2.0)
    area('rimR', (1.7, 1.2, 1.7), Euler((math.radians(-70), math.radians(40), 0)), 150, 0.5, accent, size_y=2.0)
    area('top', (0, 0, 3.4), Euler((0, 0, 0)), 120, 1.2, (1, 0.95, 0.88))
    # soft glow pool behind the garment
    area('glow', (0, 3.5, 1.1), Euler((math.radians(90), 0, 0)), 140, 3.0, accent)


def render_frames(out_pattern, f0, f1, step=1):
    sc = bpy.context.scene
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        sc.render.filepath = out_pattern % f
        bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------- outdoor environments
def sun(elev, azim, strength=3.0, color=(1.0, 0.75, 0.5), angle=1.5):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = color; l.angle = math.radians(angle)
    o = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(o)
    # sun shines from direction (azim, elev): light points opposite
    o.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim + 180)))
    return o


def noise_mat(name, c1, c2, scale=8, rough=0.8, bump=0.3, detail=6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    b = N['Principled BSDF']
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    cr = N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L.new(nz.outputs['Fac'], cr.inputs['Fac']); L.new(cr.outputs['Color'], b.inputs['Base Color'])
    fine = N.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = scale * 60
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
    L.new(fine.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    return m


def beach(sun_elev=3.5, sun_az=0):
    """sun sets over the sea in front of camera (+Y is 'behind the garment' = toward the horizon)"""
    world_sky(sun_elev, sun_az, strength=0.16, air=2.5, dust=5.0, ozone=2.0)
    sun(sun_elev, sun_az, 2.6, (1.0, 0.55, 0.3), 1.0)
    # ocean
    bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -0.6))
    sea = bpy.context.object; sea.name = 'sea'
    oc = sea.modifiers.new('ocean', 'OCEAN')
    oc.geometry_mode = 'GENERATE'; oc.size = 1.0; oc.spatial_size = 120; oc.resolution = 9
    oc.repeat_x = 3; oc.repeat_y = 3; oc.wave_scale = 0.35; oc.choppiness = 0.8; oc.wind_velocity = 9
    sea.location = (-180, 30, -0.4)
    oc.time = 1.0; oc.keyframe_insert('time', frame=1); oc.time = 1.0 + 400 / 30 * 0.6; oc.keyframe_insert('time', frame=400)
    wm = simple_mat('water', (0.005, 0.012, 0.025), rough=0.12, spec=0.5); sea.data.materials.append(wm)
    # sand
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 4, -0.38))
    sand = bpy.context.object; sand.name = 'sand'
    sand.data.materials.append(noise_mat('sand', (0.42, 0.30, 0.20), (0.62, 0.47, 0.33), scale=2, rough=0.9, bump=0.4))
    sm = sand.modifiers.new('sub', 'SUBSURF'); sm.subdivision_type = 'SIMPLE'; sm.levels = 4; sm.render_levels = 6
    tex = bpy.data.textures.new('dunes', 'CLOUDS'); tex.noise_scale = 3
    dm = sand.modifiers.new('disp', 'DISPLACE'); dm.texture = tex; dm.strength = 0.25
    # sand ends at the shoreline ~ 9 m behind the garment
    bpy.ops.object.mode_set(mode='OBJECT')
    sand.scale = (1, 0.35, 1); sand.location = (0, -2, -0.42)


def hills(sun_elev=7, sun_az=35):
    world_sky(sun_elev, sun_az, strength=0.18, air=2.0, dust=4.0, ozone=1.5)
    sun(sun_elev, sun_az, 2.8, (1.0, 0.62, 0.38), 1.5)
    gm = noise_mat('grass', (0.012, 0.045, 0.006), (0.06, 0.13, 0.02), scale=0.8, rough=0.95, bump=0.6)
    add_haze(gm, (0.85, 0.58, 0.42), 10, 900, 0.75)
    for i, (y, sc_, st, z) in enumerate([(14, 30, 4.0, -4.5), (70, 130, 20, -16), (420, 1200, 90, -40)]):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, z))
        p = bpy.context.object; p.name = f'hill{i}'; p.scale = (sc_ * 2.5, sc_, 1)
        bpy.ops.object.transform_apply(scale=True)
        sm = p.modifiers.new('sub', 'SUBSURF'); sm.subdivision_type = 'SIMPLE'; sm.levels = 6; sm.render_levels = 7
        tex = bpy.data.textures.new(f'h{i}', 'CLOUDS'); tex.noise_scale = sc_ * 0.4; tex.noise_depth = 1
        dm = p.modifiers.new('disp', 'DISPLACE'); dm.texture = tex; dm.strength = st; dm.texture_coords = 'GLOBAL'
        p.data.materials.append(gm)
        p.modifiers.new('smooth', 'SMOOTH')
    # ground directly under/behind the garment
    bpy.ops.mesh.primitive_uv_sphere_add(radius=14, location=(0, 0, -14.6), segments=64, ring_count=32)
    g = bpy.context.object; g.data.materials.append(gm)
    bpy.ops.object.shade_smooth()


def sky_clouds(sun_elev=8, sun_az=20):
    world_sky(sun_elev, sun_az, strength=0.2, altitude=2500, air=1.8, dust=2.0, ozone=1.5)
    sun(sun_elev, sun_az, 2.8, (1.0, 0.72, 0.5), 1.0)
    # sea of clouds far below: emissive/translucent procedural layer
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -40))
    p = bpy.context.object; p.scale = (3000, 3000, 1)
    m = bpy.data.materials.new('cloudsea'); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent')
    mix = N.new('ShaderNodeMixShader'); nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 12; nz.inputs['Roughness'].default_value = 0.62
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[1].position = 0.62
    L.new(nz.outputs['Fac'], cr.inputs['Fac'])
    col = N.new('ShaderNodeValToRGB'); col.color_ramp.elements[0].color = (0.75, 0.68, 0.78, 1); col.color_ramp.elements[1].color = (1.0, 0.9, 0.85, 1)
    L.new(nz.outputs['Fac'], col.inputs['Fac'])
    L.new(col.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.8
    L.new(cr.outputs['Color'], mix.inputs['Fac']); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs['Surface'])
    p.data.materials.append(m)


def studio_color(accent):
    studio(accent)


def add_haze(mat, color, near, far, strength=1.0):
    """aerial perspective: blend the surface toward a glowing haze colour with camera distance"""
    N = mat.node_tree.nodes; L = mat.node_tree.links
    out = N['Material Output']; b = N['Principled BSDF']
    cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = near; mr.inputs['From Max'].default_value = far
    L.new(cd.outputs['View Distance'], mr.inputs['Value'])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.6
    L.new(mr.outputs['Result'], pw.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = strength
    mx = N.new('ShaderNodeMixShader')
    L.new(pw.outputs[0], mx.inputs['Fac']); L.new(b.outputs['BSDF'], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])


def fill_light(cam, energy=60, color=(1.0, 0.85, 0.7), size=1.5):
    """soft reflector that travels with the camera"""
    l = bpy.data.lights.new('fill', 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new('fill', l); bpy.context.collection.objects.link(o)
    o.parent = cam; o.location = (-0.6, 0.4, 0.2); o.rotation_euler = (0, math.radians(-10), 0)
    return o
