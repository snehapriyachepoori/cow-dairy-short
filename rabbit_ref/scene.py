"""Rabbit Short set: a bright, full back garden with a hutch whose run grows step by step.
Units are metres. Camera looks roughly toward +Y. The hutch spans x -2.1..-0.3, the run x -0.3..2.7, y -1..1.
Everything is built once; anim.py shows, hides and moves things for each time t."""
import math, random
import bmesh, bpy
from mathutils import Vector
import toon as T
import motion as M

RX0, RX1, RY = -0.3, 2.7, 1.0          # run box: x from RX0 to RX1, y from -RY to RY
RH = 1.0                               # run height
PLZ, PLW = 0.22, 1.28; PLX = RX0 + 0.02 + PLW / 2   # raised deck: x -0.28..1.0, top PLZ (shelter end)
HX, HY = 1.48, 0.55                    # hideout tunnel centre (0.8 long along x, doors at both ends)
DBX, DBY, DBW, DBD = 2.15, -0.5, 1.0, 0.8   # dig box centre and size (two rabbits fit)
BTX, BTY = 2.3, 0.05                   # frozen bottle (lies on its side)
PILE = (0.55, -0.45)                   # hay pile on the deck (Bun eats from the +y side)
R = random.Random(7)
MAT = {}


def C(name, col, shade=0.72):
    MAT[name] = T.toon(name, col, shade); return MAT[name]


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; T.O[name] = e
    if parent: e.parent = parent
    return e


def bars_mesh(name, segs, th, m, parent=None):
    """One object made of many thin square bars. segs = [((x0,y0,z0),(x1,y1,z1)), ...] in local space."""
    bm = bmesh.new()
    for a, b in segs:
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-6: continue
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r['verts']
        bmesh.ops.scale(bm, vec=(th, th, L), verts=vs)
        q = d.to_track_quat('Z', 'Y' if abs(d.normalized().y) < 0.9 else 'X')
        bmesh.ops.rotate(bm, verts=vs, cent=(0, 0, 0), matrix=q.to_matrix())
        bmesh.ops.translate(bm, vec=(a + b) / 2, verts=vs)
    return T._obj(name, bm, m, parent)


def mesh_panel(name, w, h, kind, hole=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Wire panel in the local XZ plane (width w along X, height h along Z), centred on x, bottom at z=0.
    kind 'chicken': thin light diagonal lattice (weak). 'welded': thick dark square grid (strong).
    hole = (cx, cz, r): leave a torn gap (no bars whose middle is inside the circle)."""
    segs = []
    def keep(a, b):
        if not hole: return True
        mx, mz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
        return (mx - hole[0]) ** 2 + (mz - hole[1]) ** 2 > hole[2] ** 2
    if kind == 'chicken':
        st = 0.12; n = int((w + h) / st) + 2
        for i in range(-n, n):
            for sgn in (1, -1):
                # diagonal lines x = x0 + sgn*z, clipped to the panel, split into short pieces so a hole can cut them
                x0 = -w / 2 + i * st
                pts = []
                for k in range(0, 9):
                    z = h * k / 8; x = x0 + sgn * z
                    if -w / 2 <= x <= w / 2: pts.append((x, 0, z))
                for p, q in zip(pts, pts[1:]):
                    if keep(p, q): segs.append((p, q))
        th, m = 0.006, C('chickenwire', (0.82, 0.84, 0.86), 0.85)
    else:
        st = 0.15                                   # open enough to see the rabbits through
        for k in range(int(w / st) + 1):
            x = -w / 2 + k * st; segs.append(((x, 0, 0), (x, 0, h)))
        for k in range(int(h / st) + 1):
            z = k * st; segs.append(((-w / 2, 0, z), (w / 2, 0, z)))
        segs = [s for s in segs if keep(*s)]
        th, m = 0.009, C('weldmesh', (0.44, 0.46, 0.50))
    e = empty(name, loc, parent); e.rotation_euler = [math.radians(a) for a in rot]
    o = bars_mesh(name + '_w', segs, th, m, e)
    return e



# ------------------------------------------------------------------ real-looking detail helpers
def lathe(name, prof, m, parent=None, loc=(0, 0, 0), seg=28, ink=0.0):
    """Turned shape (bowl, bottle, pot) from a profile [(radius, z), ...] bottom to top; closed at both ends."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    o = T._obj(name, bm, m, parent, smooth=True); o.location = loc
    if ink: T.ink(o, ink)
    return o


def straws(name, n, place, m, parent=None, th=0.005, rng=None):
    """n thin straw stalks; place(rng) -> (start, end) in local space. One object (fast to render)."""
    rng = rng or random.Random(hash(name) % 9973)
    o = bars_mesh(name, [place(rng) for _ in range(n)], th, m, parent); T.noink(o); return o


def on_dome(rx, ry, h, z0=0.0, out=0.06):
    """stalk lying on a dome of radii rx, ry, height h: random point on it, pointing along the surface and a bit out"""
    def f(r):
        a = r.uniform(0, 2 * math.pi); u = math.sqrt(r.random()) * 0.98
        x, y = rx * u * math.cos(a), ry * u * math.sin(a); z = z0 + h * math.sqrt(max(0.0, 1 - u * u))
        L = r.uniform(0.07, 0.16); b = r.uniform(0, 2 * math.pi); tilt = r.uniform(-0.5, 0.6)
        d = Vector((math.cos(b), math.sin(b), tilt)).normalized() * L
        p = Vector((x, y, z)) - d * 0.5; q = Vector((x, y, z)) + d * 0.5
        nrm = Vector((x / max(rx, 1e-3), y / max(ry, 1e-3), (z - z0) / max(h, 1e-3))).normalized() * out * r.random()
        return tuple(p + nrm), tuple(q + nrm)
    return f


def planks(prefix, size, loc, m, parent, axis='z', gap=0.11, th=0.006, face='-y', col=None):
    """Dark groove lines between boards on a flat wall (size x, y, z of the wall; boards run horizontally).
    face: which side the grooves sit on ('-y', '+y', '-x', '+x', '+z')."""
    g = col or C('groove', (0.55, 0.32, 0.16))
    sx, sy, sz = size; segs = []
    if face in ('-y', '+y'):
        yy = (-sy / 2 - 0.002) if face == '-y' else (sy / 2 + 0.002)
        k = 1
        while k * gap < sz - 0.01:
            z = -sz / 2 + k * gap; segs.append(((-sx / 2 + 0.01, yy, z), (sx / 2 - 0.01, yy, z))); k += 1
    elif face in ('-x', '+x'):
        xx = (-sx / 2 - 0.002) if face == '-x' else (sx / 2 + 0.002)
        k = 1
        while k * gap < sz - 0.01:
            z = -sz / 2 + k * gap; segs.append(((xx, -sy / 2 + 0.01, z), (xx, sy / 2 - 0.01, z))); k += 1
    else:
        k = 1
        while k * gap < sx - 0.01:
            x = -sx / 2 + k * gap; segs.append(((x, -sy / 2 + 0.01, sz / 2 + 0.002), (x, sy / 2 - 0.01, sz / 2 + 0.002))); k += 1
    if not segs: return None
    e = empty(prefix + '_pl', loc, parent)
    return bars_mesh(prefix + '_grooves', segs, th, g, e)


# ------------------------------------------------------------------ animals
def rabbit(name, body, patch=None, scale=1.5):
    """Toy rabbit facing +X, feet at z=0. Parts for anim: _body, _head, _earL/_earR (pivots), _nose, _tail."""
    s = scale
    root = empty(name)
    white = C('rab_white', (0.98, 0.97, 0.94)); pink = C('rab_pink', (0.98, 0.62, 0.70)); eye = C('rab_eye', (0.08, 0.06, 0.08))
    bp = empty(name + '_body', (0, 0, 0), root)
    T.ink(T.sphere(name + '_torso', 0.5, (-0.02 * s, 0, 0.13 * s), body, bp, scale=(0.30 * s, 0.21 * s, 0.22 * s)), 0.008)
    T.ink(T.sphere(name + '_haunch', 0.5, (-0.08 * s, 0, 0.10 * s), body, bp, scale=(0.20 * s, 0.24 * s, 0.17 * s)), 0.008)
    if patch:
        T.ink(T.sphere(name + '_patch', 0.5, (-0.03 * s, 0, 0.21 * s), patch, bp, scale=(0.16 * s, 0.17 * s, 0.07 * s)), 0.004)
    hp = empty(name + '_head', (0.12 * s, 0, 0.22 * s), bp)
    T.ink(T.sphere(name + '_skull', 0.5, (0.04 * s, 0, 0), body, hp, scale=(0.15 * s, 0.13 * s, 0.13 * s)), 0.007)
    T.sphere(name + '_cheekL', 0.5, (0.07 * s, 0.035 * s, -0.025 * s), white, hp, scale=(0.06 * s, 0.05 * s, 0.05 * s))
    T.sphere(name + '_cheekR', 0.5, (0.07 * s, -0.035 * s, -0.025 * s), white, hp, scale=(0.06 * s, 0.05 * s, 0.05 * s))
    T.sphere(name + '_nose', 0.5, (0.115 * s, 0, -0.005 * s), pink, hp, scale=(0.022 * s, 0.026 * s, 0.018 * s))
    for sd in (1, -1):
        T.sphere(f'{name}_eye{sd}', 0.5, (0.075 * s, sd * 0.055 * s, 0.025 * s), eye, hp, scale=(0.028 * s, 0.022 * s, 0.03 * s))
        ep = empty(f'{name}_ear{"L" if sd > 0 else "R"}', (0.0, sd * 0.03 * s, 0.05 * s), hp)
        T.ink(T.sphere(f'{name}_earo{sd}', 0.5, (0, 0, 0.09 * s), body, ep, scale=(0.045 * s, 0.022 * s, 0.19 * s)), 0.005)
        T.sphere(f'{name}_eari{sd}', 0.5, (0.006 * s, 0, 0.09 * s), pink, ep, scale=(0.03 * s, 0.016 * s, 0.14 * s))
        ep.rotation_euler = (math.radians(-12 * sd), math.radians(-10), 0)
    T.ink(T.sphere(name + '_tail', 0.5, (-0.19 * s, 0, 0.16 * s), white, bp, scale=(0.07 * s, 0.07 * s, 0.07 * s)), 0.005)
    for sd in (1, -1):
        T.ink(T.sphere(f'{name}_foot{sd}', 0.5, (-0.02 * s, sd * 0.08 * s, 0.015 * s), body, bp, scale=(0.15 * s, 0.05 * s, 0.03 * s)), 0.004)
        T.ink(T.sphere(f'{name}_paw{sd}', 0.5, (0.11 * s, sd * 0.05 * s, 0.02 * s), white, bp, scale=(0.05 * s, 0.035 * s, 0.03 * s)), 0.003)
    return root


def fox():
    """a real-looking red fox: orange coat, black socks, white bib + cheeks + muzzle, black-backed ears, bushy white-tipped tail"""
    orange = C('fox_orange', (0.93, 0.47, 0.16)); white = C('fox_white', (0.98, 0.96, 0.92)); dark = C('fox_dark', (0.18, 0.12, 0.10))
    root = M.quadruped('fox', orange, orange, size=0.75, proportions='dog')
    hp = T.O['fox_head']; sz = 0.75; leg = 0.45 * sz
    T.ink(T.cyl('fox_snout', 0.055, 0.2, (0.27, 0, -0.03), orange, hp, seg=12, rot=(0, math.radians(90), 0), r2=0.02), 0.005)
    T.sphere('fox_muzzle', 0.5, (0.27, 0, -0.06), white, hp, scale=(0.19, 0.08, 0.05))
    T.sphere('fox_nosetip', 0.026, (0.375, 0, -0.03), dark, hp)
    for sd in (1, -1):
        T.ink(T.cyl(f'fox_ear{sd}', 0.06, 0.14, (0.1, sd * 0.09, 0.15), dark, hp, seg=4, r2=0.0), 0.004)
        T.cyl(f'fox_earin{sd}', 0.04, 0.1, (0.125, sd * 0.09, 0.14), white, hp, seg=4, r2=0.0)
        T.sphere(f'fox_eye{sd}', 0.022, (0.2, sd * 0.07, 0.04), dark, hp)
        T.sphere(f'fox_cheek{sd}', 0.5, (0.17, sd * 0.07, -0.04), white, hp, scale=(0.11, 0.06, 0.07))
    T.sphere('fox_bib', 0.5, (0.27, 0, leg + 0.07), white, root, scale=(0.2, 0.2, 0.2))
    tp = T.O['fox_tail']
    T.ink(T.sphere('fox_brush', 0.5, (-0.22, 0, -0.06), orange, tp, scale=(0.55, 0.2, 0.2)), 0.006)
    T.sphere('fox_tip', 0.5, (-0.48, 0, -0.08), white, tp, scale=(0.15, 0.14, 0.14))
    for i in range(4):
        pv = T.O[f'fox_leg{i}']
        T.ink(T.cyl(f'fox_sock{i}', 0.047 * sz, leg * 0.45, (0, 0, -leg * 0.775), dark, pv, seg=12), 0.004)
        T.ink(T.sphere(f'fox_paw{i}', 0.5, (0.02, 0, -leg + 0.012), dark, pv, scale=(0.075, 0.06, 0.03)), 0.003)
    return root


# ------------------------------------------------------------------ garden (rich and colourful)
def garden():
    grass = C('grass', (0.55, 0.80, 0.38)); grass2 = C('grass2', (0.50, 0.76, 0.34))
    T.box('lawn', (60, 60, 0.1), (0, 10, -0.05), grass)
    for i in range(-12, 13):                                    # mown stripes
        T.box(f'stripe{i}', (1.2, 60, 0.004), (i * 2.4, 10, 0.002), grass2)
    # cottage
    yel = C('cottage', (0.99, 0.86, 0.45)); roofc = C('roof', (0.86, 0.33, 0.25)); blue = C('door', (0.25, 0.52, 0.85))
    win = C('glass', (0.62, 0.84, 0.98), 0.9); wt = C('white', (0.98, 0.97, 0.94)); flower_box = C('fbox', (0.82, 0.30, 0.25))
    T.ink(T.box('house', (11, 0.4, 4.2), (0, 9.5, 2.1), yel), 0.03)
    roof = T.ink(T.cyl('houseroof', 3.6, 11.4, (0, 9.6, 4.9), roofc, seg=3, rot=(0, math.radians(-90), 0), smooth=False), 0.03)
    roof.scale = (0.65, 0.35, 1)
    T.ink(T.box('hdoor', (1.0, 0.1, 2.1), (-1.2, 9.28, 1.05), blue), 0.02)
    T.sphere('hknob', 0.05, (-0.85, 9.2, 1.05), C('brass', (0.95, 0.78, 0.25)))
    for i, x in enumerate((-4, 1.3, 4.0)):
        for z, hz in ((1.5, 1.1), (3.2, 0.9)):
            T.ink(T.box(f'hwin{i}_{z}', (1.3, 0.08, hz), (x, 9.27, z), win), 0.02)
            T.ink(T.box(f'hwinb{i}_{z}', (0.06, 0.06, hz), (x, 9.22, z), wt), 0.008)
            T.ink(T.box(f'hwinh{i}_{z}', (1.3, 0.06, 0.06), (x, 9.22, z), wt), 0.008)
        T.ink(T.box(f'fb{i}', (1.4, 0.3, 0.25), (x, 9.15, 0.85), flower_box), 0.012)
        for k in range(6):
            T.ink(T.sphere(f'fbf{i}_{k}', 0.11, (x - 0.55 + k * 0.22, 9.12, 1.05), C(f'flc{k % 3}', [(0.95, 0.35, 0.55), (0.98, 0.85, 0.25), (0.65, 0.45, 0.95)][k % 3])), 0.006)
    T.O['hwin1_3.2']['night'] = True
    # shed
    mint = C('shed', (0.55, 0.85, 0.75))
    T.ink(T.box('shed', (2.6, 2.0, 2.2), (-6.0, 5.0, 1.1), mint), 0.025)
    T.ink(T.box('shedroof', (2.9, 2.3, 0.15), (-6.0, 5.0, 2.3), roofc, rot=(math.radians(8), 0, 0)), 0.02)
    T.ink(T.box('sheddoor', (0.9, 0.06, 1.7), (-6.0, 3.98, 0.85), C('shedd', (0.35, 0.62, 0.55))), 0.015)
    # picket fence: sides and back
    fence = C('fence', (0.98, 0.62, 0.30))
    for side, x in (('L', -8.0), ('R', 8.0)):
        for k in range(26):
            y = -6 + k * 0.5
            if side == 'R' and -3.6 < y < -2.4: continue          # gap where the fox gets in
            T.ink(T.box(f'pk{side}{k}', (0.1, 0.18, 1.0), (x, y, 0.5), fence), 0.008)
        if side == 'R':                                           # the rail stops at the fox's gap too
            T.ink(T.box('railR', (0.08, 9.15, 0.1), (x, 2.175, 0.7), fence), 0.008)
            T.ink(T.box('railR2', (0.08, 2.55, 0.1), (x, -4.875, 0.7), fence), 0.008)
        else:
            T.ink(T.box(f'rail{side}', (0.08, 13, 0.1), (x, 0.25, 0.7), fence), 0.008)
    # trees (leaves sway in anim)
    trunk = C('trunk', (0.55, 0.36, 0.22)); leaf = C('leaf', (0.35, 0.68, 0.32)); leaf2 = C('leaf2', (0.45, 0.75, 0.35))
    for i, (x, y, s) in enumerate(((-5.2, 2.5, 1.2), (5.8, 4.2, 1.4), (-9.5, 7.5, 1.3))):
        T.ink(T.cyl(f'trunk{i}', 0.18 * s, 2.4 * s, (x, y, 1.2 * s), trunk, seg=10), 0.012)
        cr = empty(f'crown{i}', (x, y, 2.6 * s))
        for k, (dx, dy, dz, r) in enumerate(((0, 0, 0.4, 1.0), (-0.7, 0, 0, 0.75), (0.7, 0.1, 0.05, 0.8), (0, -0.4, 0.9, 0.7))):
            T.ink(T.sphere(f'leaf{i}_{k}', r * s, (dx * s, dy * s, dz * s), leaf if k % 2 == 0 else leaf2, cr), 0.015)
    # vegetable patch
    soil = C('soil', (0.50, 0.33, 0.22)); carrot = C('carrot', (0.98, 0.55, 0.15)); lettuce = C('lettuce', (0.55, 0.85, 0.35))
    T.ink(T.box('vegbed', (3.0, 2.0, 0.2), (4.6, 2.2, 0.1), soil), 0.015)
    for r_ in range(4):
        for k in range(6):
            x, y = 3.4 + k * 0.48, 1.5 + r_ * 0.45
            if r_ % 2 == 0:
                T.ink(T.sphere(f'let{r_}_{k}', 0.17, (x, y, 0.3), lettuce, scale=(1, 1, 0.7)), 0.006)
            else:
                T.ink(T.cyl(f'car{r_}_{k}', 0.05, 0.12, (x, y, 0.26), carrot, seg=8, r2=0.01), 0.004)
                T.ink(T.cyl(f'cart{r_}_{k}', 0.07, 0.18, (x, y, 0.4), leaf2, seg=5, r2=0.0), 0.004)
    # flower beds along the side fences and in front of the house
    stem = C('stem', (0.30, 0.62, 0.28))
    cols = [(0.95, 0.30, 0.40), (0.98, 0.55, 0.75), (0.70, 0.45, 0.95), (0.99, 0.85, 0.25), (1.0, 1.0, 1.0)]
    k = 0
    for x0, y0, x1, y1, n in ((-7.6, -4, -7.6, 4, 22), (7.5, 4.5, 7.5, 8, 9), (-5, 8.7, 5, 8.7, 26), (-4, -3.4, -2.6, -3.0, 6)):
        for j in range(n):
            f = j / max(1, n - 1); x = x0 + (x1 - x0) * f + R.uniform(-0.15, 0.15); y = y0 + (y1 - y0) * f + R.uniform(-0.2, 0.2)
            h = R.uniform(0.25, 0.5)
            T.cyl(f'stem{k}', 0.015, h, (x, y, h / 2), stem, seg=5)
            T.ink(T.sphere(f'flw{k}', R.uniform(0.07, 0.11), (x, y, h), C(f'flcol{k % 5}', cols[k % 5])), 0.005)
            k += 1
    # daisies on the lawn
    yolk = C('yolk', (0.99, 0.82, 0.2))
    for j in range(70):
        x, y = R.uniform(-7, 7), R.uniform(-6, 8)
        if RX0 - 2.2 < x < RX1 + 0.8 and -RY - 0.8 < y < RY + 0.5: continue
        T.sphere(f'daisy{j}', 0.04, (x, y, 0.02), wt, scale=(1, 1, 0.3)); T.sphere(f'dy{j}', 0.018, (x, y, 0.035), yolk)
    # bird bath, watering can
    stone = C('stone', (0.80, 0.80, 0.84))
    T.ink(T.cyl('bb_post', 0.1, 0.8, (5.2, -1.5, 0.4), stone, seg=12), 0.01)
    T.ink(T.cyl('bb_bowl', 0.45, 0.15, (5.2, -1.5, 0.85), stone, seg=20, r2=0.3), 0.01)
    T.cyl('bb_water', 0.38, 0.02, (5.2, -1.5, 0.92), C('water', (0.55, 0.80, 0.98)), seg=20)
    can = C('can', (0.30, 0.70, 0.45))
    T.ink(T.cyl('can', 0.18, 0.35, (-3.4, -1.9, 0.18), can, seg=14), 0.01)
    T.ink(T.cyl('canspout', 0.03, 0.45, (-3.15, -1.9, 0.35), can, seg=8, rot=(0, math.radians(55), 0)), 0.006)
    # washing line with towels (sway in anim)
    pole = C('pole', (0.85, 0.85, 0.88))
    for x in (-3.5, 3.5):
        T.ink(T.cyl(f'wpole{x}', 0.04, 2.2, (x, 7.0, 1.1), pole, seg=8), 0.008)
    T.cyl('wline', 0.008, 7.0, (0, 7.0, 2.1), C('line', (0.95, 0.95, 0.95)), seg=6, rot=(0, math.radians(90), 0))
    tcols = [(0.95, 0.35, 0.35), (0.35, 0.65, 0.95), (0.99, 0.80, 0.30), (0.60, 0.85, 0.55), (0.95, 0.55, 0.80)]
    for i, x in enumerate((-2.6, -1.4, -0.1, 1.2, 2.5)):
        pv = empty(f'towel{i}', (x, 7.0, 2.1))
        T.ink(T.box(f'towelm{i}', (0.8, 0.03, 0.9), (0, 0, -0.45), C(f'towel{i}', tcols[i]), pv), 0.01)
    # sky things: clouds, sun, moon
    cl = C('cloud', (1.0, 1.0, 1.0), 0.92)
    for i, (x, z) in enumerate(((-6, 9.5), (2, 11), (8, 10))):
        c = empty(f'cloud{i}', (x, 22, z))
        for k, (dx, dz, r) in enumerate(((0, 0, 1.3), (-1.2, -0.3, 0.9), (1.2, -0.2, 1.0), (0.4, 0.6, 0.8))):
            T.ink(T.sphere(f'cl{i}_{k}', r, (dx, 0, dz), cl, c, scale=(1, 0.6, 0.8)), 0.03)
    T.ink(T.sphere('sun_disc', 1.6, (-7, 30, 15), C('sunc', (1.0, 0.84, 0.30), 0.95)), 0.04)
    T.ink(T.sphere('moon', 1.2, (6, 30, 13), C('moonc', (0.97, 0.96, 0.85), 0.95)), 0.04)
    # a lived-in lawn (never a blank green floor): grass tufts, clover, pebbles, a stepping-stone path.
    # Kept clear of the run + skirt, the hutch, the fox's route in from the fence gap, and the props.
    def free(x, y):
        if RX0 - 2.2 < x < RX1 + 0.9 and -RY - 1.0 < y < RY + 0.6: return False      # hutch, run, skirt, holes
        if 1.2 < x < 8.6 and -3.5 < y < -1.0: return False                            # fox route + digging spot
        if 3.0 < x < 6.2 and 0.9 < y < 3.4: return False                              # vegetable bed
        if math.hypot(x - 5.2, y + 1.5) < 0.6 or math.hypot(x + 3.4, y + 1.9) < 0.45: return False
        return True
    blade = C('blade', (0.38, 0.68, 0.26)); blade2 = C('blade2', (0.47, 0.76, 0.28))
    segs = [[], []]; rr = random.Random(11); n = 0
    while n < 900:                                             # denser in the foreground the camera looks over
        x, y = (rr.uniform(-7.4, 7.4), rr.uniform(-6.5, 8.5)) if n % 2 else (rr.uniform(-3.5, 5.0), rr.uniform(-6.5, -1.0))
        if not free(x, y): continue
        n += 1; h = rr.uniform(0.08, 0.16); side = segs[n % 2]
        for b in range(9):
            a = 2 * math.pi * b / 7 + rr.uniform(-0.3, 0.3); lean = rr.uniform(0.25, 0.6) * h
            side.append(((x, y, 0.0), (x + math.cos(a) * lean, y + math.sin(a) * lean, h * rr.uniform(0.7, 1.0))))
    T.noink(bars_mesh('tufts_a', segs[0], 0.013, blade), bars_mesh('tufts_b', segs[1], 0.013, blade2))
    clov = C('clover', (0.40, 0.70, 0.30)); stonec = C('pebble', (0.74, 0.72, 0.70)); stonec2 = C('pebble2', (0.62, 0.60, 0.60))
    k = 0
    while k < 40:
        x, y = rr.uniform(-7, 7), rr.uniform(-6, 8)
        if not free(x, y): continue
        for j in range(3):
            a = 2 * math.pi * j / 3
            T.noink(T.sphere(f'clov{k}_{j}', 0.5, (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 0.012), clov, scale=(0.05, 0.05, 0.012), seg=10))
        k += 1
    k = 0
    while k < 30:
        x, y = rr.uniform(-7, 7), rr.uniform(-6, 8)
        if not free(x, y): continue
        r_ = rr.uniform(0.03, 0.07)
        T.ink(T.sphere(f'pebble{k}', 0.5, (x, y, r_ * 0.25), stonec if k % 2 else stonec2, scale=(2 * r_, 1.6 * r_, 0.9 * r_), seg=12), 0.003)
        k += 1
    flag = C('flag', (0.84, 0.82, 0.78))
    for j in range(7):                                                # stepping stones from the cottage door
        x, y = -1.2 + 0.25 * math.sin(j * 1.3), 8.4 - j * 0.85
        T.ink(T.cyl(f'step{j}', 0.28, 0.04, (x, y, 0.02), flag, seg=10, rot=(0, 0, j)), 0.008)
    T.no_shadow(*[o for n, o in T.O.items() if n.startswith(('lawn', 'stripe', 'house', 'hwin', 'cl', 'sun_disc', 'moon', 'trunk', 'leaf', 'tufts', 'clov', 'step'))])


# ------------------------------------------------------------------ the hutch and everything that grows around it
def hutch():
    wood = C('wood', (0.88, 0.56, 0.28)); wood2 = C('wood2', (0.80, 0.48, 0.22)); roofc = C('hroof', (0.88, 0.30, 0.24))
    straw = C('straw', (0.98, 0.84, 0.42)); dark = C('hutchin', (0.42, 0.26, 0.15))
    pv = empty('hutch_pivot', (-1.2, 0, 0))                     # grows from the ground
    for i, (x, y) in enumerate(((-0.85, -0.3), (0.85, -0.3), (-0.85, 0.3), (0.85, 0.3))):
        T.ink(T.box(f'hleg{i}', (0.08, 0.08, 0.35), (x, y, 0.175), wood2, pv), 0.006)
    T.ink(T.box('hfloor', (1.8, 0.7, 0.05), (0, 0, 0.375), wood, pv), 0.01)
    # walls on their own empties so each one flies in after the floor (bru3D build: piece by piece)
    wb, wl, wr = empty('hw_back', (0, 0, 0), pv), empty('hw_left', (0, 0, 0), pv), empty('hw_right', (0, 0, 0), pv)
    T.ink(T.box('hback', (1.8, 0.05, 0.7), (0, 0.33, 0.75), wood, wb), 0.01)
    T.ink(T.box('hleft', (0.05, 0.7, 0.7), (-0.88, 0, 0.75), wood, wl), 0.01)
    # right wall with a real doorway (0.42 wide, 0.48 high) into the run: rabbits pass through the hole, never the wood
    T.ink(T.box('hright', (0.05, 0.14, 0.7), (0.88, -0.28, 0.75), wood, wr), 0.01)
    T.ink(T.box('hright2', (0.05, 0.14, 0.7), (0.88, 0.28, 0.75), wood, wr), 0.01)
    T.ink(T.box('hrightl', (0.05, 0.42, 0.14), (0.88, 0, 1.03), wood, wr), 0.01)
    T.box('hinside', (1.7, 0.02, 0.65), (0, 0.3, 0.73), dark, wb)
    # real boards: groove lines on every outside face, iron hinges + a latch on the bedroom door
    planks('hback', (1.8, 0.05, 0.7), (0, 0.33, 0.75), wood, wb, face='+y', gap=0.1)
    planks('hleft', (0.05, 0.7, 0.7), (-0.88, 0, 0.75), wood, wl, face='-x', gap=0.1)
    for n_, yy in (('hright', -0.28), ('hright2', 0.28)):
        planks(n_, (0.05, 0.14, 0.7), (0.88, yy, 0.75), wood, wr, face='+x', gap=0.1)
    # front: left half solid with a little door frame (the bedroom), right half mesh window
    fp = empty('hfront', (0, -0.35, 0.4), pv)                    # hinged at the bottom: rotates down at "bedroom"
    T.ink(T.box('hfrontL', (0.9, 0.05, 0.7), (-0.45, 0, 0.35), wood, fp), 0.01)
    T.ink(T.box('hfrontLd', (0.5, 0.02, 0.45), (-0.45, -0.03, 0.35), wood2, fp), 0.006)
    planks('hfrontL', (0.9, 0.05, 0.7), (-0.45, 0, 0.35), wood, fp, face='-y', gap=0.1)
    iron = C('iron', (0.25, 0.25, 0.28))
    for zz in (0.2, 0.5):
        T.ink(T.box(f'hinge{zz}', (0.1, 0.012, 0.035), (-0.66, -0.045, zz), iron, fp), 0.003)
    T.ink(T.box('latch', (0.06, 0.015, 0.025), (-0.23, -0.045, 0.36), iron, fp), 0.003)
    T.sphere('latchknob', 0.012, (-0.21, -0.056, 0.36), iron, fp)
    T.ink(T.box('hfrontRf', (0.9, 0.05, 0.06), (0.45, 0, 0.67), wood, fp), 0.006)
    T.ink(T.box('hfrontRb', (0.9, 0.05, 0.06), (0.45, 0, 0.03), wood, fp), 0.006)
    mesh_panel('hwindow', 0.86, 0.6, 'welded', parent=fp, loc=(0.45, 0, 0.05))
    # roof: flies in
    T.ink(T.box('hroof', (2.1, 1.0, 0.08), (-1.2, -0.05, 1.18), roofc, rot=(math.radians(-10), 0, 0)), 0.012)
    # bedroom inside: straw bed + tiny pillow
    T.ink(T.sphere('bed', 0.5, (-1.65, 0.05, 0.45), straw, scale=(0.6, 0.45, 0.1)), 0.006)
    T.ink(T.box('pillow', (0.2, 0.14, 0.06), (-1.85, 0.08, 0.5), C('pillowc', (0.55, 0.75, 0.98)), bevel=0.02), 0.004)
    # pop-door from hutch into the run (right wall), swings open at the end
    dp = empty('hdoor_pivot', (-0.29, -0.15, 0.4))
    T.ink(T.box('hpopdoor', (0.04, 0.3, 0.32), (0, 0.15, 0.16), wood2, dp), 0.006)
    T.ink(T.box('ramp_in', (0.5, 0.3, 0.03), (-0.05, 0.0, 0.2), wood, rot=(0, math.radians(38), 0)), 0.006)
    T.O['ramp_in'].location = (-0.05, 0.0, 0.2)


def run():
    wood = C('wood', (0.88, 0.56, 0.28))
    # posts (each on its own pivot at the base so it can swing up)
    posts = [(RX0, -RY), (1.2, -RY), (RX1, -RY), (RX1, RY), (1.2, RY), (RX0, RY)]
    for i, (x, y) in enumerate(posts):
        pv = empty(f'post{i}', (x, y, 0))
        T.ink(T.box(f'postm{i}', (0.08, 0.08, RH), (0, 0, RH / 2), wood, pv), 0.008)
    rails = [((RX0 + RX1) / 2, -RY, RX1 - RX0, 'x'), ((RX0 + RX1) / 2, RY, RX1 - RX0, 'x'), (RX1, 0, 2 * RY, 'y')]
    for i, (x, y, L, ax) in enumerate(rails):
        size = (L, 0.07, 0.07) if ax == 'x' else (0.07, L, 0.07)
        T.ink(T.box(f'rail{i}', size, (x, y, RH), wood), 0.008)
    # ghost of the whole run
    T.ghost_box('run_ghost', (RX1 - RX0, 2 * RY, RH), ((RX0 + RX1) / 2, 0, RH / 2))
    # wire panels: front (y=-RY) is split in two halves so a hole can appear in the right one
    W2 = (RX1 - RX0) / 2
    for kind in ('chicken', 'welded'):
        k = kind[0]
        mesh_panel(f'{k}_front1', W2, RH, kind, loc=(RX0 + W2 / 2, -RY, 0))
        mesh_panel(f'{k}_front2', W2, RH, kind, loc=(RX0 + 1.5 * W2, -RY, 0))
        mesh_panel(f'{k}_back', RX1 - RX0, RH, kind, loc=((RX0 + RX1) / 2, RY, 0))
        mesh_panel(f'{k}_end', 2 * RY, RH, kind, loc=(RX1, 0, 0), rot=(0, 0, 90))
    mesh_panel('c_front2_torn', W2, RH, 'chicken', hole=(0.05, 0.45, 0.2), loc=(RX0 + 1.5 * W2, -RY, 0))
    curl = C('chickenwire', (0.82, 0.84, 0.86), 0.85)
    for i in range(5):                                           # torn wire ends sticking out
        a = i / 5 * math.pi * 2
        T.cyl(f'tornbit{i}', 0.004, 0.12, (RX0 + 1.5 * W2 + 0.05 + math.cos(a) * 0.2, -RY - 0.04, 0.45 + math.sin(a) * 0.2), curl,
              seg=4, rot=(math.radians(70), 0, a), parent=T.O['c_front2_torn'] if False else None)
    ex = empty('ext', (RX1, 0, 0))
    T.ghost_box('ext_ghost', (1.5, 2 * RY, RH), (0.75, 0, RH / 2), parent=ex)
    # run floor: grass; mud puddles grow in the rain
    T.box('runfloor', (RX1 - RX0, 2 * RY, 0.01), ((RX0 + RX1) / 2, 0, 0.006), C('rungrass', (0.62, 0.85, 0.42)))
    mud = C('mud', (0.50, 0.34, 0.22))
    for i in range(7):
        x, y = R.uniform(RX0 + 0.3, RX1 - 0.3), R.uniform(-RY + 0.3, RY - 0.3)
        T.sphere(f'mud{i}', 0.5, (x, y, 0.012), mud, scale=(R.uniform(0.6, 1.1), R.uniform(0.5, 0.9), 0.01))
    # the dig guard: four mesh strips lying flat outside, each unrolls from one end
    sk = C('weldmesh', (0.44, 0.46, 0.50))
    strips = [('skirt_f', (RX0, -RY - 0.25), 0, RX1 - RX0), ('skirt_e', (RX1 + 0.25, -RY), 90, 2 * RY),
              ('skirt_b', (RX1, RY + 0.25), 180, RX1 - RX0)]
    for name, (x, y), ang, L in strips:
        pv = empty(name, (x, y, 0.01)); pv.rotation_euler = (0, 0, math.radians(ang))
        segs = []
        for k in range(int(L / 0.075) + 1): segs.append(((k * 0.075, -0.25, 0), (k * 0.075, 0.25, 0)))
        for k in range(7): segs.append(((0, -0.25 + k * 0.083, 0), (L, -0.25 + k * 0.083, 0)))
        bars_mesh(name + '_w', segs, 0.008, sk, pv)
        T.ghost_box(name + '_ghost', (L, 0.5, 0.04), (L / 2, 0, 0.02), parent=pv)
    # fox holes
    hole = C('hole', (0.28, 0.18, 0.12))
    T.sphere('foxhole', 0.5, (1.9, -RY - 0.18, 0.01), hole, scale=(0.5, 0.35, 0.02))
    T.sphere('foxhole2', 0.5, (1.9, -RY - 0.55, 0.012), hole, scale=(0.35, 0.25, 0.02))
    for i in range(8):
        T.ink(T.sphere(f'dirt{i}', 0.04, (0, 0, -5), C('soil', (0.50, 0.33, 0.22))), 0.004)
    # shelter: roof over the hutch half + raised floor
    roofc = C('sroof', (0.30, 0.62, 0.90))
    T.ink(T.box('shelter_roof', (1.55, 2.15, 0.06), ((RX0 + 1.2) / 2, 0, RH + 0.08), roofc), 0.012)
    T.ghost_box('shelter_ghost', (1.55, 2.15, 0.06), ((RX0 + 1.2) / 2, 0, RH + 0.08))
    pv = empty('platform', (PLX, 0, 0))                       # raised plank deck, x -0.28..1.0, top z = PLZ
    wood = C('wood', (0.88, 0.56, 0.28)); wood2 = C('wood2', (0.80, 0.48, 0.22))
    T.ink(T.box('platformm', (PLW, 1.9, 0.05), (0, 0, PLZ - 0.025), wood, pv), 0.01)
    planks('deck', (PLW, 1.9, 0.05), (0, 0, PLZ - 0.025), wood, pv, face='+z', gap=0.13)
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (0, 1))):
        T.ink(T.box(f'deckleg{i}', (0.07, 0.07, PLZ - 0.05), (dx * (PLW / 2 - 0.05), dy * 0.9, (PLZ - 0.05) / 2), wood2, pv), 0.006)
    T.ink(T.box('deckskirt', (PLW, 0.03, 0.08), (0, -0.935, PLZ - 0.09), wood2, pv), 0.006)
    T.ink(T.box('deckskirt2', (0.03, 1.9, 0.08), (PLW / 2 - 0.015, 0, PLZ - 0.09), wood2, pv), 0.006)
    # rain streaks
    rainc = C('rain', (0.75, 0.88, 1.0), 0.95)
    for i in range(70):
        o = T.cyl(f'rain{i}', 0.006, 0.35, (0, 0, -5), rainc, seg=4); o.visible_shadow = False
        o['rx'], o['ry'], o['ph'] = R.uniform(-3, 5), R.uniform(-3, 2.5), R.random()
    # chew marks on a post
    T.ink(T.sphere('chewmark', 0.5, (1.2, -RY - 0.035, 0.32), C('chew', (0.98, 0.85, 0.60)), scale=(0.07, 0.02, 0.1)), 0.004)
    for i in range(6):
        T.box(f'chip{i}', (0.03, 0.015, 0.02), (0, 0, -5), C('wood', (0.88, 0.56, 0.28)))
    # muesli bowl (the mistake): a real turned ceramic bowl, heaped with flakes, pellets, seeds and coloured bits
    bowl = C('bowl', (0.98, 0.45, 0.55)); bowlin = C('bowlin', (0.99, 0.93, 0.88))
    pv = empty('muesli', (0.7, -0.45, PLZ))
    lathe('bowlm', [(0.10, 0.0), (0.12, 0.004), (0.15, 0.03), (0.165, 0.075), (0.16, 0.085), (0.135, 0.083), (0.12, 0.03), (0.0, 0.025)],
          bowl, pv, ink=0.006)
    mc = [(0.99, 0.82, 0.25), (0.35, 0.72, 0.38), (0.95, 0.35, 0.30), (0.62, 0.42, 0.22), (0.98, 0.95, 0.85), (0.98, 0.60, 0.20)]
    rr = random.Random(21)
    for i in range(46):
        a = rr.uniform(0, 2 * math.pi); r = 0.11 * math.sqrt(rr.random()); z = 0.07 + 0.035 * (1 - (r / 0.11) ** 2) + rr.uniform(0, 0.012)
        kind = i % 4; m = C(f'mc{i % 6}', mc[i % 6])
        if kind == 0:   T.sphere(f'mus{i}', 0.5, (r * math.cos(a), r * math.sin(a), z), m, pv, scale=(0.035, 0.028, 0.008), seg=10)   # flake
        elif kind == 1: T.cyl(f'mus{i}', 0.009, 0.03, (r * math.cos(a), r * math.sin(a), z), m, pv, seg=8, rot=(rr.uniform(0, 3), rr.uniform(0, 3), 0))  # pellet
        elif kind == 2: T.sphere(f'mus{i}', 0.5, (r * math.cos(a), r * math.sin(a), z), m, pv, scale=(0.018, 0.011, 0.009), seg=8)  # seed
        else:           T.ink(T.sphere(f'mus{i}', 0.5, (r * math.cos(a), r * math.sin(a), z), m, pv, scale=(0.022, 0.022, 0.016), seg=10), 0.002)  # puff
    # hay rack on the hutch wall + hay pile on the floor
    hay = C('hay', (0.96, 0.82, 0.38)); hay2 = C('hay2', (0.86, 0.70, 0.30)); hay3 = C('hay3', (0.74, 0.78, 0.40)); metal = C('rackm', (0.35, 0.36, 0.40))
    pv = empty('hayrack', (RX0 + 0.06, 0.52, 0.45))       # clear of the hutch doorway path
    segs = [((0, -0.25, 0), (0, 0.25, 0)), ((0.22, -0.25, 0.35), (0.22, 0.25, 0.35))]
    for k in range(7): segs.append(((0, -0.25 + k * 0.083, 0), (0.22, -0.25 + k * 0.083, 0.35)))
    bars_mesh('hayrackm', segs, 0.012, metal, pv)
    T.sphere('rackcore', 0.5, (0.1, 0, 0.2), hay2, pv, scale=(0.16, 0.46, 0.26))
    def rack_straw(r):
        y = r.uniform(-0.23, 0.23); x = r.uniform(0.02, 0.2); z = r.uniform(0.05, 0.34)
        d = Vector((r.uniform(-0.3, 0.6), r.uniform(-0.6, 0.6), r.uniform(0.3, 1.0))).normalized() * r.uniform(0.08, 0.17)
        return (x, y, z), tuple(Vector((x, y, z)) + d)
    for k, m in enumerate((hay, hay2, hay3)): straws(f'rackstraw{k}', 220, rack_straw, m, pv, th=0.0045)
    pv = empty('haypile', (PILE[0], PILE[1], PLZ))                 # on the deck, as big as Bun
    T.sphere('pilecore', 0.5, (0, 0, 0.0), hay2, pv, scale=(0.6, 0.5, 0.4))
    for k, m in enumerate((hay, hay2, hay3)): straws(f'pilestraw{k}', 520, on_dome(0.3, 0.25, 0.21), m, pv, th=0.0045)
    # hideout with two doors
    pv = empty('hideout', (HX, HY, 0)); pv['base_scale'] = (1.0, 1.0, 1.3); pv.scale = (1.0, 1.0, 1.3)   # tall enough to hop through from the deck
    hw = C('hidew', (0.80, 0.52, 0.30)); hw2 = C('hidew2', (0.70, 0.44, 0.24)); hin = C('hutchin', (0.42, 0.26, 0.15))
    for sd in (1, -1):                                         # side walls with board lines
        T.ink(T.box(f'hideside{sd}', (0.8, 0.03, 0.62), (0, sd * 0.26, 0.31), hw, pv), 0.008)
        planks(f'hideside{sd}', (0.8, 0.03, 0.62), (0, sd * 0.26, 0.31), hw, pv, face='-y' if sd < 0 else '+y', gap=0.11)
        for ey in (1, -1):                                     # door frames: posts + arched lintel at both ends
            T.ink(T.box(f'hidepost{sd}{ey}', (0.03, 0.035, 0.62), (sd * 0.385, ey * 0.2275, 0.31), hw2, pv), 0.006)
        seg = 12
        lint = [(0.245, 0.40), (0.245, 0.62), (-0.245, 0.62), (-0.245, 0.40)] + [(-0.21 * math.cos(math.pi * k / seg), 0.40 + 0.16 * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
        bml = bmesh.new(); ring = []
        for xo in (-0.015, 0.015):
            ring.append([bml.verts.new((sd * 0.385 + xo, y, z)) for y, z in lint])
        n = len(lint)
        for k in range(n):
            bml.faces.new((ring[0][k], ring[0][(k + 1) % n], ring[1][(k + 1) % n], ring[1][k]))
        bml.faces.new(ring[0]); bml.faces.new(list(reversed(ring[1])))
        T.ink(T._obj(f'hidearch{sd}', bml, hw2, pv), 0.006)
    T.box('hidefloor', (0.8, 0.5, 0.012), (0, 0, 0.006), hin, pv)
    for sd in (1, -1):                                         # pitched roof of two boards
        T.ink(T.box(f'hideroof{sd}', (0.92, 0.36, 0.035), (0, sd * 0.15, 0.68), C('hroof', (0.88, 0.30, 0.24)), pv,
                    rot=(math.radians(-22 * sd), 0, 0)), 0.008)
    # dig box
    pv = empty('digbox', (DBX, DBY, 0))
    T.open_box('digboxm', (DBW, DBD, 0.22), (0, 0, 0), C('digw', (0.40, 0.65, 0.95)), 0.03, pv)
    sp = empty('digsoil', (0, 0, 0.02), pv)
    soilc = C('soil', (0.50, 0.33, 0.22)); soil2 = C('soil2', (0.42, 0.27, 0.18))
    T.box('digsoilm', (DBW - 0.06, DBD - 0.06, 0.16), (0, 0, 0.08), soilc, sp)
    rr = random.Random(5)
    for i in range(26):
        T.sphere(f'clump{i}', 0.5, (rr.uniform(-DBW / 2 + 0.08, DBW / 2 - 0.08), rr.uniform(-DBD / 2 + 0.08, DBD / 2 - 0.08), 0.16),
                 soil2 if i % 2 else soilc, sp, scale=(rr.uniform(0.05, 0.09), rr.uniform(0.04, 0.08), 0.03), seg=10)
    for i in range(5):
        T.ink(T.sphere(f'dstone{i}', 0.5, (rr.uniform(-DBW / 2 + 0.1, DBW / 2 - 0.1), rr.uniform(-DBD / 2 + 0.1, DBD / 2 - 0.1), 0.165),
                       C('pebble', (0.74, 0.72, 0.70)), sp, scale=(0.05, 0.04, 0.025), seg=10), 0.003)
    for i in range(10):
        T.ink(T.sphere(f'dhole{i}', 0.5, (R.uniform(RX0 + 0.3, RX1 - 0.3), R.uniform(-0.8, 0.8), 0.014), C('hole', (0.28, 0.18, 0.12)),
                       scale=(0.16, 0.12, 0.01)), 0.003)
    # shade sail + frozen bottle
    pv = empty('sail', (1.9, 0, RH + 0.35))
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in ((-0.45, -1.1, 0), (0.75, -1.0, -0.12), (0.25, 1.15, 0.05))]   # leaves open sky at x~1.3 for the hand
    bm.faces.new(vs)
    T.ink(T._obj('sailm', bm, C('sailc', (0.20, 0.78, 0.74)), pv), 0.01)
    T.O['sailm'].data.polygons[0].use_smooth = False
    bp = empty('bottle', (BTX, BTY, 0.0))
    prof = [(0.0, 0.0), (0.055, 0.0), (0.07, 0.015)]
    for k in range(9): prof.append((0.07 - 0.006 * (k % 2), 0.03 + k * 0.022))        # ribbed body
    prof += [(0.07, 0.23), (0.05, 0.27), (0.026, 0.29), (0.026, 0.31)]
    b = lathe('bottlem', prof, C('ice', (0.80, 0.93, 1.0), 0.9), bp, ink=0.005)
    b.rotation_euler = (0, math.radians(90), 0); b.location = (-0.16, 0, 0.07)
    T.ink(T.cyl('bottlecap', 0.03, 0.04, (0.17, 0, 0.07), C('cap', (0.25, 0.50, 0.95)), bp, seg=14, rot=(0, math.radians(90), 0)), 0.004)
    T.sphere('bottlefrost', 0.5, (-0.02, 0, 0.07), C('frost', (0.95, 0.98, 1.0), 0.95), bp, scale=(0.22, 0.125, 0.125)).hide_render = True
    # the hand that checks the rabbit
    skin = C('skin', (0.98, 0.78, 0.62))
    hp = empty('hand', (0.9, -0.2, 3))
    T.ink(T.sphere('palm', 0.5, (0, 0, 0), skin, hp, scale=(0.22, 0.26, 0.08)), 0.006)
    for k in range(4):
        T.ink(T.cyl(f'finger{k}', 0.025, 0.16, (0.14, -0.1 + k * 0.065, -0.04), skin, hp, seg=8, rot=(0, math.radians(115), 0)), 0.004)
    T.ink(T.cyl('sleeve', 0.1, 1.2, (0.0, 0, 0.64), C('sleevec', (0.35, 0.55, 0.95)), hp, seg=12), 0.008)    # arm straight up
    T.ink(T.cyl('wrist', 0.07, 0.12, (0.0, 0, 0.07), skin, hp, seg=12), 0.005)
    # flies
    for i in range(4):
        fp = empty(f'fly{i}', (0, 0, -5))
        T.sphere(f'flyb{i}', 0.02, (0, 0, 0), C('flyc', (0.12, 0.12, 0.14)), fp)
        T.sphere(f'flyw{i}', 0.5, (0, 0, 0.02), C('flyw', (0.85, 0.92, 1.0), 0.95), fp, scale=(0.02, 0.04, 0.005))
    # hawk (in the sky) and its shadow (on the ground)
    hk = empty('hawk', (0, 0, 9))
    dk = C('hawkc', (0.35, 0.25, 0.20))
    T.ink(T.sphere('hawkbody', 0.5, (0, 0, 0), dk, hk, scale=(0.6, 0.18, 0.15)), 0.01)
    T.ink(T.box('hawkwings', (0.35, 1.8, 0.03), (0, 0, 0.02), dk, hk), 0.01)
    sh = empty('hawkshadow', (0, 0, 0.02))
    T.sphere('hshb', 0.5, (0, 0, 0), C('shadowc', (0.30, 0.45, 0.25), 1.0), sh, scale=(0.9, 0.3, 0.01))
    T.box('hshw', (0.5, 2.6, 0.005), (0, 0, 0), C('shadowc', (0.30, 0.45, 0.25), 1.0), sh)
    for o in (T.O['hshb'], T.O['hshw']): o.visible_shadow = False


def signs():
    """part names painted in the world (popped in on "That's the ___")"""
    g = (0.99, 0.86, 0.25)
    M.sign3d('sign_home', 'a rabbit home', (-1.2, -0.2, 1.55), rot=(80, 0, 0), size=0.28, col=g)
    M.sign3d('sign_run', 'the run', (1.2, -RY - 0.65, 0.02), rot=(0, 0, 0), size=0.42, col=g)
    M.sign3d('sign_mesh', 'welded mesh', (1.2, -RY - 0.06, 1.12), rot=(90, 0, 0), size=0.26, col=g)
    M.sign3d('sign_guard', 'the dig guard', (1.2, -RY - 0.75, 0.03), rot=(0, 0, 0), size=0.3, col=g)
    M.sign3d('sign_shelter', 'the shelter', ((RX0 + 1.2) / 2, -0.2, RH + 0.13), rot=(0, 0, 0), size=0.26, col=(1, 1, 1))
    M.sign3d('sign_rack', 'the hay rack', (0.35, -0.3, 0.95), rot=(80, 0, 0), size=0.2, col=g)
    M.sign3d('sign_pair', 'a bonded pair', (1.2, -RY - 0.65, 0.02), rot=(0, 0, 0), size=0.3, col=(0.98, 0.55, 0.75))
    M.sign3d('sign_hide', 'the hideout', (HX, HY - 0.16, 0.91), rot=(22, 0, 0), size=0.15, col=(1, 1, 1))   # painted on the roof slope
    M.sign3d('sign_dig', 'the dig box', (2.05, -RY - 0.3, 0.02), rot=(0, 0, 0), size=0.22, col=g)
    M.sign3d('sign_sail', 'the shade sail', (1.9, -0.3, RH + 0.42), rot=(0, 0, 0), size=0.26, col=(1, 1, 1))
    M.sign3d('sign_bed', 'the bedroom', (-1.2, -0.42, 1.0), rot=(90, 0, 0), size=0.22, col=g)


def build():
    sc = T.setup_render()
    T.sky((0.60, 0.82, 0.98))
    garden(); hutch(); run()
    bun = rabbit('bun', C('bunw', (0.98, 0.96, 0.92)), C('bunp', (0.72, 0.48, 0.30)))
    pip = rabbit('pip', C('pipg', (0.66, 0.66, 0.70)), C('pipd', (0.50, 0.50, 0.55)))
    fox()
    M.dust_ring('dust_bun', (0, 0, 0), r=0.3); M.dust_ring('dust_pip', (0, 0, 0), r=0.3)
    M.dust_ring('dust_bowl', (0.7, -0.45, PLZ), r=0.25); M.dust_ring('dust_pile', (PILE[0], PILE[1], PLZ), r=0.3)
    M.dust_ring('dust_box', (DBX, DBY, 0), r=0.55); M.dust_ring('dust_bottle', (BTX, BTY, 0), r=0.25)
    signs()
    return sc
