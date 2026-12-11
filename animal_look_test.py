"""Look test for the ANIMAL FACTS tools (nature.py) -> 4 stills. CLOUD ONLY (never on the laptop):
    /opt/bvenv/bin/python animal_look_test.py -- OUTDIR [ink|soft] [scale]
  1_ice_penguin.png   ice world + emperor penguin with the body window open (throat + stomach + milk) + thermometer
  2_fur.png           fur on a smooth body (two-tone, combed) in the ice world
  3_micro.png         microscope set: clear hollow hairs, depth of field, a light ray bouncing inside one hair
  4_skin.png          polar-bear skin slice: muscle, fat, black skin, clear hairs
Check them against the reference frames in references/animal-facts-mode.md before using a tool in a video."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, toon as T, nature as N
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.abspath(A[0] if A else 'animal_look'); os.makedirs(out, exist_ok=True)
N.STYLE = A[1] if len(A) > 1 else 'ink'; scale = float(A[2]) if len(A) > 2 else 0.5

sc = T.setup_render(freestyle=(N.STYLE == 'ink'))
sc.render.resolution_percentage = int(scale * 100)
W = N.ice_world()
cam = T.O['cam']


def shot(name, loc, tgt, lens=40):
    T.look(cam, loc, tgt, lens=lens); sc.render.filepath = os.path.join(out, name)
    bpy.ops.render.render(write_still=True); print('LOOK_OK', sc.render.filepath)


# 1 penguin + window + organs + thermometer
peng = N.penguin('peng', loc=(0, 0, 0))
bpy.context.view_layer.update()
win = N.body_window('pwin', N.body_mesh('peng'), center=(0.32, 0, 0.62), normal=(1, 0, 0), radius=0.14)
N.tube_organ('throat', [(0.22, 0, 0.95), (0.25, 0, 0.72), (0.24, 0, 0.58)], 0.022, parent=win, flow_n=5)
st = N.sac('stomach', (0.24, 0, 0.55), (0.07, 0.06, 0.055), parent=win)
milk = N.liquid('milk', st, level=0.6)
egg = N._sphere('egg', 0.06, (0.12, 0, 0.07), N.mat('egg', (0.97, 0.95, 0.88)), scale=(1, 1, 1.3))
th = N.thermometer('therm', (-0.9, 0.4, 0.0), height=0.7, level=0.2)
N.window_open(win, 10, 0); N.flow(T.O['throat_flow'], 1.0, 0, 5); N.brood(egg, peng, 1, 0)
N.snowfall(W['snow'], 3.0); N.waddle(peng, 0.0, [(0, 0), (0, 1)], 1, 2)
shot('1_ice_penguin.png', (2.4, -2.2, 1.0), (0.1, 0, 0.6), 45)

# 2 fur on a body
mf = N.mat('bearbody', (0.92, 0.90, 0.84))
body = N._sphere('furbody', 0.5, (3, 0, 0.55), mf, scale=(1.4, 0.8, 0.7)); N._ink(body, 0.01)
N.fur('bodyfur', body, length=0.05, density=1500, root=(0.84, 0.82, 0.76), tip=(1, 1, 0.97))
shot('2_fur.png', (4.6, -1.6, 0.9), (3, 0, 0.5), 50)

# 3 microscope set far away
N.setup_micro(cam, focus=0.55, fstop=1.2)
base = N._empty('micro', (500, 0, 0))
N.strand_field('hairs', area=(1.6, 1.6), n=260, length=0.9, radius=0.03,
               mat_=N.clear_mat('hairglass'), parent=base, tilt_deg=22)
N.light_ray('ray', [(499.9, 0, 0.9), (500.02, 0, 0.7), (499.98, 0, 0.5), (500.02, 0, 0.3), (500, 0, 0.05)])
N.ray_grow(T.O['ray'], 5, 0)
shot('3_micro.png', (500.5, -0.5, 0.7), (500, 0, 0.45), 50)

# 4 skin slice
cam.data.dof.use_dof = False
N.skin_section('skin', (-500, 0, 0), size=(0.6, 0.4))
shot('4_skin.png', (-499.4, -0.7, 0.45), (-500, 0, 0.18), 45)
