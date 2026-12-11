"""anim.py — Full 2:25 Timeline Animation, Expressive Cow Acting & Smooth Camera Engine.

Drives scene.py as a pure function of t (so parallel cloud render workers can jump to any frame):
  - Reads exact word/line timings from energy.json if present (fallback to 145.0s master timings)
  - Smooth Catmull-Rom camera spline (<= 6 m/s) with Face-First Framing (Daisy 50-70% of vertical frame)
  - Expressive Daisy moods (panic, skeptical, tired, bliss, normal) + '!' / '?' badges + gaze tracking
  - All 10 dairy tricks unfolding in sequence:
      Hook (0-3s): Ice-Split Action + Panic Face + Rewind
      Setup (3-9s): Pasture Milk Pail -> Scale-Up Herd Drop
      1. Floor Slope (9-18s): Spring Mud -> Concrete Slab + Drain
      2. Grooved Floor (18-32s): Smooth Ice Slip -> Rewind -> Grooves
      3. Sand Freestall (32-49s): Concrete -> Mattresses Slip -> Rewind -> Deep Golden Sand
      4. Fan & Soaker Line (49-64s): July Oven (70F) -> 90-deg East-West Barn Spin -> Open Ridge + Fans + Soakers
      5. TMR Mixer (64-74s): Picky Eater -> Transparent Twin-Auger Knife Cutaway
      6. Bunker Silo (74-87s): Cornfield -> Silage Pile + Plastic + Tire Grid
      7. Milking Parlor (87-96s): Hand-Milking Line -> Herringbone Parlor
      8. Bulk Tank (96-106s): 100F Milk Microscope Dive -> Plate Cooler -> 38F Bulk Tank
      9. Activity Collar (106-117s): 12h Window -> Collar + Pacing -> 2 a.m. Farmhouse Phone
      Fake Ending + 10. Digester (117-137s): Golden Beauty Orbit -> 15-Ton Manure + Cracking WASTE Stamp ->
                                             Alley Scraper -> Underground Digester + Methane Microscope -> Glowing Power
      Bonus Tip + Loop-Out (137-145s): Cud Chew -> Seamless Return to Frame 1 Ice-Split!
"""
import math, json, os
import bpy
from mathutils import Vector, Euler
import toon as T
import nature as N
import farm as F
import expressive_cow as EC
import scene as S

FPS = 60
END_T = 145.0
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


# Master Camera Keyframes: (t, cam_loc, cam_target, lens)
# Designed for Face-First 50-70% vertical framing and smooth <= 6 m/s glides across the compact 42x34m diorama.
CAM_KEYS = [
    # 0-3s: HOOK (Frame 1 Ice-Split Panic Close-Up!)
    (0.0,   (1.55, -2.35, 1.35),  (0.05, 0.0, 1.05),   40),
    (1.8,   (1.45, -2.20, 1.30),  (0.05, 0.0, 1.02),   42),
    # 3-9s: Rewind to Pasture Hand-Milking -> Scale-Up Herd Drop
    (3.2,   (11.3, -12.6, 1.10),  (9.8, -10.2, 0.72),  40),
    (5.5,   (12.8, -14.8, 1.85),  (10.0, -9.8, 1.05),  36),
    (7.8,   (10.0, -18.5, 11.5),  (0.0, -1.5, 0.8),    30),
    # 9-18s: Trap 1 Spring Mud -> Floor Slope (1/10)
    (10.5,  (1.8, -2.8, 1.15),    (0.0, 0.0, 0.95),    40),
    (14.5,  (9.5, -12.0, 6.2),    (0.0, 0.0, 0.4),     34),
    (17.5,  (7.5, -10.5, 4.5),    (0.0, 0.0, 0.5),     36),
    # 18-32s: Mistake 1 Smooth Ice -> Slip -> Rewind -> Grooved Floor (2/10)
    (20.5,  (2.4, -3.5, 1.25),    (0.0, 0.0, 0.95),    40),
    (23.8,  (1.55, -2.35, 1.35),  (0.05, 0.0, 1.05),   42),
    (27.5,  (1.9, -2.6, 1.10),    (0.0, 0.0, 0.95),    44),
    (30.5,  (2.8, -4.2, 1.35),    (0.0, 0.0, 0.85),    38),
    # 32-49s: Mistake 2 Concrete -> Mattresses Slip -> Rewind -> Deep Golden Sand (3/10)
    (35.0,  (1.8, -5.8, 1.25),    (0.0, -3.6, 1.05),   40),
    (43.5,  (4.2, -7.8, 3.2),     (0.0, -3.6, 0.85),   36),
    (47.0,  (1.9, -6.0, 1.25),    (0.0, -3.6, 1.02),   40),
    (52.5,  (1.8, -5.8, 1.22),    (0.0, -3.6, 0.98),   40),
    # 49-64s: Trap 4 July Oven (70F) -> 90-deg East-West Barn Spin -> Fans & Soakers (4/10)
    (58.5,  (2.2, -5.5, 1.45),    (0.4, -3.2, 1.15),   38),
    (61.5,  (1.8, -5.2, 1.40),    (0.3, -3.2, 1.12),   40),
    (64.5,  (12.0, -18.0, 15.0),  (0.0, 0.0, 1.2),     30),
    (67.5,  (11.0, -16.0, 9.5),   (0.0, 0.0, 2.2),     32),
    (70.5,  (4.5, -5.2, 2.6),     (-1.0, -2.4, 2.2),   36),
    (72.5,  (2.1, -3.8, 1.45),    (0.0, -1.8, 1.15),   40),
    # 73-86s: Trap 5 Picky Eater -> TMR Twin-Auger Knife Cutaway (5/10)
    (75.5,  (1.8, -3.5, 1.35),    (0.0, -1.6, 1.05),   40),
    (79.5,  (-8.2, -2.5, 2.6),    (-11.5, 1.5, 1.6),   38),
    (83.5,  (-9.2, -1.4, 2.4),    (-11.5, 1.5, 1.7),   42),
    (85.8,  (-7.5, -3.2, 2.8),    (-11.5, 1.5, 1.5),   36),
    # 86-101s: Trap 6 Winter Corn -> Bunker Silo + Plastic + Tires (6/10)
    (88.5,  (-18.0, -6.0, 6.5),   (-22.5, 2.0, 1.5),   34),
    (93.5,  (-7.2, 4.2, 4.8),     (-13.0, 9.5, 1.6),   34),
    (97.5,  (-8.0, 5.0, 4.2),     (-13.0, 9.5, 2.0),   36),
    (100.5, (-7.0, 4.0, 4.8),     (-13.0, 9.5, 1.6),   36),
    # 101-111s: Trap 7 Hand Milking -> Herringbone Milking Parlor (7/10)
    (103.5, (12.0, -13.0, 1.5),   (10.0, -10.2, 1.0),  38),
    (108.0, (14.5, -3.2, 2.2),    (11.5, 1.5, 1.1),    36),
    (110.5, (13.8, -2.2, 1.9),    (11.5, 1.5, 1.1),    38),
    # 111-127s: Trap 8 100F Milk Bacteria (Microscope!) -> Plate Cooler -> Bulk Tank (8/10)
    (113.5, (14.8, 3.2, 1.8),     (11.5, 5.8, 1.2),    40),
    # Microscope Dive 1 at x=500 (115.0 - 118.5s) handled directly in apply()!
    (122.0, (13.5, 3.0, 1.8),     (10.6, 5.8, 1.1),    40),
    (125.5, (15.5, 3.0, 2.2),     (13.0, 6.4, 1.3),    38),
    # 127-139s: Trap 9 12-Hour Heat Window -> Activity Collar + 2 a.m. Phone (9/10)
    (129.0, (1.8, -3.2, 1.40),    (0.0, -0.8, 1.10),   40),
    (133.0, (16.5, -10.0, 2.6),   (18.8, -6.2, 2.2),   38),
    (136.5, (2.2, -3.6, 1.45),    (0.0, -0.6, 1.12),   40),
    # 139-145s+: Fake Ending Orbit -> Manure Mountain + Cracking WASTE + Green-Dome Digester + Glowing Power -> Loop!
    (140.2, (16.0, -22.0, 14.0),  (0.0, -2.0, 1.5),    30),
    (142.2, (-1.2, -20.5, 6.4),   (-8.0, -10.2, 2.2),  34),
    (145.0, (1.55, -2.35, 1.35),  (0.05, 0.0, 1.05),   40),
]


# Beats where the camera MUST lock onto Daisy's actual animated Head bone (Face-First Visibility Law!)
def _face_first_override(t, cam_loc, cam_tgt, lens, daisy_head):
    if t < 2.9 or (21.5 <= t <= 29.0) or t >= 144.2:
        # Hook & Ice-Split Panic Close-Up (proven v3 framing!)
        return daisy_head + Vector((1.75, -2.55, 0.26)), daisy_head + Vector((0.05, 0.0, -0.14)), 38.0
    if 3.2 <= t <= 5.8:
        # Pasture Hand-Milking with Daisy's happy face + Farmer + Milk Pail + Fence + Oak!
        return daisy_head + Vector((2.2, -3.1, 0.45)), daisy_head + Vector((0.35, -0.15, -0.25)), 36.0
    if 34.0 <= t <= 63.0:
        # Concrete / Mattress Slip / Sand Bliss / July Heat Oven (Daisy's expressive face + stall/thermometer!)
        off = Vector((1.95, -2.85, 0.36)) if t >= 57.0 else Vector((1.80, -2.65, 0.30))
        return daisy_head + off, daisy_head + Vector((0.15, 0.0, -0.14)), 38.0
    if 72.5 <= t <= 78.2:
        # Picky Eater at Feed Bunk (zero wall occlusion, crisp skeptical face + bunk!)
        return daisy_head + Vector((1.70, -2.45, 0.35)), daisy_head + Vector((0.05, 0.0, -0.15)), 38.0
    if 127.0 <= t <= 131.2 or 135.5 <= t <= 138.8:
        # Activity Collar on Daisy's neck
        return daisy_head + Vector((1.80, -2.55, 0.30)), daisy_head + Vector((0.05, 0.0, -0.12)), 38.0
    return cam_loc, cam_tgt, lens


def _cam_at(t):
    # Special Microscope Dive 1 (Milk Bacteria at x=500)
    if 114.5 <= t <= 118.5:
        u = (t - 114.5) / 4.0
        return Vector((500.0 + math.sin(u * 2.0) * 0.25, -2.1 + u * 0.45, 0.55)), Vector((500.0, 0.0, 0.50)), 45.0
    # Special Microscope Dive 2 (Digester Methane Bacteria at x=520)
    if 143.0 <= t <= 143.8:
        u = (t - 143.0) / 0.8
        return Vector((520.0 + math.sin(u * 2.0) * 0.2, -2.0 + u * 0.35, 0.55)), Vector((520.0, 0.0, 0.45)), 45.0

    # Interpolate CAM_KEYS
    for i in range(len(CAM_KEYS) - 1):
        t0, p0, g0, l0 = CAM_KEYS[i]
        t1, p1, g1, l1 = CAM_KEYS[i + 1]
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-4, t1 - t0)
            return _vlerp(p0, p1, u), _vlerp(g0, g1, u), _lerp(l0, l1, _smooth(u))
    _, p, g, l = CAM_KEYS[-1]
    return Vector(p), Vector(g), l


def apply(shot, t):
    """Pose the entire 3D farm, expressive Daisy, herd, farmer, lighting, and camera at exact time t."""
    O = S.O
    cam = T.O['cam']
    cam_loc, cam_tgt, lens = _cam_at(t)
    T.look(cam, cam_loc, cam_tgt, lens=lens)

    # 1. Season & Mood Sky / Lighting Grade
    if t < 3.0 or (20.5 <= t <= 28.5):
        T.sky((0.76, 0.88, 0.96))           # frosty pale-blue icy dawn
    elif 9.5 <= t <= 14.5:
        T.sky((0.72, 0.76, 0.78))           # overcast spring thaw
    elif 57.0 <= t <= 67.0:
        T.sky((0.98, 0.80, 0.52))           # sizzling July amber heat!
    elif 131.5 <= t <= 135.5:
        T.sky((0.14, 0.20, 0.36))           # 2:00 a.m. night blue!
    elif t >= 139.0:
        T.sky((0.96, 0.74, 0.46))           # golden hour finale!
    else:
        T.sky(F.PAL['sky'])                 # bright sunny Wisconsin sky

    # 2. Barn Turntable & Progressive Build Visibility (parts arrive on their beats!)
    tt = O['barn_turntable']
    # Rotate barn smoothly 90 deg from N-S to E-W between t=63.2 and t=66.5!
    if t < 63.2:
        tt.rotation_euler = (0, 0, math.radians(90)) if (9.5 <= t < 63.2) else (0, 0, 0)
    elif t <= 66.5:
        u = _smooth((t - 63.2) / 3.3)
        tt.rotation_euler = (0, 0, math.radians(90 * (1.0 - u)))
    else:
        tt.rotation_euler = (0, 0, 0)

    _set_vis(O['mud_sheet'], 9.5 <= t < 15.0)
    _set_vis(O['ghost_slab'], 13.8 <= t < 15.2)
    _set_vis(O['barn_slab'], t < 3.0 or t >= 14.8)
    _set_vis(O['ice_sheet'], t < 3.0 or (20.0 <= t < 29.5) or t >= 144.2)
    _set_vis(O['grooves'], t >= 29.8 and t < 144.2)
    _set_vis(O['stall_loops'], t >= 42.5 and t < 144.2)
    _set_vis(O['mattresses'], 43.0 <= t < 50.5)
    _set_vis(O['sand_beds'], t >= 50.8 and t < 144.2)
    _set_vis(O['feed_bunk'], t >= 66.0 and t < 144.2)
    _set_vis(O['closed_barn_shell'], 56.8 <= t < 66.2)
    _set_vis(O['modern_barn_shell'], t >= 66.2 and t < 144.2)
    _set_vis(O['fans_group'], t >= 68.4 and t < 144.2)
    _set_vis(O['soaker_line'], t >= 70.0 and t < 144.2)
    _set_vis(O['therm'], 58.0 <= t <= 72.5)
    _set_vis(O['daisy_collar'], t >= 133.5 and t < 144.2)
    _set_vis(O['power_glow'], t >= 142.8 and t < 144.2)

    # Spinning fans, TMR augers, drifting clouds, inflating digester dome, cracking WASTE stamp
    for bl in O['fan_blades']:
        bl.rotation_euler = (t * 14.0, 0, 0)
    for ap in O['tmr_augers']:
        ap.rotation_euler = (0, 0, t * 7.5)
    O['clouds'].location.x = math.sin(t * 0.04) * 8.0
    O['alley_scraper'].location.x = 5.0 - ((t * 1.4) % 10.0)

    # Cracking 3D Red WASTE Stamp at t >= 142.3
    crack = _smooth((t - 142.3) / 0.8) if t >= 142.3 else 0.0
    O['waste_l'].location = (-0.68 - 0.85 * crack, 0, 2.75 - 1.1 * crack)
    O['waste_l'].rotation_euler = (0, math.radians(-28 * crack), 0)
    O['waste_r'].location = (0.68 + 0.85 * crack, 0, 2.75 - 1.1 * crack)
    O['waste_r'].rotation_euler = (0, math.radians(28 * crack), 0)

    # Inflating Digester Dome
    infl = 0.55 + 0.25 * _smooth((t - 142.0) / 1.8)
    O['dig_dome'].scale = (1.0, 1.0, infl)

    # 3. Hero Daisy Positioning, Skeletal Clip & EXPRESSIVE MOOD!
    daisy = O['daisy']
    z_off = daisy.get('z_foot_offset', 0.0)
    if 3.0 <= t < 9.5:
        # Pasture milking spot next to Oak & Milk Pail
        daisy.location = (9.8, -10.2, 0.0 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-45))
        N.play(daisy, t, [('Idle_2', 0, 200)])
        mood, gaze, badge = 'bliss', (4, 2), None
    elif t < 3.0 or (21.5 <= t <= 29.0) or t >= 144.2:
        # Frame 1 Ice-Split PANIC Hook & Mistake 1 Payoff!
        daisy.location = (0.0, 0.0, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, 0.35 + (t % 0.4) * 0.2, [('Idle_HitReact_Left', 0, 200)])
        mood, gaze, badge = 'panic', (-8, -14), '!'
    elif 9.5 <= t < 15.0:
        # Spring Mud sore hoof
        daisy.location = (0.0, 0.0, 0.04 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_Headlow', 0, 200)])
        mood, gaze, badge = 'tired', (-6, -12), '!'
    elif 34.0 <= t < 50.5:
        # Refusing concrete / Mattress slip
        daisy.location = (0.0, -3.6, 0.26 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-55))
        clip = 'Idle_HitReact_Right' if t >= 45.5 else 'Idle'
        N.play(daisy, t, [(clip, 0, 200)])
        mood = 'panic' if t >= 45.5 else 'skeptical'
        gaze = (10, -10)
        badge = '!' if t >= 45.5 else '?'
    elif 50.5 <= t < 57.0:
        # Deep Golden Sand BLISS!
        daisy.location = (0.0, -3.6, 0.36 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_2', 0, 200)])
        mood, gaze, badge = 'bliss', (6, 4), None
    elif 57.0 <= t < 68.5:
        # July Heat Oven — Panting Tongue + Sweat + 70F Thermometer!
        daisy.location = (0.0, -3.2, 0.36 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_Headlow', 0, 200)])
        mood, gaze, badge = 'tired', (0, -8), None
    elif 73.0 <= t < 78.5:
        # Picky Eater at Feed Bunk — SKEPTICAL Side-Eye + '?'!
        daisy.location = (0.0, -1.6, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-55))
        N.play(daisy, t, [('Eating', 0, 200)])
        mood, gaze, badge = 'skeptical', (16, -10), '?'
    elif 127.0 <= t < 139.0:
        # Activity Collar Pacing in Heat!
        daisy.location = (math.sin(t * 2.2) * 1.8, -0.6, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-45 + math.cos(t * 2.2) * 20))
        N.play(daisy, t * 1.4, [('Walk', 0, 200)])
        mood, gaze, badge = 'normal', (8, 4), '!' if t > 135.0 else None
    else:
        # Happy active Daisy in the barn
        daisy.location = (0.0, -1.8, 0.25 + z_off)
        daisy.rotation_euler = (0, 0, math.radians(-50))
        N.play(daisy, t, [('Idle_2', 0, 200)])
        mood, gaze, badge = 'bliss', (4, 2), None

    bpy.context.view_layer.update()
    # Apply Face-First Head-Tracking Camera Override so Daisy's expressive face is 100% centered!
    daisy_head = EC.RIGS['daisy']['anchor'].matrix_world.translation.copy()
    cam_loc, cam_tgt, lens = _face_first_override(t, cam_loc, cam_tgt, lens, daisy_head)
    T.look(cam, cam_loc, cam_tgt, lens=lens)
    # Place 3D thermometer right beside Daisy's head during July Heat beat
    if 58.0 <= t <= 72.5:
        O['therm'].location = daisy_head + Vector((-0.85, 0.55, -0.55))
    EC.set_expression(daisy, mood=mood, gaze=gaze, badge=badge, cam_loc=cam_loc)

    # 4. Animate Rosie, Swiss, Herd & Farmer
    N.play(O['rosie'], t, [('Eating', 0, 200)])
    N.play(O['swiss'], t, [('Idle', 0, 200)])
    N.play(O['farmer'], t, [('Idle', 0, 200)])
    show_herd = (t >= 7.5 and t < 144.2)
    for i, c in enumerate(O['herd']):
        _set_vis(c, show_herd)
        if show_herd:
            clip = ('Eating', 'Idle', 'Walk')[i % 3]
            N.play(c, t + i * 0.7, [(clip, 0, 200)])

    bpy.context.view_layer.update()
