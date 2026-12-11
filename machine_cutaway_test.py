"""4-PANEL REAL WORKING MACHINE CUTAWAY VISUAL GATE (Cloud Only):
    /opt/bvenv/bin/python machine_cutaway_test.py -- OUTDIR [scale]
Renders close-up 9:16 frames of ALL 4 upgraded multi-part cutaway machines so the user can verify
real pistons, copper AC coils, pulsator liner, plate cooler, bulk tank agitator, and helical TMR knives!
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy
import toon as T
import farm as F
import expressive_cow as EC
import machines as MC

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.abspath(A[0] if A else 'machine_gate'); os.makedirs(out, exist_ok=True)
scale = float(A[1]) if len(A) > 1 else 0.5

sc = EC.setup_high_contrast(res=(1440, 2560), fps=60)
sc.render.resolution_percentage = int(scale * 100)
cam = T.O['cam']
O = {}

# Clean sunlit farm ground + sky
g = T.box('ground', (120, 120, 0.2), (0, 0, -0.1), F.toon('grass', F.PAL['grass']))
T.no_shadow(g); T.noink(g)

MC.build_biogas_genset(O, loc=(0, 0, 0))
MC.build_teat_cup_cutaway(O, loc=(14, 0, 0))
MC.build_milk_house_machines(O, loc=(28, 0, 0))
MC.build_tmr_mixer_cutaway(O, loc=(42, 0, 0))

MC.animate_machines(O, 1.35)
bpy.context.view_layer.update()


def shot(name, loc, tgt, lens=40):
    T.look(cam, loc, tgt, lens=lens)
    sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True)
    print('MACHINE_OK', sc.render.filepath, flush=True)


# 1. Biogas Engine-Generator Cutaway (pistons, spark, flywheel, copper AC generator, radiator fan, muffler)
shot('1_biogas_engine.png', (1.2, -5.2, 2.0), (0.0, 0.0, 1.25), 38)
# 2. Pulsator Teat-Cup Cutaway (transparent shell, rubber liner pulsing, milk stream, claw bowl)
shot('2_pulsator_cup.png', (14.6, -2.2, 1.35), (14.0, -0.4, 1.15), 42)
# 3. Plate Cooler + 3,000-Gal Bulk Tank Cutaway (hot->cold plates, spinning agitator, compressor fan, 38F)
shot('3_cooler_tank.png', (28.5, -5.6, 2.2), (28.2, 0.0, 1.25), 36)
# 4. Red TMR Mixer Wagon Cutaway (twin helical spiral augers, serrated knives, weigh-scale, conveyor)
shot('4_tmr_mixer.png', (43.5, -5.2, 2.5), (42.0, 0.0, 1.45), 38)
