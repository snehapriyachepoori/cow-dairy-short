"""Render + composite a few chosen real times at 25 % (quick check).  times from DEBUG_TIMES."""
import sys, os, json
ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
import bpy
import scene as S, anim as AN, post_modern as PM
TIMES = [5.13, 6.73, 7.6, 14.67, 30.0, 103.37, 104.5, 128.5, 130.61, 166.51, 167.62, 170.9]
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
