"""LOOK GATE 1 (cloud only):  /opt/bvenv/bin/python cow_look_test.py -- OUTDIR [scale]
Renders the cast in the A0 look (Blueprintoon-inspired flat pastel + bold ink) in a small pasture:
  1_wide.png    Holstein standing (Idle), Jersey eating (Eating), Brown Swiss mid-walk (Walk), farmer (Idle), oak, fence
  2_close.png   close 3/4 on the Holstein's head + shoulder (markings, no horns, ear tag, muzzle, eye)
  3_herd.png    12 cows of mixed breeds from above-side (patches differ per cow, nobody overlaps)
Send all three to the user before anything else is built."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import toon as T, nature as N, farm as F

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.abspath(A[0] if A else 'look_gate1'); os.makedirs(out, exist_ok=True)
scale = float(A[1]) if len(A) > 1 else 0.5
sc = F.setup(); sc.render.resolution_percentage = int(scale * 100)
P = F.PAL; R = random.Random(3)


def ground():
    g = T.box('ground', (220, 220, 0.2), (0, 0, -0.1), F.toon('grass', P['grass'])); T.no_shadow(g)
    for i, (x, y, r, h) in enumerate([(-40, 70, 45, 9), (25, 85, 55, 12), (80, 60, 40, 8)]):   # soft far hills
        hill = T.sphere(f'hill{i}', r, (x, y, -r + h), F.toon(f'hill{i}', P['hill'] if i != 1 else P['hill_far']))
        hill.scale = (1, 0.45, 1); T.no_shadow(hill)
    tufts = []
    for i in range(160):                                  # a few clean grass tufts, denser near the camera
        x = R.uniform(-9, 9); y = R.uniform(-6, 10) if i > 60 else R.uniform(-6, 0)
        t = T.cyl(f'tuft{i}', 0.07, 0.12, (x, y, 0.05), F.toon('tuft', P['grass_deep']), seg=6, r2=0.0)
        tufts.append(t)
    T.noink(*tufts)


def fence():
    wood = F.toon('fence', P['cream'])
    for i in range(9):
        x = -8 + i * 2.0
        T.ink(T.box(f'post{i}', (0.12, 0.12, 1.3), (x, 4.0, 0.65), wood, bevel=0.025))
    for k, z in enumerate((0.45, 0.85, 1.2)):
        T.ink(T.box(f'rail{k}', (16.2, 0.05, 0.14), (0, 3.94, z), wood, bevel=0.02))


def oak(loc=(5.5, 6.5, 0)):
    x, y, _ = loc
    T.ink(T.cyl('oak_trunk', 0.45, 3.4, (x, y, 1.7), F.toon('trunk', P['trunk']), r2=0.32))
    leaf = F.toon('leaf', P['leaf']); leaf2 = F.toon('leaf2', P['leaf_light'])
    for i, (dx, dy, dz, r) in enumerate([(0, 0, 4.6, 2.4), (-1.8, 0.3, 4.0, 1.7), (1.9, -0.2, 4.1, 1.8),
                                         (0.4, 0.6, 5.8, 1.7), (-0.9, -0.8, 5.2, 1.5)]):
        T.ink(T.sphere(f'oak_leaf{i}', r, (x + dx, y + dy, dz), leaf if i % 2 == 0 else leaf2))


ground(); fence(); oak()
hol = F.cow('daisy', 'holstein', loc=(-1.2, 0.2, 0), face_deg=-20, tag='daisy')
jer = F.cow('rosie', 'jersey', loc=(1.6, 1.6, 0), face_deg=200, size=0.88, tag='rosie')
bsw = F.cow('swiss', 'swiss', loc=(-3.6, 2.6, 0), face_deg=10, tag='swiss')
man = F.farmer('farmer', loc=(1.9, -0.9, 0), face_deg=150)
for o in (hol, jer, bsw, man): bpy.context.view_layer.update()
N.play(hol, 1.0, [('Idle', 0, 9)]); N.play(jer, 1.3, [('Eating', 0, 9)])
N.play(bsw, 0.6, [('Walk', 0, 9)]); N.play(man, 1.0, [('Idle', 0, 9)])
cam = T.O['cam']


def shot(name, loc, tgt, lens):
    T.look(cam, loc, tgt, lens=lens); sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True); print('LOOK_OK', sc.render.filepath, flush=True)


shot('1_wide.png', (2.8, -9.5, 1.7), (-0.3, 1.0, 0.9), 30)
shot('2_close.png', (-0.2, -3.2, 1.45), (-1.55, -0.75, 1.15), 40)
# herd: 12 more cows behind the fence line area, mixed breeds, spaced so nobody overlaps
for i in range(12):
    br = 'holstein' if i % 6 not in (2, 5) else ('jersey' if i % 6 == 2 else 'swiss')
    c = F.cow(f'h{i}', br, loc=(-7 + (i % 4) * 3.4 + R.uniform(-0.4, 0.4), -14 - (i // 4) * 3.0, 0),
              face_deg=R.uniform(0, 360), size=R.uniform(0.93, 1.07), tag=f'h{i}')
    bpy.context.view_layer.update()
    N.play(c, R.uniform(0, 3), [(R.choice(['Idle', 'Eating', 'Walk']), 0, 9)])
shot('3_herd.png', (6, -27, 9), (-2, -17, 0.5), 32)
