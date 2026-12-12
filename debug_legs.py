"""Debug: do Daisy's legs splay?  prints bone chain + foot positions, renders front + side views."""
import sys, os
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import bpy
from mathutils import Vector
import scene as S, anim as AN, toon as T, nature as N
sc = S.build(); sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 4
os.makedirs('dbg', exist_ok=True)
daisy = S.O['daisy']; arm = bpy.data.objects[daisy['arm']]
pbs = arm.pose.bones
print('BONES', [b.name for b in pbs])
for n in ('BackLowerLeg.L', 'FrontLowerLeg.L'):
    if n in pbs:
        ch = []; b = pbs[n]
        while b: ch.append(b.name); b = b.parent
        print('CHAIN', n, ' <- '.join(ch))
sk = [m for m in daisy.children_recursive if m.type == 'MESH']
print('MESHES', [(m.name, [md.type for md in m.modifiers], [vg.name for vg in m.vertex_groups][:12]) for m in sk][:4])
cam = T.O['cam']
for t in (1.0, 25.5):
    AN.apply('A', t)
    W = arm.matrix_world
    print('T', t, 'feet', {n: tuple(round(x, 3) for x in (W @ pbs[n].tail)) for n in ('BackLowerLeg.L', 'BackLowerLeg.R') if n in pbs},
          'daisy z', round(daisy.location.z, 3))
    sc.render.filepath = os.path.abspath(f'dbg/front_{t}.png'); bpy.ops.render.render(write_still=True)
    h = Vector(daisy.location)
    T.look(cam, h + Vector((0.0, -5.5, 1.0)), h + Vector((0, 0, 0.7)), lens=35)
    sc.render.filepath = os.path.abspath(f'dbg/side_{t}.png'); bpy.ops.render.render(write_still=True)
    T.look(cam, h + Vector((5.5, 0.0, 1.0)), h + Vector((0, 0, 0.7)), lens=35)
    sc.render.filepath = os.path.abspath(f'dbg/side2_{t}.png'); bpy.ops.render.render(write_still=True)
print('DEBUG DONE')
