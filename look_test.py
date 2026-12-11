"""Look test: a small room with a hamster box and a lime ghost cage -> look_test.png
blender -b --gpu-backend opengl --python look_test.py -- OUT.png [scale]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, toon as T
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.abspath(A[0] if A else 'look_test.png'); scale = float(A[1]) if len(A) > 1 else 0.5

sc = T.setup_render()
floor = T.toon('floor', (0.80, 0.62, 0.42)); wall = T.toon('wall', (0.78, 0.88, 0.84))
wood = T.toon('wood', (0.80, 0.50, 0.24)); card = T.toon('card', (0.82, 0.64, 0.40))
curt = T.toon('curtain', (0.93, 0.50, 0.42)); white = T.toon('white', (0.97, 0.96, 0.92))
ham = T.toon('ham', (0.93, 0.62, 0.33)); wheel = T.toon('wheel', (0.95, 0.52, 0.18))
T.box('floor', (8, 8, 0.1), (0, 0, -0.05), floor)
T.ink(T.box('wallB', (8, 0.1, 4), (0, 1.6, 2), wall), 0.02)
T.ink(T.box('wallL', (0.1, 8, 4), (-2.2, 0, 2), wall), 0.02)
T.ink(T.box('win', (1.6, 0.05, 1.4), (0.4, 1.54, 2.2), T.toon('skyw', (0.55, 0.78, 0.98))), 0.015)
T.ink(T.box('winbar', (0.06, 0.06, 1.4), (0.4, 1.5, 2.2), white), 0.008)
T.ink(T.box('curtain', (0.4, 0.08, 1.8), (-0.6, 1.45, 2.1), curt), 0.012)
T.ink(T.box('table', (2.4, 1.2, 0.08), (0, 0.6, 0.9), wood), 0.012)
for i, (x, y) in enumerate([(-1.1, 0.1), (1.1, 0.1), (-1.1, 1.1), (1.1, 1.1)]):
    T.ink(T.box(f'leg{i}', (0.08, 0.08, 0.9), (x, y, 0.45), wood), 0.008)
T.open_box('cardbox', (0.9, 0.6, 0.35), (-0.3, 0.6, 0.94), card, 0.02)
T.ink(T.sphere('hamster', 0.07, (-0.45, 0.5, 1.03), ham, scale=(1.3, 1, 0.8)), 0.006)
T.ink(T.cyl('wheel', 0.16, 0.06, (-0.05, 0.7, 1.13), wheel, rot=(0, math.radians(90), math.radians(20))), 0.008)
T.no_shadow(*[T.O[n] for n in ('floor','wallB','wallL','win','winbar','curtain')])
g = T.ghost(); T.set_ghost(g, 1.0)
T.ghost_box('ghost_cage', (1.05, 0.72, 0.6), (-0.3, 0.6, 1.25))
T.look(T.O['cam'], (0.7, -1.6, 2.3), (-0.25, 0.6, 1.0), lens=30)
sc.render.resolution_percentage = int(scale * 100)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('LOOK_OK', out)
