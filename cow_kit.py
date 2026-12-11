"""cow_kit.py - the dairy cow in the bru3D comic-ink look, built ONLY from the toolset:
toon.py (T.toon flat 2-tone colours, T.sphere / T.cyl, T.ink outlines) + motion.py (M.walk, M.graze, M.idle),
the same way the approved rabbit was built (rabbit_ref/scene.py: parts on pivots, patches as flat blobs).

    import cow_kit as CK
    daisy = CK.cow('daisy', 'holstein', loc=(0, 0, 0), face_deg=0)   # faces +X at 0 deg, hooves at z = 0
    M.walk(daisy, t, [(0, 0), (4, 1)], 1, 4)     # works: legs are T.O[f'{name}_leg{i}'], body/head/tail named like M.quadruped
    M.graze(daisy, t, 5, 8);  M.idle(daisy, t)
    CK.act(daisy, t, [('slip', 26.8, 28.0), ('lie', 40, 46), ('blink', 3, 3.2)])   # the extra cow actions, every frame

Real size: Holstein ~1.45 m at the back, ~2.4 m nose to tail. No horns (dairy cows are dehorned).
Nothing touches bpy at import (sim_test.py)."""
import math
try:
    import bpy
    import toon as T
except ImportError:
    bpy = T = None

HEX = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
BREED = {  # main coat, patch / dark colour, muzzle, lower legs, size
    'holstein': dict(coat=(0.97, 0.96, 0.93), patch=(0.13, 0.12, 0.14), muzzle=(0.96, 0.66, 0.66), sock=(0.97, 0.96, 0.93), size=1.0),
    'jersey':   dict(coat=(0.80, 0.55, 0.30), patch=(0.55, 0.35, 0.20), muzzle=(0.18, 0.15, 0.15), sock=(0.45, 0.30, 0.18), size=0.88),
    'swiss':    dict(coat=(0.62, 0.57, 0.52), patch=(0.45, 0.41, 0.37), muzzle=(0.18, 0.15, 0.15), sock=(0.50, 0.46, 0.42), size=1.02),
}
PARTS = {}
# Holstein patches: (part, centre in that part's unit sphere, half-size, ) flat black blobs on the coat, like the rabbit patch
HOL_PATCH = {
    'barrel': [((0.35, 0.80, 0.35), (0.42, 0.30, 0.40)), ((-0.45, 0.75, 0.10), (0.35, 0.35, 0.45)),
               ((0.10, -0.80, 0.45), (0.45, 0.32, 0.35)), ((-0.30, -0.85, -0.15), (0.30, 0.25, 0.32)),
               ((0.0, 0.0, 0.95), (0.30, 0.45, 0.12))],
    'hips': [((-0.3, 0.6, 0.6), (0.45, 0.4, 0.4))],
    'neckm': [((0.0, -0.75, 0.4), (0.55, 0.35, 0.5))],
    'skull': [((-0.2, 0.75, 0.45), (0.45, 0.35, 0.45)), ((-0.2, -0.75, 0.45), (0.45, 0.35, 0.45))],   # black round the eyes/ears
}


def _th(half, k=0.014):
    """ink thickness in local units so every part gets the same ~1.4 cm outline after its scale"""
    return k / (sum(half) / 3.0)


def blob(name, loc, half, m, parent, ink=True, rot=(0, 0, 0)):
    o = T.sphere(name, 1.0, loc, m, parent=parent, scale=half)
    o.rotation_euler = rot
    if ink: T.ink(o, _th(half))
    return o


def piv(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; T.O[name] = e
    if parent: e.parent = parent
    return e


def cow(name, breed='holstein', loc=(0, 0, 0), face_deg=0.0, size=None, tag=True, seed=0.0):
    B = BREED[breed]; s = size or B['size']
    C = lambda k, c, sh=0.72: T.toon(f'cow_{breed}_{k}', c, shade=sh)
    coat, dark, muz, sock = C('coat', B['coat']), C('patch', B['patch']), C('muzzle', B['muzzle']), C('sock', B['sock'])
    hoof = T.toon('cow_hoof', (0.24, 0.21, 0.19)); udder = T.toon('cow_udder', (0.96, 0.70, 0.70))
    eyew = T.toon('cow_eyew', (0.98, 0.97, 0.95), shade=0.9); pupil = T.toon('cow_pupil', (0.05, 0.04, 0.05))
    tagm = T.toon('cow_tag', HEX('#F5C518')); inner = T.toon('cow_ear_in', (0.96, 0.70, 0.70))
    face = coat if breed == 'holstein' else dark
    root = piv(name, loc); root.rotation_euler = (0, 0, math.radians(face_deg)); root.scale = (s, s, s)
    root['seed'] = seed; root['stride'] = 0.95; root['breed'] = breed
    P = {'root': root}
    body = P['body'] = piv(f'{name}_body', (0, 0, 0), root)
    br = P['breath'] = piv(f'{name}_breath', (0, 0, 1.05), body)
    parts = {
        'barrel': blob(f'{name}_barrel', (0, 0, 0), (0.92, 0.40, 0.38), coat, br),
        'hips': blob(f'{name}_hips', (-0.62, 0, 0.14), (0.40, 0.41, 0.28), coat, br),
    }
    blob(f'{name}_belly', (0.02, 0, -0.14), (0.72, 0.43, 0.33), coat, br, ink=False)
    blob(f'{name}_withers', (0.56, 0, 0.12), (0.40, 0.38, 0.30), coat, br, ink=False)
    blob(f'{name}_udder', (-0.42, 0, -0.42), (0.25, 0.21, 0.16), udder, br)
    for i, (dx, dy) in enumerate([(-0.33, 0.08), (-0.33, -0.08), (-0.51, 0.08), (-0.51, -0.08)]):
        T.ink(T.cyl(f'{name}_teat{i}', 0.022, 0.09, (dx, dy, -0.58), udder, parent=br, seg=10, r2=0.017), 0.006)
    # neck + head (T.O[name_head] is what M.graze / M.idle turn)
    nk = P['neck'] = piv(f'{name}_neck', (0.78, 0, 0.14), br)
    parts['neckm'] = blob(f'{name}_neckm', (0.2, 0, 0.02), (0.34, 0.26, 0.27), coat, nk, rot=(0, math.radians(-25), 0))
    hd = P['head'] = piv(f'{name}_head', (0.44, 0, 0.16), nk)
    parts['skull'] = blob(f'{name}_skull', (0.10, 0, 0.04), (0.27, 0.23, 0.25), face, hd)
    jaw = P['jaw'] = piv(f'{name}_jaw', (0.3, 0, -0.1), hd)
    blob(f'{name}_muzzle', (0.08, 0, 0.0), (0.16, 0.19, 0.14), muz, jaw)
    for sd in (1, -1):
        blob(f'{name}_nostril{sd}', (0.215, sd * 0.07, 0.04), (0.02, 0.03, 0.025), pupil, jaw, ink=False)
    if breed != 'holstein':   # pale ring round a Jersey / Brown Swiss muzzle
        blob(f'{name}_ring', (0.26, 0, -0.1), (0.05, 0.2, 0.16), T.toon('cow_ring', (0.93, 0.90, 0.84)), hd, ink=False)
    for sd, side in ((1, 'L'), (-1, 'R')):
        ey = P[f'eye{side}'] = piv(f'{name}_eye{side}', (0.24, sd * 0.155, 0.11), hd)
        blob(f'{name}_eyew{side}', (0, 0, 0), (0.075, 0.06, 0.085), eyew, ey)
        blob(f'{name}_pupil{side}', (0.035, sd * 0.03, 0.004), (0.045, 0.036, 0.055), pupil, ey, ink=False)
        blob(f'{name}_shine{side}', (0.07, sd * 0.04, 0.03), (0.014, 0.014, 0.014), eyew, ey, ink=False)
        lid = P[f'lid{side}'] = blob(f'{name}_lid{side}', (0.004, 0, 0), (0.08, 0.066, 0.09), face, ey, ink=False)
        lid.hide_render = True
        ea = P[f'ear{side}'] = piv(f'{name}_ear{side}', (0.02, sd * 0.2, 0.17), hd)
        blob(f'{name}_earo{side}', (0, sd * 0.15, 0), (0.08, 0.16, 0.045), dark if breed == 'holstein' else face, ea)
        blob(f'{name}_eari{side}', (0.015, sd * 0.15, 0.012), (0.055, 0.12, 0.03), inner, ea, ink=False)
        if tag:
            T.ink(T.cyl(f'{name}_tag{side}', 0.035, 0.012, (0.0, sd * 0.2, -0.07), tagm, parent=ea, seg=16,
                        rot=(math.radians(90), 0, 0)), 0.006)
    # legs: T.O[f'{name}_leg{i}'] hip pivots, same order and naming as M.quadruped, so M.walk / M.legs drive them
    for i, (x, y, front) in enumerate([(0.58, -0.22, True), (0.58, 0.22, True), (-0.66, -0.22, False), (-0.66, 0.22, False)]):
        hp = P[f'hip{i}'] = piv(f'{name}_leg{i}', (x, y, 0.88), root)
        up = (0.15, 0.13, 0.27) if front else (0.21, 0.15, 0.31)
        blob(f'{name}_upper{i}', (0 if front else -0.03, 0, -0.18), up, coat, hp)
        kn = P[f'knee{i}'] = piv(f'{name}_knee{i}', (0, 0, -0.44), hp)
        blob(f'{name}_shin{i}', (0, 0, -0.19), (0.08, 0.08, 0.24), sock, kn)
        T.ink(T.cyl(f'{name}_hoof{i}', 0.085, 0.08, (0.01, 0, -0.395), hoof, parent=kn, seg=16, r2=0.075), 0.01)
    # tail (T.O[name_tail] is what M.idle swishes)
    t1 = P['tail1'] = piv(f'{name}_tail', (-0.95, 0, 0.3), br)
    blob(f'{name}_tailA', (0, 0, -0.27), (0.035, 0.035, 0.3), coat, t1)
    t2 = P['tail2'] = piv(f'{name}_tail2', (0, 0, -0.55), t1)
    blob(f'{name}_tailB', (0, 0, -0.17), (0.028, 0.028, 0.2), coat, t2)
    blob(f'{name}_tuft', (0, 0, -0.4), (0.06, 0.06, 0.12), dark if breed == 'holstein' else T.toon('cow_tuft', (0.2, 0.16, 0.14)), t2)
    # Holstein markings: flat black blobs sitting just proud of the coat (inside the outline)
    if breed == 'holstein':
        for pn, lst in HOL_PATCH.items():
            host = parts[pn]
            for j, (c, h) in enumerate(lst):
                pb = T.sphere(f'{name}_patch_{pn}{j}', 1.0, (c[0], c[1] * 1.02, c[2] * 1.02), dark, parent=host,
                              scale=(h[0], max(0.05, h[1] * (0.25 if abs(c[1]) > 0.5 else 1)), max(0.05, h[2] * (0.25 if abs(c[2]) > 0.8 else 1))))
    PARTS[name] = P
    return root


# ------------------------------------------------------------------ extra cow actions (on top of M.walk / M.graze / M.idle)
def _s(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def _win(t, t0, t1, a=0.25, b=0.3):
    return 0.0 if t < t0 or t > t1 else min(_s((t - t0) / a), _s((t1 - t) / b))


def act(root, t, acts=(), walking=False):
    """Call AFTER M.walk / M.graze / M.idle each frame (walking=True while M.walk moves it). acts: [(kind, t0, t1)]:
    eat (neck down to the ground / feed bunk; pair with M.graze for the chewing nod), slip (hind legs shoot apart, rump drops, head jerks up), lie (fold legs, body down, hold, get up),
    chew (side-to-side jaw), alert (head up, ears forward), happy (ears forward, slow blink, chew),
    shake (head shake), blink. Breathing, ear flicks and blinks every ~4 s run always."""
    P = PARTS[root.name]; sd = root['seed']
    W = {}
    for a in acts:
        k = _win(t, a[1], a[2], *((0.08, 0.3) if a[0] in ('slip', 'blink') else (0.25, 0.35)))
        if k > W.get(a[0], (0, 0))[0]: W[a[0]] = (k, (t - a[1]) / max(1e-3, a[2] - a[1]))
    g = lambda n: W.get(n, (0.0, 0.0))
    P['breath'].scale = (1, 1 + 0.012 * math.sin(t * 2.4 + sd), 1 + 0.015 * math.sin(t * 2.4 + sd))
    # everything below is SET (never added to): render workers jump between frames in any order
    lie = g('lie')[0]; k, u = g('slip'); sp = math.sin(min(1.0, u * 3) * math.pi / 2) * k
    if not walking:
        P['body'].location = (0, 0, -0.62 * lie - 0.16 * sp)
        P['body'].rotation_euler = (0, math.radians(-9 * sp), 0)
        for i in range(4):
            fr = i < 2
            P[f'hip{i}'].location.z = 0.88 - 0.62 * lie - (0.16 * sp if i >= 2 else 0)
            rx = math.radians(38 * sp) * (1 if i == 2 else -1) if i >= 2 else 0.0
            P[f'hip{i}'].rotation_euler = (rx, math.radians((-70 if fr else 60) * lie - (10 * sp if i >= 2 else 0)), 0)
            P[f'knee{i}'].rotation_euler = (0, math.radians((150 if fr else -120) * lie), 0)
    up = max(g('alert')[0], k)
    P['neck'].rotation_euler = (0, math.radians(58 * g('eat')[0] - 16 * up), 0)
    sh = g('shake')
    P['head'].rotation_euler.z = math.radians(10) * math.sin(t * 0.8 + sd * 2) + \
        math.radians(26 * sh[0]) * math.sin(sh[1] * 6 * math.pi)
    ch = max(g('chew')[0], 0.6 * g('happy')[0])
    P['jaw'].rotation_euler = (math.radians(6 * ch * math.sin(t * 9.5)), math.radians(5 * ch * max(0, math.sin(t * 9.5))), 0)
    fwd = max(up, g('happy')[0])
    for side, sg, ph in (('L', 1, 0.0), ('R', -1, 1.7)):
        fl = max(0.0, math.sin((t + sd + ph) * 1.3)) ** 24
        P[f'ear{side}'].rotation_euler = (sg * math.radians(-10 + 25 * fl), math.radians(-20 * fwd), sg * math.radians(-15 * fwd + 10 * fl))
    bl = max(1.0 if (t + sd * 1.7) % 4.2 < 0.12 else 0.0, g('blink')[0], 0.75 * g('happy')[0] * (0.5 + 0.5 * math.sin(t * 2)))
    for side in ('L', 'R'):
        lid = P[f'lid{side}']; lid.hide_render = bl < 0.05
        lid.scale = (0.08, 0.066, 0.09 * max(0.05, bl)); lid.location = (0.004, 0, 0.09 * (1 - max(0.05, bl)))
    P['tail2'].rotation_euler = (math.radians(20 * math.sin(t * 2.2 + sd - 0.9)), 0, 0)
