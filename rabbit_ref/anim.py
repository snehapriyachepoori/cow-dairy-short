"""Rabbit Short animation. ONE continuous camera (no cuts). Every state is a pure function of time.
State functions use st = M.rewind_time(t, REWINDS) (freeze + play backwards); the camera keeps real t.
All times come from timing.py (words.json), so every action lands on the word that names it."""
import json, math, os
import toon as T
import motion as M
from timing import E, END, REWINDS, R1_END, R2_END
from scene import PLZ, PLW, PLX, HX, HY, DBX, DBY, DBW, DBD, BTX, BTY, PILE   # set layout (one source of truth)

FPS = 30
SHOTS = [('A', 0.0, END)]
json.dump(SHOTS, open(os.path.join(os.getcwd(), 'shots.json'), 'w'))
RX0, RX1, RY, RH = -0.3, 2.7, 1.0, 1.0
rad = math.radians
HOME = {}


def home(o):
    if o.name not in HOME: HOME[o.name] = (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale))
    return HOME[o.name]


def plan(f):
    return f / FPS, [('A', 1.0)]


def sm(x): return M.smooth(x)


def bell(u): return math.sin(math.pi * max(0.0, min(1.0, u)))


# ------------------------------------------------------------------ actor paths
def track(keys, t):
    """keys: [(time, (x, y, z), mode[, heading_deg])], mode = style of the move INTO that key
    ('hop', 'run', 'walk', 'sniff', 'slide' = moved without turning). Returns pos, heading, moving, mode, dist."""
    t = max(keys[0][0], min(keys[-1][0], t))
    i = max(j for j in range(len(keys) - 1) if keys[j][0] <= t) if t < keys[-1][0] else len(keys) - 2
    a, b = keys[i], keys[i + 1]
    pa, pb = a[1], b[1]
    d = [pb[k] - pa[k] for k in range(3)]; L = math.hypot(d[0], d[1])
    u = 1.0 if b[0] == a[0] else max(0.0, min(1.0, (t - a[0]) / (b[0] - a[0])))
    pos = tuple(pa[k] + d[k] * u for k in range(3))
    moving = L > 1e-4 and 0 < u < 1
    if moving and not (b[2] == 'slide' and len(b) > 3):
        return pos, math.atan2(d[1], d[0]), moving, b[2], L * u
    for j in range(i + 1 if u >= 1 or b[2] == 'slide' else i, -1, -1):
        if len(keys[j]) > 3: return pos, rad(keys[j][3]), moving, b[2], L * u
        if j > 0:
            q0, q1 = keys[j - 1][1], keys[j][1]
            if math.hypot(q1[0] - q0[0], q1[1] - q0[1]) > 1e-4:
                return pos, math.atan2(q1[1] - q0[1], q1[0] - q0[0]), moving, b[2], L * u
    return pos, 0.0, moving, b[2], L * u


def act(acts, t):
    """acts: [(t0, t1, name)] -> {name: u 0..1} for the active ones"""
    return {n: (t - a) / max(1e-6, b - a) for a, b, n in acts if a <= t < b}


# ------------------------------------------------------------------ BUN (white rabbit) and PIP (grey rabbit)
HZ = 0.4                     # hutch floor height
EAT = (PILE[0], PILE[1] + 0.66)          # Bun eating at the hay pile (head at its edge)
CORNER = (2.30, 0.36)                    # Bun's corner of the run
PIP0 = (1.64, 0.55)                      # where Pip lands, next to Bun's corner
BBOX, PBOX = (1.92, -0.42), (2.40, -0.42)  # Bun / Pip digging side by side in the dig box
def K(t, x, y, z=0.0, mode='hop', hd=None):
    return (t, (x, y, z), mode) if hd is None else (t, (x, y, z), mode, hd)


BUN = sorted([
    K(0, -1.0, -0.02, 0.0, hd=0), K(E['hutch_grow'], -1.0, -0.02, 0.0), K(E['hutch_grow'] + 0.35, -1.0, -0.02, HZ, 'slide', 0),
    K(E['home_sign'], -1.0, -0.02, HZ),
    K(E['watch'] - 0.05, -1.45, -0.02, HZ, hd=0),
    K(E['hop1'], -1.45, -0.02, HZ), K(E['hop1'] + 0.9, -0.72, -0.02, HZ),
    K(E['bonk'], -0.72, -0.02, HZ), K(E['bonk'] + 0.25, -0.92, -0.02, HZ, 'slide', 0),
    K(E['run_name'] + 0.25, -0.92, -0.02, HZ), K(E['run_name'] + 0.7, -0.45, -0.02, HZ),
    K(E['run_name'] + 1.1, 0.15, -0.02, 0.0),
    K(E['zoom'], 0.4, -0.55, 0.0, 'run'), K(E['zoom'] + 0.3, 2.3, -0.6, 0, 'run'), K(E['zoom'] + 0.55, 2.35, 0.55, 0, 'run'),
    K(E['zoom'] + 0.85, 0.45, 0.6, 0, 'run'), K(E['binky'] - 0.05, 1.2, -0.1, 0, 'run'),
    K(E['fox_in'], 1.2, 0.35), K(E['fox_in'] + 2.2, 1.3, 0.45, hd=-60),
    K(E['dig1'], 1.3, 0.45), K(E['dig1'] + 0.5, 0.9, 0.5, hd=-80),
    K(E['rain'] + 0.2, 0.9, 0.5), K(E['rain'] + 0.8, 1.8, 0.2, hd=-90),
    K(E['raise'] + 0.5, 1.8, 0.2), K(E['raise'] + 1.3, 0.45, 0.0, 0.22, hd=-90),
    K(E['morning'] + 0.2, 0.45, 0.0, 0.22), K(E['morning'] + 0.9, 0.9, -0.4, 0.0), K(E['gnaw'] - 0.3, 1.2, -0.62, 0.0, hd=-90),
    K(E['muesli'] + 0.1, 1.2, -0.62, 0), K(E['muesli'] + 0.35, 1.0, 0.1, 0), K(E['muesli'] + 0.6, 0.7, 0.07, 0, hd=-90), K(E['pause2'], 0.7, 0.07, 0, hd=-90),
    K(R2_END, 1.2, -0.62, 0, 'slide', -90),                     # after rewind 2: back at the post (pose at back_to)
    K(E['pile'] + 0.2, 1.2, -0.62, 0), K(E['pile'] + 0.5, 1.0, 0.0, 0), K(E['pile'] + 0.8, *EAT, 0, hd=-90),
    K(E['rack_name'] + 1.0, *EAT, 0, hd=-90),
    K(E['corner'], 0.9, 0.1, 0), K(E['corner'] + 0.8, *CORNER, 0, hd=-120),
    K(E['groom'] - 0.2, *CORNER, 0, hd=200),
    K(E['trapped'] + 0.5, *CORNER, 0), K(E['trapped'] + 0.9, 2.15, HY, 0), K(E['trapped'] + 1.7, 0.75, HY, 0),
    K(E['digup'] + 0.6, 0.75, HY, 0), K(E['digup'] + 0.9, 0.82, 0.32, 0, hd=-90),      # after Pip has passed
    K(E['love'] + 0.3, 0.82, 0.32, 0), K(E['love'] + 0.9, *BBOX, 0, hd=-90),
    K(E['everything'], *BBOX, 0), K(E['everything'] + 0.7, 0.65, 0.15, 0),
    K(E['degrees'], 0.65, 0.25, 0), K(E['degrees'] + 0.3, 0.6, HY, 0), K(E['degrees'] + 0.9, 2.3, HY, 0),
    K(E['degrees'] + 1.1, 2.35, 0.55, 0, hd=-100),
    K(E['bottle'] + 0.4, 2.35, 0.55, 0), K(E['bottle'] + 0.9, 2.35, 0.36, 0, hd=180),
    K(E['look'] + 0.4, 2.35, 0.36, 0), K(E['look'] + 0.7, 2.3, HY, 0, 'run'), K(E['running'], 0.7, HY, 0, 'run'),
    K(E['running'] + 0.5, *EAT, 0, 'run', -90), K(E['flopping'], *EAT, 0, hd=-90), K(E['flopping'] + 0.2, 0.6, 0.6, 0, hd=0),
    K(E['most'] + 0.5, 0.6, 0.6, 0), K(E['most'] + 0.9, 0.62, 0.08, 0), K(E['most'] + 1.5, 0.15, -0.04, 0),
    K(E['bedroom_h'] - 0.2, -0.45, -0.02, HZ),
    K(E['bedroom_h'] + 0.4, -1.45, -0.27, HZ + 0.06, hd=180),
    K(E['open'] - 0.3, -1.45, -0.27, HZ + 0.06), K(E['open'] + 0.3, -0.45, -0.02, HZ), K(E['open'] + 0.8, 0.2, -0.04, 0),
    K(E['open2'], 0.62, 0.08, 0), K(E['open2'] + 0.3, *EAT, 0, hd=-90), K(END, *EAT, 0, hd=-90),
], key=lambda k: k[0])

BUN_ACTS = [(E['bonk'], E['bonk'] + 0.5, 'bonk'), (E['jump'], E['jump'] + 0.55, 'jump'), (E['stand'], E['stand'] + 1.3, 'rear'),
            (E['binky'], E['binky'] + 0.7, 'binky'), (E['wet'], E['wet'] + 1.1, 'shake'),
            (E['gnaw'], E['muesli'], 'chew'), (E['muesli'] + 0.6, E['pause2'], 'eat'), (R2_END, E['pile'], 'chew'),
            (E['pile'] + 0.8, E['rack_name'] + 1.0, 'eat'), (E['corner'] + 0.8, E['second'], 'hunch'),
            (E['bored'] + 0.4, E['bored'] + 0.7, 'thump'), (E['groom'], E['pair_name'], 'groom'),
            (E['pair_name'] + 0.2, E['hawk'], 'flop'), (E['freeze'], E['house'], 'stiff'),
            (E['digup'] + 0.9, E['box'], 'dig'), (E['love'] + 0.9, E['everything'], 'dig'),
            (E['flat'], E['sail'] + 0.6, 'flat'), (E['bottle'] + 0.9, E['look'], 'flop'),
            (E['eating'] + 0.1, E['flopping'], 'eat'), (E['flopping'] + 0.2, E['most'] + 0.5, 'flop'),
            (E['bedroom_h'] + 0.4, E['open'] - 0.3, 'sleep')]

PIP = sorted([
    K(0, *PIP0, 0, hd=20), K(E['second'] + 0.4, *PIP0, 0, hd=20),
    K(E['house'] - 0.7, *PIP0, 0), K(E['house'] - 0.2, 0.35, 0.05, 0, hd=180),      # out of the way before the hideout pops
    K(E['digup'], 0.35, 0.05, 0), K(E['digup'] + 0.3, 0.9, 0.08, 0), K(E['digup'] + 0.6, 1.42, -0.25, 0, hd=-90),
    K(E['love'] + 0.2, 1.42, -0.25, 0), K(E['love'] + 0.8, *PBOX, 0, hd=-90),
    K(E['everything'] + 0.2, *PBOX, 0), K(E['everything'] + 0.9, 1.42, 0.02, 0, hd=12),
    K(E['look'] + 0.6, 1.42, 0.02, 0), K(E['running'] + 0.45, *PBOX, 0, 'run', -90),
    K(E['flopping'], *PBOX, 0), K(E['flopping'] + 0.2, 2.15, -0.2, 0, hd=0),
    K(E['open'] + 0.4, 2.15, -0.2, 0), K(E['open'] + 1.1, 1.42, -0.2, 0), K(E['tip'] + 0.3, 1.42, -0.2, 0),
    K(E['tip'] + 1.2, 2.15, -0.6, 0), K(E['grow'] + 0.6, 2.15, -0.6, 0), K(E['grow'] + 1.4, 2.3, -0.5, 0), K(END, 2.3, -0.5, 0, hd=-80),
], key=lambda k: k[0])

PIP_ACTS = [(E['groom'], E['pair_name'], 'groom'), (E['pair_name'] + 0.2, E['hawk'], 'flop'), (E['freeze'], E['house'], 'stiff'),
            (E['digup'] + 0.8, E['box'], 'dig'), (E['love'] + 0.8, E['everything'], 'dig'),
            (E['flat'], E['sail'] + 0.6, 'flat'), (E['check'] + 0.8, E['check'] + 2.4, 'lift'),
            (E['digging2'] + 0.1, E['eating'], 'dig'), (E['flopping'] + 0.2, E['most'] + 0.8, 'flop')]


# ------------------------------------------------------------------ placement solver
# Every frame: feet stand ON the real surface under the animal (lawn, run floor, hutch floor, ramp, bed, deck,
# dig-box rim and soil), the body stays inside its container (hutch, run, hideout tunnel) and outside every solid
# prop, and the two rabbits never overlap. The keys are laid out so this only ever nudges by a few cm
# (DEBUG_SOLVE lists bigger moves so the keys can be fixed instead).
import numpy as np
CIRC = ((0.24, 0.11), (0.0, 0.17), (-0.15, 0.18))        # standing rabbit along its heading: head, torso, haunch
HUT = (-2.075, -0.335, -0.32, 0.285)                    # hutch interior x0, x1, y0, y1 (inside the walls)
DOOR = 0.205                                            # half width of the hutch -> run doorway (y)
TUN = (HX - 0.47, HX + 0.47, HY - 0.33, HY + 0.33)       # hideout incl. roof overhang
TUN_IN = 0.225                                          # tunnel inner half width (y)
MOVES = []                                              # (t, name, dist) of big solver moves, for DEBUG_SOLVE


def std_boxes(hd):
    c, s_ = math.cos(hd), math.sin(hd)
    return [(c * d - r, c * d + r, s_ * d - r, s_ * d + r) for d, r in CIRC]


def _k(st, t0, dur=0.35):
    return 0.0 if st < t0 else M.back_out(min(1.0, (st - t0) / dur), 1.3)


def ground(x, y, st):
    g = 0.0
    if st >= E['run_build'] and RX0 < x < RX1 and abs(y) < RY: g = 0.011
    if st >= E['hutch_grow'] + 0.35 and -2.1 < x < -0.3 and abs(y) < 0.36: g = HZ
    if st >= E['run_build'] and -0.27 <= x <= 0.17 and abs(y) < 0.16:                       # ramp hutch -> run
        g = max(g, 0.37 - (x + 0.27) / 0.44 * 0.34)
    if st >= E['hutch_grow'] + 0.35:                                                         # straw bed
        q = ((x + 1.65) / 0.31) ** 2 + ((y - 0.05) / 0.235) ** 2
        if q < 1: g = max(g, HZ + 0.1 * math.sqrt(1 - q) + 0.004)
    pk = _k(st, E['raise'])
    if pk > 0 and RX0 + 0.01 < x < RX0 + 0.03 + PLW and abs(y) < 0.96: g = max(g, (PLZ + 0.007) * pk)  # raised deck (top of the boards)
    if st >= E['box'] + M.DROP_DUR and abs(x - DBX) < DBW / 2 + 0.01 and abs(y - DBY) < DBD / 2 + 0.01:
        rim = abs(x - DBX) > DBW / 2 - 0.04 or abs(y - DBY) > DBD / 2 - 0.04
        g = max(g, 0.225 if rim else max(0.03, 0.02 + 0.185 * _k(st, E['soil'], 0.4)))      # dig box: a step
    if E['muesli'] + M.DROP_DUR <= st < R2_END and math.hypot(x - 0.7, y + 0.45) < 0.17: g = max(g, PLZ + 0.09)
    return g


def ground_box(bx, st):
    x0, x1, y0, y1 = bx
    return max(ground(x, y, st) for x in (x0, (x0 + x1) / 2, x1) for y in (y0, (y0 + y1) / 2, y1))


def _clamp(x, y, B, x0, x1, y0, y1, ax='xy'):
    dx = max([x0 - b[0] for b in B] + [0.0]) + min([x1 - b[1] for b in B] + [0.0])
    dy = max([y0 - b[2] for b in B] + [0.0]) + min([y1 - b[3] for b in B] + [0.0])
    return x + (dx if 'x' in ax else 0.0), y + (dy if 'y' in ax else 0.0)


def _push_rect(x, y, B, x0, x1, y0, y1):
    best = None
    for b in B:
        if b[1] <= x0 or b[0] >= x1 or b[3] <= y0 or b[2] >= y1: continue
        opts = [(x0 - b[1], 0.0), (x1 - b[0], 0.0), (0.0, y0 - b[3]), (0.0, y1 - b[2])]
        d = min(opts, key=lambda v: abs(v[0]) + abs(v[1]))
        if best is None or abs(d[0]) + abs(d[1]) > abs(best[0]) + abs(best[1]): best = d
    return (x + best[0], y + best[1], True) if best else (x, y, False)


def _push_disc(x, y, B, ox, oy, orr):
    best = None
    for b in B:
        px, py = min(max(ox, b[0]), b[1]), min(max(oy, b[2]), b[3])          # nearest point of the box to the disc
        d = math.hypot(px - ox, py - oy); m = orr - d
        if m > 0:
            cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
            ux, uy = ((px - ox) / d, (py - oy) / d) if d > 1e-6 else ((cx - ox), (cy - oy))
            L = math.hypot(ux, uy) or 1.0
            if best is None or m > best[0]: best = (m, ux / L, uy / L)
    return (x + best[1] * best[0], y + best[2] * best[0], True) if best else (x, y, False)


def where(x, y, st):
    if st >= E['hutch_grow'] + 0.35 and x < -0.30: return 'hutch'
    if st >= E['run_build'] and RX0 - 0.05 <= x <= RX1 and abs(y) <= RY: return 'run'
    return 'lawn'


def solve(x, y, hd, st, rel=None):
    """rel = part boxes relative to the root (x0, x1, y0, y1); default = standing rabbit"""
    rel = rel or std_boxes(hd)
    for _ in range(8):
        B = [(x + a, x + b, y + c, y + d) for a, b, c, d in rel]
        reg = where(x, y, st); moved = False
        door = st >= E['run_build'] and any(b[0] < -0.30 < b[1] for b in B) and abs(y) < DOOR + 0.1
        if door:   x, y = _clamp(x, y, B, -9, 9, -DOOR, DOOR, 'y')
        elif reg == 'hutch': x, y = _clamp(x, y, B, *HUT)
        elif reg == 'run':   x, y = _clamp(x, y, B, RX0 + 0.03, RX1 - 0.04, -RY + 0.07, RY - 0.07)
        B = [(x + a, x + b, y + c, y + d) for a, b, c, d in rel]
        if st >= E['house']:
            if abs(y - HY) < 0.1 and TUN[0] - 0.4 < x < TUN[1] + 0.4:            # running through the tunnel
                x, y = _clamp(x, y, B, -9, 9, HY - TUN_IN, HY + TUN_IN, 'y')
            else:
                x, y, m = _push_rect(x, y, B, *TUN); moved |= m
        for on, rect in ((st >= E['bottle'] + M.DROP_DUR, (BTX - 0.19, BTX + 0.19, BTY - 0.085, BTY + 0.085)),
                         (st >= max(E['rack'], R2_END), (RX0 - 0.1, RX0 + 0.35, 0.21, 0.84))):
            if on:
                B = [(x + a, x + b, y + c, y + d) for a, b, c, d in rel]; x, y, m = _push_rect(x, y, B, *rect); moved |= m
        for on, disc in ((E['muesli'] <= st < R2_END, (0.7, -0.45, 0.175)), (st >= E['pile'], (PILE[0], PILE[1], 0.31))):
            if on:
                B = [(x + a, x + b, y + c, y + d) for a, b, c, d in rel]; x, y, m = _push_disc(x, y, B, *disc); moved |= m
        if not moved: break
    return x, y


def separate(pa, pb):
    """push two (standing) rabbits apart so their footprints never overlap"""
    (xa, ya, ha), (xb, yb, hb) = pa, pb
    for _ in range(6):
        A = [(xa + a, xa + b, ya + c, ya + d) for a, b, c, d in std_boxes(ha)]
        Bq = [(xb + a, xb + b, yb + c, yb + d) for a, b, c, d in std_boxes(hb)]
        d = _overlap(A, Bq)
        if not d: break
        xa, ya, xb, yb = xa + d[0] / 2, ya + d[1] / 2, xb - d[0] / 2, yb - d[1] / 2
    return (xa, ya), (xb, yb)


def _overlap(A, Bq, gap=0.008):
    """smallest move of A (x, y) that separates box sets A and B, or None"""
    best = None
    for a in A:
        for b in Bq:
            if a[1] + gap <= b[0] or b[1] + gap <= a[0] or a[3] + gap <= b[2] or b[3] + gap <= a[2]: continue
            opts = [(b[0] - a[1] - gap, 0.0), (b[1] - a[0] + gap, 0.0), (0.0, b[2] - a[3] - gap), (0.0, b[3] - a[2] + gap)]
            d = min(opts, key=lambda v: abs(v[0]) + abs(v[1]))
            if best is None or abs(d[0]) + abs(d[1]) > abs(best[0]) + abs(best[1]): best = d
    return best


def placed(keys, t):
    pos, hd, moving, mode, dist = track(keys, t)
    x, y = solve(pos[0], pos[1], hd, t)
    return x, y, hd, moving, mode, dist


def feet_z(keys, t, xy=None, hd=None):
    """standing height: highest surface under the body, looked up a little ahead and behind in time so the rabbit
    hops up onto a step before reaching it (never cuts into an edge)"""
    g = 0.0
    for dt in (-0.12, -0.06, 0.0, 0.06, 0.12):
        if dt == 0.0 and xy is not None: x, y, h = xy[0], xy[1], hd
        else: x, y, h, *_ = placed(keys, t + dt)
        for bx in std_boxes(h): g = max(g, ground_box((x + bx[0], x + bx[1], y + bx[2], y + bx[3]), t + dt))
    return g


def ears_under(n, ceil):
    """fold the ears back until their tips are under the ceiling (hutch roof, doorway, tunnel)"""
    import bpy
    for _ in range(10):
        bpy.context.view_layer.update()
        top = max((T.O[f'{n}_earo{sd}'].matrix_world @ __import__('mathutils').Vector((0, 0, 0.5))).z for sd in (1, -1))
        if top < ceil - 0.015: return
        for e in (T.O[n + '_earL'], T.O[n + '_earR']):
            r = e.rotation_euler; e.rotation_euler = (r[0], max(rad(-100), r[1] - rad(12)), r[2])


# ------------------------------------------------------------------ settle the POSED body (lying, rearing, digging ...)
_LV, _PARTS = {}, {}


def _parts(n):
    if n not in _PARTS: _PARTS[n] = [o for o in T.O[n].children_recursive if o.type == 'MESH']
    return _PARTS[n]


def posed(n):
    """world vertices of every visible body part"""
    import bpy
    bpy.context.view_layer.update(); out = []
    for o in _parts(n):
        if o.hide_render: continue
        if o.name not in _LV:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a)
            _LV[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        out.append((o.name, (_LV[o.name] @ np.array(o.matrix_world).T)[:, :3]))
    return out


def rel_boxes(P, x, y):
    return [(float(w[:, 0].min()) - x, float(w[:, 0].max()) - x, float(w[:, 1].min()) - y, float(w[:, 1].max()) - y) for _, w in P]


def ceiling(x, y, z, st):
    c = 9.0
    if where(x, y, st) == 'hutch' and z > HZ - 0.05: c = min(c, 1.07)                               # hutch roof
    if st >= E['run_build'] and abs(x + 0.30) < 0.45 and abs(y) < 0.3: c = min(c, 0.95)            # doorway lintel
    if st >= E['roof2'] + 1.2 and x < 1.32 and abs(y) < 1.1: c = min(c, 1.03)                      # shelter roof
    if st >= E['house'] and abs(y - HY) < 0.3 and TUN[0] - 0.45 < x < TUN[1] + 0.45: c = min(c, 0.67)   # tunnel
    return c


def settle(n, t):
    """make the posed rabbit legal: every part on/above the surface under it, inside its container, out of
    every prop, and under the ceiling (ears fold first, then the hop is lowered)"""
    root = T.O[n]
    for _ in range(5):
        P = posed(n); x, y, z = root.location
        lift = max(ground_box((float(w[:, 0].min()), float(w[:, 0].max()), float(w[:, 1].min()), float(w[:, 1].max())), t)
                   - float(w[:, 2].min()) for nm, w in P if 'ear' not in nm)
        x2, y2 = solve(x, y, root.rotation_euler.z, t, rel_boxes(P, x, y))
        if lift <= 1e-4 and abs(x2 - x) + abs(y2 - y) < 1e-4: break
        root.location = (x2, y2, z + max(0.0, lift))
    x, y, z = root.location; c = ceiling(x, y, z, t)
    if c < 9:
        ears_under(n, c)
        P = posed(n); top = max(float(w[:, 2].max()) for nm, w in P if 'ear' not in nm)
        low = max(ground_box((float(w[:, 0].min()), float(w[:, 0].max()), float(w[:, 1].min()), float(w[:, 1].max())), t)
                  - float(w[:, 2].min()) for nm, w in P if 'ear' not in nm)          # <= 0: room left above the floor
        if top > c - 0.012: root.location.z -= min(top - (c - 0.012), -low)


def separate_posed(t):
    """Bun and Pip: push the posed bodies apart (box vs box), then settle each again"""
    A, B = T.O['bun'], T.O['pip']
    if A.hide_render or B.hide_render: return
    for _ in range(4):
        PA, PB = posed('bun'), posed('pip')
        ba = [(float(w[:, 0].min()), float(w[:, 0].max()), float(w[:, 1].min()), float(w[:, 1].max())) for nm, w in PA]
        bb = [(float(w[:, 0].min()), float(w[:, 0].max()), float(w[:, 1].min()), float(w[:, 1].max())) for nm, w in PB]
        za = (min(float(w[:, 2].min()) for _, w in PA), max(float(w[:, 2].max()) for _, w in PA))
        zb = (min(float(w[:, 2].min()) for _, w in PB), max(float(w[:, 2].max()) for _, w in PB))
        if za[1] < zb[0] or zb[1] < za[0]: return                                          # one is held up above
        d = _overlap(ba, bb)
        if not d: return
        A.location.x += d[0] / 2; A.location.y += d[1] / 2; B.location.x -= d[0] / 2; B.location.y -= d[1] / 2
        settle('bun', t); settle('pip', t)


def rabbit_apply(n, t, keys, acts, drop_t, drop_to, xy=None):
    root = T.O[n]
    if t < drop_t: M._vis(root, False); return
    M._vis(root, True)
    pos, hd, moving, mode, dist = track(keys, t)
    if xy is None: xy = solve(pos[0], pos[1], hd, t)
    x, y = xy; z = feet_z(keys, t, xy, hd)                   # stand ON whatever is under the body
    body, head = T.O[n + '_body'], T.O[n + '_head']
    eL, eR = T.O[n + '_earL'], T.O[n + '_earR']
    body.rotation_euler = (0, 0, 0); body.location = (0, 0, 0); body.scale = (1, 1, 1)
    head.rotation_euler = (0, 0, 0)
    ear_back, ear_side = 0.0, 0.0
    if moving and mode in ('hop', 'run'):
        Lh = 0.33 if mode == 'hop' else 0.55; Hh = 0.13 if mode == 'hop' else 0.09
        ph = (dist / Lh) % 1.0
        z += Hh * math.sin(math.pi * ph)
        body.rotation_euler = (0, rad(-14) * math.sin(2 * math.pi * ph), 0)
        ear_back = -25
    a = act(acts, t)
    yaw = hd
    if 'bonk' in a:
        u = a['bonk']; head.rotation_euler = (0, rad(-25) * bell(u * 2), 0); body.scale = (1 - 0.15 * bell(u * 2), 1, 1)
    if 'jump' in a:
        u = a['jump']; z += 0.16 * bell(u); ear_back = -60 * bell(u)
    if 'rear' in a:
        u = a['rear']; k = sm(u / 0.25) * sm((1 - u) / 0.25)
        body.rotation_euler = (0, rad(-50) * k, 0); body.location = (-0.05 * k, 0, 0.04 * k); ear_back = -70 * k
    if 'binky' in a:
        u = a['binky']; z += 0.38 * bell(u); yaw += 2 * math.pi * sm(u); body.rotation_euler = (rad(25) * bell(u), 0, 0)
    if 'shake' in a:
        u = a['shake']; body.rotation_euler = (rad(16) * math.sin(t * 45) * bell(u), 0, 0)
    for k_ in ('chew', 'eat', 'groom'):
        if k_ in a:
            head.rotation_euler = (0, rad(22 + 7 * math.sin(t * 15)), 0)
    if 'hunch' in a:
        body.scale = (1, 1, 0.88); ear_back = -75; head.rotation_euler = (0, rad(15), 0)
    if 'thump' in a:
        z += 0.06 * bell(a['thump'])
    if 'flop' in a or 'sleep' in a:
        u = a.get('flop', a.get('sleep')); k = sm(u * 4) if u < 0.5 else 1.0
        body.rotation_euler = (rad(80) * k, 0, 0); body.location = (0, 0, -0.05 * k); ear_back = -50 * k
        if 'sleep' in a: body.scale = (1, 1 + 0.03 * math.sin(t * 3), 1)
    if 'stiff' in a:
        ear_back = -80; body.scale = (1, 1, 0.92)
    if n == 'pip' and E['check'] <= t < E['check'] + 3.2: ear_back = -85      # held: ears flat
    if 'flat' in a:
        body.scale = (1.05, 1 + 0.06 * math.sin(t * 22), 0.72); ear_back = -70
    if 'dig' in a:
        body.rotation_euler = (0, rad(18), 0); head.rotation_euler = (0, rad(35), 0)
        body.location = (0.015 * math.sin(t * 30), 0, 0)
    if 'lift' in a:
        u = a['lift']; z += 0.32 * (sm(u / 0.4) if u < 0.6 else sm((1 - u) / 0.4)); ear_back = -85
    # alive: nose twitch + ear flicks, always (except when frozen with fear)
    if 'stiff' not in a:
        nz = T.O[n + '_nose']; ns = home(nz)[2]
        nz.scale = (ns[0], ns[1] * (1 + 0.25 * max(0.0, math.sin(t * 19))), ns[2])
        ear_side = 6 * math.sin(t * 1.7 + len(n)) + 10 * max(0.0, math.sin(t * 0.9 + len(n))) ** 8
        head.rotation_euler = (head.rotation_euler[0], head.rotation_euler[1], head.rotation_euler[2] + rad(8) * math.sin(t * 0.8 + len(n)))
    eL.rotation_euler = (rad(-12 - ear_side), rad(-10 + ear_back), 0)
    eR.rotation_euler = (rad(12 + ear_side * 0.6), rad(-10 + ear_back), 0)
    # drop from the sky
    if t < drop_t + M.DROP_DUR:
        z += 6.0 * (1 - M.ease_in((t - drop_t) / M.DROP_DUR))
    sxy, sz = M.squash(t, drop_t + M.DROP_DUR)
    root.scale = (sxy, sxy, sz)
    root.location = (x, y, z); root.rotation_euler = (0, 0, yaw)
    settle(n, t)


# ------------------------------------------------------------------ FOX
def _fox_keys():
    k = [K(E['fox_in'], 8.2, -3.0, 0, 'sniff'), K(E['fox_in'] + 1.5, 3.6, -1.75, 0, 'sniff'),
         K(E['bite'] - 0.4, 1.95, -1.84, 0, 'sniff', 90), K(E['bite'] + 0.15, 1.95, -1.79, 0, 'walk', 90)]
    p, *_ = track(k, REWINDS[0][2])                                  # pose at rewind-1 back_to
    k += [K(R1_END, p[0], p[1], 0, 'sniff'), K(E['bounce'] - 0.15, 1.95, -1.79, 0, 'walk', 90),
          K(E['bounce'] + 0.3, 1.95, -2.0, 0, 'slide', 90), K(E['dig1'] - 0.3, 1.9, -1.88, 0, 'walk', 90),
          K(E['skirt'] - 0.2, 1.9, -1.88, 0, 'walk', 90), K(E['skirt'] + 0.4, 1.9, -2.4, 0, 'slide', 90),
          K(E['fox_digs'] - 0.3, 1.9, -2.4, 0, 'walk', 90), K(E['fox_digs'], 1.9, -2.02, 0, 'walk', 90),
          K(E['hits'] + 0.1, 1.9, -2.02, 0), K(E['hits'] + 0.35, 1.9, -2.15, 0, 'slide', 90),
          K(E['quits'] + 0.6, 1.9, -2.15, 0, 'walk', 90), K(E['quits'] + 1.0, 2.5, -2.6, 0), K(E['quits'] + 2.4, 8.4, -3.0, 0)]
    return sorted(k, key=lambda q: q[0])


FOX = _fox_keys()
FOX_ACTS = [(E['bite'], E['bite'] + 0.7, 'bite'), (E['bounce'] - 0.15, E['bounce'] + 0.4, 'bite'),
            (E['bounce'] + 0.05, E['bounce'] + 0.5, 'recoil'), (E['dig1'], E['skirt'] - 0.2, 'dig'),
            (E['fox_digs'], E['hits'] + 0.1, 'dig'), (E['quits'], E['quits'] + 0.6, 'sit'),
            (E['quits'], E['quits'] + 3.0, 'taildown')]


def fox_apply(t):
    root = T.O['fox']
    on = E['fox_in'] <= t < E['quits'] + 2.5
    M._vis(root, on)
    for i in range(8): T.O[f'dirt{i}'].hide_render = True
    if not on: return
    pos, hd, moving, mode, dist = track(FOX, t)
    a = act(FOX_ACTS, t)
    root.location = pos; root.rotation_euler = (0, 0, hd)
    M.legs('fox', dist * 1.8 if moving else 0.0, 30 if moving else 0)
    head, tail = T.O['fox_head'], T.O['fox_tail']
    head.rotation_euler = (0, rad(28) if mode == 'sniff' and moving else 0, rad(6) * math.sin(t * 2))
    tail.rotation_euler = (rad(18) * math.sin(t * 4), rad(-10), 0)
    if 'bite' in a:
        u = a['bite']; head.rotation_euler = (0, rad(20) * bell(u), 0)
    if 'recoil' in a:
        head.rotation_euler = (0, rad(-30) * bell(a['recoil']), rad(25) * math.sin(t * 30) * bell(a['recoil']))
    if 'dig' in a:
        for i in (0, 1): T.O[f'fox_leg{i}'].rotation_euler = (0, rad(55) * math.sin(t * 26 + i * math.pi), 0)
        head.rotation_euler = (0, rad(35), 0); root.rotation_euler = (0, rad(10), hd); root.location = (pos[0], pos[1], 0.06)
        hx, hy = pos[0] + math.cos(hd) * 0.35, pos[1] + math.sin(hd) * 0.35
        for i in range(8):
            u = (t * 2.2 + i / 8) % 1.0; o = T.O[f'dirt{i}']; o.hide_render = False
            o.location = (hx + 0.12 * math.sin(i * 2.1), hy - math.sin(hd) * (0.15 + 0.7 * u), 0.05 + 0.45 * bell(u))
    if 'sit' in a:
        root.rotation_euler = (0, rad(-25) * bell(a['sit'] * 0.5), hd); root.location = (pos[0], pos[1], 0.10 * bell(a['sit'] * 0.5))
    if 'taildown' in a:
        tail.rotation_euler = (0, rad(35), 0)
    low = min(float(w[:, 2].min()) for _, w in posed('fox'))            # paws ON the lawn, whatever the pose
    if low < 0.0: root.location.z -= low


# ------------------------------------------------------------------ camera (ONE continuous camera, real time)
C = lambda t, loc, tgt, lens=28: (t, loc, tgt, lens)
CAM = [
    C(0.0, (0.8, -4.9, 2.2), (-1.0, 0, 0.6)), C(E['home_sign'], (0.1, -3.8, 1.6), (-1.0, 0, 0.62), 30),
    C(E['watch'], (-0.4, -2.4, 1.0), (-0.9, 0, 0.62), 30), C(E['jump'] - 0.8, (-0.75, -2.1, 0.95), (-0.85, 0, 0.62), 30),
    C(E['stand'] + 0.8, (-0.95, -2.7, 1.25), (-0.7, 0, 0.6), 30),
    C(E['run_ghost'] + 0.3, (0.6, -5.2, 2.3), (0.4, 0, 0.45), 27), C(E['run_name'], (1.6, -5.5, 2.6), (0.5, 0, 0.45), 27),
    C(E['zoom'] + 0.2, (2.8, -4.6, 2.8), (1.2, 0, 0.3)), C(E['night'], (2.5, -4.4, 2.2), (1.6, -0.6, 0.5)),
    C(E['fox_in'] + 1.0, (3.6, -3.3, 0.9), (2.2, -1.4, 0.4)), C(E['chicken'], (2.6, -2.6, 0.8), (1.8, -1.0, 0.45), 30),
    C(E['bite'], (3.1, -1.95, 0.75), (1.85, -1.15, 0.4), 30), C(E['pause1'], (3.2, -2.15, 0.9), (1.85, -1.1, 0.4), 30),   # fox side-on
    C(R1_END + 0.3, (1.9, -3.4, 1.3), (1.5, -0.6, 0.5), 29),
    C(E['bounce'], (2.6, -3.6, 1.2), (1.9, -1.3, 0.3)), C(E['dig1'], (3.1, -3.2, 0.7), (1.9, -1.3, 0.2)),
    C(E['skirt'], (2.8, -6.0, 4.2), (1.2, -0.3, 0.0), 27), C(E['outside'], (1.8, -5.6, 3.4), (1.2, -0.3, 0.0), 27),
    C(E['fox_digs'], (3.2, -3.6, 0.9), (1.9, -1.6, 0.2)), C(E['guard_name'], (2.4, -5.2, 2.4), (1.2, -0.4, 0.3), 27),
    C(E['rain'], (1.6, -5.6, 2.6), (1.2, 0, 0.4), 27), C(E['mud'], (2.4, -3.4, 1.4), (1.6, 0.1, 0.2)),
    C(E['wet'], (2.2, -2.0, 0.8), (1.8, 0.2, 0.25), 30), C(E['roof2'], (2.0, -5.4, 2.6), (0.8, 0, 0.6), 27),
    C(E['raise'], (-0.2, -3.6, 1.2), (0.45, 0, 0.3)), C(E['shelter_name'], (0.8, -4.8, 2.0), (0.6, 0, 0.5), 27),
    C(E['morning'], (2.6, -4.6, 2.0), (1.2, -0.4, 0.4)), C(E['gnaw'], (1.9, -2.2, 0.7), (1.2, -0.8, 0.35), 30),
    C(E['teeth'], (2.1, -2.5, 0.9), (1.2, -0.8, 0.35), 30), C(E['buy'], (1.5, -2.3, 1.1), (0.8, -0.45, 0.15), 30),
    C(E['pause2'], (1.3, -2.5, 1.15), (0.85, -0.45, 0.2), 30), C(R2_END, (0.9, -2.6, 1.3), (0.2, 0, 0.45), 30),
    C(E['big'], (1.5, -2.6, 1.2), (0.6, -0.3, 0.2), 30), C(E['rack_name'], (1.8, -4.4, 2.0), (0.9, 0, 0.3)),
    C(E['corner'] + 0.5, (3.2, -1.6, 1.1), (2.2, 0.3, 0.25), 30), C(E['bored'], (2.4, -1.5, 1.05), (2.25, 0.35, 0.2), 30),
    C(E['second'] + 0.3, (2.7, -1.6, 1.6), (1.95, 0.45, 0.2), 30), C(E['pair_name'], (2.4, -1.5, 1.55), (1.95, 0.5, 0.15), 30),
    C(E['hawk'] + 0.2, (2.1, -2.6, 2.4), (1.9, 0.4, 0.2), 28), C(E['freeze'] + 0.6, (3.0, -1.5, 0.9), (2.0, 0.45, 0.25), 30),
    C(E['nowhere'] + 0.4, (3.4, 0.2, 1.4), (1.8, 0.4, 0.2), 30), C(E['house'] + 0.2, (2.9, -1.6, 1.0), (1.6, 0.45, 0.35), 30),
    C(E['trapped'], (1.9, -2.3, 0.9), (1.5, 0.5, 0.3), 28), C(E['hide_name'], (1.75, -2.2, 0.85), (1.2, 0.45, 0.3), 28),
    C(E['digup'], (1.7, -2.3, 0.8), (1.1, 0.0, 0.2), 28), C(E['built'], (1.8, -2.2, 0.9), (1.15, -0.1, 0.2), 28),
    C(E['box'], (2.7, -2.4, 1.4), (1.8, -0.35, 0.2)), C(E['love'] + 0.6, (2.6, -2.0, 1.0), (2.15, -0.45, 0.2), 30),
    C(E['everything'], (3.0, -2.6, 1.6), (1.6, -0.1, 0.3), 28), C(E['degrees'], (1.5, -2.4, 0.9), (1.5, 0.3, 0.3), 28),
    C(E['flat'], (2.9, -1.4, 1.0), (2.0, 0.3, 0.2), 30), C(E['sail'], (2.2, -3.6, 2.2), (1.8, 0.2, 0.7), 28),
    C(E['bottle'], (2.5, -1.7, 1.0), (2.3, 0.25, 0.15), 30), C(E['check'], (2.0, -2.2, 1.2), (1.42, 0.0, 0.45), 30),
    C(E['sail_name'], (2.0, -3.8, 2.2), (1.6, 0.2, 0.6), 28), C(E['look'] + 0.5, (1.75, -2.6, 1.1), (1.3, 0.0, 0.3), 28),
    C(E['flopping'] + 0.3, (0.9, -2.3, 0.95), (0.9, 0.3, 0.25), 28),
    C(E['most'] + 1.0, (-0.6, -3.2, 1.4), (-1.1, 0, 0.6)),
    C(E['bedroom'], (-1.0, -2.6, 1.1), (-1.2, 0, 0.6)), C(E['dawn'], (0.4, -5.0, 2.2), (-0.2, 0, 0.8), 27),
    C(E['open'], (0.4, -2.8, 1.0), (-0.3, 0, 0.4)), C(E['tip'], (2.4, -5.6, 2.8), (1.0, 0, 0.4), 26),
    C(E['grow'] + 0.5, (4.2, -5.4, 3.0), (2.0, 0, 0.4), 26), C(E['loop'], (0.8, -4.9, 2.2), (-1.0, 0, 0.6)),
    C(END, (0.8, -4.9, 2.2), (-1.0, 0, 0.6)),
]
CAM.sort(key=lambda c: c[0])


# ------------------------------------------------------------------ set states
GHOSTS = []   # filled per frame: (objname, k)


def ghost_win(t, t_in, t_out):
    return min(sm((t - t_in) / 0.5), 1 - sm((t - t_out) / 0.35)) if t_in <= t <= t_out + 0.35 else 0.0


def fly(o, st, t0, frm, spin, until=None):
    loc, rot, _ = home(o)
    M.fly_in(o, st, t0, loc, rot, frm, spin, until=until)


def scale_in(o, st, t0, dur=0.35, until=None, axis='xyz'):
    loc, rot, sc = home(o)
    on = st >= t0 and (until is None or st < until); M._vis(o, on)
    if on:
        k = max(0.001, M.back_out((st - t0) / dur))
        o.scale = tuple(s * (k if a in axis else 1) for s, a in zip(sc, 'xyz'))


def set_state(t, st):
    O = T.O
    g = []
    # hutch, roof, bedroom
    M.grow(O['hutch_pivot'], st, E['hutch_grow'], dur=0.35)
    # then the walls fly in one by one from outside (never through Bun), the front last, the roof after that
    for i, (n, frm) in enumerate((('hw_back', (0, 2.2, 1.2)), ('hw_left', (-2.2, 0, 1.2)), ('hw_right', (2.2, 0, 1.2)), ('hfront', (0, -2.2, 1.2)))):
        fly(O[n], st, E['hutch_grow'] + 0.3 + i * 0.13, frm, (0, 0, 0))
    for n in ('bed', 'pillow'): M.show_between(O[n], st, E['hutch_grow'] + 0.3)
    fly(O['hroof'], st, E['roof_fly'], (-3.0, 0.0, 3.0), (0, 0, 360))
    k = sm((st - E['bedroom_h']) / 0.5) * (1 - sm((st - (E['open'] - 0.8)) / 0.5))
    O['hfront'].rotation_euler = (rad(100) * k, 0, 0)       # folds OUT, away from Bun
    M._vis(O['hdoor_pivot'], False)
    M.show_between(O['ramp_in'], st, E['run_build'])
    # run
    g.append(('run_ghost', ghost_win(st, E['run_ghost'], E['run_build'] + 0.9)))
    for i in range(6): M.swing_up(O[f'post{i}'], st, E['run_build'] + i * 0.1, tilt=(0, -35 if i % 2 else 35, 0))
    for i in range(3): fly(O[f'rail{i}'], st, E['run_build'] + 0.6 + i * 0.12, (-2.5, -1.5, 2.5), (0, 0, 200))
    M.show_between(O['runfloor'], st, E['run_build'])
    for i, n in enumerate(('c_front1', 'c_front2', 'c_back', 'c_end')):
        torn = n == 'c_front2' and st >= E['bite'] + 0.3
        M.pop(O[n], st, E['run_build'] + 0.95 + i * 0.08, until=R1_END)
        if torn: M._vis(O[n], False)
    M._vis(O['c_front2_torn'], E['bite'] + 0.3 <= st < R1_END)
    for i in range(5): O[f'tornbit{i}'].hide_render = not (E['bite'] + 0.3 <= st < R1_END)
    tw = max(E['weld'], R1_END)
    for i, n in enumerate(('w_front1', 'w_front2', 'w_back', 'w_end')):
        fly(O[n], st, tw + i * 0.13, (-2.5 + i, -3.0, 2.5), (0, 0, 180))
    # fox holes and dig guard
    hk = sm((st - E['dig1'] - 0.3) / 1.7)
    O['foxhole'].hide_render = not (st >= E['dig1'] + 0.3 and st < E['skirt'] + 0.8)
    O['foxhole'].scale = (0.5 * hk + 0.001, 0.35 * hk + 0.001, 0.02)
    hk2 = sm((st - E['fox_digs']) / 0.5)
    O['foxhole2'].hide_render = not (E['fox_digs'] <= st < E['rain'])
    O['foxhole2'].scale = (0.35 * hk2 + 0.001, 0.25 * hk2 + 0.001, 0.02)
    for i, n in enumerate(('skirt_f', 'skirt_e', 'skirt_b')):
        t0 = E['skirt'] + 0.6 + i * 0.55
        g.append((n + '_ghost', ghost_win(st, E['skirt'], t0 + 0.4)))
        w_ = O[n + '_w']; w_.hide_render = st < t0
        w_.scale = (max(0.001, M.ease_out((st - t0) / 0.5)), 1, 1)
    # rain, mud, shelter, platform
    raining = E['rain'] <= st < E['shelter_name']
    for i in range(70):
        o = O[f'rain{i}']; o.hide_render = not raining
        if raining: o.location = (o['rx'], o['ry'], 3.2 - ((st * 7 + o['ph'] * 3.2) % 3.2))
    for i in range(7):
        o = O[f'mud{i}']; _, _, sc = home(o)
        k = sm((st - E['mud'] - i * 0.12) / 0.8) * (1 - sm((st - E['shelter_name'] - 0.5) / 1.0))
        o.hide_render = k < 0.01; o.scale = (sc[0] * k + 0.001, sc[1] * k + 0.001, sc[2])
    g.append(('shelter_ghost', ghost_win(st, E['roof2'], E['roof2'] + 0.6)))
    fly(O['shelter_roof'], st, E['roof2'] + 0.6, (0, 0, 3.0), (0, 0, 90))
    M.grow(O['platform'], st, E['raise'], dur=0.35)
    # chewing
    ck = sm((st - E['gnaw'] - 0.4) / 2.5); _, _, sc = home(O['chewmark'])
    O['chewmark'].hide_render = st < E['gnaw'] + 0.4; O['chewmark'].scale = tuple(s * ck + 0.001 for s in sc)
    chewing = E['gnaw'] <= st < E['muesli'] or R2_END <= st < E['pile']
    for i in range(6):
        o = O[f'chip{i}']; o.hide_render = not chewing
        if chewing:
            u = (st * 2.5 + i / 6) % 1.0
            o.location = (1.2 + 0.25 * math.sin(i * 1.9) * u, -1.06 - 0.25 * u, 0.32 + 0.2 * bell(u) - 0.3 * u * u)
            o.rotation_euler = (st * 9 + i, st * 7, 0)
    # muesli (rewound), hay
    M.drop(O['muesli'], st, E['muesli'], home(O['muesli'])[0], until=R2_END)
    M.dust(O['dust_bowl'], st if st < R2_END else -1, E['muesli'] + M.DROP_DUR)
    fly(O['hayrack'], st, max(E['rack'], R2_END), (2.0, -2.5, 2.0), (0, 0, 270))
    M.drop(O['haypile'], st, E['pile'], home(O['haypile'])[0])
    M.dust(O['dust_pile'], st, E['pile'] + M.DROP_DUR)
    # hideout, holes, dig box
    M.pop(O['hideout'], st, E['house'], dur=0.3)
    for i in range(10):
        scale_in(O[f'dhole{i}'], st, E['digup'] + 0.3 + i * 0.22, 0.25, until=E['box'] + 0.3)
    M.drop(O['digbox'], st, E['box'], home(O['digbox'])[0])
    M.dust(O['dust_box'], st, E['box'] + M.DROP_DUR)
    M.grow(O['digsoil'], st, E['soil'], dur=0.4)
    if st < E['box']: M._vis(O['digsoil'], False)
    # summer: sail, bottle, hand, flies
    fly(O['sail'], st, E['sail'], (-3.0, -3.0, 3.0), (0, 0, 360))
    if st >= E['sail']:
        k = max(0.05, M.back_out((st - E['sail'] - 0.2) / 0.4)) if st >= E['sail'] + 0.2 else 0.05
        O['sail'].scale = (k, k, 1)
    M.drop(O['bottle'], st, E['bottle'], home(O['bottle'])[0])
    M.dust(O['dust_bottle'], st, E['bottle'] + M.DROP_DUR)
    # hawk + its shadow
    u = (st - E['hawk']) / 1.8; on = 0 <= u <= 1
    M._vis(O['hawk'], on); M._vis(O['hawkshadow'], on)
    if on:
        O['hawkshadow'].location = (-4 + 9.5 * u, -2.6 + 5.0 * u, 0.03); O['hawkshadow'].rotation_euler = (0, 0, math.atan2(5.0, 9.5))
        O['hawk'].location = (-7 + 15 * u, 1.0 + 3 * u, 8.0); O['hawk'].rotation_euler = (0, 0, math.atan2(3, 15))
    # extension ghost at the tip ("grow it from there")
    gk = ghost_win(st, E['grow'], END)
    O['ext'].scale = (max(0.001, M.ease_out((st - E['grow']) / 0.8)), 1, 1)
    g.append(('ext_ghost', gk))
    # ghosts share one material: show the active ones at the strongest k
    gm = T.ghost(); kmax = max([k for _, k in g] + [0.0]); T.set_ghost(gm, kmax)
    for n, k in g:
        if n in O: O[n].hide_render = k < 0.01
    # signboards
    for n, a_, b_ in (('sign_home', E['home_sign'], E['watch'] + 0.5), ('sign_run', E['run_name'], E['night']),
                      ('sign_mesh', E['mesh_name'], E['dig1']), ('sign_guard', E['guard_name'], E['rain']),
                      ('sign_shelter', E['shelter_name'], E['morning']), ('sign_rack', E['rack_name'], E['corner']),
                      ('sign_pair', E['pair_name'], E['hawk']), ('sign_hide', E['hide_name'], E['digup']),
                      ('sign_dig', E['dig_name'], E['summer']), ('sign_sail', E['sail_name'], E['look']),
                      ('sign_bed', E['bedroom'], E['dawn'] + 0.6)):
        M.pop(O[n], st, a_, until=b_)


def world(t):
    """the always-moving garden (real time): trees, towels, clouds, sun/moon"""
    O = T.O
    for i in range(3): O[f'crown{i}'].rotation_euler = (rad(2.5) * math.sin(t * 0.9 + i), rad(2) * math.sin(t * 0.7 + i * 2), 0)
    for i in range(5): O[f'towel{i}'].rotation_euler = (rad(10) * math.sin(t * 1.6 + i * 0.8), 0, 0)
    for i in range(3):
        c = O[f'cloud{i}']; hx = home(c)[0]; c.location = (hx[0] + 0.12 * t, hx[1], hx[2])
    night = E['night'] <= t < E['day1']
    rainy = E['rain'] <= t < E['morning']
    O['moon'].hide_render = not night
    O['sun_disc'].hide_render = night or rainy
    k = 1 + 0.5 * sm((t - E['summer']) / 0.6) * (1 - sm((t - E['look']) / 0.6))
    O['sun_disc'].scale = (k, k, k)


def hand_apply(st):
    """the owner's hand reaches in over the front wall (from the camera side, under the open sky between the
    shelter roof and the sail), rests ON Pip's back and lifts her with it; fingers never sink into her"""
    O = T.O; on = E['check'] <= st < E['check'] + 3.2; M._vis(O['hand'], on)
    fl = E['flies'] <= st < E['sail_name']
    pp = O['pip'].location
    for i in range(4):
        o = O[f'fly{i}']; M._vis(o, fl)
        if fl:                                                   # flies buzz round Pip's tail
            a = st * (5 + i) + i * 1.6; hx = pp.x - 0.3 * math.cos(O['pip'].rotation_euler.z); hy = pp.y - 0.3 * math.sin(O['pip'].rotation_euler.z)
            o.location = (hx + 0.2 * math.cos(a), hy + 0.2 * math.sin(a * 1.3), pp.z + 0.42 + 0.08 * math.sin(a * 2))
    if not on: return
    u = st - E['check']
    hz_ = O['pip'].rotation_euler.z
    rest_z = pp.z + 0.47                                         # palm just above her back
    k = sm(u / 0.7) * (1 - sm((u - 2.5) / 0.7))                  # 0 = up in the air, 1 = resting on Pip
    O['hand'].location = (pp.x + 0.05 * math.cos(hz_), pp.y + 0.05 * math.sin(hz_), rest_z + (2.8 - rest_z) * (1 - k))
    O['hand'].rotation_euler = (0, 0, hz_ + math.pi)             # fingers curl over her haunch, arm straight up


def apply(shot, t):
    st = M.rewind_time(t, REWINDS)
    world(t)
    set_state(t, st)
    bxy = pxy = None
    if st >= E['bun_drop']: b = placed(BUN, st); bxy = (b[0], b[1])
    if st >= E['second']: p_ = placed(PIP, st); pxy = (p_[0], p_[1])
    if bxy and pxy:
        for _ in range(3):
            bxy, pxy = separate((*bxy, b[2]), (*pxy, p_[2]))
            bxy, pxy = solve(*bxy, b[2], st), solve(*pxy, p_[2], st)
    rabbit_apply('bun', st, BUN, BUN_ACTS, E['bun_drop'], None, xy=bxy)
    if E['hutch_grow'] <= st < E['hutch_grow'] + 0.35:      # the growing hutch floor lifts Bun (same easing as M.grow)
        T.O['bun'].location.z = HZ * M.back_out((st - E['hutch_grow']) / 0.35, 1.3)
    T.O['dust_bun'].location = (BUN[0][1][0], BUN[0][1][1], 0.0)
    M.dust(T.O['dust_bun'], st, E['bun_drop'] + M.DROP_DUR)
    rabbit_apply('pip', st, PIP, PIP_ACTS, E['second'], None, xy=pxy)
    T.O['dust_pip'].location = (*PIP0, 0)
    M.dust(T.O['dust_pip'], st, E['second'] + M.DROP_DUR)
    separate_posed(st)
    hand_apply(st)
    fox_apply(st)
    M.cam_path(T.O['cam'], t, CAM)
