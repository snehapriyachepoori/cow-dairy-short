# Antigravity prompts — "Cow manure is NOT waste" (copy one at a time, in order)

Give Antigravity the project folder `cow_dairy_us/` with `shot_plan.md`, `script.txt` and `PRODUCTION_WORKFLOW.md` inside it, plus access to `OneDrive\Desktop\youtube\all skills\` (the three skills).
**Send one prompt, check its gate, then send the next.** Never let it jump to the full render.

---

### PROMPT 0 — Read and set up
```
Read these fully before doing anything:
1. cow_dairy_us/shot_plan.md (the approved screenplay: THE source of truth)
2. cow_dairy_us/PRODUCTION_WORKFLOW.md (the stages and gates)
3. all skills/build-it-right-shorts/SKILL.md and references/production-workflow.md, solid-and-real.md, youtube-simulator-review.md
4. all skills/bru3d-replica/SKILL.md and all 9 references
5. all skills/visual-storytelling-2d-3d/SKILL.md

Rules that win over anything else:
- The screenplay is fixed. Every word -> its action/part ON that word. Do not invent, skip or reorder beats.
- Never run Blender or any render on this laptop. Laptop = code, voice, timing, sim_test only. All Blender work runs in the cloud.
- The GitHub repo stays PRIVATE, except during the full render in Prompt 9 (public for the render only, private again right after).
- Where the skills disagree, build-it-right-shorts' production workflow wins, except: rigged CC0 models (bru3d-replica) for cows and people, and the delivery spec 1440x2560 at 60 fps.

Then do Stage 0 of PRODUCTION_WORKFLOW.md: create the project folder layout, copy examples/rabbit_project/* and scripts/* and assets/ from build-it-right-shorts, create a private GitHub repo, and run timing.py and sim_test.py on the untouched rabbit files to prove the pipeline works. Report what you copied and the two command outputs. Stop there.
```

### PROMPT 1 — Voice
```
Stage 2 is DONE and locked: voice.wav (142.4 s) + words.json were made with
  python tts.py liam_puck 1.08 1.5     (the project's own tts.py: am_liam + am_puck blend, one steady pitch)
Do NOT remake the voice unless I change script.txt. Then run: python make_energy.py -> energy.json (mood + time of every line).
Read shot_plan.md section D0: the camera, arrivals and action follow each line's mood (excited = faster + shake, strong = ease to a stop and hold).
```

### PROMPT 2 — Timing
```
Stage 3. Write timing.py for this video from words.json, using the E[...] event list in PRODUCTION_WORKFLOW.md stage 3 (chain w(word, after) so repeated words resolve), plus REWINDS for the two rewinds.
Run it and print every event in order.
Then update the t column of every row in shot_plan.md with the real times.
List any action whose words give it less time than it needs (barn rotation 0.9 s, stall wave 1.0 s, tire grid 1.0 s, slip+fall 1.4 s, every arrival 0.25-0.35 s). Do not squeeze them: propose where to add a pause in the voice. Stop.
```

### PROMPT 3 — Assets + inspection test
```
Stage 4. Source every model, texture, inset, sound and music track in PRODUCTION_WORKFLOW.md stage 4 and screenplay section C.
- Rigged cow .glb (CC0 or CC-BY) with walk / eat / idle clips; retexture as Holstein (+ Jersey and Brown Swiss recolours); no horns.
- Rigged man + woman (Quaternius CC0 or Mixamo); check every material slot (no black faces).
- Machines from Poly Pizza / Sketchfab (wheels separate). Build the TMR augers, teat cup, plate cooler, bulk tank, parlor, stalls, headlocks, fans and digester in code.
- Sounds from freesound.org (CC0 only) and the YouTube Audio Library; one calm ~96 bpm marimba/pizzicato music loop.
Write assets/LICENSES.md (file, URL, licence) for everything.
NEW TOOLS: use scripts/nature.py (read references/animal-facts-mode.md + PRODUCTION_WORKFLOW.md section 0b): load every cow with N.load_animal (+ recolor for the 3 breeds), play clips with N.play. In the CLOUD first run animal_look_test.py -- OUT ink and fix any Blender 5.3 errors in nature.py; then write cow_look_test.py (cow standing + mid-walk, 3 breeds, hip window + rumen window with the cud dot, one micro set with bacteria + focus pull, 3D thermometer at 70 F) and send those stills too.
Then in the CLOUD: render the 2-frame inspection test (front + 3/4, toon look) for the cow (3 breeds), the farmer, the customer, the vet, and every vehicle. Send me the sheet. Stop for my approval.
```

### PROMPT 4 — Build the world
```
Stage 5. Write scene.py and machines.py following PRODUCTION_WORKFLOW.md stage 5 in that order, with every size from shot_plan.md section A1 and every look from section C.
Everything is built once, hidden or parked until its word; each structure is pieces on empties so they can arrive one by one; the barn, slab, stalls and cows sit on one barn pivot for the 90-degree rotation.
Toon materials + ink from toon.py; Freestyle-only outlines on imported .glb models; fine grass in NOINK; no_shadow() on big floors and walls.
In the CLOUD: run look_test.py and render close-ups of the barn, TMR cutaway, teat-cup cutaway, plate cooler, bulk tank cutaway and digester cutaway. Send them. Stop.
```

### PROMPT 5 — Action libraries
```
Stage 6. Write actions_cow.py and actions_human.py with every action in screenplay sections B2 and B3 as a named action (wind-up -> peak -> settle), using the model's own clips via NLA strip_time where they exist and code-keyed bones for the rest.
Real order: lie_down = front knees first; get_up = head lunge, rear end first.
Machine moves from B4 in machines.py.
In the CLOUD: render one close-up frame per action at its peak (about 15 cow + 10 human). Send the sheet. Stop for my approval.
```

### PROMPT 6 — Animate + camera
```
Stages 7 and 8. Write anim.py and herd.py:
- actor keys + action windows for Daisy, Rosie, the farmer, customer, hauler and vet, every action starting on its E[...] word, hold keys around every action;
- the herd: ~40 rigged near-camera cows + ~160 instanced with offset idle cycles, following the story positions in PRODUCTION_WORKFLOW.md stage 7; every cow moves within 3 s;
- the solver (solid-and-real.md + solver_example.py) with z_foot_offset for imported models; cows parented to the barn pivot during the rotation; cows step over the alley scraper;
- nature.py every frame: N.play (cow clips), N.window_open (hip on "dislocate", rumen on "eight hours"), N.flow (cud bolus, milk, gas, slurry), N.fill (pail, tank), N.therm_level (both thermometers), N.focus_pull + 3-frame white flash for the two micro dives;
- set_state(t, st) for every ghost and arrival move, material state, season, weather, rotation, cutaway, X-ray, dome inflation, glowing wires, corn growth; rewinds via M.rewind_time;
- world(t) for everything that always moves;
- the camera keys from shot_plan.md section E, re-timed to E[...] and re-aimed at where each actor IS.
Run python sim_test.py on the laptop (no Blender): report errors (must be 0), max camera speed (must be < 6 m/s), near-stopped frames, and confirm the last frame's camera = frame 1. Stop.
```

### PROMPT 7 — Cues, overlays and mix
```
Stages 9 and 10. Write make_cues.py -> stickers.json, sfx.json, style.json from E[...] times, following screenplay section F (US units) and the beat tables: count parts N/10, 11 labels, tags, cross/check, danger, pause+rewind, ff, inset (boot tread, sauerkraut), vs bars, arrows, subscribe at the pause after "Now the farm has everything.", and the $ profit meter as a bar with its up/down moves per beat.
Add the new overlay kinds to post.py if missing: thermometer, 21-day calendar strip, activity graph, phone rumination chart, 12-month ring, 24-hour lying ring, Grade-A rule card, circular loop arrow.
style.json: mode build, grades (thaw, frost, heat, night-lights, night, golden, winter), music_in at the first "But", music_gain about 0.45, a 0.6 s music drop-out on "It isn't."
Run make_cues.py and mix.py; report the sticker count per second (max 2 besides meter + count) and the mix length (voice + 0.3 s). Stop.
```

### PROMPT 8 — Push + cloud test frames (the big gate)
```
Stages 11 and 12. Push everything to the private repo with CLOUD_RENDER.md updated for this project (1440x2560, 60 fps, chunked render, the test-frame times).
In the CLOUD, in order:
1. Fix every Blender error.
2. python clip_audit.py -- 0.1 until TOTAL pairs = 0.
3. Render the ~45 test frames listed in PRODUCTION_WORKFLOW.md stage 12 (moved to the real event times), post-processed (stickers, captions, grades), at full 1440x2560.
4. Send me EVERY frame labelled with its time + a contact sheet, compared against build-it-right-shorts/examples/final_beehive_v2_contact_sheet.jpg, with your own check of each frame against youtube-simulator-review.md (readable in 1 s, subject >= 1/4 of frame, no lime wall, nothing blank, stickers visible, captions in the lower third, nothing passing through anything).
Do NOT start the full render. Wait for my approval and fix lists.
```

### PROMPT 9 — Full render (GitHub Actions, 12–20 workers, public only during the render)
```
Stage 13 (only after I approved every test frame).
Before starting, tell me the frame count, the seconds per frame measured on the test frames, the number of workers (12-20, max-parallel), and the expected finish time.
Before making the repo public, check and report: no tokens, keys or secrets in any file or in the git history; every asset's licence allows redistribution (assets/LICENSES.md). If anything fails, stop and tell me.
Quality is never lowered to save time (same size, fps, samples and detail as the approved test frames). It may take a day or more; that is fine.
Use 20 parallel jobs (max-parallel: 20). GitHub kills any job after 6 hours, so size each chunk to about 2-3 hours: chunk frames = 9000 / seconds-per-frame from the test frames. Put all chunks in the matrix (max 256 jobs per run; split into two runs if more). Each chunk uploads its segment as an artifact as soon as it is done.
Then: make the repo public, run the GitHub Actions render: 1440x2560 at 60 fps in those contiguous chunks; each job runs post.py and encodes its segment (crf 13, 1-second GOP); a final job joins with -c copy and muxes mix.wav once. Settings must match the approved test frames exactly. A failed chunk is re-run alone.
As soon as the last job finishes and out.mp4 is downloaded, make the repo PRIVATE again:
  gh repo edit OWNER/REPO --visibility private --accept-visibility-change-consequences
and confirm with gh repo view --json visibility.
No progress messages during the render. Message me only when out.mp4 is ready and the repo is private again, or if a decision is blocked.
```

### PROMPT 10 — Review + deliver
```
Stage 14. Run python review.py out.mp4 and report every line (all must PASS: format 1440x2560 at 60 fps, 0 % duplicates, no camera brakes, stickers visible, voice sync / audio offset ~0 ms, no dark frames) + review/contact_sheet.jpg.
Check every on-screen number against shot_plan.md section I.
Send me out.mp4 and the contact sheet. If anything sags or runs long, propose a cut with cut.py + make_cut.py on silent gaps (no new voice).
```

### PROMPT 11 — Packaging
```
Stage 15. Write the upload pack: the title "Cow manure is NOT waste"; the best cover-frame time (WASTE stamp cracking with the digester behind); the description (one line + all sources from shot_plan.md section I + CC-BY credits from assets/LICENSES.md); 3-5 hashtags; a pinned comment question ("Farmers: sand or mattresses in your freestalls?"). Save it as UPLOAD.md.
```
