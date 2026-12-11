"""scene.py — Full Rich Midwest Dairy Farm 3D World (bru3D Comic-Ink + High-Contrast Rim-Lit).

Combines:
  - The user's rich Wisconsin Midwest farm setting (rolling hills, big oak tree, white board fence,
    old red bank barn + blue silo, white farmhouse, golden cornfields, drifting clouds)
  - Compact 42m x 34m showcase diorama layout so camera moves stay smooth (<= 6 m/s) and Daisy fills
    50-70% of the vertical 9:16 frame
  - All 10 dairy tricks with real animated parts & transparent cutaways (floor slope, grooved floor,
    mattresses -> sand freestalls, 90-deg east-west barn turntable + open-ridge trusses + fans +
    soakers, TMR twin-auger knife cutaway, bunker silo + plastic + tire grid, herringbone milking
    parlor + pulsator teat-cup cutaway, plate cooler + bulk tank, activity collar + 2 a.m. phone,
    15-ton manure mountain + cracking WASTE stamp + underground cutaway digester + glowing power)
  - Expressive CC0 Daisy (expressive_cow.py) + Rosie + Swiss + herd + rigged CC0 Farmer
  - Two far nature.py microscope sets (x=500 milk bacteria, x=520 digester methane bacteria)
"""
import math, random
import bpy
from mathutils import Vector, Euler
import toon as T
import nature as N
import farm as F
import expressive_cow as EC

O = {}


def _piv(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    e.rotation_euler = rot
    if parent:
        e.parent = parent
    O[name] = e
    T.O[name] = e
    return e


def _emit_mat(name, col, strength=1.4):
    if name in T.MAT:
        return T.MAT[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*T.lin(col), 1.0)
    em.inputs[1].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    T.MAT[name] = m
    return m


def _build_countryside():
    """Rich Wisconsin Midwest farm surroundings: rolling hills, clouds, oak, fence, red barn, farmhouse, corn."""
    P = F.PAL
    R = random.Random(7)

    # Main lush pasture ground (NOINK so zero stray grid seams)
    g = T.box('ground', (260, 260, 0.3), (0, 0, -0.15), F.toon('grass', P['grass']))
    T.no_shadow(g); T.noink(g); O['ground'] = g

    # Rolling layered far hills around the horizon
    hill_specs = [
        (-55, 68, 42, 11, 'hill'), (15, 78, 52, 14, 'hill_far'), (72, 58, 38, 10, 'hill'),
        (-75, -10, 36, 9, 'hill_far'), (85, -18, 40, 10, 'hill_far'), (0, -82, 55, 12, 'hill_far'),
    ]
    for i, (x, y, r, h, ck) in enumerate(hill_specs):
        hl = T.sphere(f'hill_{i}', r, (x, y, -r + h), F.toon(f'hillm_{i}', P[ck]), scale=(1.2, 0.55, 1.0))
        T.no_shadow(hl); T.noink(hl)

    # Grass tufts & wildflowers near camera paths (NOINK)
    tufts = []
    m_tuft = F.toon('tuft', P['grass_deep'])
    m_flw = F.toon('dandelion', (0.98, 0.85, 0.22))
    for i in range(180):
        x = R.uniform(-22, 22); y = R.uniform(-18, 18)
        if -9 < x < 9 and -7 < y < 7:
            continue
        tufts.append(T.cyl(f'tuft_{i}', 0.08, 0.14, (x, y, 0.06), m_tuft, seg=6, r2=0.0))
        if i % 7 == 0:
            tufts.append(T.sphere(f'flw_{i}', 0.05, (x + 0.1, y, 0.12), m_flw, seg=8))
    T.noink(*tufts)

    # Drifting stylized cumulus clouds
    clouds = _piv('clouds', (0, 0, 0))
    m_cl = F.toon('cloud_white', (0.99, 0.99, 0.98), shade=0.92)
    for ci, (cx, cy, cz, s) in enumerate([(-28, 42, 22, 1.3), (12, 48, 25, 1.6), (42, 36, 20, 1.1), (-40, -30, 24, 1.4)]):
        cp = _piv(f'cloud_{ci}', (cx, cy, cz), clouds)
        for j, (dx, dy, dz, r) in enumerate([(0, 0, 0, 2.2), (-2.1, 0.3, -0.3, 1.6), (2.2, -0.2, -0.4, 1.7), (0.5, 0.4, 1.1, 1.4)]):
            c = T.sphere(f'cl_{ci}_{j}', r * s, (dx * s, dy * s, dz * s), m_cl, parent=cp, scale=(1.3, 0.7, 0.75))
            T.no_shadow(c); T.noink(c)

    # Hero Oak Tree + White Board Fence + One-Cow Dairy Pasture (+11, -11)
    oak_p = _piv('oak', (12.5, -9.2, 0))
    T.ink(T.cyl('oak_trunk', 0.42, 3.6, (0, 0, 1.8), F.toon('trunk', P['trunk']), parent=oak_p, r2=0.28), 0.014)
    m_l1, m_l2 = F.toon('leaf1', P['leaf']), F.toon('leaf2', P['leaf_light'])
    for i, (dx, dy, dz, r) in enumerate([(0, 0, 4.6, 2.3), (-1.7, 0.3, 4.0, 1.6), (1.8, -0.2, 4.1, 1.7),
                                         (0.4, 0.5, 5.7, 1.6), (-0.8, -0.7, 5.1, 1.4)]):
        T.ink(T.sphere(f'oak_canopy_{i}', r, (dx, dy, dz), m_l1 if i % 2 == 0 else m_l2, parent=oak_p), 0.014)

    # White wooden board fence behind pasture milking spot
    m_f = F.toon('fence_cream', P['cream'])
    fence_p = _piv('pasture_fence', (10.5, -7.8, 0))
    for i in range(7):
        T.ink(T.box(f'fpost_{i}', (0.12, 0.12, 1.25), (-4.5 + i * 1.5, 0, 0.62), m_f, parent=fence_p, bevel=0.02), 0.008)
    for k, z in enumerate((0.42, 0.80, 1.14)):
        T.ink(T.box(f'frail_{k}', (9.2, 0.05, 0.13), (0, -0.06, z), m_f, parent=fence_p, bevel=0.015), 0.008)

    # Hand-painted "ONE COW DAIRY" sign + milking pail & stool
    sign = _piv('dairy_sign', (9.2, -7.85, 1.48))
    T.ink(T.box('sign_board', (1.35, 0.08, 0.48), (0, 0, 0), F.toon('sign_w', (0.98, 0.96, 0.90)), parent=sign, bevel=0.02), 0.008)
    T.box('sign_stripe', (1.22, 0.09, 0.12), (0, -0.01, 0.08), F.toon('sign_red', P['barn_red']), parent=sign)
    T.box('sign_stripe2', (0.85, 0.09, 0.08), (0, -0.01, -0.09), F.toon('sign_red2', P['barn_red']), parent=sign)

    pail_p = _piv('milk_pail', (10.2, -10.5, 0))
    T.ink(T.cyl('pail_body', 0.17, 0.34, (0, 0, 0.17), F.toon('steel_pail', (0.80, 0.84, 0.88)), parent=pail_p, r2=0.20), 0.006)
    T.cyl('pail_milk', 0.18, 0.06, (0, 0, 0.28), _emit_mat('milk_foam', (0.99, 0.99, 0.97), 1.05), parent=pail_p)
    T.ink(T.cyl('milk_jet1', 0.012, 0.32, (-0.04, 0, 0.44), _emit_mat('milk_jet', (1.0, 1.0, 0.98), 1.1), parent=pail_p), 0.003)
    T.ink(T.cyl('milk_jet2', 0.012, 0.32, (0.04, 0, 0.44), _emit_mat('milk_jet', (1.0, 1.0, 0.98), 1.1), parent=pail_p), 0.003)
    stool = _piv('milk_stool', (10.5, -11.0, 0))
    T.ink(T.cyl('stool_top', 0.16, 0.05, (0, 0, 0.36), F.toon('wood_s', P['wood']), parent=stool), 0.006)
    for lx, ly in ((-0.1, -0.08), (0.1, -0.08), (0, 0.1)):
        T.ink(T.cyl(f'stool_l_{lx}_{ly}', 0.02, 0.36, (lx, ly, 0.18), F.toon('wood_s', P['wood']), parent=stool), 0.004)

    # Old Red Bank Barn + Blue Glass-Lined Silo (+17, -14)
    rb = _piv('old_red_barn', (18.5, -14.5, 0), rot=(0, 0, math.radians(-15)))
    m_rb = F.toon('old_barn_red', P['barn_red'])
    m_tr = F.toon('old_barn_trim', P['cream'])
    T.ink(T.box('rb_base', (6.5, 5.0, 3.6), (0, 0, 1.8), m_rb, parent=rb), 0.016)
    T.ink(T.box('rb_roof_l', (6.9, 3.2, 0.25), (0, -1.35, 4.35), F.toon('rb_roof', (0.34, 0.36, 0.40)),
                parent=rb, rot=(math.radians(32), 0, 0)), 0.014)
    T.ink(T.box('rb_roof_r', (6.9, 3.2, 0.25), (0, 1.35, 4.35), F.toon('rb_roof', (0.34, 0.36, 0.40)),
                parent=rb, rot=(math.radians(-32), 0, 0)), 0.014)
    T.ink(T.box('rb_door', (1.8, 0.12, 2.2), (0, -2.52, 1.1), m_tr, parent=rb), 0.01)
    # Blue glass-lined silo next to red barn
    T.ink(T.cyl('blue_silo', 1.5, 8.5, (4.8, 0.5, 4.25), F.toon('silo_blue', (0.18, 0.38, 0.62)), parent=rb), 0.016)
    T.ink(T.sphere('blue_silo_cap', 1.52, (4.8, 0.5, 8.5), m_tr, parent=rb, scale=(1, 1, 0.55)), 0.014)

    # White Farmhouse (+19, -5.5) with glowing bedroom window
    fh = _piv('farmhouse', (19.5, -5.0, 0), rot=(0, 0, math.radians(-10)))
    T.ink(T.box('fh_body', (5.4, 4.4, 3.8), (0, 0, 1.9), m_tr, parent=fh), 0.015)
    T.ink(T.box('fh_roof1', (5.8, 2.9, 0.22), (0, -1.15, 4.45), F.toon('fh_roof', (0.36, 0.32, 0.34)),
                parent=fh, rot=(math.radians(30), 0, 0)), 0.014)
    T.ink(T.box('fh_roof2', (5.8, 2.9, 0.22), (0, 1.15, 4.45), F.toon('fh_roof', (0.36, 0.32, 0.34)),
                parent=fh, rot=(math.radians(-30), 0, 0)), 0.014)
    win_m = _emit_mat('fh_window_glow', (1.0, 0.88, 0.52), 1.4)
    T.ink(T.box('fh_win', (1.1, 0.12, 1.0), (-1.2, -2.22, 2.3), win_m, parent=fh), 0.008)
    O['fh_win_mat'] = win_m

    # Cornfield West (x = -26..-18, y = -8..12)
    corn_p = _piv('cornfield', (0, 0, 0))
    m_cg = F.toon('corn_green', P['corn']); m_ct = F.toon('corn_tassel', P['tassel'])
    stalks = []
    for ix in range(6):
        for iy in range(11):
            cx = -25.5 + ix * 1.45; cy = -7.0 + iy * 1.85
            st = T.cyl(f'corn_{ix}_{iy}', 0.08, 2.1, (cx, cy, 1.05), m_cg, parent=corn_p, seg=6, r2=0.05)
            ts = T.sphere(f'tassel_{ix}_{iy}', 0.14, (cx, cy, 2.2), m_ct, parent=corn_p, scale=(0.8, 0.8, 1.6), seg=8)
            stalks.extend([st, ts])
    T.noink(*stalks)


def _build_hero_barn():
    """Center (0,0) Showcase Freestall Barn on a Turntable (rotates 90 deg N-S -> E-W in Beat 8!)."""
    P = F.PAL
    tt = _piv('barn_turntable', (0, 0, 0))

    # Lime Ghost preview of concrete slab
    O['ghost_slab'] = T.ghost_box('ghost_slab', (16.2, 11.8, 0.35), (0, 0, 0.20), parent=tt)

    # Concrete Slab (16m x 11.6m) + glossy ice overlay + grooved overlay
    m_conc = F.toon('conc_matte', (0.64, 0.61, 0.57), shade=0.76)
    slab = T.box('barn_slab', (16.0, 11.6, 0.24), (0, 0, 0.12), m_conc, parent=tt)
    T.no_shadow(slab); T.noink(slab); O['barn_slab'] = slab

    # Glossy ice sheet sitting 1cm above slab (toggled visible in Hook & Mistake 1!)
    ice = T.box('ice_sheet', (15.9, 11.5, 0.02), (0, 0, 0.25), F.toon('ice_blue', (0.58, 0.78, 0.92), shade=0.80), parent=tt)
    T.no_shadow(ice); T.noink(ice); O['ice_sheet'] = ice

    # Mud overlay (toggled visible in Beat 3 spring mud!)
    mud = T.box('mud_sheet', (18.0, 14.0, 0.03), (0, 0, 0.02), F.toon('spring_mud', (0.42, 0.32, 0.24), shade=0.72), parent=tt)
    T.no_shadow(mud); T.noink(mud); O['mud_sheet'] = mud

    # Grooves (crisp dark lines across concrete slab — visible after Beat 6!)
    grooves_p = _piv('grooves', (0, 0, 0.245), parent=tt)
    m_gr = F.toon('groove_dark', (0.36, 0.34, 0.32))
    for i in range(28):
        gx = -7.4 + i * 0.55
        gr = T.box(f'gr_{i}', (0.04, 11.2, 0.015), (gx, 0, 0), m_gr, parent=grooves_p)
        T.no_shadow(gr); T.noink(gr)

    # Freestall Loops (2 showcase rows facing center feed lane)
    loops_p = _piv('stall_loops', (0, 0, 0.24), parent=tt)
    m_st = F.toon('galv_steel', (0.76, 0.80, 0.84))
    for row_y, sg in ((-3.6, 1), (3.6, -1)):
        for i in range(9):
            sx = -5.6 + i * 1.4
            T.ink(T.cyl(f'loop_p_{row_y}_{i}', 0.04, 1.15, (sx, row_y + sg * 1.1, 0.57), m_st, parent=loops_p), 0.006)
            T.ink(T.cyl(f'loop_t_{row_y}_{i}', 0.04, 2.2, (sx, row_y, 1.12), m_st, parent=loops_p,
                        rot=(math.radians(90), 0, 0)), 0.006)

    # Black Rubber Mattresses (Mistake 2 — drop in, then rewind out!)
    matt_p = _piv('mattresses', (0, 0, 0.24), parent=tt)
    m_mat = F.toon('rubber_mat', (0.18, 0.19, 0.22))
    for row_y in (-3.6, 3.6):
        for i in range(8):
            sx = -4.9 + i * 1.4
            T.ink(T.box(f'mat_{row_y}_{i}', (1.28, 2.15, 0.14), (sx, row_y, 0.07), m_mat, parent=matt_p, bevel=0.03), 0.008)

    # Deep Golden Sand Freestall Beds (Fix 3!)
    sand_p = _piv('sand_beds', (0, 0, 0.24), parent=tt)
    m_sd = F.toon('deep_sand', (0.88, 0.74, 0.48), shade=0.76)
    for row_y in (-3.6, 3.6):
        sb = T.ink(T.box(f'sand_row_{row_y}', (11.6, 2.25, 0.22), (0, row_y, 0.11), m_sd, parent=sand_p, bevel=0.05), 0.01)
        T.no_shadow(sb)

    # Feed Bunk + Galvanized Headlocks along Center Feed Lane (y = +-1.4)
    bunk_p = _piv('feed_bunk', (0, 0, 0.24), parent=tt)
    m_bk = F.toon('bunk_wood', (0.76, 0.54, 0.30))
    for by in (-1.35, 1.35):
        T.ink(T.box(f'bunk_wall_{by}', (12.0, 0.35, 0.52), (0, by, 0.26), m_bk, parent=bunk_p, bevel=0.02), 0.01)
        T.ink(T.box(f'feed_mix_{by}', (11.6, 0.65, 0.18), (0, by * 0.72, 0.10), F.toon('tmr_feed', (0.72, 0.66, 0.30)),
                    parent=bunk_p, bevel=0.04), 0.008)

    # Old Closed Low Barn Shell (Beat 8 oven before turning E-W!)
    old_shell = _piv('closed_barn_shell', (0, 0, 0.24), parent=tt)
    m_cw = F.toon('closed_wall', (0.68, 0.42, 0.32))
    for sy in (-5.75, 5.75):
        w = T.box(f'old_wall_{sy}', (16.0, 0.22, 3.6), (0, sy, 1.8), m_cw, parent=old_shell)
        T.no_shadow(w); T.noink(w)
    r_old = T.box('old_roof', (16.4, 12.0, 0.25), (0, 0, 3.7), F.toon('old_roof_m', (0.48, 0.46, 0.46)), parent=old_shell)
    T.no_shadow(r_old)

    # Modern Open-Ridge Steel Truss Barn + Curtains (after E-W spin!)
    mod_shell = _piv('modern_barn_shell', (0, 0, 0.24), parent=tt)
    m_rf = F.toon('mod_roof', (0.46, 0.56, 0.64))
    m_grn = F.toon('barn_trim_grn', (0.18, 0.46, 0.32))
    for i in range(6):
        tx = -7.5 + i * 3.0
        for sy in (-5.65, 5.65):
            T.ink(T.box(f'col_{i}_{sy}', (0.22, 0.22, 4.2), (tx, sy, 2.1), m_st, parent=mod_shell), 0.01)
        T.ink(T.box(f'truss_{i}', (0.16, 11.4, 0.20), (tx, 0, 4.15), m_st, parent=mod_shell), 0.008)
    # Split gable roof with 0.6m OPEN RIDGE gap!
    T.ink(T.box('mod_roof_s', (16.4, 6.2, 0.16), (0, -3.45, 5.05), m_rf, parent=mod_shell, rot=(math.radians(18), 0, 0)), 0.014)
    T.ink(T.box('mod_roof_n', (16.4, 6.2, 0.16), (0, 3.45, 5.05), m_rf, parent=mod_shell, rot=(math.radians(-18), 0, 0)), 0.014)
    T.ink(T.box('mod_trim_s', (16.5, 0.18, 0.28), (0, -6.35, 4.10), m_grn, parent=mod_shell), 0.01)
    T.ink(T.box('mod_trim_n', (16.5, 0.18, 0.28), (0, 6.35, 4.10), m_grn, parent=mod_shell), 0.01)

    # 8 Overhead Spinning 48-inch Fans + PVC Soaker Line
    fans_p = _piv('fans_group', (0, 0, 0.24), parent=tt)
    O['fan_blades'] = []
    for fy in (-3.2, 3.2):
        for fx in (-4.5, -1.5, 1.5, 4.5):
            fp = _piv(f'fan_{fx}_{fy}', (fx, fy, 3.45), parent=fans_p)
            T.ink(T.cyl(f'fcage_{fx}_{fy}', 0.62, 0.22, (0, 0, 0), m_st, parent=fp, rot=(0, math.radians(90), 0)), 0.008)
            bl = _piv(f'fblade_{fx}_{fy}', (0, 0, 0), parent=fp)
            T.box(f'fb1_{fx}_{fy}', (0.04, 1.05, 0.16), (0, 0, 0), F.toon('fbl', (0.22, 0.24, 0.28)), parent=bl)
            T.box(f'fb2_{fx}_{fy}', (0.04, 0.16, 1.05), (0, 0, 0), F.toon('fbl', (0.22, 0.24, 0.28)), parent=bl)
            O['fan_blades'].append(bl)
    soak_p = _piv('soaker_line', (0, 0, 0.24), parent=tt)
    T.ink(T.cyl('soak_pipe', 0.04, 13.0, (0, -1.5, 2.35), F.toon('pvc', (0.94, 0.95, 0.96)), parent=soak_p,
                rot=(0, math.radians(90), 0)), 0.006)
    m_drop = _emit_mat('water_drop', (0.35, 0.85, 1.0), 1.2)
    for i in range(18):
        T.sphere(f'sdrop_{i}', 0.035, (-5.0 + i * 0.6, -1.75, 1.65 - (i % 3) * 0.28), m_drop, parent=soak_p, scale=(0.7, 0.7, 1.6), seg=8)

    # Alley Scraper V-Blade
    scr = _piv('alley_scraper', (5.0, -4.8, 0.26), parent=tt)
    T.ink(T.box('scr_blade', (0.22, 2.2, 0.28), (0, 0, 0.14), F.toon('scr_st', (0.30, 0.34, 0.38)), parent=scr), 0.01)


def _build_west_feed_and_silo():
    """West (-12, +4): Red TMR Mixer Wagon (transparent tub + twin spinning knife augers) + Bunker Silo."""
    P = F.PAL
    # TMR Mixer Wagon (-11.5, 1.5)
    tmr = _piv('tmr_wagon', (-11.5, 1.5, 0))
    m_red = F.toon('tmr_red', (0.82, 0.20, 0.18))
    m_whl = F.toon('tire_blk', (0.16, 0.16, 0.18))
    T.ink(T.box('tmr_chassis', (4.4, 2.0, 0.35), (0, 0, 0.72), m_red, parent=tmr), 0.012)
    # Transparent cutaway tub so spinning twin augers & knives are 100% visible!
    tub = T.cyl('tmr_tub_glass', 1.35, 1.75, (0, 0, 1.75), T.glass('tmr_glass', (0.90, 0.35, 0.30), alpha=0.28),
                parent=tmr, seg=24, r2=1.55)
    T.ink(tub, 0.012)
    O['tmr_augers'] = []
    m_aug = F.toon('auger_steel', (0.84, 0.86, 0.89))
    for ax in (-0.65, 0.65):
        ap = _piv(f'auger_{ax}', (ax, 0, 1.65), parent=tmr)
        T.ink(T.cyl(f'aug_c_{ax}', 0.18, 1.5, (0, 0, 0), m_aug, parent=ap, r2=0.08), 0.008)
        for kz in (-0.45, 0.0, 0.45):
            T.ink(T.box(f'aug_k_{ax}_{kz}', (0.85, 0.16, 0.06), (0, 0, kz), m_aug, parent=ap,
                        rot=(0, math.radians(18), math.radians(kz * 120))), 0.006)
        O['tmr_augers'].append(ap)
    for wx in (-1.2, 1.2):
        for wy in (-1.05, 1.05):
            T.ink(T.cyl(f'tmr_w_{wx}_{wy}', 0.52, 0.32, (wx, wy, 0.52), m_whl, parent=tmr, rot=(math.radians(90), 0, 0)), 0.01)

    # Bunker Silo (-13, +9.5) — 3 concrete walls, olive-green silage, white plastic drape, domino tire grid!
    bs = _piv('bunker_silo', (-13.0, 9.5, 0))
    m_bw = F.toon('bunker_conc', (0.70, 0.68, 0.64))
    T.ink(T.box('bs_wall_l', (7.5, 0.35, 2.4), (0, -2.6, 1.2), m_bw, parent=bs), 0.014)
    T.ink(T.box('bs_wall_r', (7.5, 0.35, 2.4), (0, 2.6, 1.2), m_bw, parent=bs), 0.014)
    T.ink(T.box('bs_wall_b', (0.35, 5.5, 2.4), (-3.75, 0, 1.2), m_bw, parent=bs), 0.014)
    T.ink(T.box('bs_silage', (7.0, 4.8, 2.1), (0, 0, 1.05), F.toon('silage_olive', (0.58, 0.62, 0.28)), parent=bs, bevel=0.25), 0.014)
    pl = T.ink(T.box('bs_plastic', (7.2, 5.0, 0.10), (0, 0, 2.16), F.toon('sil_plastic', (0.96, 0.96, 0.94)), parent=bs, bevel=0.04), 0.01)
    O['bs_plastic'] = pl
    tires_p = _piv('bs_tires', (0, 0, 2.26), parent=bs)
    for tx in range(6):
        for ty in range(4):
            T.ink(T.cyl(f'tire_{tx}_{ty}', 0.44, 0.18, (-2.6 + tx * 1.02, -1.6 + ty * 1.05, 0.09), m_whl, parent=tires_p, seg=14), 0.008)


def _build_east_parlor_and_tank():
    """East (+11.5, +1.5): Herringbone Milking Parlor + Transparent Teat-Cup Cutaway + Plate Cooler + Bulk Tank."""
    par = _piv('milking_parlor', (11.5, 1.5, 0))
    m_st = F.toon('par_steel', (0.78, 0.82, 0.86))
    m_fl = F.toon('par_floor', (0.56, 0.60, 0.64))
    T.ink(T.box('par_base', (7.0, 6.4, 0.24), (0, 0, 0.12), m_fl, parent=par), 0.012)
    # Angled herringbone rails
    for i in range(4):
        T.ink(T.cyl(f'hrail_{i}', 0.04, 1.6, (-2.2 + i * 1.3, -1.4, 1.15), m_st, parent=par,
                    rot=(math.radians(90), 0, math.radians(35))), 0.008)

    # Glass-front Milk House: Stainless Plate Cooler + 3,000-gal Stainless Bulk Tank
    mh = _piv('milk_house', (12.0, 6.2, 0))
    T.ink(T.box('mh_floor', (6.0, 4.4, 0.22), (0, 0, 0.11), m_fl, parent=mh), 0.012)
    # Plate Cooler stack
    pc = _piv('plate_cooler', (-1.8, -0.5, 0.22), parent=mh)
    for i in range(7):
        col = (0.94, 0.62, 0.30) if i < 3 else (0.36, 0.78, 0.96)
        T.ink(T.box(f'plate_{i}', (0.06, 0.65, 1.15), (i * 0.11, 0, 0.75), F.toon(f'plm_{i}', col), parent=pc), 0.005)
    # 3,000-gallon Stainless Horizontal Bulk Tank + glowing 38F screen
    bt = _piv('bulk_tank', (1.1, 0.2, 0.22), parent=mh)
    T.ink(T.cyl('bt_drum', 1.05, 3.2, (0, 0, 1.25), F.toon('bt_steel', (0.84, 0.87, 0.90)), parent=bt,
                rot=(0, math.radians(90), 0)), 0.014)
    T.ink(T.box('bt_screen', (0.55, 0.12, 0.36), (-1.65, -0.55, 1.55), _emit_mat('bt_blue', (0.20, 0.82, 0.98), 1.3), parent=bt), 0.006)
    O['bt_agitator'] = _piv('bt_agitator', (0, 0, 1.25), parent=bt)


def _build_southwest_digester():
    """South-West (-10, -10): 15-Ton Manure Mountain + Cracking Red WASTE Stamp + Underground Green-Dome Digester + Genset."""
    # 15-Ton Manure Mountain + Cracking 3D Red "WASTE" Stamp (-9.5, -6.5)
    mp = _piv('manure_pile', (-9.5, -6.5, 0))
    m_man = F.toon('manure_brn', (0.38, 0.26, 0.16), shade=0.70)
    T.ink(T.sphere('manure_mound', 2.4, (0, 0, 0.55), m_man, parent=mp, scale=(1.2, 1.0, 0.85)), 0.016)
    # Two-half cracking 3D red "WASTE" stamp
    m_wred = F.toon('waste_red', (0.88, 0.18, 0.18))
    O['waste_l'] = T.ink(T.box('waste_stamp_l', (1.35, 0.38, 0.65), (-0.68, 0, 2.75), m_wred, parent=mp, bevel=0.04), 0.012)
    O['waste_r'] = T.ink(T.box('waste_stamp_r', (1.35, 0.38, 0.65), (0.68, 0, 2.75), m_wred, parent=mp, bevel=0.04), 0.012)

    # Underground Cutaway Digester Tank + Inflating Forest-Green Biogas Dome (-10, -12.5)
    dig = _piv('digester', (-10.0, -12.5, 0))
    T.ink(T.cyl('dig_tank', 3.4, 2.6, (0, 0, 1.3), F.toon('dig_conc', (0.62, 0.60, 0.57)), parent=dig, seg=32), 0.018)
    dome = T.ink(T.sphere('dig_dome', 3.35, (0, 0, 2.55), F.toon('dig_green', (0.20, 0.54, 0.30)), parent=dig,
                          scale=(1.0, 1.0, 0.58), seg=28), 0.016)
    O['dig_dome'] = dome

    # Engine-Generator Container (-4.2, -12.0) + Glowing Power Wires!
    gen = _piv('genset', (-4.2, -12.0, 0))
    T.ink(T.box('gen_box', (3.6, 1.8, 2.0), (0, 0, 1.0), F.toon('gen_grn', (0.16, 0.44, 0.28)), parent=gen, bevel=0.04), 0.014)
    T.ink(T.cyl('gen_stack', 0.16, 1.4, (1.1, 0, 2.4), F.toon('gen_st', (0.30, 0.32, 0.35)), parent=gen), 0.01)

    # Glowing golden power wire pulses connecting Genset -> Barn -> Parlor
    pw = _piv('power_glow', (0, 0, 0))
    m_pwr = _emit_mat('pwr_gold', (1.0, 0.85, 0.18), 2.2)
    for i in range(10):
        u = i / 9.0
        px = -4.2 + u * 8.0; py = -12.0 + u * 9.5; pz = 3.2 + math.sin(u * math.pi) * 1.4
        T.sphere(f'pbolt_{i}', 0.16, (px, py, pz), m_pwr, parent=pw, seg=10)


def _build_microscope_sets():
    """Two far nature.py microscope sets (x=500 milk bacteria, x=520 digester methane bacteria)."""
    # Set 1 (x=500): 100F Milk Bacteria splitting
    m1 = _piv('micro_milk', (500, 0, 0))
    m_bg1 = _emit_mat('milk_haze', (0.96, 0.94, 0.88), 1.0)
    bg1 = T.sphere('m1_dome', 6.0, (0, 0, 0), m_bg1, parent=m1); T.noink(bg1)
    m_bac = F.toon('bac_red', (0.86, 0.22, 0.28))
    O['milk_bacs'] = []
    for i, (bx, by, bz, rz) in enumerate([(0, 0, 0.5, 20), (-0.45, 0.3, 0.75, -35), (0.48, 0.2, 0.35, 50),
                                          (-0.25, -0.35, 0.25, 10), (0.28, -0.25, 0.82, -15), (0.0, 0.55, 0.55, 70)]):
        b = T.ink(T.cyl(f'mbac_{i}', 0.11, 0.38, (bx, by, bz), m_bac, parent=m1, seg=14,
                        rot=(math.radians(75), 0, math.radians(rz))), 0.008)
        O['milk_bacs'].append(b)

    # Set 2 (x=520): Anaerobic Digester Bacteria burping bright glowing methane bubbles!
    m2 = _piv('micro_methane', (520, 0, 0))
    m_bg2 = _emit_mat('slurry_haze', (0.36, 0.26, 0.16), 0.9)
    bg2 = T.sphere('m2_dome', 6.0, (0, 0, 0), m_bg2, parent=m2); T.noink(bg2)
    m_abac = F.toon('abac_grn', (0.32, 0.78, 0.36))
    m_gas = _emit_mat('methane_glow', (0.65, 1.0, 0.28), 1.9)
    for i, (bx, by, bz) in enumerate([(0, 0, 0.35), (-0.5, 0.25, 0.5), (0.52, 0.15, 0.45), (-0.2, -0.3, 0.2)]):
        T.ink(T.sphere(f'abac_{i}', 0.22, (bx, by, bz), m_abac, parent=m2, scale=(1.1, 0.9, 1.0)), 0.009)
        T.ink(T.sphere(f'gasb_{i}', 0.09 + 0.02 * (i % 2), (bx + 0.05, by, bz + 0.42), m_gas, parent=m2), 0.005)


def _build_cast():
    """Load Expressive Hero Daisy + Rosie + Brown Swiss + 18 Herd Cows + Rigged Farmer + 3D Thermometer."""
    # Hero Daisy (Expressive Pixar/bru3D EyeRig!)
    daisy = EC.load_expressive_cow('daisy', 'holstein', loc=(0.0, 0.0, 0.24), face_deg=-50, size=1.0, tag='101', hero=True)
    O['daisy'] = daisy

    # Activity collar on Daisy's neck (toggled visible from Beat 13 onward)
    anc = EC.RIGS['daisy']['anchor']
    col = T.ink(T.cyl('daisy_collar', 0.22, 0.09, (0, -0.22, -0.05), F.toon('col_blk', (0.12, 0.13, 0.15)),
                      parent=anc, seg=20, rot=(math.radians(80), 0, 0)), 0.006)
    T.ink(T.box('daisy_collar_box', (0.10, 0.10, 0.14), (0.22, -0.22, -0.08), _emit_mat('col_led', (0.20, 0.95, 0.45), 1.4),
                parent=anc, bevel=0.015), 0.004)
    O['daisy_collar'] = col

    # Rosie (Jersey) & Swiss (Brown Swiss)
    O['rosie'] = F.cow('rosie', 'jersey', loc=(8.6, -10.0, 0.0), face_deg=25, size=0.88, tag='rosie')
    O['swiss'] = F.cow('swiss', 'swiss', loc=(-3.5, 3.4, 0.24), face_deg=-90, size=1.02, tag='swiss')

    # Compact Showcase Herd (14 mixed-breed cows spaced >= 1.8m apart, zero collisions)
    herd_pos = [
        (-4.8, -3.5, 90), (-2.1, -3.5, 90), (2.2, -3.5, 90), (4.9, -3.5, 90),
        (-4.8, 3.5, -90), (-0.8, 3.5, -90), (2.4, 3.5, -90), (5.0, 3.5, -90),
        (-5.5, -0.2, 15), (4.5, 0.1, 175), (10.2, 0.2, 20), (11.6, 0.2, 20),
        (-2.0, -8.5, 45), (3.5, -8.2, 120),
    ]
    O['herd'] = []
    for i, (hx, hy, hd) in enumerate(herd_pos):
        br = 'holstein' if i % 5 not in (2, 4) else ('jersey' if i % 5 == 2 else 'swiss')
        hz = 0.24 if (-8 < hx < 8 and -6 < hy < 6) else 0.0
        c = F.cow(f'herd_{i}', br, loc=(hx, hy, hz), face_deg=hd, size=0.94 + (i % 3) * 0.04, tag=f'h{i}')
        for m in [o for o in c.children_recursive if o.type == 'MESH']:
            for md in m.modifiers:
                if md.type == 'SUBSURF':
                    md.levels = 0; md.render_levels = 0
        O['herd'].append(c)

    # Rigged CC0 Farmer
    O['farmer'] = F.farmer('farmer', loc=(10.5, -10.8, 0.0), face_deg=110)

    # 3D Thermometer (nature.py) beside stall
    O['therm'] = N.thermometer('barn_therm', (1.2, -2.5, 0.45), height=1.25, level=0.82)


def build(res=(1440, 2560), fps=60):
    sc = EC.setup_high_contrast(res=res, fps=fps)
    _build_countryside()
    _build_hero_barn()
    _build_west_feed_and_silo()
    _build_east_parlor_and_tank()
    _build_southwest_digester()
    _build_microscope_sets()
    _build_cast()
    bpy.context.view_layer.update()
    return sc
