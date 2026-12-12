"""cam_audit.py - is anything blocking the camera?  (bpy; no rendering)
usage: /opt/bvenv/bin/python cam_audit.py -- OUT.csv START_S END_S [STEP_S]
For every sample (real voice time) it casts a 9 x 16 grid of rays through the camera frame and writes:
  t, design_t, target_dist, near_frac (rays hitting closer than 40% of the target distance or 0.6 m),
  close_frac (rays hitting within 0.35 m: the camera is inside / touching something), top objects hit near.
A shot FAILS when close_frac > 0.05 or near_frac > 0.30 (a third of the picture is a foreground blob)."""
import sys, os, csv
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
A = sys.argv[sys.argv.index('--') + 1:]
out, a, b = A[0], float(A[1]), float(A[2]); step = float(A[3]) if len(A) > 3 else 0.1
import bpy
from mathutils import Vector
import scene as S, anim as AN, timeline as TL, toon as T

sc = S.build()
cam = T.O['cam']
rows = []
t = a
while t < b - 1e-6:
    AN.apply('A', t)
    dg = bpy.context.evaluated_depsgraph_get()
    loc, tgt, _ = AN._cam_at(TL.old(t))
    M = cam.matrix_world; O = M.translation.copy()
    tgt_d = max(0.5, (Vector(tgt) - O).length)
    fr = [M @ v for v in cam.data.view_frame(scene=sc)]        # tr, br, bl, tl
    tr, br, bl, tl = fr
    near = close = n = 0; names = {}
    for iy in range(16):
        for ix in range(9):
            u = (ix + 0.5) / 9; v = (iy + 0.5) / 16
            top = tl.lerp(tr, u); bot = bl.lerp(br, u); p = top.lerp(bot, v)
            d = (p - O).normalized()
            hit, hl, nrm, idx, obj, _m = sc.ray_cast(dg, O, d, distance=200.0)
            n += 1
            if not hit: continue
            dist = (hl - O).length
            if dist < 0.35: close += 1
            if dist < max(0.6, 0.4 * tgt_d):
                near += 1; names[obj.name] = names.get(obj.name, 0) + 1
    top = ' '.join(f'{k}:{v}' for k, v in sorted(names.items(), key=lambda kv: -kv[1])[:3])
    rows.append([round(t, 2), round(TL.old(t), 2), round(tgt_d, 2), round(near / n, 3), round(close / n, 3), top])
    t += step
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['t', 'design_t', 'target_dist', 'near_frac', 'close_frac', 'near_objects']); w.writerows(rows)
bad = [r for r in rows if r[4] > 0.05 or r[3] > 0.30]
print('AUDIT', len(rows), 'samples,', len(bad), 'blocked')
