"""Placement solver from the rabbit-hutch Short (anim.py). Copy it into a new anim.py and change the surfaces
(ground), containers and props (solve), ceilings and the actor names. See references/solid-and-real.md."""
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


