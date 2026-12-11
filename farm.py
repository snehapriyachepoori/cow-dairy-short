"""farm.py - this video's look + cast helpers (Blender 5.3, EEVEE). Import in scene.py as F.
THE LOOK (shot_plan.md A0, learned from Blueprintoon): flat cartoon colours with one soft shadow tone, bold even
warm-dark outlines on everything, a soft muted pastel world, warmer saturated heroes, light paper grain.
CAST: Quaternius CC0 rigged cow (recoloured: Holstein patches / Jersey / Brown Swiss, horns removed) and farmer.
Nothing here touches bpy at import time (sim_test.py imports scene.py without Blender)."""
import math, random
from mathutils import Vector
try:
    import bpy, bmesh
    import toon as T, nature as N
except ImportError:
    bpy = bmesh = T = N = None

INK = (0.165, 0.141, 0.149)              # #2A2426 warm near-black
SHADE = 0.86                             # light shadow tone (flat look)
LINE_PX_1080 = 2.2                       # outline width at 1080 px wide (scaled with the render width)
HEX = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
PAL = {  # shot_plan.md A5 (updated)
    'sky': HEX('#BFE3E0'), 'grass': HEX('#9CC58A'), 'grass_deep': HEX('#7FB06E'), 'barn_red': HEX('#C0574A'),
    'cream': HEX('#F4EBD7'), 'wood': HEX('#D9B27C'), 'concrete': HEX('#CFC8BC'), 'concrete_wet': HEX('#A49D92'),
    'sand': HEX('#EBD3A0'), 'steel': HEX('#D5DCE0'), 'digester': HEX('#5E8C61'), 'corn': HEX('#7FB06E'),
    'tassel': HEX('#E8C468'), 'hol_black': HEX('#2B2B30'), 'hol_white': HEX('#F6F2EA'), 'muzzle': HEX('#E9A3A0'),
    'jersey': HEX('#C98B4E'), 'jersey_dark': HEX('#8A5A33'), 'swiss': HEX('#8F857C'), 'swiss_light': HEX('#C9C0B5'),
    'tag': HEX('#F5C518'), 'cap': HEX('#3C7A3C'), 'denim': HEX('#4A6FA5'), 'jeans': HEX('#34507A'),
    'boots': HEX('#2B2B30'), 'skin': HEX('#E8B894'), 'beard': HEX('#6B4A33'), 'red_x': HEX('#E04A3A'),
    'ghost': HEX('#C6F21E'), 'hoof': HEX('#4A4038'), 'trunk': HEX('#8A6A4E'), 'leaf': HEX('#7FB06E'),
    'leaf_light': HEX('#A9CF8F'), 'hill': HEX('#B5D3A0'), 'hill_far': HEX('#CFE3C6'), 'gravel': HEX('#D8CDBA'),
}


# LOOK: 'toy' = rich toy-model 3D (saturated colours, soft glossy shading, real light, no outlines), chosen by the
# user on 11 Dec 2026 after look gate 1; 'flat' = the A0 Blueprintoon flat pastel + bold ink look.
# 'rabbit' = the approved rabbit-hutch Short look (toon.py defaults: bright saturated colours, 2-tone shade 0.72,
# thin black ink lines, paper grain), chosen by the user on 11 Dec 2026 after rejecting 'flat' and 'toy'.
LOOK = 'rabbit'
RABBIT = {  # bright palette (the older shot_plan.md A5 list + the rabbit garden), sRGB
    'sky': HEX('#8EC9F0'), 'grass': HEX('#6DBE45'), 'grass_deep': HEX('#58A83A'), 'hill': HEX('#7CC85A'),
    'hill_far': HEX('#A8DA8A'), 'cream': HEX('#F7F5F0'), 'barn_red': HEX('#B22222'), 'leaf': HEX('#58A83A'),
    'leaf_light': HEX('#7BC74F'), 'trunk': HEX('#7A5233'), 'hol_black': HEX('#222226'), 'hol_white': HEX('#F7F5F0'),
    'muzzle': HEX('#EE9A9A'), 'jersey': HEX('#C98B4E'), 'jersey_dark': HEX('#7E4E28'), 'swiss': HEX('#8C7F73'),
    'swiss_light': HEX('#C8BDB0'), 'cap': HEX('#3C7A3C'), 'denim': HEX('#4A6FA5'), 'jeans': HEX('#34507A'),
    'boots': HEX('#1E1E22'), 'skin': HEX('#EDB48E'), 'tag': HEX('#F5C518'),
}
if LOOK == 'rabbit': PAL.update(RABBIT); SHADE = 0.72
TOY = {  # saturated toy-model palette (sRGB), overrides PAL in the toy look
    'sky': HEX('#7EC8F2'), 'grass': HEX('#4FA23C'), 'grass_deep': HEX('#3A8A30'), 'hill': HEX('#6DB34F'),
    'hill_far': HEX('#9CCF7E'), 'cream': HEX('#FFF7E6'), 'leaf': HEX('#4FA83D'), 'leaf_light': HEX('#7CC653'),
    'trunk': HEX('#7A5032'), 'barn_red': HEX('#C8302A'), 'hol_black': HEX('#1E1E22'), 'hol_white': HEX('#FAFAF7'),
    'muzzle': HEX('#F29C9C'), 'jersey': HEX('#C97A35'), 'jersey_dark': HEX('#7A4520'), 'swiss': HEX('#8A7A6C'),
    'swiss_light': HEX('#C4B8AA'), 'cap': HEX('#3E8A3A'), 'denim': HEX('#4C7CC4'), 'jeans': HEX('#2C4A80'),
    'boots': HEX('#1C1C20'), 'skin': HEX('#EDB48E'), 'hoof': HEX('#3A302A'), 'tag': HEX('#FFC81A'),
}
if LOOK == 'toy': PAL.update(TOY)


def setup(res=(1440, 2560), fps=60):
    """render setup in the chosen LOOK (toy: warm sun, sky fill, no outlines; flat: ink colour + width, grain)"""
    if LOOK == 'toy':
        T.HULL = False
        sc = T.setup_render(res=res, fps=fps, freestyle=False)
        T.sky(PAL['sky'])
        sun = bpy.data.objects['sun']; sun.data.energy = 4.0; sun.data.angle = math.radians(4)
        sun.data.color = (1.0, 0.95, 0.86)
        amb = [n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'][1]       # soft blue sky fill
        amb.inputs[0].default_value = (*T.lin((0.90, 0.93, 1.0)), 1); amb.inputs[1].default_value = 0.6
        sc.eevee.taa_render_samples = 32
        for a, v in (('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 8)):
            try: setattr(sc.eevee, a, v)
            except Exception: pass
        N.STYLE = 'soft'
        return sc
    if LOOK == 'rabbit':                              # toon.py defaults, exactly as in the rabbit Short
        sc = T.setup_render(res=res, fps=fps, freestyle=True, line_px=1.6 * res[0] / 1080)
        T.sky(PAL['sky']); N.STYLE = 'ink'
        return sc
    T.INK = INK
    T.RICH['shade'] = None
    sc = T.setup_render(res=res, fps=fps, freestyle=True, line_px=LINE_PX_1080 * res[0] / 1080)
    T.sky(PAL['sky'])
    N.STYLE = 'ink'
    return sc


def toy(name, col, rough=0.38, coat=0.3):
    """toy-model material: saturated base colour, soft gloss, a thin clear coat (painted vinyl / plastic)"""
    if name in T.MAT: return T.MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    _toy_bsdf(m.node_tree.nodes['Principled BSDF'], rough, coat).inputs['Base Color'].default_value = (*T.lin(col), 1)
    T.MAT[name] = m; return m


def _toy_bsdf(b, rough=0.38, coat=0.3):
    b.inputs['Roughness'].default_value = rough
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.2
    return b


def toon(name, col, shade=SHADE):
    if LOOK == 'toy': return toy(name, col)
    if LOOK == 'rabbit': return T.toon(name, col, shade=shade)
    return T.toon(name, col, shade=shade, grain=0.012)


# ------------------------------------------------------------------ patterned toon (Holstein patches etc.)
def toon_mask(name, col_a, col_b, scale=1.6, thresh=0.52, shade=SHADE, warp=0.6, unit=1.0):
    """Flat 2-tone toon whose base colour switches between col_a and col_b by a big soft-edged noise mask in
    object space, offset per object (Object Info Random), so every cow gets its own patches.
    unit = metres per object-space unit (the rigged glb mesh lives in tiny units under a x100 armature)."""
    if name in T.MAT: return T.MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); oi = nt.nodes.new('ShaderNodeObjectInfo')
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'ADD'
    sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = 37.0
    us = nt.nodes.new('ShaderNodeVectorMath'); us.operation = 'SCALE'; us.inputs[3].default_value = unit
    L(tc.outputs['Object'], us.inputs[0])
    L(oi.outputs['Random'], sc.inputs[0]); L(us.outputs[0], off.inputs[0]); L(sc.outputs[0], off.inputs[1])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 1.5; nz.inputs['Roughness'].default_value = 0.45
    if 'Distortion' in nz.inputs: nz.inputs['Distortion'].default_value = warp
    L(off.outputs[0], nz.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeValToRGB'); st.color_ramp.interpolation = 'CONSTANT'
    e = st.color_ramp.elements; e[0].position = 0.0; e[0].color = (*T.lin(col_a), 1)
    e[1].position = thresh; e[1].color = (*T.lin(col_b), 1)
    L(nz.outputs['Fac'], st.inputs[0])
    if LOOK == 'toy':
        b = _toy_bsdf(nt.nodes.new('ShaderNodeBsdfPrincipled'), rough=0.5, coat=0.15)
        L(st.outputs[0], b.inputs['Base Color'])
        out = nt.nodes.new('ShaderNodeOutputMaterial'); L(b.outputs[0], out.inputs[0])
        T.MAT[name] = m; return m
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); s2r = nt.nodes.new('ShaderNodeShaderToRGB'); L(dif.outputs[0], s2r.inputs[0])
    sh = nt.nodes.new('ShaderNodeValToRGB'); sh.color_ramp.interpolation = 'CONSTANT'
    se = sh.color_ramp.elements; se[0].position = 0.0; se[0].color = (shade * 0.92, shade * 0.88, shade, 1)
    se[1].position = 0.32; se[1].color = (1, 1, 1, 1)
    L(s2r.outputs[0], sh.inputs[0])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1
    L(st.outputs[0], mul.inputs['A']); L(sh.outputs[0], mul.inputs['B'])
    em = nt.nodes.new('ShaderNodeEmission'); L(mul.outputs['Result'], em.inputs[0])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs[0])
    T.MAT[name] = m; return m


# ------------------------------------------------------------------ cows
COW_GLB = 'assets/models/cow.glb'
FARMER_GLB = 'assets/models/farmer.glb'
COW_H = 1.45                    # Holstein ~1.45-1.5 m at the hips; the model's height is its highest point


def _strip_material(o, mat_name):
    """delete the faces that use a material (the horns): US dairy cows have no horns"""
    idx = [i for i, s in enumerate(o.material_slots) if s.material and mat_name.lower() in s.material.name.lower()]
    if not idx: return
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in idx], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(o.data); bm.free()


def breed_mats(breed, tag, unit=1.0):
    if breed == 'holstein':
        body = toon_mask(f'hol_body_{tag}', PAL['hol_white'], PAL['hol_black'], scale=1.5, thresh=0.53, unit=unit)
    elif breed == 'jersey':
        body = toon_mask(f'jer_body_{tag}', PAL['jersey'], PAL['jersey_dark'], scale=0.7, thresh=0.72, warp=0.2, unit=unit)
    else:
        body = toon_mask(f'bsw_body_{tag}', PAL['swiss'], PAL['swiss_light'], scale=0.8, thresh=0.75, warp=0.2, unit=unit)
    return {'main_light': body, 'main': body,
            'muzzle': toon('cow_muzzle', PAL['muzzle'] if breed == 'holstein' else PAL['hol_black']),
            'hooves': toon('cow_hoof', PAL['hoof']), 'eye_black': toon('cow_eye_black', (0.08, 0.07, 0.08)),
            'eye_white': toon('cow_eye_white', (0.97, 0.96, 0.94))}


def cow(name, breed='holstein', loc=(0, 0, 0), face_deg=0.0, size=1.0, tag=None):
    """rigged Quaternius cow at real size, recoloured to a breed, horns removed, ear tags added.
    Returns the root empty (T.O[name]); animate with N.play(root, t, [('Walk', t0, t1), ...])."""
    root = N.load_animal(COW_GLB, name, height=COW_H * size, loc=loc, face_deg=face_deg, subsurf=1)
    meshes = [c for c in root.children_recursive if c.type == 'MESH']
    bpy.context.view_layer.update()
    unit = max(meshes, key=lambda o: len(o.data.vertices)).matrix_world.to_scale().x / size   # metres per unit
    mats = breed_mats(breed, tag or breed, unit)
    for o in meshes:
        _strip_material(o, 'Horns')
        for s in o.material_slots:
            if not s.material: continue
            k = s.material.name.lower().split('.')[0]
            s.material = mats.get(k, mats['main'])
    cow_face(root, size)
    root['breed'] = breed
    return root


def _on_bone(o, arm, bone):
    """parent o to a bone, keeping its world placement"""
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone
    bpy.context.view_layer.update(); o.matrix_world = mw


def cow_face(root, size=1.0):
    """Readable cartoon face on the imported cow (shot_plan B1b: big readable eyes, expressive face):
    white eyeballs with a dark outline, black pupils + highlights (T.O[name+'_pupilL'/'R'] for glances,
    T.O[name+'_eyeL'/'R'] for blinks), two dark nostrils and a mouth line, all on the Head bone."""
    name = root.name; arm = bpy.data.objects[root['arm']]; body = bpy.data.objects[root['mesh']]
    bpy.context.view_layer.update()
    R3 = root.matrix_world.to_3x3().normalized()
    side = R3 @ Vector((1, 0, 0)); fwd = R3 @ Vector((0, -1, 0)); up = Vector((0, 0, 1))
    def pts(key):
        ids = [i for i, sl in enumerate(body.material_slots) if sl.material and key in sl.material.name]
        vs = {v for p in body.data.polygons if p.material_index in ids for v in p.vertices}
        return [body.matrix_world @ body.data.vertices[v].co for v in vs]
    eye = pts('eye_black'); mz = pts('muzzle')
    if not eye or not mz: return
    c0 = sum(eye, Vector()) / len(eye); k = size
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); W = body.matrix_world; Wi = W.inverted()
    def hit(origin, d):
        """point where a ray from origin along d meets the smoothed body (world space)"""
        ok, loc, _, _ = ev.ray_cast(Wi @ origin, (Wi.to_3x3() @ d).normalized(), depsgraph=dg)
        return W @ loc if ok else None
    white = toon('cow_eyeball', (0.98, 0.98, 0.96)); black = toon('cow_pupil', (0.05, 0.04, 0.05))
    shine = T.MAT.get('cow_shine') or N.glow('cow_shine', (1, 1, 1), 1.0); dark = toon('cow_nostril', (0.30, 0.12, 0.13))
    rz = root.rotation_euler.z
    for sd, tag in ((1, 'R'), (-1, 'L')):
        grp = [p for p in eye if (p - c0).dot(side) * sd > 0]
        if not grp: continue
        c = sum(grp, Vector()) / len(grp)
        h = hit(c + side * sd * 0.4 * k, -side * sd) or c
        ball = T.sphere(f'{name}_eye{tag}', 0.040 * k, h - side * sd * 0.016 * k, white)
        pup = T.sphere(f'{name}_pupil{tag}', 0.022 * k, h + side * sd * 0.012 * k + fwd * 0.014 * k, black)
        hi = T.sphere(f'{name}_shine{tag}', 0.0075 * k, h + side * sd * 0.030 * k + fwd * 0.020 * k + up * 0.010 * k, shine)
        T.ink(ball, 0.003 * k)
        for o in (ball, pup, hi): _on_bone(o, arm, 'Head')
    head = [p for p in mz if p.z > c0.z - 0.5 * k]                      # the muzzle (not the udder)
    tip = max(head, key=lambda p: p.dot(fwd)); low = min(p.z for p in head)
    def front(lat, z):
        o = tip + fwd * 0.4 * k + side * lat; o.z = z
        return hit(o, -fwd)
    for sd, tag in ((1, 'R'), (-1, 'L')):
        q = front(sd * 0.036 * k, tip.z - 0.022 * k)
        if q is None: continue
        n = T.sphere(f'{name}_nostril{tag}', 0.020 * k, q - fwd * 0.003 * k, dark, scale=(0.75, 0.4, 0.55))
        n.rotation_euler = (0, 0, rz); _on_bone(n, arm, 'Head')
    zm = low + 0.30 * (tip.z - low)                                      # mouth: a gentle smile on the lower muzzle
    P = [front(l * k, zm + (l / 0.045) ** 2 * 0.010 * k) for l in (-0.045, -0.022, 0.0, 0.022, 0.045)]
    P = [q + fwd * 0.003 * k for q in P if q is not None and (q - tip).dot(fwd) > -0.06 * k]   # only the muzzle front
    if len(P) >= 3:
        cu = bpy.data.curves.new(f'{name}_mouth', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = 0.0045 * k; cu.bevel_resolution = 2; cu.use_fill_caps = True
        sp = cu.splines.new('NURBS'); sp.points.add(len(P) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for i, q in enumerate(P): sp.points[i].co = (*q, 1)
        cu.materials.append(dark)
        mo = bpy.data.objects.new(f'{name}_mouth', cu); bpy.context.scene.collection.objects.link(mo); T.O[mo.name] = mo
        _on_bone(mo, arm, 'Head')


def farmer(name='farmer', loc=(0, 0, 0), face_deg=0.0):
    """rigged Quaternius farmer recoloured to the cast: faded green cap, denim shirt, jeans, black muck boots"""
    # slot names are reused across the model's meshes, so map per mesh (checked by face height on the T-pose):
    # Body: brown = shirt + sleeves, lightblue = overall bib, beige = rolled cuffs; Head: beige = cap, red = cap band,
    # eyebrows = brows + beard; Feet: brown/brown2 = boot / sole; Pants: lightblue = jeans
    rec = {'body': {'brown': PAL['denim'], 'lightblue': PAL['jeans'], 'beige': PAL['denim'], 'skin': PAL['skin']},
           'head': {'skin': PAL['skin'], 'beige': PAL['cap'], 'red': tuple(c * 0.75 for c in PAL['cap']),
                    'eyebrows': PAL['beard'], 'eye': (0.08, 0.07, 0.08)},
           'feet': {'brown': PAL['boots'], 'brown2': PAL['boots']}, 'pants': {'lightblue': PAL['jeans']}}
    root = N.load_animal(FARMER_GLB, name, height=1.8, loc=loc, face_deg=face_deg, subsurf=1)
    for o in [c for c in root.children_recursive if c.type == 'MESH']:
        part = next((p for p in rec if p in o.name.lower()), None)
        for i, s in enumerate(o.material_slots):
            if not s.material or not part: continue
            k = s.material.name.lower().split('.')[0]
            col = rec[part].get(k)
            if col: s.material = toon(f'farmer_{part}_{k}', col)
    return root
