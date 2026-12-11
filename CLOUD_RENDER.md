# Cloud render: "These cows pay the farm's electric bill" (US dairy, bru3D BUILD mode)

Blender 5.3 is the Python package `bpy`: run every script with `/opt/bvenv/bin/python script.py -- args`
(never `blender.exe`). Never render on the user's laptop.

## CURRENT TASK (replaces everything below): COW LOOK GATE in the bru3D comic-ink look
The user REJECTED the rich/toy 3D look and the imported Quaternius models. The look is the bru3D comic-ink look
from the toolset ONLY: `toon.py` (`setup_render`, `toon`, `ink`, `sphere`/`cyl`/`box`, `noink`) + `motion.py`
(`walk`, `graze`, `idle`) + the new code-built cow `cow_kit.py`. Revert any toy/rich-look edits to `toon.py`,
`nature.py` or `farm.py` (`git checkout 28a3062 -- toon.py nature.py` if they changed). Then:
```
/opt/bvenv/bin/python cow_ink_test.py -- look_cow_ink 0.5
```
Fix only Blender 5.3 API errors (minimal). Check: no horns, Holstein black patches on white, Jersey fawn, Brown
Swiss grey; hooves on the grass; even dark outlines; bright friendly colours. Send all 6 stills, then stop and wait.

## (old) LOOK GATE 1
```
/opt/bvenv/bin/python animal_look_test.py -- look_nature ink 0.5     # proves nature.py works in Blender 5.3
/opt/bvenv/bin/python cow_look_test.py -- look_gate1 0.5             # the cast in the A0 look
```
1. Fix any Blender 5.3 API error in `nature.py`, `farm.py`, `toon.py` or the test scripts until every still renders.
   Keep fixes minimal and commit them to this repo.
2. Look at every still yourself first. Check: the cows have NO horns; Holstein black-and-white patches,
   Jersey fawn, Brown Swiss grey-brown; hooves ON the ground (not sunk, not floating); the farmer's colours are
   faded green cap, denim shirt, jeans, black boots (if the slot mapping in `farm.farmer()` is wrong, fix the
   mapping); bold warm-dark outlines on everything; soft pastel world (shot_plan.md section A0).
3. Send ALL stills to the user (the 4 nature stills + 1_wide, 2_close, 3_herd) with a short note of what you fixed.
4. Then STOP and wait for the user's approval. Do not build or render anything else.

## Later stages (not now)
Test frames and the full render follow PRODUCTION_WORKFLOW.md stages 12-13 (1440x2560, 60 fps, chunked).
