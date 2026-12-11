"""expressive_cow.py — Pixar/bru3D Expressive Face Rig + High-Contrast Upgrade for rigged CC0 cow.glb.

Attaches a pure-metre Head Anchor (COPY_LOCATION + COPY_ROTATION to AnimalArmature/Head) so every
expressive facial element moves 100% locked to the cow's skeletal NLA animations (Idle, Walk, Eating,
Idle_Headlow, Gallop, HitReact):
  - Enlarged glossy white sclera eyeballs + dark espresso pupils + pinned white sparkle highlights
  - Eye-aim pupil shifting (look at camera, look down at hooves/ice, side-eye at hay)
  - 5 keyframed expression presets: 'normal', 'panic', 'skeptical', 'tired', 'bliss'
  - Expressive curved upper/lower eyelids + bold comic eyebrows
  - Panting pink tongue + 3D cyan sweat droplets (for July heat)
  - Yellow ear tags (#101) + floating comic '!' / '?' reaction bubbles
  - High-contrast bru3D rim-lit setup (shade=0.74, warm key + cool rim, crisp Freestyle ink)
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
    # Freestyle silhouette + border only on smooth characters (no ugly facet crease lines)
    try:
        vl = sc.view_layers[0]
        ls = vl.freestyle_settings.linesets[0]
        ls.select_crease = False
        ls.linestyle.color = T.INK
        ls.linestyle.thickness = 2.0 * res[0] / 1440.0
    except Exception:
        pass
    # Warm sunlit key on camera side
    sun = bpy.data.objects.get('sun')
    if sun:
        sun.data.energy = 3.4
        sun.data.color = (1.0, 0.96, 0.88)
        sun.rotation_euler = Euler((math.radians(44), 0, math.radians(-32)))
    # Cool sky rim light behind subject so Daisy's silhouette pops cleanly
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
    """Return world-space centroid and list of world points of vertices belonging to faces matching mat_substrings."""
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


def _basis_from_head(M_inv, eye_l_w, eye_r_w, muz_w, head_pos_w):
    """Compute orthonormal local axes (right, fwd, up) inside head_anchor space."""
    el = M_inv @ eye_l_w
    er = M_inv @ eye_r_w
    em = (el + er) * 0.5
    mz = M_inv @ muz_w
    hp = M_inv @ head_pos_w

    right = (er - el).normalized()
    # Forward points from head/eye midpoint toward muzzle
    raw_fwd = (mz - em).normalized()
    # World +Z mapped into head_anchor local space gives reliable 'up'
    up_hint = (M_inv.to_3x3() @ Vector((0, 0, 1))).normalized()
    up = (up_hint - right * up_hint.dot(right)).normalized()
    fwd = right.cross(up).normalized()
    if fwd.dot(raw_fwd) < 0:
        fwd = -fwd
    # Re-orthogonalize up
    up = fwd.cross(right).normalized()
    return el, er, em, mz, right, fwd, up


def _local_rot_from_axes(right, fwd, up):
    """Build a 3x3 rotation matrix whose X=right, Y=fwd, Z=up."""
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


def _create_bubble_sign(name, symbol, parent, loc, rot):
    """Create a crisp 3D comic reaction badge ('!' or '?') floating over Daisy's head."""
    grp = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(grp)
    grp.parent = parent
    grp.location = loc
    grp.rotation_euler = rot

    bg_col = (0.98, 0.97, 0.94)
    fg_col = (0.90, 0.18, 0.20) if symbol == '!' else (0.96, 0.65, 0.08)
    m_bg = _gloss_mat(f'bub_bg_{symbol}', bg_col)
    m_fg = _gloss_mat(f'bub_fg_{symbol}', fg_col)

    # White disc backing with crisp ink outline
    disc = T.cyl(f'{name}_disc', 0.13, 0.025, (0, 0, 0), m_bg, parent=grp, seg=24,
                 rot=(math.radians(90), 0, 0))
    T.ink(disc, 0.012)
    disc.visible_shadow = False

    if symbol == '!':
        bar = T.box(f'{name}_bar', (0.042, 0.035, 0.115), (0, -0.012, 0.025), m_fg, parent=grp, bevel=0.01)
        dot = T.sphere(f'{name}_dot', 0.025, (0, -0.012, -0.068), m_fg, parent=grp, seg=14)
        bar.visible_shadow = False
        dot.visible_shadow = False
    else:
        # '?' made from top hook + stem + dot
        top = T.box(f'{name}_q1', (0.095, 0.035, 0.036), (0, -0.012, 0.068), m_fg, parent=grp, bevel=0.01)
        side = T.box(f'{name}_q2', (0.036, 0.035, 0.055), (0.032, -0.012, 0.032), m_fg, parent=grp, bevel=0.01)
        mid = T.box(f'{name}_q3', (0.055, 0.035, 0.034), (0.008, -0.012, 0.004), m_fg, parent=grp, bevel=0.01)
        dot = T.sphere(f'{name}_qdot', 0.024, (0, -0.012, -0.062), m_fg, parent=grp, seg=14)
        for p in (top, side, mid, dot):
            p.visible_shadow = False

    return grp


def load_expressive_cow(name='daisy', breed='holstein', loc=(0, 0, 0), face_deg=0.0, size=1.0, tag='101'):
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

    # Ensure crisp high-contrast materials + find eye & muzzle centroids BEFORE modifying eye polys
    bpy.context.view_layer.update()
    eye_c, eye_pts = _mat_centroid(cow_mesh, ['eye_white', 'eye_black'])
    muz_c, muz_pts = _mat_centroid(cow_mesh, ['muzzle'])

    anc = _make_head_anchor(arm, name)
    M_anc = anc.matrix_world.copy()
    M_inv = M_anc.inverted()

    # Split eye vertices into Left & Right using head center
    head_w = M_anc.translation.copy()
    if eye_pts and muz_c:
        # Lateral axis = cross(up, fwd)
        fwd_w = (muz_c - head_w).normalized()
        right_w = fwd_w.cross(Vector((0, 0, 1))).normalized()
        left_pts = [p for p in eye_pts if (p - eye_c).dot(right_w) < 0]
        right_pts = [p for p in eye_pts if (p - eye_c).dot(right_w) >= 0]
        eye_l_w = sum(left_pts, Vector((0, 0, 0))) / max(1, len(left_pts))
        eye_r_w = sum(right_pts, Vector((0, 0, 0))) / max(1, len(right_pts))
    else:
        # Fallback offsets if mesh lacks eye material
        eye_l_w = head_w + Vector((0.12, 0.14, 0.04))
        eye_r_w = head_w + Vector((0.12, -0.14, 0.04))
        muz_c = head_w + Vector((0.35, 0.0, -0.12))

    el, er, em, mz, right, fwd, up = _basis_from_head(M_inv, eye_l_w, eye_r_w, muz_c, head_w)
    base_rot = _local_rot_from_axes(right, fwd, up)

    # Materials for expressive face parts
    m_sclera = _gloss_mat(f'{name}_sclera', (0.99, 0.98, 0.96))
    m_pupil = _gloss_mat(f'{name}_pupil', (0.06, 0.04, 0.04))
    m_shine = _gloss_mat(f'{name}_shine', (1.0, 1.0, 1.0), emit=0.35)
    m_lid = F.toon(f'{name}_lid', (0.18, 0.17, 0.20) if breed == 'holstein' else F.PAL['jersey_dark'])
    m_brow = _gloss_mat(f'{name}_brow', (0.09, 0.08, 0.09))
    m_tongue = F.toon(f'{name}_tongue', (0.95, 0.42, 0.48))
    m_sweat = _gloss_mat(f'{name}_sweat', (0.35, 0.85, 1.0), emit=0.15)
    m_tag = F.toon(f'{name}_eartag', F.PAL['tag'])

    rig = {'root': root, 'arm': arm, 'anchor': anc, 'eyes': {}, 'lids_up': {}, 'lids_lo': {},
           'brows': {}, 'pupils': {}, 'base_rot': base_rot}

    # Build Left & Right Pixar/bru3D Expressive Eyes
    # Push slightly outward along side & forward so they sit cleanly proud of the socket
    for side, pos, sg in (('L', el, -1.0), ('R', er, 1.0)):
        eye_pos = pos + right * (sg * 0.018) + fwd * 0.014 + up * 0.008
        epiv = bpy.data.objects.new(f'{name}_eyepiv_{side}', None)
        bpy.context.scene.collection.objects.link(epiv)
        epiv.parent = anc
        epiv.location = eye_pos
        epiv.rotation_euler = base_rot
        # Slight outward angle (~28 deg) so eyes read both from front 3/4 and side!
        epiv.rotation_euler.rotate_axis('Z', math.radians(-sg * 28.0))
        rig['eyes'][side] = epiv

        # Glossy white sclera eyeball (enlarged ~25% for instant phone readability)
        eb = T.sphere(f'{name}_eyeball_{side}', 0.056, (0, 0, 0), m_sclera, parent=epiv,
                      scale=(0.82, 0.92, 1.08), seg=24)
        T.ink(eb, 0.0055)
        eb.visible_shadow = False

        # Pupil + 2 white specular sparkle dots (parented to pupil pivot so we can aim gaze!)
        ppiv = bpy.data.objects.new(f'{name}_pupilpiv_{side}', None)
        bpy.context.scene.collection.objects.link(ppiv)
        ppiv.parent = epiv
        rig['pupils'][side] = ppiv

        pup = T.sphere(f'{name}_pupil_{side}', 0.033, (0, 0.036, 0.0), m_pupil, parent=ppiv,
                       scale=(0.82, 0.55, 1.02), seg=20)
        pup.visible_shadow = False
        sh1 = T.sphere(f'{name}_shine1_{side}', 0.011, (-sg * 0.011, 0.054, 0.015), m_shine, parent=ppiv, seg=12)
        sh2 = T.sphere(f'{name}_shine2_{side}', 0.0055, (sg * 0.009, 0.053, -0.010), m_shine, parent=ppiv, seg=10)
        sh1.visible_shadow = False
        sh2.visible_shadow = False

        # Upper & Lower Eyelid caps (rotate around local X to open/close/squint/droop!)
        lup = bpy.data.objects.new(f'{name}_lidup_{side}', None)
        bpy.context.scene.collection.objects.link(lup)
        lup.parent = epiv
        lup_m = T.sphere(f'{name}_lidupm_{side}', 0.062, (0, 0.004, 0.022), m_lid, parent=lup,
                         scale=(0.88, 0.96, 0.58), seg=20)
        lup_m.visible_shadow = False
        rig['lids_up'][side] = lup

        llo = bpy.data.objects.new(f'{name}_lidlo_{side}', None)
        bpy.context.scene.collection.objects.link(llo)
        llo.parent = epiv
        llo_m = T.sphere(f'{name}_lidlom_{side}', 0.062, (0, 0.004, -0.022), m_lid, parent=llo,
                         scale=(0.88, 0.96, 0.55), seg=20)
        llo_m.visible_shadow = False
        rig['lids_lo'][side] = llo

        # Bold expressive floating comic brow above each eye
        bpiv = bpy.data.objects.new(f'{name}_browpiv_{side}', None)
        bpy.context.scene.collection.objects.link(bpiv)
        bpiv.parent = epiv
        bpiv.location = (0, 0.022, 0.078)
        bm = T.box(f'{name}_brow_{side}', (0.075, 0.022, 0.018), (0, 0, 0), m_brow, parent=bpiv, bevel=0.007)
        bm.visible_shadow = False
        rig['brows'][side] = bpiv

    # Panting pink tongue hanging from bottom of muzzle (hidden unless 'tired')
    tpiv = bpy.data.objects.new(f'{name}_tonguepiv', None)
    bpy.context.scene.collection.objects.link(tpiv)
    tpiv.parent = anc
    tpiv.location = mz - up * 0.085 + fwd * 0.045
    tpiv.rotation_euler = base_rot
    tmesh = T.sphere(f'{name}_tongue', 0.048, (0, 0.03, -0.04), m_tongue, parent=tpiv,
                     scale=(0.75, 1.35, 0.42), seg=18)
    T.ink(tmesh, 0.0045)
    tmesh.visible_shadow = False
    rig['tongue'] = tpiv

    # 3D Cyan Sweat Drops (hidden unless 'tired' / heat)
    sweat_grp = bpy.data.objects.new(f'{name}_sweat', None)
    bpy.context.scene.collection.objects.link(sweat_grp)
    sweat_grp.parent = anc
    sweat_grp.location = em + up * 0.14
    sweat_grp.rotation_euler = base_rot
    for idx_s, (sx, sy, sz, sr) in enumerate([(-0.18, 0.02, 0.06, 0.028), (0.19, 0.03, 0.02, 0.024), (-0.15, 0.04, -0.03, 0.020)]):
        dr = T.sphere(f'{name}_drop{idx_s}', sr, (sx, sy, sz), m_sweat, parent=sweat_grp, scale=(0.75, 0.75, 1.45), seg=14)
        T.ink(dr, 0.004)
        dr.visible_shadow = False
    rig['sweat'] = sweat_grp

    # Yellow Ear Tags (#101) hanging cleanly beneath both ears
    for side, sg in (('L', -1.0), ('R', 1.0)):
        tloc = em + right * (sg * 0.24) - fwd * 0.06 + up * 0.06
        tag_o = T.box(f'{name}_eartag_{side}', (0.055, 0.012, 0.072), tloc, m_tag, parent=anc,
                      rot=base_rot, bevel=0.004)
        T.ink(tag_o, 0.005)
        tag_o.visible_shadow = False

    # Floating '!' and '?' comic reaction badges (hidden by default)
    rig['bang'] = _create_bubble_sign(f'{name}_bang', '!', anc, em + up * 0.36 + right * 0.14, base_rot)
    rig['quest'] = _create_bubble_sign(f'{name}_quest', '?', anc, em + up * 0.36 + right * 0.14, base_rot)

    RIGS[name] = rig
    set_expression(root, 'normal')
    return root


def _set_vis(obj, show):
    obj.hide_render = not show
    obj.hide_viewport = not show
    for c in obj.children_recursive:
        c.hide_render = not show
        c.hide_viewport = not show


def set_expression(root, mood='normal', gaze=(0.0, 0.0), badge=None):
    """Apply one of 5 expressive moods to Daisy:
      mood: 'normal' | 'panic' | 'skeptical' | 'tired' | 'bliss'
      gaze: (yaw_deg, pitch_deg) pupil aim offset (+yaw = right, +pitch = up)
      badge: None | '!' | '?'
    """
    rig = RIGS.get(root.name)
    if not rig:
        return

    # Defaults
    pup_scale = 1.0
    up_lid_rot = -38.0   # negative = lifted open, positive = drooped closed
    lo_lid_rot = 42.0    # positive = lowered open, negative = raised squint
    brow_z = 0.078
    brow_tilt = 0.0      # positive = inner brow down (angry/skeptical), negative = inner brow up (worried/panic)
    show_tongue = False
    show_sweat = False

    if mood == 'panic':
        pup_scale = 0.68         # tiny shocked pupils!
        up_lid_rot = -62.0       # wide open eyes
        lo_lid_rot = 58.0
        brow_z = 0.105
        brow_tilt = -24.0        # high worried/shocked arch
    elif mood == 'skeptical':
        pup_scale = 0.95
        up_lid_rot = 8.0         # flat skeptical upper lid!
        lo_lid_rot = -10.0       # slight lower squint
        brow_z = 0.068
        brow_tilt = 18.0         # furrowed brow
    elif mood == 'tired':
        pup_scale = 0.88
        up_lid_rot = 22.0        # heavy droopy eyelids
        lo_lid_rot = 18.0
        brow_z = 0.072
        brow_tilt = -16.0        # sad/exhausted droop
        show_tongue = True
        show_sweat = True
    elif mood == 'bliss':
        pup_scale = 1.05
        up_lid_rot = 14.0        # relaxed half-closed upper lid
        lo_lid_rot = -22.0       # happy raised lower cheek squint!
        brow_z = 0.088
        brow_tilt = -8.0

    for side, sg in (('L', -1.0), ('R', 1.0)):
        # Eyelids
        rig['lids_up'][side].rotation_euler = (math.radians(up_lid_rot), 0, 0)
        rig['lids_lo'][side].rotation_euler = (math.radians(lo_lid_rot), 0, 0)
        # Brows (asymmetrical extra sass for 'skeptical')
        extra_z = 0.018 if (mood == 'skeptical' and side == 'R') else 0.0
        bt = brow_tilt * (0.3 if (mood == 'skeptical' and side == 'R') else 1.0)
        rig['brows'][side].location = (0, 0.022, brow_z + extra_z)
        rig['brows'][side].rotation_euler = (0, math.radians(-sg * bt), 0)
        # Pupils + Gaze
        pp = rig['pupils'][side]
        pp.scale = (pup_scale, pup_scale, pup_scale)
        pp.rotation_euler = (math.radians(gaze[1]), 0, math.radians(-gaze[0]))

    _set_vis(rig['tongue'], show_tongue)
    _set_vis(rig['sweat'], show_sweat)
    _set_vis(rig['bang'], badge == '!')
    _set_vis(rig['quest'], badge == '?')
