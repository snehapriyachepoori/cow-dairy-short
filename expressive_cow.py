"""expressive_cow.py — Pixar/bru3D Expressive Face Rig + High-Contrast Upgrade for rigged CC0 cow.glb.

Attaches a pure-metre Head Anchor (COPY_LOCATION + COPY_ROTATION to AnimalArmature/Head) so every
expressive facial element moves 100% locked to the cow's skeletal NLA animations (Idle, Walk, Eating,
Idle_Headlow, Gallop, HitReact):
  - Right-handed orthonormal Head basis (X=right, Y=fwd, Z=up guaranteed pointing toward world +Z!)
  - Enlarged glossy white sclera eyeballs + dark espresso pupils + pinned white sparkle highlights
  - Clean upper & lower hemisphere eyelids + bold expressive comic eyebrows
  - 5 keyframed expression presets: 'normal', 'panic', 'skeptical', 'tired', 'bliss'
  - Panting pink tongue at muzzle tip + 3D cyan sweat droplets (for July heat)
  - Yellow ear tags (#101) hanging cleanly beneath the real ears
  - Floating comic '!' / '?' reaction badges ABOVE the head facing the camera
  - Locked clean white face on hero Daisy so eyes & brows always have 100% contrast
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
import toon as T
import nature as N
import farm as F

RIGS = {}


def setup_high_contrast(res=(1440, 2560), fps=60):
    """High-contrast bru3D comic-ink render setup: bright saturated colors, shade=0.74,
    warm sunlit key from camera-side + cool sky rim light so white Holsteins POP off every set."""
    F.LOOK = 'rabbit'
    F.PAL.update(F.RABBIT)
    F.SHADE = 0.74
    sc = T.setup_render(res=res, fps=fps, freestyle=True, line_px=2.0 * res[0] / 1440.0)
    T.INK = (0.10, 0.085, 0.09)
    try:
        vl = sc.view_layers[0]
        ls = vl.freestyle_settings.linesets[0]
        ls.select_crease = False
        ls.linestyle.color = T.INK
        ls.linestyle.thickness = 2.0 * res[0] / 1440.0
    except Exception:
        pass
    sun = bpy.data.objects.get('sun')
    if sun:
        sun.data.energy = 3.4
        sun.data.color = (1.0, 0.96, 0.88)
        sun.rotation_euler = Euler((math.radians(44), 0, math.radians(-32)))
    rim_d = bpy.data.lights.new('rim_sun', 'SUN')
    rim_d.energy = 1.15
    rim_d.color = (0.72, 0.89, 1.0)
    rim_d.angle = math.radians(8)
    rim_o = bpy.data.objects.new('rim_sun', rim_d)
    sc.collection.objects.link(rim_o)
    rim_o.rotation_euler = Euler((math.radians(125), 0, math.radians(145)))
    T.sky(F.PAL['sky'])
    N.STYLE = 'ink'
    return sc


def _mat_centroid(mesh_obj, mat_substrings):
    idx = {i for i, s in enumerate(mesh_obj.material_slots)
           if s.material and any(sub in s.material.name.lower() for sub in mat_substrings)}
    if not idx:
        return None, []
    me = mesh_obj.data
    v_ids = set()
    for p in me.polygons:
        if p.material_index in idx:
            v_ids.update(p.vertices)
    if not v_ids:
        return None, []
    mw = mesh_obj.matrix_world
    pts = [mw @ me.vertices[vi].co for vi in v_ids]
    c = sum(pts, Vector((0, 0, 0))) / len(pts)
    return c, pts


def _make_head_anchor(arm, name):
    """Create a 1.0-scale Empty locked to the Head bone's world position & rotation."""
    anc = bpy.data.objects.new(f'{name}_head_anchor', None)
    bpy.context.scene.collection.objects.link(anc)
    anc.scale = (1.0, 1.0, 1.0)
    c1 = anc.constraints.new('COPY_LOCATION')
    c1.target = arm
    c1.subtarget = 'Head'
    c1.head_tail = 0.0
    c2 = anc.constraints.new('COPY_ROTATION')
    c2.target = arm
    c2.subtarget = 'Head'
    bpy.context.view_layer.update()
    return anc


def _basis_from_head(M_inv, eye_l_w, eye_r_w, muz_w):
    """Compute guaranteed right-handed orthonormal axes (right, fwd, up) in head_anchor local space.
    X = right (cow's right), Y = fwd (toward muzzle), Z = up (guaranteed pointing toward world +Z)."""
    el = M_inv @ eye_l_w
    er = M_inv @ eye_r_w
    em = (el + er) * 0.5
    mz = M_inv @ muz_w

    right = (er - el).normalized()
    raw_fwd = (mz - em).normalized()
    up_hint = (M_inv.to_3x3() @ Vector((0, 0, 1))).normalized()

    # Project fwd orthogonal to right
    fwd = (raw_fwd - right * raw_fwd.dot(right)).normalized()
    # Right-handed cross product: X(right) x Y(fwd) = +Z(up)!
    up = right.cross(fwd).normalized()
    # Double-check up agrees with world +Z; if not, flip right so basis stays right-handed!
    if up.dot(up_hint) < 0:
        right = -right
        el, er = er, el
        up = right.cross(fwd).normalized()

    return el, er, em, mz, right, fwd, up


def _local_rot_from_axes(right, fwd, up):
    """Build a 3x3 rotation matrix whose local X=right, Y=fwd, Z=up (det = +1)."""
    m = Matrix((
        (right.x, fwd.x, up.x),
        (right.y, fwd.y, up.y),
        (right.z, fwd.z, up.z),
    ))
    return m.to_euler()


def _gloss_mat(name, col, emit=0.0):
    if name in T.MAT:
        return T.MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*T.lin(col), 1.0)
    em.inputs[1].default_value = 1.0 + emit
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    T.MAT[name] = m
    return m


def _daisy_clean_face_mat(name, unit=1.0, shade=0.74):
    """Fixed-seed Holstein patch material that guarantees Daisy's face stays clean crisp white
    while her barrel/back/hips get classic bold black Holstein patches."""
    if name in T.MAT:
        return T.MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord')
    us = nt.nodes.new('ShaderNodeVectorMath'); us.operation = 'SCALE'; us.inputs[3].default_value = unit
    L(tc.outputs['Object'], us.inputs[0])
    # Deterministic offset so patches are consistent across all shots
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'ADD'
    off.inputs[1].default_value = (1.35, 0.42, 0.78)
    L(us.outputs[0], off.inputs[0])

    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1.45
    nz.inputs['Detail'].default_value = 1.5
    nz.inputs['Roughness'].default_value = 0.45
    if 'Distortion' in nz.inputs:
        nz.inputs['Distortion'].default_value = 0.55
    L(off.outputs[0], nz.inputs['Vector'])

    st = nt.nodes.new('ShaderNodeValToRGB'); st.color_ramp.interpolation = 'CONSTANT'
    e = st.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*T.lin(F.PAL['hol_white']), 1.0)
    e[1].position = 0.58; e[1].color = (*T.lin(F.PAL['hol_black']), 1.0)
    L(nz.outputs['Fac'], st.inputs[0])

    dif = nt.nodes.new('ShaderNodeBsdfDiffuse')
    s2r = nt.nodes.new('ShaderNodeShaderToRGB'); L(dif.outputs[0], s2r.inputs[0])
    sh = nt.nodes.new('ShaderNodeValToRGB'); sh.color_ramp.interpolation = 'CONSTANT'
    se = sh.color_ramp.elements
    se[0].position = 0.0; se[0].color = (shade * 0.92, shade * 0.88, shade, 1.0)
    se[1].position = 0.32; se[1].color = (1.0, 1.0, 1.0, 1.0)
    L(s2r.outputs[0], sh.inputs[0])

    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    L(st.outputs[0], mul.inputs['A']); L(sh.outputs[0], mul.inputs['B'])
    em = nt.nodes.new('ShaderNodeEmission'); L(mul.outputs['Result'], em.inputs[0])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs[0])
    T.MAT[name] = m
    return m


def _hemisphere(name, r, mat, parent, upper=True, seg=24):
    """Create a clean upper (z >= 0) or lower (z <= 0) hollow-cap hemisphere eyelid mesh."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    if upper:
        del_v = [v for v in bm.verts if v.co.z < -0.002]
    else:
        del_v = [v for v in bm.verts if v.co.z > 0.002]
    bmesh.ops.delete(bm, geom=del_v, context='VERTS')
    o = T._obj(name, bm, mat, parent=parent, smooth=True)
    o.visible_shadow = False
    return o


def _create_bubble_sign(name, symbol, parent, loc, rot):
    """Crisp upright 3D comic reaction badge ('!' or '?') floating ABOVE Daisy's head."""
    grp = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent
    grp.location = loc
    grp.rotation_euler = rot

    bg_col = (0.99, 0.98, 0.94)
    fg_col = (0.92, 0.16, 0.18) if symbol == '!' else (0.96, 0.62, 0.05)
    m_bg = _gloss_mat(f'bub_bg_{symbol}', bg_col)
    m_fg = _gloss_mat(f'bub_fg_{symbol}', fg_col)

    # Disc facing +Y (forward) AND -Y so it reads from any front-3/4 angle
    disc = T.cyl(f'{name}_disc', 0.135, 0.026, (0, 0, 0), m_bg, parent=grp, seg=28,
                 rot=(math.radians(90), 0, 0))
    T.ink(disc, 0.013)
    disc.visible_shadow = False

    if symbol == '!':
        bar = T.box(f'{name}_bar', (0.042, 0.042, 0.115), (0, 0, 0.028), m_fg, parent=grp, bevel=0.01)
        dot = T.sphere(f'{name}_dot', 0.025, (0, 0, -0.068), m_fg, parent=grp, seg=14)
        bar.visible_shadow = False; dot.visible_shadow = False
    else:
        top = T.box(f'{name}_q1', (0.095, 0.042, 0.036), (0, 0, 0.068), m_fg, parent=grp, bevel=0.01)
        side = T.box(f'{name}_q2', (0.036, 0.042, 0.055), (-0.032, 0, 0.032), m_fg, parent=grp, bevel=0.01)
        mid = T.box(f'{name}_q3', (0.055, 0.042, 0.034), (-0.008, 0, 0.004), m_fg, parent=grp, bevel=0.01)
        dot = T.sphere(f'{name}_qdot', 0.024, (0, 0, -0.062), m_fg, parent=grp, seg=14)
        for p in (top, side, mid, dot):
            p.visible_shadow = False
    return grp


def load_expressive_cow(name='daisy', breed='holstein', loc=(0, 0, 0), face_deg=0.0, size=1.0, tag='101', hero=True):
    """Load real rigged CC0 cow.glb + strip horns + upgrade materials + attach Expressive Face Rig."""
    root = F.cow(name, breed=breed, loc=loc, face_deg=face_deg, size=size, tag=tag or name)
    arm = bpy.data.objects[root['arm']]
    meshes = [c for c in root.children_recursive if c.type == 'MESH']
    cow_mesh = max(meshes, key=lambda o: len(o.data.vertices))

    # Smooth subdivision level 2 for silky bru3D silhouette
    for md in cow_mesh.modifiers:
        if md.type == 'SUBSURF':
            md.levels = 2
            md.render_levels = 2

    # For hero Daisy, guarantee consistent white-face Holstein markings (never solid black head!)
    bpy.context.view_layer.update()
    if hero and breed == 'holstein':
        unit = cow_mesh.matrix_world.to_scale().x / size
        dm = _daisy_clean_face_mat('daisy_hero_coat', unit=unit, shade=F.SHADE)
        for s in cow_mesh.material_slots:
            if s.material and 'hol_body' in s.material.name.lower():
                s.material = dm

    eye_c, eye_pts = _mat_centroid(cow_mesh, ['eye_white', 'eye_black'])
    _, raw_muz_pts = _mat_centroid(cow_mesh, ['muzzle'])
    # Filter muzzle vertices to within 0.55m of eye_c so udder vertices (which share Muzzle mat) are excluded!
    if eye_c and raw_muz_pts:
        muz_pts = [p for p in raw_muz_pts if (p - eye_c).length < 0.55]
        muz_c = sum(muz_pts, Vector((0, 0, 0))) / len(muz_pts) if muz_pts else None
    else:
        muz_pts = raw_muz_pts
        muz_c = sum(muz_pts, Vector((0, 0, 0))) / len(muz_pts) if muz_pts else None

    anc = _make_head_anchor(arm, name)
    M_anc = anc.matrix_world.copy()
    M_inv = M_anc.inverted()
    head_w = M_anc.translation.copy()

    if eye_pts and muz_c:
        fwd_w = (muz_c - head_w).normalized()
        right_w = fwd_w.cross(Vector((0, 0, 1))).normalized()
        left_pts = [p for p in eye_pts if (p - eye_c).dot(right_w) < 0]
        right_pts = [p for p in eye_pts if (p - eye_c).dot(right_w) >= 0]
        eye_l_w = sum(left_pts, Vector((0, 0, 0))) / max(1, len(left_pts))
        eye_r_w = sum(right_pts, Vector((0, 0, 0))) / max(1, len(right_pts))
    else:
        eye_l_w = head_w + Vector((0.12, 0.14, 0.04))
        eye_r_w = head_w + Vector((0.12, -0.14, 0.04))
        muz_c = head_w + Vector((0.35, 0.0, -0.12))

    el, er, em, mz, right, fwd, up = _basis_from_head(M_inv, eye_l_w, eye_r_w, muz_c)
    base_rot = _local_rot_from_axes(right, fwd, up)

    m_sclera = _gloss_mat(f'{name}_sclera', (0.99, 0.99, 0.97))
    m_pupil = _gloss_mat(f'{name}_pupil', (0.06, 0.04, 0.04))
    m_shine = _gloss_mat(f'{name}_shine', (1.0, 1.0, 1.0), emit=0.4)
    m_lid = F.toon(f'{name}_lid', F.PAL['hol_white'] if breed == 'holstein' else F.PAL['jersey'])
    m_brow = _gloss_mat(f'{name}_brow', (0.08, 0.07, 0.08))
    m_tongue = F.toon(f'{name}_tongue', (0.96, 0.40, 0.46))
    m_sweat = _gloss_mat(f'{name}_sweat', (0.30, 0.84, 1.0), emit=0.18)
    m_tag = F.toon(f'{name}_eartag', F.PAL['tag'])

    rig = {'root': root, 'arm': arm, 'anchor': anc, 'eyes': {}, 'lids_up': {}, 'lids_lo': {},
           'brows': {}, 'pupils': {}, 'base_rot': base_rot}

    # Build Left & Right Expressive Eyes (X=right, Y=fwd, Z=up inside epiv!)
    for side, pos, sg in (('L', el, -1.0), ('R', er, 1.0)):
        eye_pos = pos + right * (sg * 0.015) + fwd * 0.012 + up * 0.006
        epiv = bpy.data.objects.new(f'{name}_eyepiv_{side}', None)
        bpy.context.scene.collection.objects.link(epiv)
        epiv.parent = anc
        epiv.location = eye_pos
        epiv.rotation_euler = base_rot
        # Angle each eye outward ~48 deg so it sits naturally on the side of a cow's head
        # while staying 100% readable from front-3/4!
        epiv.rotation_euler.rotate_axis('Z', math.radians(-sg * 48.0))
        rig['eyes'][side] = epiv

        # White glossy eyeball (slightly oval vertically)
        eb = T.sphere(f'{name}_eyeball_{side}', 0.052, (0, 0, 0), m_sclera, parent=epiv,
                      scale=(0.88, 0.85, 1.04), seg=24)
        T.ink(eb, 0.005)
        eb.visible_shadow = False

        # Pupil + 2 sparkle highlights
        ppiv = bpy.data.objects.new(f'{name}_pupilpiv_{side}', None)
        bpy.context.scene.collection.objects.link(ppiv)
        ppiv.parent = epiv
        rig['pupils'][side] = ppiv

        pup = T.sphere(f'{name}_pupil_{side}', 0.030, (0, 0.034, 0.0), m_pupil, parent=ppiv,
                       scale=(0.86, 0.55, 1.02), seg=20)
        pup.visible_shadow = False
        sh1 = T.sphere(f'{name}_shine1_{side}', 0.0105, (-sg * 0.010, 0.050, 0.014), m_shine, parent=ppiv, seg=12)
        sh2 = T.sphere(f'{name}_shine2_{side}', 0.005, (sg * 0.008, 0.049, -0.009), m_shine, parent=ppiv, seg=10)
        sh1.visible_shadow = False; sh2.visible_shadow = False

        # Upper & Lower Hemisphere Eyelids (clean white lids + dark lash rim rotating around local X!)
        lup = bpy.data.objects.new(f'{name}_lidup_{side}', None)
        bpy.context.scene.collection.objects.link(lup)
        lup.parent = epiv
        lup_m = _hemisphere(f'{name}_lidupm_{side}', 0.056, m_lid, lup, upper=True)
        lup_m.scale = (0.91, 0.90, 1.05)
        T.ink(lup_m, 0.004)
        rig['lids_up'][side] = lup

        llo = bpy.data.objects.new(f'{name}_lidlo_{side}', None)
        bpy.context.scene.collection.objects.link(llo)
        llo.parent = epiv
        llo_m = _hemisphere(f'{name}_lidlom_{side}', 0.056, m_lid, llo, upper=False)
        llo_m.scale = (0.91, 0.90, 1.05)
        T.ink(llo_m, 0.004)
        rig['lids_lo'][side] = llo

        # Bold expressive floating comic brow right above each eye
        bpiv = bpy.data.objects.new(f'{name}_browpiv_{side}', None)
        bpy.context.scene.collection.objects.link(bpiv)
        bpiv.parent = epiv
        bpiv.location = (0, 0.025, 0.072)
        bm = T.box(f'{name}_brow_{side}', (0.072, 0.022, 0.018), (0, 0, 0), m_brow, parent=bpiv, bevel=0.007)
        bm.visible_shadow = False
        rig['brows'][side] = bpiv

    # Panting pink tongue hanging cleanly from bottom-front of muzzle
    tpiv = bpy.data.objects.new(f'{name}_tonguepiv', None)
    bpy.context.scene.collection.objects.link(tpiv)
    tpiv.parent = anc
    tpiv.location = mz - up * 0.065 + fwd * 0.055
    tpiv.rotation_euler = base_rot
    tmesh = T.sphere(f'{name}_tongue', 0.044, (0, 0.025, -0.025), m_tongue, parent=tpiv,
                     scale=(0.75, 1.30, 0.42), seg=18)
    T.ink(tmesh, 0.0045)
    tmesh.visible_shadow = False
    rig['tongue'] = tpiv

    # 3D Cyan Sweat Drops floating beside forehead (up + side)
    sweat_grp = bpy.data.objects.new(f'{name}_sweat', None)
    bpy.context.scene.collection.objects.link(sweat_grp)
    sweat_grp.parent = anc
    sweat_grp.location = em + up * 0.12 + fwd * 0.02
    sweat_grp.rotation_euler = base_rot
    for idx_s, (sx, sy, sz, sr) in enumerate([(-0.18, 0.02, 0.05, 0.026), (0.19, 0.02, 0.02, 0.024), (-0.15, 0.04, -0.03, 0.020)]):
        dr = T.sphere(f'{name}_drop{idx_s}', sr, (sx, sy, sz), m_sweat, parent=sweat_grp, scale=(0.75, 0.75, 1.45), seg=14)
        T.ink(dr, 0.004)
        dr.visible_shadow = False
    rig['sweat'] = sweat_grp

    # Yellow Ear Tags (#101) hanging cleanly beneath the real ears (BEHIND the eyes, not in front!)
    for side, sg in (('L', -1.0), ('R', 1.0)):
        tloc = em + right * (sg * 0.23) - fwd * 0.14 + up * 0.01
        tag_o = T.box(f'{name}_eartag_{side}', (0.052, 0.012, 0.068), tloc, m_tag, parent=anc,
                      rot=base_rot, bevel=0.004)
        T.ink(tag_o, 0.005)
        tag_o.visible_shadow = False

    # Floating '!' and '?' comic reaction badges cleanly ABOVE Daisy's head!
    rig['bang'] = _create_bubble_sign(f'{name}_bang', '!', anc, em + up * 0.34 - fwd * 0.02, base_rot)
    rig['quest'] = _create_bubble_sign(f'{name}_quest', '?', anc, em + up * 0.34 - fwd * 0.02, base_rot)

    RIGS[name] = rig
    set_expression(root, 'normal')
    return root


def _set_vis(obj, show):
    obj.hide_render = not show
    obj.hide_viewport = not show
    for c in obj.children_recursive:
        c.hide_render = not show
        c.hide_viewport = not show


T_NOW = {}           # anim sets T_NOW['t'] each frame (drives blinking)
BLINK_UP, BLINK_LO = -38.0, 4.0     # lid angles for a closed eye


def set_expression(root, mood='normal', gaze=(0.0, 0.0), badge=None, cam_loc=None):
    """Apply one of 5 expressive moods to Daisy:
      mood: 'normal' | 'panic' | 'skeptical' | 'tired' | 'bliss'
      gaze: (yaw_deg, pitch_deg) pupil aim offset
      badge: None | '!' | '?'
      cam_loc: optional Vector so '!' / '?' badge faces the camera cleanly!
    """
    rig = RIGS.get(root.name)
    if not rig:
        return

    # Local X rotation of upper hemisphere eyelid:
    #   +80 deg = rotated way back behind eyeball (wide open!)
    #   +12 deg = relaxed open
    #   -18 deg = half-closed skeptical/droopy!
    # Local X rotation of lower hemisphere eyelid:
    #   -80 deg = rotated down out of sight (wide open!)
    #   +22 deg = raised smiling cheek squint (bliss!)
    pup_scale = 1.0
    up_lid_rot = 48.0
    lo_lid_rot = -58.0
    brow_z = 0.072
    brow_tilt = 0.0
    show_tongue = False
    show_sweat = False

    if mood == 'panic':
        pup_scale = 0.62         # tiny shocked pupils!
        up_lid_rot = 85.0        # upper lid fully retracted (huge white eyes!)
        lo_lid_rot = -85.0       # lower lid fully retracted
        brow_z = 0.095
        brow_tilt = -26.0        # high shocked arch
    elif mood == 'skeptical':
        pup_scale = 0.95
        up_lid_rot = 26.0        # flat skeptical upper lid covering top 35% of eye!
        lo_lid_rot = -38.0       # slight lower squint
        brow_z = 0.066
        brow_tilt = 22.0         # furrowed skeptical brow
    elif mood == 'tired':
        pup_scale = 0.88
        up_lid_rot = 16.0        # heavy droopy exhausted upper lid (55% eye visible)
        lo_lid_rot = -55.0
        brow_z = 0.072
        brow_tilt = -20.0        # sad/tired droop
        show_tongue = True
        show_sweat = True
    elif mood == 'bliss':
        pup_scale = 1.08
        up_lid_rot = 36.0        # relaxed upper lid
        lo_lid_rot = -12.0       # happy raised lower cheek-smile squint!
        brow_z = 0.086
        brow_tilt = -10.0

    # natural blink (not while panicking - those eyes stay huge): ~every 3 s, 0.16 s, a double blink now and then
    tb = T_NOW.get('t')
    if tb is not None and mood != 'panic':
        k = 0.0
        for per, ph in ((3.1, 0.0), (7.7, 1.3)):
            x = (tb + ph) % per
            if x < 0.16: k = max(k, math.sin(math.pi * x / 0.16))
        up_lid_rot += (BLINK_UP - up_lid_rot) * k
        lo_lid_rot += (BLINK_LO - lo_lid_rot) * k
    for side, sg in (('L', -1.0), ('R', 1.0)):
        rig['lids_up'][side].rotation_euler = (math.radians(up_lid_rot), 0, 0)
        rig['lids_lo'][side].rotation_euler = (math.radians(lo_lid_rot), 0, 0)
        extra_z = 0.018 if (mood == 'skeptical' and side == 'R') else 0.0
        bt = brow_tilt * (0.3 if (mood == 'skeptical' and side == 'R') else 1.0)
        rig['brows'][side].location = (0, 0.025, brow_z + extra_z)
        rig['brows'][side].rotation_euler = (0, math.radians(-sg * bt), 0)
        pp = rig['pupils'][side]
        pp.scale = (pup_scale, pup_scale, pup_scale)
        pp.rotation_euler = (math.radians(gaze[1]), 0, math.radians(-gaze[0]))

    _set_vis(rig['tongue'], show_tongue)
    _set_vis(rig['sweat'], show_sweat)
    _set_vis(rig['bang'], badge == '!')
    _set_vis(rig['quest'], badge == '?')

    # Face active badge directly toward camera if cam_loc provided
    if cam_loc is not None and badge in ('!', '?'):
        b_obj = rig['bang'] if badge == '!' else rig['quest']
        bpy.context.view_layer.update()
        # Orient badge in world space cleanly toward camera
        d = Vector(cam_loc) - b_obj.matrix_world.translation
        d.z = 0
        if d.length > 1e-4:
            # Convert desired world facing (+Y toward camera) to local rotation under anchor
            q_world = d.to_track_quat('Y', 'Z')
            q_anc = rig['anchor'].matrix_world.to_quaternion()
            b_obj.rotation_euler = (q_anc.inverted() @ q_world).to_euler()
