"""EXPRESSIVE COW LOOK GATE v2 (Cloud Only):
    /opt/bvenv/bin/python expressive_cow_test.py -- OUTDIR [scale]
Renders 4 high-contrast bru3D 9:16 key frames showing Daisy's fixed Expressive Face Rig
with slightly wider 3/4 framing so BOTH face expressions AND props (ice, hay bunk, 3D thermometer, sand stall) read clearly.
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
    g = T.box('ground', (120, 120, 0.2), (0, 0, -0.1), F.toon('grass', F.PAL['grass']))
    T.no_shadow(g); T.noink(g)

    # Bay 1 (x=0): Glossy icy concrete + slate barn wall
    b1 = T.box('bay1_floor', (8, 8, 0.08), (0, 0, 0.02), T.toon('ice_floor', (0.56, 0.76, 0.90), shade=0.78))
    T.no_shadow(b1); T.noink(b1)
    w1 = T.box('bay1_wall', (9, 0.25, 4.2), (0, 3.2, 2.1), F.toon('barn_slate', (0.34, 0.42, 0.50)))
    T.no_shadow(w1); T.noink(w1)

    # Bay 2 (x=12): Warm tan wood feed bunk + golden hay pile + barn red wall
    b2 = T.box('bay2_floor', (8, 8, 0.08), (12, 0, 0.02), F.toon('conc', (0.62, 0.60, 0.56)))
    T.no_shadow(b2); T.noink(b2)
    T.ink(T.box('bunk', (4.5, 0.9, 0.55), (12.2, -1.15, 0.28), F.toon('wood', (0.76, 0.53, 0.28)), bevel=0.03), 0.012)
    T.ink(T.sphere('hay', 0.36, (12.0, -1.1, 0.68), F.toon('hay', (0.88, 0.76, 0.32)), scale=(1.6, 0.85, 0.55)), 0.01)
    w2 = T.box('bay2_wall', (9, 0.25, 4.2), (12, 3.2, 2.1), F.toon('barn_red', F.PAL['barn_red']))
    T.no_shadow(w2); T.noink(w2)

    # Bay 3 (x=24): July heat stall + 3D thermometer right beside Daisy
    b3 = T.box('bay3_floor', (8, 8, 0.08), (24, 0, 0.02), F.toon('conc_hot', (0.72, 0.62, 0.50)))
    T.no_shadow(b3); T.noink(b3)
    w3 = T.box('bay3_wall', (9, 0.25, 4.2), (24, 3.2, 2.1), F.toon('barn_warm', (0.68, 0.36, 0.24)))
    T.no_shadow(w3); T.noink(w3)
    N.thermometer('therm_july', (23.35, -0.55, 0.55), height=1.15, level=0.84)

    # Bay 4 (x=36): Deep golden sand freestall + steel stall divider loop + warm wood fence
    b4 = T.box('bay4_sand', (6.5, 5.5, 0.22), (36, 0, 0.08), F.toon('sand', (0.88, 0.74, 0.48)))
    T.no_shadow(b4); T.noink(b4)
    for px in (34.4, 37.6):
        T.ink(T.cyl(f'rail_{px}', 0.045, 2.6, (px, 0.6, 1.15), F.toon('steel', (0.75, 0.79, 0.83)),
                    rot=(math.radians(90), 0, 0)), 0.008)
    w4 = T.box('bay4_fence', (9, 0.14, 1.4), (36, 3.0, 0.7), F.toon('wood_warm', (0.72, 0.50, 0.26)))
    T.no_shadow(w4)


def shot(name, loc, tgt, lens=40):
    T.look(cam, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True)
    print('EXPRESSIVE_OK', sc.render.filepath, flush=True)


build_stage()

# 1. PANIC (Frame 1 Hook on Ice)
c1 = EC.load_expressive_cow('daisy_panic', 'holstein', loc=(0.0, 0.0, 0.06), face_deg=-50)
N.play(c1, 0.35, [('Idle_HitReact_Left', 0, 5)])
bpy.context.view_layer.update()
head1 = EC.RIGS['daisy_panic']['anchor'].matrix_world.translation
cam1 = head1 + Vector((1.55, -2.35, 0.25))
EC.set_expression(c1, 'panic', gaze=(-6, -12), badge='!', cam_loc=cam1)
T.sky((0.76, 0.88, 0.96))
shot('1_panic_hook.png', cam1, head1 + Vector((0.05, 0.0, -0.10)), lens=40)

# 2. SKEPTICAL (Picky Eater at Feed Bunk)
c2 = EC.load_expressive_cow('daisy_skep', 'holstein', loc=(12.0, 0.3, 0.06), face_deg=-55)
N.play(c2, 1.2, [('Idle', 0, 5)])
bpy.context.view_layer.update()
head2 = EC.RIGS['daisy_skep']['anchor'].matrix_world.translation
cam2 = head2 + Vector((1.55, -2.35, 0.25))
EC.set_expression(c2, 'skeptical', gaze=(14, -10), badge='?', cam_loc=cam2)
T.sky(F.PAL['sky'])
shot('2_skeptical_hay.png', cam2, head2 + Vector((0.05, 0.0, -0.14)), lens=40)

# 3. TIRED / JULY HEAT (Panting Tongue + Sweat + 3D Thermometer)
c3 = EC.load_expressive_cow('daisy_heat', 'holstein', loc=(24.0, 0.0, 0.06), face_deg=-50)
N.play(c3, 1.0, [('Idle_Headlow', 0, 5)])
bpy.context.view_layer.update()
head3 = EC.RIGS['daisy_heat']['anchor'].matrix_world.translation
cam3 = head3 + Vector((1.75, -2.55, 0.32))
EC.set_expression(c3, 'tired', gaze=(0, -8), badge=None, cam_loc=cam3)
T.sky((0.98, 0.82, 0.56))
shot('3_tired_heat.png', cam3, head3 + Vector((0.25, 0.0, -0.05)), lens=38)

# 4. BLISS / SAND FREESTALL PAYOFF
c4 = EC.load_expressive_cow('daisy_bliss', 'holstein', loc=(36.0, 0.0, 0.18), face_deg=-50)
N.play(c4, 1.5, [('Idle_2', 0, 5)])
bpy.context.view_layer.update()
head4 = EC.RIGS['daisy_bliss']['anchor'].matrix_world.translation
cam4 = head4 + Vector((1.55, -2.35, 0.25))
EC.set_expression(c4, 'bliss', gaze=(6, 4), badge=None, cam_loc=cam4)
T.sky(F.PAL['sky'])
shot('4_bliss_sand.png', cam4, head4 + Vector((0.05, 0.0, -0.10)), lens=40)
