"""COW LOOK GATE (bru3D comic-ink, toolset only), cloud:  /opt/bvenv/bin/python cow_ink_test.py -- OUTDIR [scale]
Uses ONLY toon.py + motion.py + cow_kit.py (no imported models, no new render look).
  1_breeds.png   Holstein, Jersey, Brown Swiss side by side in a bright pasture (red barn, fence, grass)
  2_head.png     close 3/4 on the Holstein's face (eyes, muzzle, ear tags, no horns)
  3_walk.png     Holstein mid-stride (M.walk)        4_eat.png   head down eating (act eat + M.graze)
  5_lie.png      lying down chewing (act lie)         6_slip.png  hind legs shooting apart (act slip)
Send all six to the user and wait."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy
import toon as T, motion as M, cow_kit as CK

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.abspath(A[0] if A else 'look_cow_ink'); os.makedirs(out, exist_ok=True)
scale = float(A[1]) if len(A) > 1 else 0.5
sc = T.setup_render(res=(1080, 1920), fps=30); sc.render.resolution_percentage = int(scale * 100)
T.sky((0.62, 0.80, 0.95)); R = random.Random(5)

# bright bru3D pasture: grass, red barn wall, white fence, oak, tufts (NOINK)
g = T.box('ground', (200, 200, 0.2), (0, 0, -0.1), T.toon('grass', (0.45, 0.72, 0.32), shade=0.85)); T.no_shadow(g)
barn = T.toon('barn', (0.78, 0.22, 0.18)); trim = T.toon('trim', (0.97, 0.95, 0.9))
T.no_shadow(T.ink(T.box('barn', (12, 6, 5), (-2, 14, 2.5), barn), 0.03))
T.ink(T.box('barn_roof', (12.6, 6.6, 0.3), (-2, 14, 5.1), T.toon('roof', (0.35, 0.33, 0.36))), 0.03)
T.ink(T.box('barn_door', (3, 0.1, 3.6), (-2, 10.95, 1.8), trim), 0.02)
for i in range(10):
    T.ink(T.box(f'post{i}', (0.14, 0.14, 1.3), (-9 + i * 2, 5, 0.65), trim), 0.012)
for k, z in enumerate((0.5, 1.0)):
    T.ink(T.box(f'rail{k}', (18.2, 0.06, 0.16), (0, 4.95, z), trim), 0.012)
T.ink(T.cyl('oak_t', 0.35, 3, (7, 8, 1.5), T.toon('trunk', (0.55, 0.38, 0.24))))
for i, (dx, dz, r) in enumerate([(0, 4.2, 2.0), (-1.4, 3.6, 1.4), (1.5, 3.7, 1.5), (0.2, 5.3, 1.4)]):
    T.ink(T.sphere(f'oak{i}', r, (7 + dx, 8, dz), T.toon('leaf', (0.30, 0.58, 0.28))), 0.02)
tuft = T.toon('tuft', (0.36, 0.62, 0.26))
T.noink(*[T.cyl(f'tuft{i}', 0.06, 0.14, (R.uniform(-8, 8), R.uniform(-8, 4), 0.07), tuft, seg=6, r2=0.0) for i in range(220)])
for i in range(30):
    T.noink(T.sphere(f'flower{i}', 0.05, (R.uniform(-8, 8), R.uniform(-8, 4), 0.06),
                     T.toon('flw', (0.98, 0.95, 0.6) if i % 2 else (0.97, 0.97, 0.97))))

daisy = CK.cow('daisy', 'holstein', loc=(-2.6, 0, 0), face_deg=-15, seed=0.3)
rosie = CK.cow('rosie', 'jersey', loc=(0.4, 0.6, 0), face_deg=-25, seed=1.1)
hazel = CK.cow('hazel', 'swiss', loc=(3.3, 0.2, 0), face_deg=-35, seed=2.2)
cam = T.O['cam']


def still(t, cows_acts):
    for c, acts in cows_acts:
        M.idle(c, t, c['seed']); CK.act(c, t, acts)


def shot(fn, loc, tgt, lens=32):
    T.look(cam, loc, tgt, lens); sc.render.filepath = os.path.join(out, fn)
    bpy.ops.render.render(write_still=True); print('LOOK_OK', fn, flush=True)


still(1.0, [(daisy, []), (rosie, []), (hazel, [])])
shot('1_breeds.png', (0.6, -9.5, 1.6), (0.4, 0.3, 0.9), 30)
still(1.0, [(daisy, [('alert', 0, 3)])])
shot('2_head.png', (-0.4, -2.2, 1.5), (-1.6, -0.35, 1.45), 40)
# walk: Daisy halfway along a path, legs mid-stride
M.walk(daisy, 2.0, [(-6, -1), (2, -1)], 0.0, 4.0); CK.act(daisy, 2.0, [], walking=True)
shot('3_walk.png', (-2.0, -7.5, 1.3), (-2.0, -1, 0.85), 35)
# eat: head down to the grass
daisy.location = (-2.6, 0, 0); daisy.rotation_euler = (0, 0, math.radians(-15))
M.graze(daisy, 1.0, 0.0, 3.0); CK.act(daisy, 1.0, [('eat', 0, 3)])
shot('4_eat.png', (-0.2, -4.6, 1.2), (-2.0, 0.0, 0.5), 35)
# lie: legs folded, chewing cud
M.idle(daisy, 1.0, 0.3); CK.act(daisy, 1.2, [('lie', 0, 3), ('chew', 0, 3)])
shot('5_lie.png', (-0.2, -4.6, 1.2), (-2.4, 0.0, 0.45), 35)
# slip: the "skating rink" moment, 0.35 s into the slip
CK.act(daisy, 0.35, [('slip', 0, 1.2)])
shot('6_slip.png', (-4.6, -4.0, 1.1), (-2.6, 0.0, 0.6), 35)
