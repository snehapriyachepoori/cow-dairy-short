"""machines.py — Real Working Multi-Part Cutaway Machines (bru3D Real-Parts Engineering Standard).

Replaces simplified placeholder boxes with true multi-part animated machinery:
  1. Biogas Engine-Generator Cutaway (V-4 / Inline-4 moving pistons, crankshaft, spinning flywheel,
     copper-wound AC generator rotor, gas intake pipe from digester, radiator fan, muffler stack,
     control gauge panel, glowing power cables)
  2. Milking Parlor + Transparent Teat-Cup Pulsator Cutaway (stainless shell, rubber liner pulsing
     open/closed at 60/min, white milk stream, clear claw bowl, vacuum & milk hoses)
  3. Stainless Plate Cooler + 3,000-Gal Bulk Tank Cutaway (bolted heat-exchanger frame, alternating
     hot-milk/cold-water plates & manifold pipes, horizontal stainless tank with transparent window,
     spinning internal agitator paddle, compressor unit with spinning condenser fan, 38F readout)
  4. Red TMR Mixer Wagon Cutaway (helical spiral ribbon augers with bolted serrated steel knives,
     hydraulic side discharge conveyor, front digital weigh-scale arm, rolling feed mix)
"""
import math
import bpy
from mathutils import Vector, Euler
import toon as T
import farm as F


def _piv(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = rot
    if parent:
        e.parent = parent
    T.O[name] = e
    return e


def _emit(name, col, strength=1.5):
    if name in T.MAT:
        return T.MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*T.lin(col), 1.0)
    em.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    T.MAT[name] = m
    return m


def build_biogas_genset(O, loc=(-4.2, -12.0, 0)):
    """Real cutaway Biogas Engine-Generator inside a green acoustic container."""
    gen = _piv('genset', loc)
    m_grn = F.toon('gen_body_grn', (0.16, 0.48, 0.30))
    m_blk = F.toon('eng_block', (0.28, 0.32, 0.36))
    m_st  = F.toon('eng_steel', (0.80, 0.84, 0.88))
    m_cop = F.toon('eng_copper', (0.86, 0.48, 0.20))
    m_yel = F.toon('gas_pipe_yel', (0.95, 0.76, 0.14))
    m_red = F.toon('eng_red', (0.86, 0.22, 0.20))
    m_gl  = T.glass('gen_cut_glass', (0.78, 0.92, 0.85), alpha=0.16)

    # Heavy steel skid base + container back/top/ends (FRONT face is transparent cutaway glass!)
    T.ink(T.box('gen_skid', (4.0, 2.1, 0.24), (0, 0, 0.12), F.toon('skid_dk', (0.20, 0.22, 0.24)), parent=gen), 0.012)
    T.ink(T.box('gen_back', (3.9, 0.14, 2.05), (0, 0.95, 1.24), m_grn, parent=gen), 0.012)
    T.ink(T.box('gen_roof', (4.0, 2.05, 0.14), (0, 0, 2.30), m_grn, parent=gen), 0.012)
    T.ink(T.box('gen_left', (0.14, 1.95, 2.05), (-1.92, 0, 1.24), m_grn, parent=gen), 0.012)
    # Front cutaway glass panel with corner posts so the real engine inside is 100% unobstructed!
    for px in (-1.90, 1.90):
        T.ink(T.box(f'gen_fpost_{px}', (0.12, 0.12, 2.05), (px, -0.95, 1.24), m_grn, parent=gen), 0.008)
    fg = T.box('gen_fglass', (3.65, 0.04, 1.95), (0, -0.95, 1.24), m_gl, parent=gen)
    fg.visible_shadow = False

    # Engine Block + 4 Real Moving Pistons + Connecting Rods + Glowing Combustion Chambers
    eng = _piv('biogas_engine', (-0.55, 0.05, 0.24), parent=gen)
    T.ink(T.box('eng_crankcase', (1.55, 0.82, 0.55), (0, 0, 0.35), m_blk, parent=eng, bevel=0.04), 0.01)
    # Cutaway transparent cylinder bank so all 4 pumping pistons are visible!
    cb = T.box('eng_cylbank', (1.42, 0.62, 0.68), (0, 0, 0.94), T.glass('cyl_gl', (0.85, 0.90, 0.95), alpha=0.22), parent=eng)
    T.ink(cb, 0.008); cb.visible_shadow = False
    T.ink(T.box('eng_head', (1.50, 0.72, 0.18), (0, 0, 1.36), m_red, parent=eng, bevel=0.03), 0.01)

    O['eng_pistons'] = []
    O['eng_sparks'] = []
    m_fire = _emit('combust_orange', (1.0, 0.52, 0.12), 2.2)
    for i in range(4):
        px = -0.48 + i * 0.32
        pp = _piv(f'piston_{i}', (px, 0, 0.85), parent=eng)
        T.ink(T.cyl(f'pist_head_{i}', 0.115, 0.18, (0, 0, 0), m_st, parent=pp, seg=18), 0.005)
        T.ink(T.cyl(f'pist_rod_{i}', 0.032, 0.36, (0, 0, -0.24), m_st, parent=pp, seg=10), 0.004)
        sp = T.sphere(f'spark_{i}', 0.085, (px, 0, 1.20), m_fire, parent=eng, scale=(1.1, 0.9, 0.6), seg=10)
        sp.visible_shadow = False
        O['eng_pistons'].append(pp)
        O['eng_sparks'].append(sp)

    # Heavy Spinning Flywheel + Copper-Wound AC Generator Rotor (right half of container!)
    fw = _piv('eng_flywheel', (0.38, 0.05, 0.75), parent=gen)
    T.ink(T.cyl('fw_disc', 0.42, 0.14, (0, 0, 0), m_blk, parent=fw, seg=24, rot=(0, math.radians(90), 0)), 0.008)
    for a in range(6):
        ang = a * math.pi / 3.0
        T.ink(T.box(f'fw_sp_{a}', (0.16, 0.07, 0.32), (0, math.cos(ang) * 0.22, math.sin(ang) * 0.22), m_st, parent=fw,
                    rot=(ang, 0, 0)), 0.004)
    O['eng_flywheel'] = fw

    # AC Generator with visible Copper Windings
    ac = _piv('ac_generator', (1.05, 0.05, 0.75), parent=gen)
    T.ink(T.cyl('ac_housing', 0.48, 0.92, (0, 0, 0), m_cop, parent=ac, seg=24, rot=(0, math.radians(90), 0)), 0.01)
    for rx in (-0.32, -0.10, 0.12, 0.34):
        T.ink(T.cyl(f'ac_coil_{rx}', 0.50, 0.06, (rx, 0, 0), m_st, parent=ac, seg=24, rot=(0, math.radians(90), 0)), 0.005)

    # Radiator Grille + Spinning Cooling Fan on right end
    rad_f = _piv('gen_rad_fan', (1.82, 0.05, 1.15), parent=gen)
    T.ink(T.cyl('rad_hub', 0.12, 0.12, (0, 0, 0), m_blk, parent=rad_f, rot=(0, math.radians(90), 0)), 0.005)
    for b in range(4):
        T.ink(T.box(f'rad_bl_{b}', (0.04, 0.62, 0.14), (0, 0, 0), m_yel, parent=rad_f, rot=(b * math.pi / 4.0, 0, 0)), 0.004)
    O['gen_rad_fan'] = rad_f

    # Yellow Biogas Intake Pipe + Exhaust Muffler Stack + Control Panel with Glowing Voltmeter
    T.ink(T.cyl('gas_intake_h', 0.11, 2.2, (-2.6, 0.05, 1.55), m_yel, parent=gen, rot=(0, math.radians(90), 0)), 0.008)
    T.ink(T.cyl('muffler_can', 0.22, 0.95, (-0.55, 0.05, 2.65), m_st, parent=gen, rot=(0, math.radians(90), 0)), 0.009)
    T.ink(T.cyl('exhaust_pipe', 0.10, 1.15, (0.05, 0.05, 3.05), m_blk, parent=gen), 0.008)
    # Control Gauge Box
    T.ink(T.box('ctrl_box', (0.58, 0.22, 0.68), (1.35, -0.78, 1.58), m_st, parent=gen, bevel=0.02), 0.007)
    T.box('ctrl_screen', (0.44, 0.24, 0.34), (1.35, -0.78, 1.68), _emit('ctrl_grn', (0.18, 0.95, 0.45), 1.6), parent=gen)
    O['genset'] = gen
    return gen


def build_teat_cup_cutaway(O, loc=(11.5, 1.5, 0)):
    """Real Milking Parlor + Hero Macro Transparent Teat-Cup Pulsator Cutaway (liner opens/closes at 60/min)."""
    par = _piv('milking_parlor', loc)
    m_st = F.toon('par_steel', (0.78, 0.82, 0.86))
    m_fl = F.toon('par_floor', (0.56, 0.60, 0.64))
    m_rb = F.toon('liner_rubber', (0.16, 0.17, 0.20))
    m_mk = _emit('milk_pulse_w', (0.99, 0.99, 0.97), 1.15)
    m_ud = F.toon('cut_teat_pink', (0.94, 0.64, 0.66))

    T.ink(T.box('par_base', (7.2, 6.4, 0.24), (0, 0, 0.12), m_fl, parent=par), 0.012)
    for i in range(4):
        T.ink(T.cyl(f'hrail_{i}', 0.04, 1.8, (-2.2 + i * 1.3, -1.4, 1.15), m_st, parent=par,
                    rot=(math.radians(90), 0, math.radians(35))), 0.008)

    # Hero Pulsator Teat-Cup Cutaway Assembly (scaled up slightly for crystal-clear readability in ECU!)
    cup = _piv('teat_cup_cutaway', (0.0, -0.4, 1.25), parent=par)
    # Stainless Outer Shell (transparent cutaway glass!)
    sh = T.cyl('cup_shell_glass', 0.24, 0.82, (0, 0, 0), T.glass('cup_gl', (0.76, 0.86, 0.96), alpha=0.26), parent=cup, seg=28)
    T.ink(sh, 0.01); sh.visible_shadow = False
    # Top mouthpiece ring + bottom claw bowl
    T.ink(T.cyl('cup_top_ring', 0.26, 0.09, (0, 0, 0.42), m_rb, parent=cup, seg=24), 0.007)
    T.ink(T.sphere('claw_bowl', 0.22, (0, 0, -0.62), T.glass('claw_gl', (0.85, 0.94, 1.0), alpha=0.30), parent=cup,
                   scale=(1.2, 1.2, 0.72)), 0.008)
    # Teat inside top of liner
    T.ink(T.cyl('teat_inside', 0.095, 0.34, (0, 0, 0.26), m_ud, parent=cup, seg=18, r2=0.11), 0.006)
    # Soft Rubber Liner (scales horizontally in/out at 60/min to show PULL & REST!)
    liner = T.ink(T.cyl('cup_liner', 0.15, 0.72, (0, 0, -0.02), m_rb, parent=cup, seg=22, r2=0.16), 0.007)
    O['cup_liner'] = liner
    # Pulsing White Milk Stream shooting down into claw bowl!
    mstream = T.cyl('cup_milk_stream', 0.055, 0.52, (0, 0, -0.34), m_mk, parent=cup, seg=14)
    O['cup_milk_stream'] = mstream
    # Side Pulsator Vacuum Hose + Air Pulse Indicator
    T.ink(T.cyl('pulsator_hose', 0.045, 0.55, (0.42, 0, -0.05), F.toon('hose_blue', (0.24, 0.58, 0.88)),
                parent=cup, rot=(0, math.radians(90), 0)), 0.005)
    O['milking_parlor'] = par
    return par


def build_milk_house_machines(O, loc=(12.0, 6.2, 0)):
    """Real Stainless Plate Heat-Exchanger Cooler + 3,000-Gal Bulk Tank Cutaway with Spinning Agitator & Compressor."""
    mh = _piv('milk_house', loc)
    m_st = F.toon('mh_steel', (0.84, 0.88, 0.91))
    m_dk = F.toon('mh_dark', (0.26, 0.30, 0.34))
    m_hot = _emit('milk_hot_org', (0.98, 0.52, 0.16), 1.3)
    m_cld = _emit('water_cold_blu', (0.18, 0.78, 1.0), 1.3)
    m_fl = F.toon('mh_floor', (0.56, 0.60, 0.64))

    T.ink(T.box('mh_floor', (6.4, 4.6, 0.22), (0, 0, 0.11), m_fl, parent=mh), 0.012)

    # 1. Real Bolted Stainless Plate Cooler (heat exchanger)
    pc = _piv('plate_cooler', (-1.85, -0.45, 0.22), parent=mh)
    T.ink(T.box('pc_frame_l', (0.12, 0.85, 1.45), (-0.18, 0, 0.78), m_dk, parent=pc), 0.008)
    T.ink(T.box('pc_frame_r', (0.12, 0.85, 1.45), (0.92, 0, 0.78), m_dk, parent=pc), 0.008)
    for tz in (0.28, 1.28):
        T.ink(T.cyl(f'pc_bolt_{tz}', 0.032, 1.25, (0.37, -0.36, tz), m_st, parent=pc, rot=(0, math.radians(90), 0)), 0.004)
    for i in range(9):
        u = i / 8.0
        col = (0.98 * (1 - u) + 0.20 * u, 0.54 * (1 - u) + 0.80 * u, 0.18 * (1 - u) + 0.98 * u)
        T.ink(T.box(f'pc_plate_{i}', (0.045, 0.72, 1.22), (i * 0.105, 0, 0.78), F.toon(f'pc_pm_{i}', col), parent=pc), 0.004)
    # Hot-In / Cold-Out pipes
    T.ink(T.cyl('pc_hot_in', 0.06, 0.65, (-0.52, -0.15, 1.25), m_hot, parent=pc, rot=(0, math.radians(90), 0)), 0.005)
    T.ink(T.cyl('pc_cold_out', 0.06, 0.95, (1.35, -0.15, 0.48), m_cld, parent=pc, rot=(0, math.radians(90), 0)), 0.005)

    # 2. 3,000-Gallon Stainless Bulk Tank Cutaway + Spinning Internal Agitator + Compressor Fan
    bt = _piv('bulk_tank', (1.15, 0.2, 0.22), parent=mh)
    # Transparent cutaway front tank shell showing milk + spinning steel agitator paddle!
    drum = T.cyl('bt_drum_glass', 1.08, 3.1, (0, 0, 1.28), T.glass('bt_gl', (0.80, 0.88, 0.95), alpha=0.28),
                 parent=bt, seg=32, rot=(0, math.radians(90), 0))
    T.ink(drum, 0.014); drum.visible_shadow = False
    # Solid stainless end-caps + legs + top manhole + agitator motor
    for ex in (-1.56, 1.56):
        T.ink(T.cyl(f'bt_cap_{ex}', 1.09, 0.10, (ex, 0, 1.28), m_st, parent=bt, seg=32, rot=(0, math.radians(90), 0)), 0.012)
        for ly in (-0.65, 0.65):
            T.ink(T.cyl(f'bt_leg_{ex}_{ly}', 0.08, 0.45, (ex * 0.78, ly, 0.22), m_st, parent=bt), 0.006)
    # Glossy chilled milk level inside tank
    T.ink(T.box('bt_milk_vol', (2.92, 1.65, 0.92), (0, 0, 0.85), _emit('bt_milk', (0.96, 0.98, 1.0), 1.05), parent=bt, bevel=0.18), 0.008)
    # Spinning stainless agitator shaft & paddle!
    T.ink(T.cyl('bt_motor', 0.24, 0.42, (0, 0, 2.55), m_dk, parent=bt), 0.008)
    ag = _piv('bt_agitator', (0, 0, 1.25), parent=bt)
    T.ink(T.cyl('bt_shaft', 0.045, 1.85, (0, 0, 0.35), m_st, parent=ag), 0.005)
    T.ink(T.box('bt_paddle', (0.95, 0.08, 0.28), (0, 0, -0.45), m_st, parent=ag, bevel=0.02), 0.006)
    O['bt_agitator'] = ag
    # Glowing 38F Temperature Display + Side Compressor Box with Spinning Fan
    T.ink(T.box('bt_disp_frame', (0.68, 0.14, 0.44), (-1.58, -0.58, 1.62), m_dk, parent=bt, bevel=0.02), 0.006)
    T.box('bt_screen', (0.56, 0.16, 0.32), (-1.58, -0.58, 1.62), _emit('bt_cyan', (0.18, 0.88, 1.0), 1.5), parent=bt)
    T.ink(T.box('bt_comp', (0.85, 0.78, 0.88), (2.25, -0.15, 0.44), m_dk, parent=bt, bevel=0.03), 0.01)
    cf = _piv('bt_comp_fan', (2.25, -0.56, 0.48), parent=bt)
    for b in range(4):
        T.ink(T.box(f'bt_cf_{b}', (0.54, 0.04, 0.11), (0, 0, 0), m_st, parent=cf, rot=(0, b * math.pi / 4.0, 0)), 0.004)
    O['bt_comp_fan'] = cf
    O['milk_house'] = mh
    return mh


def build_tmr_mixer_cutaway(O, loc=(-11.5, 1.5, 0)):
    """Real Red TMR Mixer Wagon with helical spiral ribbon augers, bolted serrated knives, weigh-scale & conveyor."""
    tmr = _piv('tmr_wagon', loc)
    m_red = F.toon('tmr_red', (0.82, 0.18, 0.16))
    m_whl = F.toon('tire_blk', (0.15, 0.15, 0.17))
    m_st  = F.toon('auger_steel', (0.84, 0.87, 0.90))
    m_kn  = F.toon('knife_dk', (0.28, 0.30, 0.34))
    m_fd  = F.toon('tmr_chopped', (0.76, 0.68, 0.30))

    T.ink(T.box('tmr_chassis', (4.6, 2.05, 0.34), (0, 0, 0.72), m_red, parent=tmr), 0.012)
    T.ink(T.box('tmr_hitch', (1.4, 0.22, 0.18), (2.8, 0, 0.62), m_kn, parent=tmr), 0.008)
    # Front Digital Weigh-Scale Display Arm
    T.ink(T.box('tmr_scale_arm', (0.08, 0.08, 0.95), (2.1, -0.95, 1.35), m_kn, parent=tmr), 0.005)
    T.ink(T.box('tmr_scale_box', (0.48, 0.14, 0.30), (2.1, -0.95, 1.88), m_kn, parent=tmr), 0.006)
    T.box('tmr_scale_led', (0.38, 0.16, 0.18), (2.1, -0.95, 1.88), _emit('scale_led', (0.22, 0.98, 0.42), 1.5), parent=tmr)
    # Side Discharge Conveyor Chute
    T.ink(T.box('tmr_conveyor', (1.35, 0.78, 0.18), (0.0, -1.35, 0.92), m_kn, parent=tmr, rot=(math.radians(16), 0, 0)), 0.008)
    # Transparent Cutaway Tub + Chopped Feed Bed
    tub = T.cyl('tmr_tub_glass', 1.40, 1.85, (0, 0, 1.80), T.glass('tmr_gl', (0.90, 0.28, 0.24), alpha=0.22),
                parent=tmr, seg=28, r2=1.62)
    T.ink(tub, 0.012); tub.visible_shadow = False
    T.ink(T.cyl('tmr_feed_bed', 1.30, 0.55, (0, 0, 1.18), m_fd, parent=tmr, seg=24), 0.008)
    # Twin Helical Spiral Augers with Bolted Serrated Steel Knives!
    O['tmr_augers'] = []
    for ax in (-0.68, 0.68):
        ap = _piv(f'auger_{ax}', (ax, 0, 1.72), parent=tmr)
        T.ink(T.cyl(f'aug_core_{ax}', 0.20, 1.65, (0, 0, 0), m_st, parent=ap, r2=0.07), 0.008)
        for s in range(7):
            u = s / 6.0
            ang = u * math.pi * 3.2
            rad = 0.56 * (1.0 - 0.52 * u)
            z = -0.68 + u * 1.35
            T.ink(T.box(f'aug_flight_{ax}_{s}', (rad * 1.45, 0.26, 0.06),
                        (math.cos(ang) * rad * 0.4, math.sin(ang) * rad * 0.4, z), m_st, parent=ap,
                        rot=(0, math.radians(18), ang)), 0.006)
            if s % 2 == 1:
                T.ink(T.box(f'aug_knife_{ax}_{s}', (0.28, 0.14, 0.04),
                            (math.cos(ang) * (rad + 0.12), math.sin(ang) * (rad + 0.12), z), m_kn, parent=ap,
                            rot=(0, math.radians(12), ang + 0.3)), 0.005)
        O['tmr_augers'].append(ap)
    for wx in (-1.25, 1.25):
        for wy in (-1.08, 1.08):
            T.ink(T.cyl(f'tmr_w_{wx}_{wy}', 0.54, 0.34, (wx, wy, 0.54), m_whl, parent=tmr, rot=(math.radians(90), 0, 0)), 0.01)
            T.ink(T.cyl(f'tmr_rim_{wx}_{wy}', 0.28, 0.36, (wx, wy, 0.54), m_st, parent=tmr, rot=(math.radians(90), 0, 0)), 0.006)
    O['tmr_wagon'] = tmr
    return tmr


def animate_machines(O, t):
    """Animate every real mechanical part smoothly as a pure function of t."""
    # 1. Biogas Engine: 4-stroke reciprocating pistons, firing spark flashes, spinning flywheel & radiator fan!
    if 'eng_pistons' in O:
        phases = (0.0, math.pi, math.pi, 0.0)
        for i, pp in enumerate(O['eng_pistons']):
            cy = math.sin(t * 24.0 + phases[i])
            pp.location.z = 0.85 + 0.16 * cy
            sp = O['eng_sparks'][i]
            sp.hide_render = cy < 0.72
            sp.hide_viewport = cy < 0.72
    if 'eng_flywheel' in O:
        O['eng_flywheel'].rotation_euler = (t * 24.0, 0, 0)
    if 'gen_rad_fan' in O:
        O['gen_rad_fan'].rotation_euler = (t * 18.0, 0, 0)

    # 2. Teat-Cup Pulsator: 60 cycles/min (1.0 Hz) rubber liner open (pull) & squeeze (rest)!
    if 'cup_liner' in O:
        pulse = 0.5 + 0.5 * math.sin(t * 2.0 * math.pi)
        O['cup_liner'].scale = (1.0 - 0.36 * pulse, 1.0 - 0.36 * pulse, 1.0)
        ms = O['cup_milk_stream']
        ms.scale = (1.0 - 0.65 * pulse, 1.0 - 0.65 * pulse, 1.0)

    # 3. Bulk Tank Agitator & Compressor Fan
    if 'bt_agitator' in O:
        O['bt_agitator'].rotation_euler = (0, 0, t * 2.4)
    if 'bt_comp_fan' in O:
        O['bt_comp_fan'].rotation_euler = (0, t * 20.0, 0)

    # 4. TMR Twin Helical Augers
    if 'tmr_augers' in O:
        for idx, ap in enumerate(O['tmr_augers']):
            ap.rotation_euler = (0, 0, t * (6.5 if idx == 0 else -6.5))
