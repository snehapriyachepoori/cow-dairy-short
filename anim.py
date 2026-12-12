"""anim.py — Exact 173.6s (2:53.6) Chatterbox-Synced Timeline Animation, Expressive Cow Acting & Camera Engine.

Every beat is locked to exact Whisper/energy.json timestamps of voice.wav (Chatterbox 'rick turbo v2'):
   0.00 -   3.08: HOOK (Frame 1 Ice-Split Panic Close-Up + '!' badge!)
   3.08 -   5.50: VHS Rewind to One Cow & Bucket
   5.50 -   8.56: Pasture Hand-Milking -> "A DAIRY"
   8.56 -  12.76: Scale-Up 200 Cows Herd Drop!
  12.76 -  20.62: Trap 1 Spring Mud -> Concrete Floor Slope (1/10)
  20.62 -  34.68: Mistake 1 Smooth Ice -> Slip -> Rewind -> Grooved Floor (2/10)
  34.68 -  55.44: Mistake 2 Hard Concrete -> Mattresses 2x Lame -> Rewind -> Deep Golden Sand (3/10)
  55.44 -  69.96: Trap 4 July Oven (70F) -> 90-deg East-West Barn Spin -> Open Ridge + Fans + Soakers (4/10)
  69.96 -  81.44: Trap 5 Picky Eater -> Real Cutaway TMR Twin Helical Augers & Knives (5/10)
  81.84 -  97.16: Trap 6 Winter Corn -> Bunker Silo + Plastic + Domino Tire Grid (6/10)
  97.40 - 108.12: Trap 7 Hand Milking -> Herringbone Parlor + 60/min Pulsator Teat-Cup Cutaway (7/10)
 108.12 - 120.54: Trap 8 100F Milk Bacteria Microscope Dive -> Plate Cooler -> 3,000-Gal Bulk Tank Cutaway (8/10)
 120.66 - 132.70: Trap 9 12-Hour Heat Window -> Activity Collar + 2 a.m. Farmhouse Phone (9/10)
 132.70 - 143.90: Fake Ending Golden Orbit -> 15-Ton Manure Mountain + Cracking 3D WASTE Stamp
 143.90 - 157.14: Trap 10 Payoff: Underground Digester + Methane Microscope + Real Biogas Engine Pistons -> Glowing Power (10/10)
 157.14 - 167.80: Bonus Tip (8h Cud Chew) + Seamless Return to Frame 1 Ice-Split Loop!
"""
import math
import bpy
from mathutils import Vector, Matrix
import toon as T
import nature as N
import farm as F
import expressive_cow as EC
import machines as MC
import scene as S
import timeline as TL

FPS = 60
IDLE_SPEED = 0.45        # idle clips at full speed loop every ~1 s and read as constant nodding
END_T = TL.END_T          # real voice length; design times below are mapped by timeline.old()
SHOTS = [('A', 0.0, END_T)]


def plan(f):
    t = f / FPS
    return t, [('A', 1.0)]


def _set_vis(obj, show):
    if obj is None:
        return
    obj.hide_render = not show
    obj.hide_viewport = not show
    for c in obj.children_recursive:
        c.hide_render = not show
        c.hide_viewport = not show


def _lerp(a, b, u):
    u = max(0.0, min(1.0, u))
    return a + (b - a) * u


def _smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _vlerp(va, vb, u):
    u = _smooth(u)
    return Vector(va).lerp(Vector(vb), u)


def _spread_legs(root, back=0.0, front=0.0, wobble=0.0):
    """Splay the rigged cow's legs sideways (back = the ice splits, front = the mattress skid), 0..1 each.
    Rotates each hip bone about the body's long axis, outward, then drops the body so the hooves stay ON the floor."""
    arm = bpy.data.objects.get(root.get('arm') or '')
    if arm is None or (back <= 0 and front <= 0):
        return
    pbs = arm.pose.bones
    need = ('Head', 'Tail1', 'BackLeg.L', 'BackLeg.R', 'BackLowerLeg.L')
    if any(n not in pbs for n in need):
        return
    bpy.context.view_layer.update()
    feet = [n for n in ('BackLowerLeg.L', 'BackLowerLeg.R', 'FrontLowerLeg.L', 'FrontLowerLeg.R') if n in pbs]
    W = arm.matrix_world
    z0 = min((W @ pbs[n].tail).z for n in feet)
    # body axes from the bones themselves: lat = left hip -> right hip, up = foot -> hip, fwd = lat x up
    hl, hr = pbs['BackLeg.L'].head, pbs['BackLeg.R'].head
    lat_ax = (hl - hr).normalized()
    up_ax = (hl - pbs['BackLowerLeg.L'].tail).normalized()
    fwd = lat_ax.cross(up_ax).normalized()
    mid = (pbs['Head'].head + pbs['Tail1'].head) * 0.5
    for side in ('L', 'R'):
        for hip, foot, amt, deg in (('BackLeg.' + side, 'BackLowerLeg.' + side, back, 42.0),
                                     ('FrontUpperLeg.' + side, 'FrontLowerLeg.' + side, front, 30.0)):
            if amt <= 0 or hip not in pbs or foot not in pbs:
                continue
            pb = pbs[hip]
            lat = pb.head - mid; lat = lat - fwd * lat.dot(fwd)
            leg = pbs[foot].tail - pb.head
            sign = 1.0 if fwd.cross(leg).dot(lat) > 0 else -1.0
            ang = math.radians(deg * amt * (1.0 + wobble)) * sign
            P = pb.head.copy()
            R = Matrix.Translation(P) @ Matrix.Rotation(ang, 4, fwd) @ Matrix.Translation(-P)
            pb.matrix = R @ pb.matrix
            bpy.context.view_layer.update()
    z1 = min((W @ pbs[n].tail).z for n in feet)
    root.location.z -= (z1 - z0)
    bpy.context.view_layer.update()


def _clear_view(O, cam_loc, cam_tgt):
    """Hide any background cow that sits between the camera and what it looks at, or right at the lens."""
    cl = Vector(cam_loc); tg = Vector(cam_tgt); d = tg - cl; L = max(0.5, d.length); d = d / L
    for c in list(O['herd']) + [O['rosie'], O['swiss']]:
        if c.hide_render:
            continue
        p = c.matrix_world.translation + Vector((0, 0, 0.75))
        v = p - cl; along = v.dot(d); perp = (v - d * along).length
        if v.length < 2.6 or (0.0 < along < L - 0.9 and perp < 1.35):
            _set_vis(c, False)


def _splits_amount(t):
    """Design-time amount of the ice splits: the hook, 'her back legs shoot apart', and the loop ending."""
    if t < 3.1 or t >= 167.5:
        return 1.0
    if 22.94 <= t <= 28.05:
        return _smooth((t - 24.55) / 0.30)          # shoots apart on the word 'apart', held until 'Rewind!'
    return 0.0


CAM_KEYS = [
    # 0-3.1s: HOOK (Frame 1 Ice-Split Panic Close-Up!)
    (0.0,    (1.55, -2.35, 1.35),   (0.05, 0.0, 1.05),    40),
    (3.0,    (1.45, -2.20, 1.30),   (0.05, 0.0, 1.02),    42),
    # 3.1-12.8s: Rewind -> Pasture Hand-Milking -> 200 Cows Herd Drop
    (4.5,    (11.3, -12.6, 1.15),   (9.8, -10.2, 0.80),   40),
    (8.0,    (12.8, -14.8, 1.85),   (10.0, -9.8, 1.05),   36),
    (11.0,   (10.0, -18.5, 11.5),   (0.0, -1.5, 0.8),     30),
    # 12.8-20.6s: Spring Mud -> Concrete Floor Slope (1/10)
    (13.5,   (1.8, -2.8, 1.15),     (0.0, 0.0, 0.95),     40),
    (16.8,   (9.5, -12.0, 6.2),     (0.0, 0.0, 0.4),      34),
    (20.0,   (7.5, -10.5, 4.5),     (0.0, 0.0, 0.5),      36),
    # 20.6-34.7s: Smooth Ice -> Slip -> Rewind -> Grooved Floor (2/10)
    (22.0,   (2.4, -3.5, 1.25),     (0.0, 0.0, 0.95),     40),
    (25.0,   (1.55, -2.35, 1.35),   (0.05, 0.0, 1.05),    42),
    (28.5,   (1.9, -2.6, 1.10),     (0.0, 0.0, 0.95),     44),
    (33.5,   (2.8, -4.2, 1.35),     (0.0, 0.0, 0.85),     38),
    # 34.7-55.4s: Concrete -> Mattresses 2x Lame -> Rewind -> Deep Golden Sand (3/10)
    (36.0,   (1.8, -5.8, 1.25),     (0.0, -3.6, 1.05),    40),
    (42.0,   (4.2, -7.8, 3.2),      (0.0, -3.6, 0.85),    36),
    (46.0,   (1.9, -6.0, 1.25),     (0.0, -3.6, 1.02),    40),
    (53.0,   (1.8, -5.8, 1.22),     (0.0, -3.6, 0.98),    40),
    # 55.4-70.0s: July Oven (70F) -> 90-deg East-West Barn Spin -> Fans & Soakers (4/10)
    (57.0,   (2.2, -5.5, 1.45),     (0.4, -3.2, 1.15),    38),
    (61.0,   (1.8, -5.2, 1.40),     (0.3, -3.2, 1.12),    40),
    (63.8,   (12.0, -18.0, 15.0),   (0.0, 0.0, 1.2),      30),
    (66.5,   (11.0, -16.0, 9.5),    (0.0, 0.0, 2.2),      32),
    (68.8,   (5.0, -8.6, 2.9),      (-1.0, -2.4, 2.2),    32),     # outside the barn columns
    # 70.0-81.4s: Picky Eater -> Real Cutaway TMR Twin Helical Augers & Knives (5/10)
    (73.0,   (1.8, -3.5, 1.35),     (0.0, -1.6, 1.05),    40),
    (76.2,   (-9.8, -3.4, 2.5),     (-11.5, 1.5, 1.45),   38),
    (80.5,   (-10.2, -2.8, 2.4),    (-11.5, 1.5, 1.55),   40),
    # 81.8-97.2s: Winter Corn -> Bunker Silo + Plastic + Tires (6/10)
    (84.0,   (-18.0, -6.0, 6.5),    (-22.5, 2.0, 1.5),    34),
    (88.5,   (-6.8, -1.8, 8.2),     (-13.0, 9.5, 1.4),    30),     # high 3/4 on the whole bunker: pile, plastic, tires
    (92.0,   (-7.2, -1.2, 7.6),     (-13.0, 9.5, 1.6),    30),
    (96.5,   (-7.0, -1.6, 7.9),     (-13.0, 9.5, 1.4),    30),
    # 97.4-108.1s: Hand Milking -> Herringbone Parlor + 60/min Pulsator Teat-Cup Cutaway (7/10)
    (100.0,  (12.0, -13.0, 1.5),    (10.0, -10.2, 1.0),   38),
    (103.5,  (12.1, -0.7, 1.35),    (11.5, 1.1, 1.15),    42),
    (107.5,  (12.3, -0.9, 1.40),    (11.5, 1.1, 1.15),    42),
    # 108.1-120.5s: 100F Milk Bacteria Microscope Dive -> Plate Cooler -> Bulk Tank Cutaway (8/10)
    # (109.5 - 114.2s = Microscope Dive 1 at x=500)
    (115.5,  (12.5, 0.6, 2.1),      (12.2, 6.2, 1.25),    36),
    (120.0,  (12.8, 1.0, 2.0),      (12.5, 6.2, 1.25),    38),
    # 120.7-132.7s: 12-Hour Heat Window -> Activity Collar + 2 a.m. Farmhouse Phone (9/10)
    (123.0,  (1.8, -3.2, 1.40),     (0.0, -0.8, 1.10),    40),
    (125.8,  (16.5, -10.0, 2.6),    (18.8, -6.2, 2.2),    38),
    (130.5,  (2.2, -3.6, 1.45),     (0.0, -0.6, 1.12),    40),
    # 132.7-143.9s: Fake Ending Orbit -> 15-Ton Manure Mountain + Cracking WASTE Stamp
    (133.8,  (16.0, -22.0, 14.0),   (0.0, -2.0, 1.5),     30),
    (137.5,  (-4.5, -13.0, 3.8),    (-9.5, -6.5, 1.8),    36),
    (142.5,  (-5.0, -12.5, 3.5),    (-9.5, -6.5, 1.9),    38),
    # 143.9-157.1s: Underground Digester + Methane Microscope -> REAL BIOGAS ENGINE PISTONS -> Glowing Power (10/10)
    # (146.5 - 149.8s = Microscope Dive 2 at x=520)
    (150.2,  (-1.2, -19.5, 3.4),    (-4.2, -12.0, 1.25),  36),     # out of the genset roof
    (153.2,  (-1.2, -21.0, 6.8),    (-7.5, -10.2, 2.2),   34),
    (156.8,  (-2.0, -22.0, 8.2),    (-7.0, -9.5, 2.0),    32),
    # 157.1-173.6s: Bonus Cud-Chew Tip -> Seamless Return to Frame 1 Ice-Split Loop!
    (160.5,  (1.8, -5.8, 1.22),     (0.0, -3.6, 0.98),    40),
    (164.5,  (1.8, -5.8, 1.22),     (0.0, -3.6, 0.98),    40),
    (173.6,  (1.55, -2.35, 1.35),   (0.05, 0.0, 1.05),    40),
]


def _face_first_override(t, cam_loc, cam_tgt, lens, daisy_head, daisy_body):
    if t < 3.05 or (22.5 <= t <= 34.7) or t >= 167.5:
        # face + legs (the splits / the grooves): aim between head and body, low 3/4 front angle
        c = (daisy_head + daisy_body) * 0.5
        return c + Vector((2.7, -3.9, 0.05)), c + Vector((0.0, 0.0, -0.10)), 30.0
    if 3.05 <= t <= 8.5:          # cut on the rewind straight to the pasture (the glide flew through Daisy)
        return daisy_head + Vector((2.2, -3.1, 0.45)), daisy_head + Vector((0.35, -0.15, -0.25)), 36.0
    if 34.7 <= t <= 62.2:
        off = Vector((1.95, -2.85, 0.36)) if t >= 55.4 else Vector((1.80, -2.65, 0.30))
        return daisy_head + off, daisy_head + Vector((0.15, 0.0, -0.14)), 38.0
    if 70.0 <= t <= 74.8:
        return daisy_head + Vector((1.70, -2.45, 0.35)), daisy_head + Vector((0.05, 0.0, -0.15)), 38.0
    if (120.7 <= t <= 124.0) or (127.5 <= t <= 132.5) or (157.2 <= t < 167.5):
        return daisy_head + Vector((1.80, -2.55, 0.30)), daisy_head + Vector((0.05, 0.0, -0.12)), 38.0
    return cam_loc, cam_tgt, lens


def _cam_at(t):
    if 109.5 <= t <= 114.2:
        u = (t - 109.5) / 4.7
        return Vector((500.0 + math.sin(u * 2.0) * 0.25, -2.1 + u * 0.45, 0.55)), Vector((500.0, 0.0, 0.50)), 45.0
    if 146.5 <= t <= 149.8:
        u = (t - 146.5) / 3.3
        return Vector((520.0 + math.sin(u * 2.0) * 0.2, -2.0 + u * 0.35, 0.55)), Vector((520.0, 0.0, 0.45)), 45.0

    for i in range(len(CAM_KEYS) - 1):
        t0, p0, g0, l0 = CAM_KEYS[i]
        t1, p1, g1, l1 = CAM_KEYS[i + 1]
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-4, t1 - t0)
            return _vlerp(p0, p1, u), _vlerp(g0, g1, u), _lerp(l0, l1, _smooth(u))
    _, p, g, l = CAM_KEYS[-1]
    return Vector(p), Vector(g), l


def apply(shot, t):
    t = TL.old(t)             # real voice time -> design time (see timeline.py)
    O = S.O
    cam = T.O['cam']
    cam_loc, cam_tgt, lens = _cam_at(t)
    T.look(cam, cam_loc, cam_tgt, lens=lens)

    # 1. Season & Mood Sky Grade
    if t < 3.1 or (22.0 <= t <= 28.1) or t >= 167.5:
        T.sky((0.76, 0.88, 0.96))
    elif 12.7 <= t <= 16.5:
        T.sky((0.72, 0.76, 0.78))
    elif 55.4 <= t <= 65.5:
        T.sky((0.98, 0.80, 0.52))
    elif 124.0 <= t <= 127.5:
        T.sky((0.14, 0.20, 0.36))
    elif 132.7 <= t < 167.5:
        T.sky((0.96, 0.74, 0.46))
    else:
        T.sky(F.PAL['sky'])

    # 2. Barn Turntable & Progressive Build Visibility
    tt = O['barn_turntable']
    if t < 62.2:
        tt.rotation_euler = (0, 0, math.radians(90)) if (12.7 <= t < 62.2) else (0, 0, 0)
    elif t <= 66.0:
        u = _smooth((t - 62.2) / 3.8)
        tt.rotation_euler = (0, 0, math.radians(90 * (1.0 - u)))
    else:
        tt.rotation_euler = (0, 0, 0)

    _set_vis(O['mud_sheet'], 12.7 <= t < 16.2)
    _set_vis(O['ghost_slab'], 15.6 <= t < 16.8)
    _set_vis(O['barn_slab'], t < 3.1 or t >= 16.2)
    _set_vis(O['ice_sheet'], t < 3.1 or (20.8 <= t < 28.2) or t >= 167.5)
    _set_vis(O['grooves'], 28.3 <= t < 167.5)
    _set_vis(O['stall_loops'], 40.5 <= t < 167.5)
    _set_vis(O['mattresses'], 40.8 <= t < 48.2)
    _set_vis(O['sand_beds'], 48.3 <= t < 167.5)
    _set_vis(O['feed_bunk'], 65.5 <= t < 167.5)
    _set_vis(O['closed_barn_shell'], 55.4 <= t < 65.5)
    _set_vis(O['modern_barn_shell'], 65.5 <= t < 167.5)
    _set_vis(O['fans_group'], 66.1 <= t < 167.5)
    _set_vis(O['soaker_line'], 67.2 <= t < 167.5)
    _set_vis(O['therm'], 56.0 <= t <= 69.5)
    _set_vis(O['daisy_collar'], 127.1 <= t < 167.5)
    _set_vis(O['power_glow'], 150.2 <= t < 167.5)

    for bl in O['fan_blades']:
        bl.rotation_euler = (t * 14.0, 0, 0)
    MC.animate_machines(O, t)
    O['clouds'].location.x = math.sin(t * 0.04) * 8.0
    O['alley_scraper'].location.x = 5.0 - ((t * 1.4) % 10.0)

    # Cracking 3D Red WASTE Stamp at t >= 141.8 ("This farm gets paid by it!")
    crack = _smooth((t - 141.8) / 0.9) if t >= 141.8 else 0.0
    O['waste_l'].location = (-0.68 - 0.85 * crack, 0, 2.75 - 1.1 * crack)
    O['waste_l'].rotation_euler = (0, math.radians(-28 * crack), 0)
    O['waste_r'].location = (0.68 + 0.85 * crack, 0, 2.75 - 1.1 * crack)
    O['waste_r'].rotation_euler = (0, math.radians(28 * crack), 0)

    # Bunker silo: 'Seal it under plastic, tires touching tires' (design 89.82 - 92.70)
    pl = O.get('bs_plastic')
    if pl is not None:
        u = _smooth((t - 89.95) / 0.8)
        _set_vis(pl, t >= 89.95)
        pl.location.z = 2.16 + 2.2 * (1.0 - u)
    tires = O.get('_tires')
    if tires is None:
        tires = sorted([o for o in bpy.data.objects if o.name.startswith('tire_')], key=lambda o: (o.location.y, o.location.x))
        O['_tires'] = tires
    for k, tr in enumerate(tires):
        t0 = 90.9 + 1.6 * k / max(1, len(tires) - 1)
        v = _smooth((t - t0) / 0.18)
        tr.hide_render = tr.hide_viewport = v <= 0.0
        tr.scale = (max(v, 1e-3),) * 3

    infl = 0.55 + 0.25 * _smooth((t - 145.0) / 3.0)
    O['dig_dome'].scale = (1.0, 1.0, infl)

    # 3. Hero Daisy Positioning, Skeletal Clip & Expressive Mood
    daisy = O['daisy']
    z_off = daisy.get('z_foot_offset', 0.0)
    if 3.1 <= t < 12.7:
        daisy.location = (9.8, -10.2, 0.0 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-45))
        N.play(daisy, t, [('Idle_2', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = 'bliss', (4, 2), None
    elif t < 3.1 or (22.5 <= t <= 28.0) or t >= 167.5:
        daisy.location = (0.0, 0.0, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, 0.42, [('Idle_HitReact_Left', 0, 200, 1.0, False)])     # one held panic pose (the old 0.4 s loop nodded)
        mood, gaze, badge = 'panic', (-8, -14), '!'
    elif 12.7 <= t < 16.2:
        daisy.location = (0.0, 0.0, 0.04 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_Headlow', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = 'tired', (-6, -12), '!'
    elif 28.0 < t < 34.7:
        daisy.location = (0.0, 0.0, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_2', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = 'bliss', (6, 2), None
    elif 34.7 <= t < 48.2:
        daisy.location = (0.0, -3.6, 0.26 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-55))
        clip = 'Idle_HitReact_Right' if t >= 42.8 else 'Idle'
        N.play(daisy, t, [(clip, 0, 200, IDLE_SPEED)])
        mood = 'panic' if t >= 42.8 else 'skeptical'
        gaze = (10, -10)
        badge = '!' if t >= 42.8 else '?'
    elif 48.2 <= t < 55.4:
        daisy.location = (0.0, -3.6, 0.36 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_2', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = 'bliss', (6, 4), None
    elif 55.4 <= t < 66.0:
        daisy.location = (0.0, -3.2, 0.36 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_Headlow', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = 'tired', (0, -8), None
    elif 70.0 <= t < 75.0:
        daisy.location = (0.0, -1.6, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-55))
        N.play(daisy, t, [('Eating', 0, 200, 0.6)])
        mood, gaze, badge = 'skeptical', (16, -10), '?'
    elif 120.7 <= t < 132.7:
        daisy.location = (math.sin(t * 2.2) * 1.8, -0.6, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-45 + math.cos(t * 2.2) * 20))
        N.play(daisy, t * 1.4, [('Walk', 0, 200)])
        mood, gaze, badge = 'normal', (8, 4), '!' if t > 128.0 else None
    elif 157.1 <= t < 167.5:
        daisy.location = (0.0, -3.6, 0.36 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        sick = t >= 161.6
        N.play(daisy, t, [('Idle_Headlow' if sick else 'Idle_2', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = ('tired' if sick else 'bliss'), (0, -6 if sick else 4), ('!' if sick else None)
    else:
        daisy.location = (0.0, -1.8, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_2', 0, 200, IDLE_SPEED)])
        mood, gaze, badge = 'bliss', (4, 2), None

    bpy.context.view_layer.update()
    sp = _splits_amount(t)
    skid = _smooth((t - 44.75) / 0.30) * (1.0 - _smooth((t - 47.7) / 0.3)) if 44.3 <= t <= 48.1 else 0.0
    if sp > 0 or skid > 0:
        _spread_legs(daisy, back=sp + 0.3 * skid, front=0.25 * sp + skid, wobble=0.06 * math.sin(t * 9.0) * (sp + skid))
    daisy_head = EC.RIGS['daisy']['anchor'].matrix_world.translation.copy()
    daisy_body = Vector(daisy.location) + Vector((0.0, 0.0, 0.75))
    cam_loc, cam_tgt, lens = _face_first_override(t, cam_loc, cam_tgt, lens, daisy_head, daisy_body)
    T.look(cam, cam_loc, cam_tgt, lens=lens)
    if 56.0 <= t <= 69.5:
        O['therm'].location = daisy_head + Vector((-0.85, 0.55, -0.55))
    EC.set_expression(daisy, mood=mood, gaze=gaze, badge=badge, cam_loc=cam_loc)

    N.play(O['rosie'], t, [('Eating', 0, 200, 0.5)])
    N.play(O['swiss'], t, [('Idle', 0, 200, IDLE_SPEED)])
    N.play(O['farmer'], t, [('Idle', 0, 200, 0.6)])
    _set_vis(O['rosie'], True); _set_vis(O['swiss'], True)      # re-shown every frame; _clear_view may hide them
    show_herd = (t >= 9.0 and t < 167.5)
    for i, c in enumerate(O['herd']):
        _set_vis(c, show_herd)
        if show_herd:
            clip = ('Eating', 'Idle', 'Idle_2')[i % 3]          # no 'Walk': the herd stands still, walking in place looked broken
            N.play(c, t + i * 0.7, [(clip, 0, 200, 0.35 + 0.05 * (i % 4))])
    _clear_view(O, cam_loc, cam_tgt)

    bpy.context.view_layer.update()
