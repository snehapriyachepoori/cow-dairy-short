"""farm.py - this video's look + cast helpers (Blender 5.3, EEVEE). Import in scene.py as F.
THE LOOK (shot_plan.md A0, learned from Blueprintoon): flat cartoon colours with one soft shadow tone, bold even
warm-dark outlines on everything, a soft muted pastel world, warmer saturated heroes, light paper grain.
CAST: Quaternius CC0 rigged cow (recoloured: Holstein patches / Jersey / Brown Swiss, horns removed) and farmer.
Nothing here touches bpy at import time (sim_test.py imports scene.py without Blender)."""
import math, random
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


def setup(res=(1440, 2560), fps=60):
    """render setup in the A0 look (ink colour + width, light grain, sky)"""
    T.INK = INK
    T.RICH['shade'] = None
    sc = T.setup_render(res=res, fps=fps, freestyle=True, line_px=LINE_PX_1080 * res[0] / 1080)
    T.sky(PAL['sky'])
    N.STYLE = 'ink'
    return sc


def toon(name, col, shade=SHADE):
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
    root['breed'] = breed
    return root


def farmer(name='farmer', loc=(0, 0, 0), face_deg=0.0):
    """rigged Quaternius farmer recoloured to the cast: faded green cap, denim shirt, jeans, black muck boots"""
    rec = {'lightblue': PAL['denim'], 'brown2': PAL['jeans'], 'brown': PAL['boots'], 'skin': PAL['skin'],
           'beige': PAL['cap'], 'eyebrows': PAL['beard'], 'red': PAL['denim'], 'eye': (0.08, 0.07, 0.08)}
    root = N.load_animal(FARMER_GLB, name, height=1.8, loc=loc, face_deg=face_deg, subsurf=1)
    for o in [c for c in root.children_recursive if c.type == 'MESH']:
        for i, s in enumerate(o.material_slots):
            if not s.material: continue
            k = s.material.name.lower().split('.')[0]
            col = rec.get(k)
            if col: s.material = toon(f'farmer_{k}', col)
    return root
