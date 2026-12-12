"""Render + composite a few chosen real times at 25 % (quick check).  times from DEBUG_TIMES."""
import sys, os, json
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import bpy
import scene as S, anim as AN, post_modern as PM
TIMES = [5.13, 6.73, 10.69, 14.67, 18.01, 19.14, 22.32, 27.03, 27.6, 30.73, 38.52, 43.99, 47.57, 49.94, 51.69, 56.15, 67.99, 76.05, 77.4, 81.66, 82.7, 87.92, 90.68, 92.21, 103.37, 105.64, 107.6, 114.04, 115.45, 116.35, 130.61, 134.58, 145.14, 153.74, 166.51, 167.62, 170.41, 171.29]
import traceback
sc = S.build(); sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 4
W = json.load(open('words.json'))
os.makedirs('dbg', exist_ok=True)
for t in TIMES:
    try:
        AN.apply('A', t)
    except Exception:
        print('APPLY FAIL', t); traceback.print_exc(); continue
    p = os.path.abspath(f'dbg/raw_{t:06.2f}.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
    cap = ' '.join([w['w'] for w in W if w['s'] - 0.05 <= t <= w['e'] + 0.12][:2]).lower() or None
    PM.composite_frame(p, f'dbg/f_{t:06.2f}.jpg', t, caption_text=cap)
print('DEBUG DONE')
