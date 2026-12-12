"""acting.py - the screenplay's acting and props that the first cut skipped.

build(O)  once after scene.build(): extra props (stool farmer jets, level, water sheet, trowel, groover,
          X-ray portholes, hay pile, feed drops, snow, harvester stream, tractors, bacteria 1->2->4->8,
          Zzz, step trail, flies, stink, sun, vet pickup).
apply(t, O, daisy, cam_loc, cam_tgt, lens) every frame AFTER anim has posed the world, with DESIGN time t.
          Returns (cam_loc, cam_tgt, lens, expr) - expr is None or (mood, gaze, badge) to re-apply.

Every beat is keyed to its spoken word through timeline.word_t (design time), with a fallback time.
Bones are posed with _aim(): turn a bone so it points along a world direction (no IK, no axis guessing).
"""
import math
import bpy
from mathutils import Vector, Matrix, Quaternion
import toon as T
import nature as N
import farm as F
import timeline as TL

A = {}          # our objects
_BASE = {}      # rest transforms of objects we move
_TW = {}        # cached word times


def W(word, line_has, default):
    k = (word, line_has)
    if k not in _TW:
        _TW[k] = TL.word_t(word, line_has, default)
    return _TW[k]


def _sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3.0 - 2.0 * u)


def _win(t, a, b, ramp=0.25):
    """0 -> 1 -> 0 envelope over [a, b] with `ramp` s ease in/out"""
    if t <= a or t >= b: return 0.0
    return min(_sm((t - a) / ramp), _sm((b - t) / ramp))


def _pop(t, t0, d=0.35):
    if t < t0: return 0.0
    return N.back_out(min(1.0, (t - t0) / d))


def _vis(o, on):
    o.hide_render = o.hide_viewport = not on
    for c in o.children_recursive:
        c.hide_render = c.hide_viewport = not on


def _emit(name, col, s=1.4):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*T.lin(col), 1.0); em.inputs[1].default_value = s
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _piv(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent: e.parent = parent
    A[name] = e
    return e


def _keep(o):
    if o.name not in _BASE:
        _BASE[o.name] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy())


def _restore(o):
    if o.name in _BASE:
        o.location, o.rotation_euler, o.scale = (x.copy() for x in _BASE[o.name])


def _face(o, target, extra_deg=0.0):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.radians(extra_deg))


def _arm(root):
    return bpy.data.objects.get(root.get('arm') or '')


def _aim(arm, bone, want, k=1.0):
    """Turn pose bone `bone` about its head so it points along world direction `want` (blend k 0..1)."""
    if arm is None or k <= 0.0: return
    pb = arm.pose.bones.get(bone)
    if pb is None: return
    w = (arm.matrix_world.to_3x3().inverted() @ Vector(want))
    if w.length < 1e-6: return
    cur = (pb.tail - pb.head)
    if cur.length < 1e-6: return
    q = cur.normalized().rotation_difference(w.normalized())
    q = Quaternion().slerp(q, max(0.0, min(1.0, k)))
    P = pb.head.copy()
    pb.matrix = Matrix.Translation(P) @ q.to_matrix().to_4x4() @ Matrix.Translation(-P) @ pb.matrix
    bpy.context.view_layer.update()


def _bone_world(arm, bone, tail=False):
    pb = arm.pose.bones.get(bone) if arm else None
    if pb is None: return None
    return arm.matrix_world @ (pb.tail if tail else pb.head)


def _fwd(root):
    a = root.rotation_euler.z
    return Vector((math.cos(a), math.sin(a), 0.0))


UP = Vector((0, 0, 1))


# ------------------------------------------------------------------------------------------------- poses
def pose_lie(root, k):
    """Cow folds all four legs under her and her body settles (k 0..1). Hooves tuck, belly to the bed."""
    if k <= 0: return
    arm = _arm(root); f = _fwd(root)
    for s in ('L', 'R'):
        _aim(arm, f'FrontUpperLeg.{s}', -f * 0.85 - UP * 0.5, k)
        _aim(arm, f'FrontLowerLeg.{s}', f * 0.95 - UP * 0.05, k)
        _aim(arm, f'BackUpperLeg.{s}', f * 0.9 - UP * 0.35, k)
        _aim(arm, f'BackLowerLeg.{s}', -f * 0.95 - UP * 0.1, k)
    root.location.z -= 0.58 * _sm(k)
    bpy.context.view_layer.update()


def pose_hoof_lift(root, k, side='L'):
    """Sore hind hoof lifted and held off the ground (the mud)."""
    if k <= 0: return
    arm = _arm(root); f = _fwd(root)
    _aim(arm, f'BackUpperLeg.{side}', f * 0.55 - UP * 0.8, k)
    _aim(arm, f'BackLowerLeg.{side}', -f * 0.75 - UP * 0.45, k)


def pose_knee_tap(root, k):
    """Front knee taps the hard floor (refusing to lie down)."""
    if k <= 0: return
    arm = _arm(root); f = _fwd(root)
    _aim(arm, 'FrontUpperLeg.L', f * 0.5 - UP * 0.85, k)
    _aim(arm, 'FrontLowerLeg.L', -f * 0.6 - UP * 0.8, k)


def pose_head_turn(root, k, side=1.0):
    """Head looks back over her shoulder at the sore heel."""
    if k <= 0: return
    arm = _arm(root); f = _fwd(root); r = Vector((f.y, -f.x, 0.0)) * side
    _aim(arm, 'Neck1', f * 0.2 + r * 0.8 + UP * 0.2, 0.45 * k)
    _aim(arm, 'Neck2', -f * 0.2 + r * 0.9 + UP * 0.1, 0.55 * k)


def farmer_sit(fr, k):
    """Farmer sits on the low milking stool (thighs forward, shins down)."""
    if k <= 0: return
    arm = _arm(fr); f = _fwd(fr)
    for s in ('L', 'R'):
        _aim(arm, f'UpperLeg.{s}', f * 0.95 - UP * 0.15, k)
        _aim(arm, f'LowerLeg.{s}', -UP + f * 0.1, k)
    fr.location.z -= 0.42 * _sm(k)
    bpy.context.view_layer.update()


def farmer_milk_hands(fr, t, k):
    """Both forearms reach forward-down and squeeze in turn (left / right teat), 2 squeezes a second."""
    if k <= 0: return
    arm = _arm(fr); f = _fwd(fr)
    for s, ph in (('L', 0.0), ('R', math.pi)):
        sq = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.0 + ph)
        _aim(arm, f'UpperArm.{s}', f * 0.75 - UP * 0.65, k)
        _aim(arm, f'LowerArm.{s}', f * 0.55 - UP * (0.55 + 0.35 * sq), k)


def farmer_hand_to_head(fr, t, k, side='R', scratch=True):
    """Scratches his head (or pinches his nose with scratch=False)."""
    if k <= 0: return
    arm = _arm(fr); f = _fwd(fr); r = Vector((f.y, -f.x, 0.0)) * (1 if side == 'R' else -1)
    if scratch:
        _aim(arm, f'UpperArm.{side}', r * 0.6 + UP * 0.75, k)
        _aim(arm, f'LowerArm.{side}', -r * 0.55 + UP * 0.45 + f * 0.1 * math.sin(t * 18.0), k)
    else:
        _aim(arm, f'UpperArm.{side}', f * 0.55 + UP * 0.1 - r * 0.2, k)
        _aim(arm, f'LowerArm.{side}', -r * 0.5 + UP * 0.85, k)


def farmer_push(fr, k):
    """Both arms forward at waist height, hands on a handle (trowel / groover)."""
    if k <= 0: return
    arm = _arm(fr); f = _fwd(fr)
    for s in ('L', 'R'):
        _aim(arm, f'UpperArm.{s}', f * 0.6 - UP * 0.75, k)
        _aim(arm, f'LowerArm.{s}', f * 0.95 - UP * 0.1, k)


# ------------------------------------------------------------------------------------------------- build
def _porthole(name, inner):
    """Comic X-ray porthole: pink rim + dark cavity disc facing local -Y (we turn it to the camera).
    `inner` builds the organs on the returned pivot (local +Y = into the body, -Y = toward camera)."""
    p = _piv(name)
    m_rim = F.toon(name + '_rim', (0.95, 0.47, 0.50)); m_cav = F.toon(name + '_cav', (0.55, 0.16, 0.22))
    T.ink(T.cyl(name + '_disc', 0.36, 0.04, (0, 0.06, 0), m_cav, parent=p, rot=(math.radians(90), 0, 0), seg=40), 0.01)
    ring = N._torus(name + '_ring', 0.37, 0.035, F.toon(name + '_rimm', (0.98, 0.62, 0.62)), p)
    ring.rotation_euler = (math.radians(90), 0, 0); T.ink(ring, 0.008)
    inner(p)
    _vis(p, False)
    return p


def _hip_organs(p):
    m_b = F.toon('xr_bone', (0.98, 0.95, 0.86))
    T.ink(T.sphere('xr_socket', 0.15, (0.05, 0.02, 0.08), F.toon('xr_sock', (0.86, 0.80, 0.70)), parent=p, scale=(1.3, 0.4, 1.0)), 0.006)
    fem = _piv('xr_femur', (0.05, -0.04, 0.06), parent=p)
    T.ink(T.sphere('xr_ball', 0.085, (0, 0, 0), m_b, parent=fem), 0.006)
    T.ink(T.cyl('xr_shaft', 0.05, 0.36, (0.08, 0, -0.17), m_b, parent=fem, rot=(0, math.radians(-25), 0)), 0.006)
    A['xr_pulse'] = T.sphere('xr_pulse', 0.13, (0.05, -0.05, 0.08), _emit('xr_red', (1.0, 0.15, 0.15), 1.6), parent=p, scale=(1, 0.2, 1))


def _rumen_organs(p):
    rum = _piv('xr_rumen', (0.02, -0.02, -0.06), parent=p)
    T.ink(T.sphere('xr_rumen_sac', 0.20, (0, 0, 0), F.toon('xr_rum', (0.55, 0.75, 0.32)), parent=rum, scale=(1.15, 0.35, 0.9)), 0.006)
    for i in range(5):
        a = i * 1.26
        T.sphere(f'xr_feed_{i}', 0.04, (0.11 * math.cos(a), -0.08, 0.09 * math.sin(a)), F.toon('xr_feedm', (0.88, 0.80, 0.36)), parent=rum)
    T.ink(T.cyl('xr_throat', 0.03, 0.34, (-0.12, -0.03, 0.2), F.toon('xr_thr', (0.95, 0.55, 0.58)), parent=p, rot=(0, math.radians(-35), 0)), 0.005)
    A['xr_bolus'] = T.ink(T.sphere('xr_bolus', 0.045, (-0.04, -0.06, 0.07), F.toon('xr_bol', (0.42, 0.62, 0.26)), parent=p), 0.004)


def _truck(name, body_col, loc, cab=True):
    p = _piv(name, loc)
    m = F.toon(name + '_body', body_col); mk = F.toon('tyre_blk', (0.12, 0.12, 0.13)); mg = F.toon('cab_glass', (0.55, 0.78, 0.92))
    T.ink(T.box(name + '_bed', (2.4, 1.5, 0.55), (-0.45, 0, 0.75), m, parent=p, bevel=0.05), 0.012)
    if cab:
        T.ink(T.box(name + '_cab', (1.1, 1.45, 0.9), (1.25, 0, 1.0), m, parent=p, bevel=0.08), 0.012)
        T.ink(T.box(name + '_win', (0.05, 1.2, 0.42), (1.81, 0, 1.18), mg, parent=p), 0.006)
    for x in (-1.2, 1.25):
        for y in (-0.78, 0.78):
            T.ink(T.cyl(f'{name}_w{x}{y}', 0.34, 0.24, (x, y, 0.34), mk, parent=p, rot=(math.radians(90), 0, 0), seg=20), 0.008)
    return p


def build(O):
    # stool-side milking: two jets from the udder to the pail come from the scene's pail (milk_jet1/2)
    # spirit level + water sheet for "tilted two percent so water drains off"
    lv = _piv('spirit_level', (1.6, -1.2, 0.36))
    T.ink(T.box('lvl_body', (0.9, 0.09, 0.12), (0, 0, 0), F.toon('lvl_yel', (1.0, 0.82, 0.12)), parent=lv, bevel=0.02), 0.008)
    T.box('lvl_vial', (0.16, 0.1, 0.07), (0, -0.02, 0.0), _emit('lvl_green', (0.55, 1.0, 0.4), 1.2), parent=lv)
    A['lvl_bubble'] = T.sphere('lvl_bub', 0.025, (0.0, -0.075, 0.0), _emit('lvl_bubm', (1, 1, 1), 1.5), parent=lv)
    ws = _piv('water_sheet', (0, 0, 0.27))
    A['water_strips'] = []
    m_w = _emit('water_blu', (0.35, 0.72, 1.0), 1.15)
    for i in range(7):
        A['water_strips'].append(T.box(f'wstrip_{i}', (0.7, 0.16, 0.012), (0, -2.0 + i * 0.6, 0), m_w, parent=ws))
    T.ink(T.box('drain_ch', (0.22, 6.0, 0.06), (3.3, 0, -0.02), F.toon('drain_dk', (0.25, 0.28, 0.32)), parent=ws), 0.006)

    # power trowel + walk-behind groover (pushed by the farmer)
    tr = _piv('power_trowel')
    m_st = F.toon('tool_steel', (0.70, 0.74, 0.78)); m_or = F.toon('tool_orange', (0.98, 0.52, 0.12))
    T.ink(T.cyl('trowel_ring', 0.55, 0.08, (0, 0, 0.12), m_st, parent=tr, seg=28), 0.008)
    A['trowel_blades'] = T.ink(T.box('trowel_blades', (1.0, 0.16, 0.02), (0, 0, 0.05), m_st, parent=tr), 0.006)
    T.ink(T.box('trowel_motor', (0.3, 0.3, 0.3), (0, 0, 0.32), m_or, parent=tr, bevel=0.03), 0.008)
    T.ink(T.cyl('trowel_handle', 0.025, 1.1, (-0.45, 0, 0.7), m_st, parent=tr, rot=(0, math.radians(-55), 0)), 0.005)
    gr = _piv('groover')
    T.ink(T.box('grv_body', (0.6, 0.45, 0.32), (0, 0, 0.3), m_or, parent=gr, bevel=0.04), 0.008)
    T.ink(T.cyl('grv_blade', 0.2, 0.03, (0.18, 0, 0.18), m_st, parent=gr, rot=(math.radians(90), 0, 0)), 0.005)
    T.ink(T.cyl('grv_handle', 0.025, 1.0, (-0.45, 0, 0.72), m_st, parent=gr, rot=(0, math.radians(-55), 0)), 0.005)
    A['grv_dust'] = [T.sphere(f'grv_dust_{i}', 0.05 + 0.02 * (i % 2), (0.3, 0, 0.1), F.toon('dust', (0.82, 0.80, 0.76)), parent=gr) for i in range(6)]

    # X-ray portholes
    A['xr_hip'] = _porthole('xr_hip', _hip_organs)
    A['xr_rum'] = _porthole('xr_rum', _rumen_organs)

    # sand pour streams (one per stall, a wave)
    sp = _piv('sand_pour')
    m_sd = F.toon('sand_pour_m', (0.93, 0.80, 0.50))
    A['sand_drops'] = []
    for i in range(8):
        for j in range(5):
            A['sand_drops'].append(T.sphere(f'sdp_{i}_{j}', 0.06, (0, 0, 0), m_sd, parent=sp, seg=8))
    T.noink(*A['sand_drops'])

    # hay pile Daisy shoves aside + grain bits she licks up
    hp = _piv('hay_pile')
    m_h = F.toon('hay_long', (0.80, 0.78, 0.36)); m_g = F.toon('grain_sweet', (0.86, 0.55, 0.20))
    for i in range(7):
        T.ink(T.cyl(f'hay_{i}', 0.035, 0.6, (0.05 * i - 0.15, 0.04 * (i % 3), 0.04 * (i % 2)), m_h, parent=hp,
                    rot=(math.radians(90), math.radians(10 * i), math.radians(30 * i))), 0.004)
    A['grain'] = [T.sphere(f'grain_{i}', 0.04, (0.12 * math.cos(i), -0.22 + 0.06 * math.sin(i * 2), 0.0), m_g, parent=hp, seg=8) for i in range(8)]

    # loader drops into the TMR: hay, corn, grain (each on its word)
    A['tmr_drops'] = []
    for nm, col in (('hay', (0.82, 0.80, 0.38)), ('corn', (0.98, 0.82, 0.20)), ('grain', (0.72, 0.46, 0.20))):
        d = _piv('tmrdrop_' + nm, (-11.5, 1.5, 3.6))
        for k in range(6):
            T.ink(T.sphere(f'tmrd_{nm}_{k}', 0.22, (0.3 * math.cos(k), 0.3 * math.sin(k), 0.12 * (k % 2)), F.toon('tmrd_' + nm, col), parent=d), 0.006)
        A['tmr_drops'].append(d)

    # snow
    sn = _piv('snow_piv')
    m_sn = _emit('snow_w', (1.0, 1.0, 1.0), 1.2)
    A['snow'] = [T.sphere(f'snow_{i}', 0.07, (0, 0, 0), m_sn, parent=sn, seg=8) for i in range(90)]
    T.noink(*A['snow'])

    # harvester spout stream (bright green chopped corn) arcing into the bunker
    hv = _piv('harvest_stream')
    m_c = _emit('chop_green', (0.45, 0.88, 0.25), 1.1)
    A['chop'] = [T.sphere(f'chop_{i}', 0.12, (0, 0, 0), m_c, parent=hv, seg=8) for i in range(26)]
    T.noink(*A['chop'])
    A['harvester'] = hvm = _piv('harvester', (-19.6, 2.0, 0))
    T.ink(T.box('hv_body', (2.6, 1.8, 1.5), (0, 0, 1.15), F.toon('hv_green', (0.22, 0.58, 0.26)), parent=hvm, bevel=0.08), 0.012)
    T.ink(T.cyl('hv_spout', 0.16, 2.6, (0.6, 0.4, 2.6), F.toon('hv_green2', (0.18, 0.48, 0.22)), parent=hvm, rot=(0, math.radians(55), 0)), 0.008)
    for x in (-0.9, 0.9):
        for y in (-0.95, 0.95):
            T.ink(T.cyl(f'hv_w{x}{y}', 0.48, 0.3, (x, y, 0.48), F.toon('tyre_blk', (0.12, 0.12, 0.13)), parent=hvm, rot=(math.radians(90), 0, 0)), 0.008)

    # two heavy tractors packing the pile
    A['tractors'] = []
    for i, col in enumerate(((0.86, 0.18, 0.16), (0.20, 0.52, 0.86))):
        tp = _piv(f'pack_tractor_{i}', (-13.0, 9.5, 2.2))
        T.ink(T.box(f'pt_body_{i}', (1.5, 0.9, 0.7), (0, 0, 0.75), F.toon(f'pt_col_{i}', col), parent=tp, bevel=0.06), 0.01)
        T.ink(T.box(f'pt_cab_{i}', (0.7, 0.8, 0.7), (-0.3, 0, 1.45), F.toon('cab_glass', (0.55, 0.78, 0.92)), parent=tp, bevel=0.04), 0.008)
        for x, r in ((-0.5, 0.5), (0.55, 0.32)):
            for y in (-0.55, 0.55):
                T.ink(T.cyl(f'pt_w{i}{x}{y}', r, 0.26, (x, y, r), F.toon('tyre_blk', (0.12, 0.12, 0.13)), parent=tp, rot=(math.radians(90), 0, 0)), 0.008)
        A['tractors'].append(tp)

    # bacteria 1 -> 2 -> 4 -> 8 at the x=500 microscope set
    A['split_bacs'] = []
    m_bac = F.toon('bac_split', (0.86, 0.22, 0.28))
    for i in range(8):
        b = T.ink(T.cyl(f'sbac_{i}', 0.1, 0.34, (500, 0, 0.5), m_bac, seg=14, rot=(math.radians(75), 0, 0)), 0.008)
        A['split_bacs'].append(b)

    # Zzz over the farmhouse window
    A['zzz'] = []
    for i in range(3):
        cu = bpy.data.curves.new(f'zzz_{i}', 'FONT'); cu.body = 'Z'; cu.extrude = 0.04; cu.size = 0.55 + 0.2 * i; cu.align_x = 'CENTER'
        z = bpy.data.objects.new(f'zzz_{i}', cu); bpy.context.scene.collection.objects.link(z)
        cu.materials.append(_emit('zzz_w', (1.0, 1.0, 1.0), 1.3)); A['zzz'].append(z)

    # glowing step trail behind pacing Daisy
    m_tr = _emit('trail_lime', (0.75, 1.0, 0.25), 2.0)
    A['trail'] = [T.sphere(f'trail_{i}', 0.07, (0, 0, 0.27), m_tr, seg=10, scale=(1, 1, 0.35)) for i in range(18)]
    T.noink(*A['trail'])

    # flies + stink over the manure mountain
    m_fly = F.toon('fly_blk', (0.08, 0.08, 0.1))
    A['flies'] = [T.sphere(f'fly_{i}', 0.07, (0, 0, 0), m_fly, seg=8) for i in range(9)]
    m_st = _emit('stink_grn', (0.55, 0.85, 0.25), 1.2)
    A['stink'] = [T.sphere(f'stink_{i}', 0.09, (0, 0, 0), m_st, seg=8) for i in range(24)]
    T.noink(*A['stink'])

    # the sun arcing over the turned barn ridge
    A['sun'] = T.sphere('sun_arc', 0.9, (0, 0, 12), _emit('sun_glow', (1.0, 0.86, 0.3), 2.2), seg=20)
    T.noink(A['sun'])

    # vet pickup
    A['vet'] = _truck('vet_pickup', (0.96, 0.96, 0.95), (-16.0, 7.0, 0.0))
    T.ink(T.box('vet_cross_h', (0.6, 0.02, 0.16), (-0.45, -0.77, 0.85), _emit('vet_red', (0.92, 0.12, 0.15), 1.2), parent=A['vet']), 0.004)
    T.ink(T.box('vet_cross_v', (0.16, 0.02, 0.6), (-0.45, -0.77, 0.85), _emit('vet_red', (0.92, 0.12, 0.15), 1.2), parent=A['vet']), 0.004)

    for o in list(A.values()):
        if isinstance(o, bpy.types.Object) and o.parent is None:
            _vis(o, False)
    for lst in ('trail', 'flies', 'stink', 'snow', 'split_bacs', 'zzz'):
        for o in A[lst]: _vis(o, False)
    for nm in ('milk_pail', 'milk_stool', 'dairy_sign'):
        if nm in O: _keep(O[nm])
    _keep(O['farmer'])
    for c in O['herd']: _keep(c)


# ------------------------------------------------------------------------------------------------- per frame
def _billboard(p, anchor, cam_loc, toward=0.42, size=1.0):
    """Place an X-ray porthole `toward` m in front of `anchor` toward the camera, its disc facing the lens."""
    d = (Vector(cam_loc) - Vector(anchor)).normalized()
    p.location = Vector(anchor) + d * toward
    p.rotation_euler = (-d).to_track_quat('Y', 'Z').to_euler()
    p.scale = (size, size, size)


PASTURE = Vector((9.8, -10.2, 0.0))


def apply(t, O, daisy, cam_loc, cam_tgt, lens):
    expr = None
    fr = O['farmer']
    _restore(fr)
    for nm in ('milk_pail', 'milk_stool', 'dairy_sign'):
        if nm in O: _restore(O[nm])
    z_off = daisy.get('z_foot_offset', 0.0)
    f = _fwd(daisy); right = Vector((f.y, -f.x, 0.0))

    # ---- 1. pasture: the farmer milks Daisy by hand, two jets foam into the pail ("squeeze milk into a pail")
    t_sq = W('squeeze', 'squeeze milk', 6.3)
    t_200 = W('two', 'scale up to two hundred', 10.3)
    hand_milk = (3.05 <= t < 12.7) or (97.3 <= t < 102.75)
    if 97.3 <= t < 102.75:                       # "Now try milking two hundred cows by hand" - same spot, cow #1
        daisy.location = (PASTURE.x, PASTURE.y, z_off); daisy.rotation_euler = (0, 0, math.radians(-45))
        N.play(daisy, t, [('Idle_2', 0, 200, 0.4)])
        bpy.context.view_layer.update()
        f = _fwd(daisy); right = Vector((f.y, -f.x, 0.0))
        expr = ('tired', (6, -4), None)
    jets_on = False
    if hand_milk:
        base = Vector(daisy.location); base.z = 0.0
        udder = base - f * 0.42 + right * 0.18
        O['milk_pail'].location = udder + right * 0.15
        O['milk_stool'].location = udder + right * 0.95
        standing = 3.05 <= t < 12.7 and t >= t_200 - 0.2
        fr.location = udder + right * 0.92
        _face(fr, udder)
        if standing:                         # stands up and scratches his head at the 200 cows
            fr.location = udder + right * 1.3 - f * 0.4
            _face(fr, (0.0, -1.5, 0.0))
            N.play(fr, t, [('Idle', 0, 200, 0.6)])
            bpy.context.view_layer.update()
            farmer_hand_to_head(fr, t, _sm((t - t_200 - 0.1) / 0.4), 'R', True)
        else:
            N.play(fr, t, [('Idle', 0, 200, 0.4)])
            bpy.context.view_layer.update()
            farmer_sit(fr, 1.0)
            farmer_milk_hands(fr, t, 1.0)
            jets_on = t >= t_sq - 0.3 or t >= 97.3
    for j, ph in (('milk_jet1', 0.0), ('milk_jet2', math.pi)):
        o = bpy.data.objects.get(j)
        if o:
            on = jets_on and math.sin(t * 2 * math.pi * 2.0 + ph) > -0.2
            o.hide_render = o.hide_viewport = not on
            o.scale = (1, 1, 0.6 + 0.4 * abs(math.sin(t * 2 * math.pi * 2.0 + ph)))
    # sign pops on "you already have a dairy"
    t_dairy = W('dairy', 'already have a dairy', 8.2)
    if 'dairy_sign' in O:
        sg = O['dairy_sign']; v = _pop(t, t_dairy)
        if t < 3.05: v = 1.0
        sg.scale = Vector(_BASE['dairy_sign'][2]) * max(1e-3, min(1.15, v))
    if 9.1 <= t < 12.7:
        expr = ('panic', (-10, 6), '!')          # Daisy looks around at the crowd

    # ---- 2. mud: sore hind hoof lifted, head turned back at it
    if 13.0 <= t < 16.0:
        k = _win(t, 13.2, 15.9, 0.35)
        pose_hoof_lift(daisy, 0.8 * k, 'L')
    # spirit level on "tilted two percent", water sheets off to the drain on "water drains off"
    t_tilt = W('tilted', 'tilted two percent', 17.3); t_drain = W('water', 'so water drains', 18.4)
    lv = A['spirit_level']; _vis(lv, t_tilt <= t < 21.0)
    if t_tilt <= t < 21.0:
        v = _pop(t, t_tilt, 0.3)
        lv.scale = (v, v, v); lv.rotation_euler = (0, math.radians(-1.15), 0)
        A['lvl_bubble'].location.x = 0.06 * _sm((t - t_tilt - 0.3) / 0.5)
    ws = A['water_sheet']; _vis(ws, t_drain <= t < 21.0)
    if t_drain <= t < 21.0:
        for i, s in enumerate(A['water_strips']):
            s.location.x = -3.0 + ((t - t_drain) * 2.6 + i * 0.9) % 6.2

    # ---- 3. ice: farmer trowels it smooth; X-ray hip; farmer pushes the groover
    t_trw = W('troweled', 'troweled it smooth', 21.6)
    trw = A['power_trowel']
    on = t_trw - 0.3 <= t < 23.1
    _vis(trw, on)
    farmer_busy = False
    if on:
        u = t - t_trw
        trw.location = (-2.2 + 0.9 * math.cos(u * 0.9), 1.6 + 0.6 * math.sin(u * 0.9), 0.25)
        A['trowel_blades'].rotation_euler = (0, 0, t * 20.0)
        fr.location = Vector(trw.location) + Vector((-1.15, 0.0, -0.25)); fr.location.z = 0.25
        _face(fr, trw.location)
        N.play(fr, t, [('Idle', 0, 200, 0.6)]); bpy.context.view_layer.update()
        farmer_push(fr, 1.0); farmer_busy = True
    t_hip = W('hip', 'rip her hip', 26.7)
    xr = A['xr_hip']
    if t_hip - 0.1 <= t < 28.0:
        arm = _arm(daisy); hip = _bone_world(arm, 'BackLeg.R') or (Vector(daisy.location) + Vector((0, 0, 1.0)))
        _vis(xr, True)
        k = max(0.01, _pop(t, t_hip))
        _billboard(xr, hip, cam_loc, 0.45, max(0.01, min(1.1, k)))
        pop = _sm((t - t_hip - 0.5) / 0.25)
        A['xr_femur'].location = (0.05 + 0.13 * pop, -0.04 - 0.02 * pop, 0.06 - 0.12 * pop)
        A['xr_pulse'].hide_render = not (pop > 0.5 and math.sin(t * 16) > 0)
    else:
        _vis(xr, False)
    t_cut = W('cut', 'You cut grooves', 29.0)
    grv = A['groover']; on = t_cut - 0.4 <= t < 31.7
    _vis(grv, on)
    if on:
        u = _sm((t - t_cut + 0.4) / 2.9)
        grv.location = (-1.6, -3.2 + 6.4 * u, 0.25); grv.rotation_euler = (0, 0, math.radians(90))
        for i, d in enumerate(A['grv_dust']):
            ph = (t * 3.0 + i / 6.0) % 1.0
            d.location = (0.35 - 0.6 * ph, 0.1 * math.sin(i * 2.0), 0.1 + 0.4 * ph)
        fr.location = (-1.6, -3.2 + 6.4 * u - 1.0, 0.25); fr.rotation_euler = (0, 0, math.radians(90))
        N.play(fr, t * 0.8, [('Walk', 0, 200)]); bpy.context.view_layer.update()
        farmer_push(fr, 1.0); farmer_busy = True

    # ---- 4. hard concrete -> taps knee and refuses; mattresses: lies down, tries to stand, skids, flops
    t_ref = W('refuses', 'refuses to lie down', 36.8)
    if 36.0 <= t < 38.8:
        pose_knee_tap(daisy, _win(t, t_ref - 0.2, t_ref + 1.3, 0.25) * (0.6 + 0.4 * abs(math.sin(t * 6.0))))
    t_matt = W('mattresses', 'plush rubber mattresses', 41.8)
    t_stand = W('stand', 'tries to stand', 43.6)
    t_skid = W('skids', 'skids', 44.6)
    lie = 0.0
    if 34.7 <= t < 48.2:
        lie = _sm((t - t_matt - 0.6) / 0.6) * (1.0 - _sm((t - t_stand) / 0.6)) + _sm((t - t_skid - 0.9) / 0.35) * 0.95
        lie = min(1.0, lie)
    # sand: kneels and flops on "flops right down", lounges until July; bonus: lounging in the sand chewing cud
    t_flop = W('flops', 'flops right down', 53.4)
    if 48.2 <= t < 55.4:
        lie = _sm((t - t_flop + 0.25) / 0.6)
        if lie > 0.3: expr = ('bliss', (6, 2), None)
    if 157.1 <= t < 167.4:
        lie = 1.0 - _sm((t - 167.0) / 0.4)
    if lie > 0:
        pose_lie(daisy, lie)
    # mattresses fly out on "Rewind!"
    mk = bpy.data.objects.get('mattresses')
    if mk is not None:
        for i, o in enumerate(sorted(mk.children, key=lambda o: o.name)):
            if 47.8 <= t < 48.25:
                u = _sm((t - 47.8 - 0.02 * i) / 0.35)
                o.location.z = 0.07 + 3.5 * u; o.rotation_euler = (u * 3.0, u * 1.5, 0)
            else:
                o.rotation_euler = (0, 0, 0)
    # sand pours in a wave into every stall
    sp = A['sand_pour']; t_sand = W('sand', 'deep, soft sand', 50.2)
    on = t_sand - 1.6 <= t < t_sand + 1.4
    _vis(sp, on)
    if on:
        for n, d in enumerate(A['sand_drops']):
            i, j = divmod(n, 5)
            t0 = t_sand - 1.6 + i * 0.25
            ph = ((t - t0) * 2.2 + j / 5.0) % 1.0
            d.hide_render = d.hide_viewport = t < t0 or t > t0 + 1.2
            d.location = (-5.2 + i * 1.5, -3.4, 2.2 - 2.0 * ph)

    # ---- 5. July: the sun rides the ridge after the spin ("now the sun rides the roof")
    t_sun = W('sun', 'now the sun rides', 64.8)
    sun = A['sun']; on = (56.0 <= t < 62.2) or (t_sun - 0.3 <= t < 66.6)
    _vis(sun, on)
    if on:
        if t < 62.2:                         # low sun shining into the stall
            sun.location = (9.0, -16.0, 4.2)
        else:
            u = _sm((t - t_sun + 0.3) / 2.0)
            sun.location = (-12.0 + 24.0 * u, 0.0, 6.0 + 7.0 * math.sin(u * math.pi))

    # ---- 6. picky eater: licks up the grain, shoves the hay aside; loader drops hay / corn / grain into the TMR
    hp = A['hay_pile']
    on = 70.4 <= t < 75.1
    _vis(hp, on)
    if on:
        head = Vector(daisy.location) + f * 1.0
        t_lick = W('licks', 'licks up', 73.0); t_shove = W('shoves', 'shoves the hay', 74.0)
        sh = _sm((t - t_shove) / 0.45)
        hp.location = head + f * 0.35 + right * (0.55 * sh) + Vector((0, 0, 0.62 - z_off))
        hp.rotation_euler = (0, 0, math.atan2(f.y, f.x) + 0.6 * sh)
        for i, g in enumerate(A['grain']):
            g.hide_render = g.hide_viewport = t > t_lick + 0.12 * i
    for d, (wd, dflt) in zip(A['tmr_drops'], (('hay', 77.9), ('corn', 78.5), ('grain', 79.1))):
        t0 = W(wd, 'Hay, corn, and grain', dflt)
        on = t0 - 0.05 <= t < t0 + 0.9
        _vis(d, on)
        if on:
            u = _sm((t - t0) / 0.45)
            d.location = (-11.5, 1.5, 4.0 - 2.1 * u)
            s = 1.0 - 0.7 * _sm((t - t0 - 0.45) / 0.4)
            d.scale = (s, s, s)

    # ---- 7. winter + bunker silo: snow, harvester stream, tractors packing
    sn = A['snow']; on = 82.4 <= t < 85.9
    _vis(A['snow_piv'], on)
    if on:
        c = Vector(cam_loc) + (Vector(cam_tgt) - Vector(cam_loc)).normalized() * 7.0
        for i, s in enumerate(sn):
            s.hide_render = s.hide_viewport = False
            ph = ((t * 0.35 + (i * 0.618) % 1.0)) % 1.0
            s.location = (c.x + ((i * 1.37) % 9.0) - 4.5 + 0.3 * math.sin(t + i), c.y + ((i * 2.11) % 6.0) - 3.0, c.z + 4.5 - 9.0 * ph)
    t_chop = W('chop', 'chop it green', 86.2); t_pack = W('pack', 'pack it down', 87.6)
    hv = A['harvester']; hs = A['harvest_stream']
    on = t_chop - 0.2 <= t < t_pack + 0.3
    _vis(hv, on); _vis(hs, on)
    if on:
        hv.location = (-19.6, 1.0 + 0.9 * (t - t_chop), 0.0)
        p0 = Vector(hv.location) + Vector((1.4, 0.4, 3.4)); p1 = Vector((-15.2, 6.8, 1.6))
        for i, c in enumerate(A['chop']):
            u = ((t * 1.6) + i / len(A['chop'])) % 1.0
            p = p0.lerp(p1, u); p.z += 2.2 * math.sin(u * math.pi)
            c.location = p
    for i, tp in enumerate(A['tractors']):
        on = t_pack - 0.2 <= t < 90.0
        _vis(tp, on)
        if on:
            u = (t - t_pack) * 0.55 + i * 0.5
            x = -13.0 + 2.2 * math.sin(u * math.pi)
            tp.location = (x, 8.5 + i * 2.0, 2.15)
            tp.rotation_euler = (0, 0, 0.0 if math.cos(u * math.pi) > 0 else math.pi)

    # ---- 8. the endless line of cows waiting while he hand-milks cow #1; parlor walk-in
    t_walk = W('walks', 'she walks into a parlor', 103.0)
    herd = O['herd']
    moved = A.setdefault('_moved', set())
    for c in herd:
        if c.name in moved:
            b0 = _BASE[c.name]; c.location.x, c.location.y = b0[0].x, b0[0].y; c.rotation_euler = b0[1].copy()
    moved.clear()
    if 97.3 <= t < 102.75:
        for i, c in enumerate(herd[:11]):
            _vis(c, True)
            moved.add(c.name)
            c.location = (PASTURE.x - 2.4 * (i + 1), PASTURE.y + 0.25 * (i + 1) + 0.25 * math.sin(i * 1.7), _BASE[c.name][0].z)
            _face(c, PASTURE)
            N.play(c, t + i * 0.37, [('Idle_HitReact_Left' if i % 3 == 0 else 'Idle', 0, 200, 0.5)])
    if t_walk - 0.2 <= t < 104.6:
        par = Vector((11.5, 1.5, 0.0))
        u = _sm((t - t_walk) / 1.6)
        for i, c in enumerate(herd[:5]):
            _vis(c, True)
            slot = par + Vector((-2.2 + 1.3 * (i % 4), -1.4 + 0.1 * i, 0.24))
            start = slot + Vector((-4.0, -3.0, -0.24))
            p = start.lerp(slot, u)
            moved.add(c.name); c.location = p
            c.rotation_euler = (0, 0, math.radians(35))
            N.play(c, t * 1.2 + i * 0.3, [('Walk' if u < 0.98 else 'Idle', 0, 200, 0.6)])

    # ---- 9. bacteria split 1 -> 2 -> 4 -> 8
    sb = A['split_bacs']; on = 109.4 <= t <= 114.3
    for b in O.get('milk_bacs', []):
        b.hide_render = b.hide_viewport = on
    if on:
        t_bac = W('bacteria', 'hot tub for bacteria', 110.6)
        gen = 0
        for g, tg in enumerate((t_bac - 0.6, t_bac + 0.2, t_bac + 1.0)):
            if t >= tg: gen = g + 1
        n = 2 ** gen
        u = _sm((t - (t_bac - 0.6 + 0.8 * (gen - 1))) / 0.5) if gen else 1.0
        for i, b in enumerate(sb):
            show = i < n
            b.hide_render = b.hide_viewport = not show
            if not show: continue
            a = i * 2.399 + 0.4
            r = 0.12 + 0.13 * math.sqrt(i)
            parent_i = i - n // 2 if i >= n // 2 else i
            pa = parent_i * 2.399 + 0.4; pr = 0.12 + 0.13 * math.sqrt(max(0, parent_i))
            k = u if i >= n // 2 else 1.0
            x = (pr * math.cos(pa)) * (1 - k) + r * math.cos(a) * k
            y = (pr * math.sin(pa)) * (1 - k) + r * math.sin(a) * k
            b.location = (500.0 + x, y * 0.6, 0.5 + 0.35 * y + 0.03 * math.sin(t * 5 + i))
            b.rotation_euler = (math.radians(75), 0, a + 0.3 * math.sin(t * 2 + i))
            pinch = 1.0 - 0.35 * math.sin(math.pi * min(1.0, k)) if i >= n // 2 else 1.0
            b.scale = (pinch, pinch, 1.0)
    else:
        for b in sb: b.hide_render = b.hide_viewport = True

    # ---- 10. Zzz over the farmhouse ("Miss it while you sleep"); step trail while she paces; phone shown in 2D
    t_sleep = W('sleep', 'while you sleep', 125.3)
    on = t_sleep - 0.6 <= t < 127.6
    win = Vector((18.1, -7.4, 2.7))
    for i, z in enumerate(A['zzz']):
        z.hide_render = z.hide_viewport = not on
        if on:
            ph = ((t - t_sleep) * 0.6 + i / 3.0) % 1.0
            z.location = win + Vector((0.5 * ph + 0.2 * math.sin(t * 2 + i), -0.3, 1.6 * ph))
            d = Vector(cam_loc) - z.location
            z.rotation_euler = (math.radians(90), 0, math.atan2(d.x, -d.y))
            s = 0.5 + 0.8 * ph; z.scale = (s, s, s)
    t_pace = W('paces', 'paces like', 129.4)
    on = t_pace - 0.6 <= t < 132.6
    for i, d in enumerate(A['trail']):
        d.hide_render = d.hide_viewport = not on
        if on:
            tk = t - 0.11 * (i + 1)
            side = 0.18 if i % 2 else -0.18
            x = math.sin(tk * 2.2) * 1.8
            d.location = (x, -0.6 + side, 0.27)
            s = 1.0 - i / 20.0; d.scale = (s, s, 0.35 * s)

    # ---- 11. manure: flies, stink, farmer pinches his nose, Daisy peers around the corner
    t_man = W('manure', 'tons of manure', 136.2)
    on = t_man - 0.6 <= t < 143.6
    mc = Vector((-9.5, -6.5, 2.0))
    for i, fl in enumerate(A['flies']):
        fl.hide_render = fl.hide_viewport = not on
        if on:
            a = t * (3.0 + 0.4 * i) + i
            fl.location = mc + Vector((1.9 * math.cos(a), 1.5 * math.sin(a), 0.8 + 0.4 * math.sin(a * 1.7)))
    for i, s in enumerate(A['stink']):
        s.hide_render = s.hide_viewport = not on
        if on:
            ln = i // 8; k = i % 8
            ph = ((t * 0.5) + k / 8.0) % 1.0
            s.location = mc + Vector((-1.2 + 1.2 * ln + 0.25 * math.sin(ph * 9 + ln), 0.3 * ln - 0.3, 0.6 + 2.4 * ph))
            v = 1.0 - ph; s.scale = (v, v, v)
    if t_man - 0.6 <= t < 142.0 and not farmer_busy:
        fr.location = (-6.6, -8.9, 0.0); _face(fr, (-9.5, -6.5, 0.0))
        N.play(fr, t, [('Idle', 0, 200, 0.6)]); bpy.context.view_layer.update()
        farmer_hand_to_head(fr, t, _sm((t - t_man) / 0.4), 'R', False)
        daisy.location = (-5.0, -4.6, z_off); _face(daisy, (-9.5, -6.5, 0.0))
        N.play(daisy, 0.42, [('Idle_HitReact_Left', 0, 200, 1.0, False)])
        expr = ('panic', (-10, -4), '!')

    # ---- 12. digester bacteria chomp and burp (x=520 set)
    if 146.4 <= t <= 149.9:
        for i in range(4):
            ab = bpy.data.objects.get(f'abac_{i}'); gb = bpy.data.objects.get(f'gasb_{i}')
            if ab:
                ch = 1.0 + 0.12 * math.sin(t * 9.0 + i)
                ab.scale = (1.1 * ch, 0.9 / ch, 1.0 * ch)
            if gb:
                ph = (t * 0.9 + i * 0.25) % 1.0
                base = ab.location if ab else Vector((0, 0, 0))
                gb.location = (base.x + 0.05, base.y, base.z + 0.3 + 1.2 * ph)
                s = 0.6 + 0.8 * ph; gb.scale = (s, s, s)

    # ---- 13. bonus: rumen X-ray + cud bolus riding up in sync with the jaw; vet pickup pulls up
    t_cud = W('cud', 'chews her cud', 159.6)
    t_drop = W('drops', 'number drops', 161.9)
    xr = A['xr_rum']
    if t_cud - 0.2 <= t < t_drop + 0.6:
        arm_d = _arm(daisy); hd = _bone_world(arm_d, 'Head') or (Vector(daisy.location) + f * 1.0 + Vector((0, 0, 1.0)))
        body = hd.lerp(Vector(daisy.location) + Vector((0, 0, 0.55)), 0.5)       # shoulder: stays in the face shot
        k = max(0.01, _pop(t, t_cud))
        k *= 1.0 - _sm((t - t_drop - 0.2) / 0.35)
        _vis(xr, k > 0.02)
        _billboard(xr, body + Vector((0, 0, 0.15)), cam_loc, 0.7, 0.8 * max(0.01, min(1.1, k)))
        A['xr_rumen'].rotation_euler = (0, 0.25 * math.sin(t * 2.5), 0)
        chewing = t < t_drop
        ph = (t * 0.55) % 1.0 if chewing else 0.0
        A['xr_bolus'].location = (-0.04 - 0.16 * ph, -0.06, 0.07 + 0.26 * ph)
        A['xr_bolus'].hide_render = not chewing
    else:
        _vis(xr, False)
    if t >= 161.6 and 157.1 <= t < 167.4:
        expr = ('tired', (0, -8), '!')
    t_vet = W('vet', 'call the vet', 163.5)
    vt = A['vet']; on = t_vet - 0.4 <= t < 167.4
    _vis(vt, on)
    if on:
        u = _sm((t - t_vet + 0.4) / 1.5)
        vt.location = (-16.0 + 9.5 * u, 7.0, 0.0)
        vt.rotation_euler = (0, 0, 0)

    if 'oak' in O:                         # the oak stands between the night camera and the farmhouse window
        _vis(O['oak'], not (124.0 <= t < 127.6))
    # keep the subject clear: Rosie off the milking spot, herd cows next to Daisy out of the bonus close-up
    if hand_milk:
        _vis(O['rosie'], False)
    if 157.1 <= t < 167.4:
        for c in O['herd']:
            if (Vector(c.location) - Vector(daisy.location)).length < 4.0: _vis(c, False)

    # ---- camera: the hand-milking shots frame cow + farmer + pail, not only her face
    if (4.2 <= t < 8.5) or (97.3 <= t < 102.6):
        base = Vector(daisy.location); base.z = 0.0
        c = base - f * 0.2 + right * 0.5 + Vector((0, 0, 0.7))
        cam_loc = c + right * 2.6 + f * 2.9 + Vector((0, 0, 0.6)); cam_tgt = c + right * 0.4; lens = 32.0
        if t >= 99.5:                          # pull back: the line of cows stretches to the horizon
            u = _sm((t - 99.5) / 1.6)
            cam_loc = cam_loc.lerp(base + Vector((2.2, -6.2, 3.0)), u)
            cam_tgt = cam_tgt.lerp(base + Vector((-9.0, 0.8, 0.6)), u); lens = 32.0 - 4.0 * u
    if t_walk - 0.2 <= t < 104.4:
        cam_loc = Vector((15.5, -6.5, 3.4)); cam_tgt = Vector((10.0, 0.3, 0.9)); lens = 30.0
    if 82.3 <= t < 85.9:                        # winter: empty bunk, falling snow (wide)
        pass
    return cam_loc, cam_tgt, lens, expr
