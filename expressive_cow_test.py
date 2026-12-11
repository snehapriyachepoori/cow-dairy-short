"""EXPRESSIVE COW LOOK GATE (Cloud Only):
    /opt/bvenv/bin/python expressive_cow_test.py -- OUTDIR [scale]
Renders 4 high-contrast bru3D 9:16 key frames showing Daisy's upgraded Expressive Face Rig:
  1_panic_hook.png     Frame 1 Hook: glossy icy floor, WIDE_PANIC eyes, '!' badge, crisp contrast
  2_skeptical_hay.png  Picky Eater: tan wood bunk, SQUINT_SKEPTICAL side-eye, '?' badge
  3_tired_heat.png     July Heat: warm amber grade, DROOP_TIRED eyes, panting tongue, sweat drops, 3D thermometer
  4_bliss_sand.png     Sand Freestall Payoff: golden sand, BLISS_HALF eyes, relaxed happy cow
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
import toon as T
import nature as N
import farm as F
import expressive_cow as EC

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.abspath(A[0] if A else 'expressive_look'); os.makedirs(out, exist_ok=True)
scale = float(A[1]) if len(A) > 1 else 0.5

sc = EC.setup_high_contrast(res=(1440, 2560), fps=60)
sc.render.resolution_percentage = int(scale * 100)
cam = T.O['cam']


def build_stage():
    # Ground plane (warm sage grass outside, concrete/sand pads per test bay)
    g = T.box('ground', (120, 120, 0.2), (0, 0, -0.1), F.toon('grass', F.PAL['grass']))
    T.no_shadow(g); T.noink(g)

    # Bay 1 (x=0): Glossy icy concrete pad + dark slate barn wall behind for high figure-ground contrast
    ice_mat = T.toon('ice_floor', (0.56, 0.74, 0.88), shade=0.78)
    b1 = T.box('bay1_floor', (8, 8, 0.08), (0, 0, 0.02), ice_mat)
    T.no_shadow(b1); T.noink(b1)
    w1 = T.box('bay1_wall', (9, 0.25, 4.2), (0, 3.2, 2.1), F.toon('barn_slate', (0.34, 0.42, 0.50)))
    T.no_shadow(w1); T.noink(w1)

    # Bay 2 (x=12): Warm tan wood feed bunk + hay pile + green barn trim
    b2 = T.box('bay2_floor', (8, 8, 0.08), (12, 0, 0.02), F.toon('conc', (0.62, 0.60, 0.56)))
    T.no_shadow(b2); T.noink(b2)
    bunk = T.ink(T.box('bunk', (4.5, 0.9, 0.55), (12.8, -0.9, 0.28), F.toon('wood', (0.76, 0.53, 0.28)), bevel=0.03), 0.012)
    hay = T.ink(T.sphere('hay', 0.42, (12.8, -0.85, 0.68), F.toon('hay', (0.86, 0.74, 0.34)), scale=(1.6, 0.8, 0.55)), 0.01)
    w2 = T.box('bay2_wall', (9, 0.25, 4.2), (12, 3.2, 2.1), F.toon('barn_red', F.PAL['barn_red']))
    T.no_shadow(w2); T.noink(w2)

    # Bay 3 (x=24): July heat stall + 3D thermometer
    b3 = T.box('bay3_floor', (8, 8, 0.08), (24, 0, 0.02), F.toon('conc_hot', (0.72, 0.62, 0.50)))
    T.no_shadow(b3); T.noink(b3)
    w3 = T.box('bay3_wall', (9, 0.25, 4.2), (24, 3.2, 2.1), F.toon('barn_warm', (0.68, 0.36, 0.24)))
    T.no_shadow(w3); T.noink(w3)
    N.thermometer('therm_july', (25.15, 0.3, 0.45), height=1.15, level=0.82)

    # Bay 4 (x=36): Deep golden sand freestall + steel stall divider loop + sunny pasture fence
    b4 = T.box('bay4_sand', (6.5, 5.5, 0.22), (36, 0, 0.08), F.toon('sand', (0.88, 0.74, 0.48)))
    T.no_shadow(b4); T.noink(b4)
    for px in (34.2, 37.8):
        T.ink(T.cyl(f'rail_{px}', 0.045, 2.6, (px, 0.6, 1.15), F.toon('steel', (0.75, 0.79, 0.83)),
                    rot=(math.radians(90), 0, 0)), 0.008)
    w4 = T.box('bay4_fence', (9, 0.14, 1.4), (36, 3.0, 0.7), F.toon('wood_warm', (0.72, 0.50, 0.26)))
    T.no_shadow(w4)


def shot(name, loc, tgt, lens=42):
    T.look(cam, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True)
    print('EXPRESSIVE_OK', sc.render.filepath, flush=True)


build_stage()

# 1. PANIC (Frame 1 Hook on Ice)
c1 = EC.load_expressive_cow('daisy_panic', 'holstein', loc=(0.0, 0.0, 0.06), face_deg=-55)
N.play(c1, 0.35, [('Idle_HitReact_Left', 0, 5)])
bpy.context.view_layer.update()
EC.set_expression(c1, 'panic', gaze=(-8, -14), badge='!')
T.sky((0.76, 0.88, 0.96))
head1 = EC.RIGS['daisy_panic']['anchor'].matrix_world.translation
shot('1_panic_hook.png', head1 + Vector((1.15, -1.85, 0.18)), head1 + Vector((0.0, 0.0, -0.05)), lens=42)

# 2. SKEPTICAL (Picky Eater at Feed Bunk)
c2 = EC.load_expressive_cow('daisy_skep', 'holstein', loc=(12.0, 0.4, 0.06), face_deg=-65)
N.play(c2, 1.2, [('Idle', 0, 5)])
bpy.context.view_layer.update()
EC.set_expression(c2, 'skeptical', gaze=(18, -10), badge='?')
T.sky(F.PAL['sky'])
head2 = EC.RIGS['daisy_skep']['anchor'].matrix_world.translation
shot('2_skeptical_hay.png', head2 + Vector((1.05, -1.75, 0.15)), head2 + Vector((0.0, 0.0, -0.06)), lens=42)

# 3. TIRED / JULY HEAT (Panting Tongue + Sweat + 3D Thermometer)
c3 = EC.load_expressive_cow('daisy_heat', 'holstein', loc=(24.0, 0.0, 0.06), face_deg=-55)
N.play(c3, 1.0, [('Idle_Headlow', 0, 5)])
bpy.context.view_layer.update()
EC.set_expression(c3, 'tired', gaze=(0, -8), badge=None)
T.sky((0.98, 0.82, 0.56))
head3 = EC.RIGS['daisy_heat']['anchor'].matrix_world.translation
shot('3_tired_heat.png', head3 + Vector((1.25, -1.95, 0.22)), head3 + Vector((0.18, 0.0, -0.02)), lens=40)

# 4. BLISS / SAND FREESTALL PAYOFF
c4 = EC.load_expressive_cow('daisy_bliss', 'holstein', loc=(36.0, 0.0, 0.18), face_deg=-55)
N.play(c4, 1.5, [('Idle_2', 0, 5)])
bpy.context.view_layer.update()
EC.set_expression(c4, 'bliss', gaze=(6, 4), badge=None)
T.sky(F.PAL['sky'])
head4 = EC.RIGS['daisy_bliss']['anchor'].matrix_world.translation
shot('4_bliss_sand.png', head4 + Vector((1.10, -1.80, 0.18)), head4 + Vector((0.0, 0.0, -0.04)), lens=42)
