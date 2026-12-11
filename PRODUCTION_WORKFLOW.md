# End-to-end production workflow — "Cow manure is NOT waste" (US dairy, bru3D BUILD mode)

From the approved screenplay to a published, measured Short. This file is for you and for Antigravity. The copy-paste prompts for each stage are in `ANTIGRAVITY_PROMPTS.md`.

**What exists already:** `shot_plan.md` (the screenplay: world, cast, props, beat-by-beat table, camera keys, stickers, sound, checklist, sources) and `script.txt` (the 533-word voice-over).
**What this file adds:** every stage after that, with what goes in, what comes out, the tools, the checks, and the gate where you approve before moving on.

**The three skills, and what each one is used for here:**
- **build-it-right-shorts** (`OneDrive\Desktop\youtube\all skills\build-it-right-shorts`) = the base: the pipeline code (`scripts/`), the approved rabbit project to copy, the rules, the review tools.
- **bru3d-replica** (`…\all skills\bru3d-replica`) = real rigged cows and people, X-ray and exploded cutaways, colour rules, the 1440×2560 at 60 fps delivery spec.
- **visual-storytelling-2d-3d** (`…\all skills\visual-storytelling-2d-3d`) = the mute test, the 2D overlays (profit meter, calendars, graphs, thermometer) and the 4-layer sound design.

---

## 0. Decisions to lock before starting (your call; my suggestion is in bold)

| Decision | Options | Suggestion |
|---|---|---|
| Delivery size and frame rate | 1080×1920 at 30 fps (the proven rabbit standard) **or** 1440×2560 at 60 fps (the bru3d-replica spec) | **1440×2560 at 60 fps**, since you want no compromise. It is ~4× the render work of 1080p/30, so plan the cloud render for it (stage 13). |
| Cow models | Real rigged CC0 `.glb` cows (bru3d-replica) **or** the built-in toy `quadruped` (build-it-right) | **Rigged CC0 cows first.** Use the toy cow only if no model passes the 2-frame inspection test (stage 4). |
| Herd size on screen | All 200 animated **or** ~40 fully animated near the camera + the rest as instanced, simply animated cows | **40 hero/near cows + 160 instanced.** Every cow still moves (offset idle cycles); nobody sees the difference at phone size. |
| Voice | Kokoro `am_puck` (calm, US-sounding) **or** your own voice | **`am_puck` at ~3.4 words/s**, keeping the total ≤ 2:58. |
| Render location | GitHub Actions with 12–20 workers (public only during the render, then private: your usual way) **or** a Claude Code cloud session (one machine, repo stays private) | **GitHub Actions, 12–20 workers**, with the public window kept short and the checks in stage 13. **Never the laptop.** |
| Channel | SPH Builds | The subscribe pop-up is already planned at 143.9 s. |

---

## 0b. Your new tools (`scripts/nature.py`, added 11 Dec 2026): what this video uses
Your build-it-right-shorts skill now has `scripts/nature.py` (5 tool groups), `scripts/animal_look_test.py` and `references/animal-facts-mode.md`. They were made for the Animal Facts mode, but several are exactly what this farm video needs. **All of them are new and have NOT been rendered yet**, so they are tested first (stage 4).

| Tool | Use in this video? | Where and why |
|---|---|---|
| `N.load_animal(path, name, height, loc, face_deg, recolor)` | ✅ **YES, the main one** | Loads the rigged cow `.glb`/`.fbx`, scales it to real height, sets `z_foot_offset` (hooves ON the floor), adds weld + smooth, and gives Freestyle-only outlines (no spikes). `recolor` makes the Holstein, Jersey and Brown Swiss versions from one model. Also for the border collie, and the farmer/vet if they come as rigged models. |
| `N.play(root, t, [(clip, t0, t1), …])` | ✅ **YES** | Plays the model's own Walk / Eat / Idle clips as a **pure function of time** with 0.2 s crossfades (no NLA, no frame_set), so every render worker can render any frame on its own: perfect for the chunked 60 fps render. Code-keyed actions (slip, lie down, get up) layer on top. |
| `N.body_window` + `N.window_open` | ✅ **YES (2 beats)** | Replaces the lime-glass X-ray with a round window that irises open in the moving body (pink rim, closed cavity, never see-through): **the hip dislocation** (26.8 s) and **the rumen + cud tip** (171.9 s). |
| `N.tube_organ` + `N.flow`, `N.sac`, `N.liquid` + `N.fill` | ✅ **YES** | The rumen (sac + liquid) and the **cud bolus travelling up the oesophagus** (tube + flow). `N.flow` dots along a curve also show **milk moving through the milk line**, **gas in the gas pipe** and **slurry to the field**. `N.fill` raises the milk level in the pail and the bulk tank. |
| `N.setup_micro`, `N.clear_mat`, `N.focus_pull` (+ `N.strand_field` for a field of rods) | ✅ **YES (2 beats)** | **Microscope dives** for the two bacteria beats: milk bacteria doubling (117.9 s) and digester bacteria making gas (156.8 s). Micro sets are built far away (x = 500 and 520); the camera pushes in, a 3-frame white flash hides the jump, and focus racks on arrival, so it stays one continuous camera. `clear_mat` also gives the glass look for the pipe, plate cooler and tank cutaways. |
| `N.thermometer` + `N.therm_level` | ✅ **YES (2 beats)** | A **3D thermometer inside the scene** instead of a flat 2D one: the barn heat (climbs to 70 °F, drops to blue under the soakers) and the milk temperature (100 °F → 38 °F). |
| `N.snowfall` | ⚠️ maybe | Falling snow for the spring-thaw opening and the winter silage moment. It expects the snow particles made by `ice_world()`; use it only if it works without the full ice world, otherwise reuse its maths in a small helper. |
| `N.ice_world` | ❌ no | The farm is not polar. |
| `N.fur` | ❌ not needed | Holsteins have short coats; the toon look reads fine without strands, and it would slow the render with 200 cows. Optional only on Daisy's close-ups. |
| `N.skin_section`, `N.light_ray`, `N.penguin` / `waddle` / `flap` / `brood` | ❌ no | Nothing in this story needs them. |
| `N.STYLE` | `'ink'` | Keep the bru3D comic-ink look (our brand). |
| `animal_look_test.py` | ✅ **run it first** | Proves nature.py works in Blender 5.3 in the cloud before anything uses it. Then make a **`cow_look_test.py`** from it (stage 4). |

---

## 0c. Locked voice and voice dynamics (11 Dec 2026)
- **Script:** `script.txt` v3 (excited "inventor" style, 509 words). Older versions are kept as `script_v1_178s.txt` and `script_v2_505w.txt`.
- **Voice:** `python tts.py liam_puck 1.08 1.5` → `voice.wav` (142.4 s) + `words.json`. That's 70 % am_liam + 30 % am_puck at ONE steady pitch (+1.5 semitones). Changing the pitch per line made it sound like two different people, so that is switched off (`MOOD_PITCH = False`). Excited lines are faster and louder, punch lines are slower and get a beat before them.
- **Picture follows the voice:** `python make_energy.py` → `energy.json` (every line's start/end + mood). `anim.py` uses it for the camera speed between keys, arrival speed and stagger, impact shake and holds (screenplay section D0).
- **Stage 2 (voice) below is done.** Stage 3 re-times every screenplay row from `words.json`, because the old table times are for the 178 s voice.

---

## 1. Project setup (stage 0)
**Goal:** one clean project folder with everything the pipeline needs.

1. Create the project folder `cow_dairy_us/` and copy into it:
   - everything in `build-it-right-shorts/examples/rabbit_project/` (`timing.py`, `scene.py`, `anim.py`, `make_cues.py`, `CLOUD_RENDER.md`, `style.json`, `stickers.json`, `sfx.json`, `.gitignore`), to be adapted, never started blank;
   - everything in `build-it-right-shorts/scripts/` (`motion.py`, `toon.py`, `render.py`, `render_cloud.sh`, `post.py`, `mix.py`, `tts.py`, `sim_test.py`, `clip_audit.py`, `review.py`, `cut.py`, `make_cut.py`, `look_test.py`);
   - `build-it-right-shorts/assets/` (the Poppins font);
   - `shot_plan.md` and `script.txt` from this folder.
2. Folder layout:
```
cow_dairy_us/
  shot_plan.md  script.txt  PRODUCTION_WORKFLOW.md
  voice.wav  words.json                      (stage 2)
  timing.py                                  (stage 3)
  assets/models/  assets/textures/  assets/sfx/  assets/music/  assets/insets/   (stage 4)
  scene.py  rig_animals.py  actions_cow.py  actions_human.py  machines.py      (stages 5–6)
  anim.py  herd.py                           (stages 7–8)
  make_cues.py  stickers.json  sfx.json  style.json  mix.py  mix.wav           (stages 9–10)
  scripts…  CLOUD_RENDER.md  .github/workflows/ (only if you use GitHub Actions)
  frames_check/  frames/  final/  review/  out.mp4                             (stages 12–14)
```
3. Make a **private** GitHub repo and push. Never commit large rendered frames; `.gitignore` already skips them.

**Check:** `python timing.py` runs (with the rabbit's words for now), and `python sim_test.py` runs on the untouched rabbit project. This proves the copied pipeline works before you change anything.

---

## 2. Voice (stage 2)
**Goal:** `voice.wav` + `words.json` with exact word times.

1. `python tts.py am_puck 0.88`. It reads `script.txt` (one sentence per line) and writes `voice.wav` + `words.json`.
2. Read the printout. **Targets:**
   - **~3.3–3.5 words/s.**
   - **Total ≤ 178 s.** If longer, first shorten line 15 to "She needs twelve hours lying down.", then raise the speed a little (0.90).
   - **The pauses the screenplay needs are there:**
     - after "Rewind." ×2: ~1.2 s each, for the backwards replay;
     - after "Now the farm has everything.": ~1.5 s, for the beauty orbit and the subscribe pop-up;
     - after "It isn't.": ~0.4 s, for the beat.

     Add a pause by putting `...` at the end of that line, or by splitting the line, then remake.
3. Listen once, start to end. Words to listen for: "TMR" (should be "tee-em-ar"), "freestall", "Rewind", "digester". If one is mispronounced, spell it out phonetically in `script.txt` (for example "T. M. R.").

**Gate:** the voice sounds calm, no word is wrong, and the length is ≤ 2:58. ✅ You approve.

---

## 3. Timing (stage 3)
**Goal:** every event in the screenplay gets its real time from `words.json`.

1. In `timing.py`, write one `E[...]` entry per row of the screenplay, found with `w(word, after)`. Chain searches so repeated words resolve correctly ("Rewind" twice, "That's" ten times, "collar" twice). Key events:
```
E['put']=w('put')                E['sell']=w('sell')                E['dairy']=w('dairy')
E['hundred']=w('hundred')        E['thaw']=w('thaw')                E['mud']=w('mud')
E['soft']=w('soft')              E['pour']=w('pour')                E['percent']=w('percent')
E['drains']=w('drains')          E['name_slope']=w('slope',E['drains'])
E['smooth']=w('smooth')          E['scrape']=w('scrape')            E['icy']=w('icy')
E['slide']=w('slide')            E['down']=w('down',E['slide'])     E['dislocate']=w('dislocate')
E['rewind1']=w('Rewind')         E['grooves']=w('grooves')          E['grip']=w('grip')
E['boots']=w('boots')            E['hard']=w('hard')                E['twelve1']=w('twelve')
E['mattresses']=w('mattresses')  E['slips']=w('slips')              E['twice']=w('twice')
E['rewind2']=w('Rewind',E['twice'])  E['sand']=w('sand')            E['July']=w('July')
E['barn']=w('barn',E['July'])    E['oven']=w('oven')                E['seventy']=w('seventy')
E['turn']=w('turn',E['seventy']) E['roof']=w('roof',E['turn'])     E['fans']=w('fans')
E['lane']=w('lane')              E['sprinklers']=w('sprinklers')    E['picky']=w('picky')
E['wagon']=w('wagon')            E['augers']=w('augers')            E['hay2']=w('Hay',E['augers'])
E['corn']=w('corn',E['hay2'])    E['grain']=w('grain',E['corn'])    E['minerals']=w('minerals')
E['chop']=w('chop')              E['pile']=w('pile')                E['tractors']=w('tractors')
E['plastic']=w('Plastic')        E['tires']=w('tires')              E['month']=w('month')
E['sauerkraut']=w('sauerkraut')  E['parlor']=w('parlor')            E['cups']=w('cups')
E['sixty']=w('sixty')            E['bacteria']=w('bacteria')        E['law']=w('law')
E['cooler']=w('cooler')          E['tank']=w('tank',E['cooler'])    E['stirring']=w('stirring')
E['pregnant']=w('pregnant')      E['miss']=w('Miss')                E['collar']=w('collar')
E['walks']=w('walks',E['collar'])  E['pings']=w('pings')            E['everything']=w('everything',E['pings'])
E['manure']=w('manure')          E['tons']=w('tons')                E['waste']=w('waste')
E['isnt']=w("isn't")             E['scraper']=w('scraper')          E['sealed']=w('sealed')
E['gas']=w('gas')                E['engine']=w('engine')            E['electricity']=w('electricity')
E['cornfield']=w('cornfield')    E['feeds']=w('feeds')              E['digester']=w('digester')
E['cud']=w('cud')                E['eight']=w('eight')              E['vet']=w('vet')
E['loop']=w("that's",E['vet'])   END = WORDS[-1]['end'] + 0.3
REWINDS = [(E['dislocate']+1.3, 0.35, E['smooth']-0.2, 3.0),
           (E['twice']+2.2,    0.35, E['mattresses']-0.2, 3.0)]
```
2. Run `python timing.py`. Every event prints in order, there are no KeyErrors, and the rewinds land in the pauses.
3. **Write the real times into the `t` column of `shot_plan.md`** (replacing the estimates).

**Gate:** each action has room. If one doesn't (for example the barn rotation needs 0.9 s but the words give 0.6 s), add a pause in the voice and remake it. **Never squeeze the action.**

---

## 4. Assets: models, textures, inset pictures, sounds, music (stage 4)
**Goal:** every real thing in section C of the screenplay has a source, and every one passes a quick visual test.

### 4.1 Models (bru3d-replica rule: real rigged models for animals and people)
| Need | Where to look (free) | Check |
|---|---|---|
| **Rigged cow** with walk / eat / idle / lie clips | Quaternius (CC0 animal packs), Poly Pizza (CC0 / CC-BY), Sketchfab (filter: downloadable + rigged + animated; licence CC0 or CC-BY) | Real armature (legs, neck, head, tail); clips for at least walk + eat + idle; > 20 KB; not a Git-LFS pointer. **Re-texture** it as a Holstein (black-and-white patches, pink muzzle) and make Jersey and Brown Swiss variants by recolouring. **Remove horns** if the model has them. |
| **Rigged man** (farmer, hauler) and **woman** (customer, vet) | Quaternius (CC0 characters), Mixamo (free, royalty-free; auto-rig + motions: walking, carrying, crouching, pushing, picking up, texting, sleeping) | Per-slot materials checked (skin, hair, shirt, jeans, boots) so no black faces (bru3d-replica rule). |
| Barn swallows, border collie, cats, hawk | Quaternius / Poly Pizza | Rigged, or simple flap/walk loops. |
| Machines (ready-mix truck, skid steer, tractors, forage harvester, TMR wagon, milk tanker, pickup) | Poly Pizza, Sketchfab (CC0 / CC-BY), Quaternius vehicle packs | Wheels as separate pieces, so they can turn with distance. TMR augers, the plate cooler, the bulk tank, the parlor, the digester, stalls, headlocks and fans are **built in code** (they need cutaways and exact sizes). |
| Trees, grass, rocks, flowers, fences, hay bales | Poly Haven (CC0), Quaternius nature packs | Toon-shaded; fine grass in the `NOINK` collection. |
| Textures | Poly Haven / ambientCG (CC0): concrete, wet concrete, sand, gravel, mud, rusty steel, galvanised steel, red barn wood, corn leaves | |

**Licence log:** keep `assets/LICENSES.md` with every file, its source URL and licence. CC-BY items must be credited in the description.

### 4.2 Inset pictures
`boot_tread.png` (the black muck boot sole) and `sauerkraut_jar.png` (a mason jar of sauerkraut). Best: model both quickly in 3D and render them in the same toon look, so they match.

### 4.3 Sounds (the 4-layer plan from visual-storytelling)
Get them from **freesound.org (CC0 filter)** and the **YouTube Audio Library** (free for YouTube):
- **Foley:** cow moo, cow huff, chewing, panting, hoof steps on concrete / sand / mud, skid squeak, body thud, gate latch, pail squirts, glass bottle clink, cash-register ding.
- **Machines:** ready-mix drum, power trowel, skid steer, concrete groover, fans spinning up, sprinkler hiss, tractor, forage harvester, TMR auger churn, milking pulsator "tsh-tsh", compressor hum, truck back-up beeper, alley scraper scrape, generator start, electric hum.
- **Graphics:** pop, click, tick, ding, whoosh, VHS rewind whir, page flip, stamp thud, crack.
- **Ambience:** country morning, meltwater drips, cicadas, crickets, snow hush, rain.
- **Music:** one calm, warm loop (marimba / pizzicato, ~96 bpm, like bru3D), royalty-free (YouTube Audio Library).

### 4.4 Test the new tools first (cloud)
1. Run `animal_look_test.py -- OUT ink`. It makes 4 stills (penguin + body window, fur, microscope, skin slice). Fix any Blender 5.3 error in `nature.py` until all 4 render.
2. Make **`cow_look_test.py`** (copy `animal_look_test.py`) that renders, in the ink look:
   - the cow through `N.load_animal` at its real height, standing and mid-walk via `N.play`;
   - the Holstein / Jersey / Brown Swiss recolours side by side;
   - the **hip window** and the **rumen window** open, with the bolus dot on the oesophagus;
   - one **micro set** frame with bacteria and the focus pull;
   - the **3D thermometer** at 70 °F.
3. Send all the stills together.

**Gate (bru3d-replica "stop-and-source" gate):** every hero model renders in a **2-frame inspection test** in the cloud (front + 3/4 view, toon look). No black faces, no spikes, no horns, real markings. ✅ You approve the cow, the farmer and the machines.

---

## 5. Build the world (stage 5: `scene.py`, `machines.py`)
**Goal:** the whole farm built once, everything hidden or parked until its word, each structure as pieces on empties.

Build in this order (each is a function, all sizes from `shot_plan.md` A1):
1. **Terrain and surroundings:** rolling hills, pasture with the oak and white board fence, county road, farmhouse, old red barn, the two silos, grain bins, machine shed, round bales, farm stand, mailbox, power poles, woodlot, cornfields (instanced stalks that can grow), alfalfa, church steeple, neighbour farm. Foreground grass, clover, rocks and flowers everywhere (`NOINK`).
2. **Barn pivot:** one empty at the barn centre holding the slab, the stalls, the first closed barn and the cows during the rotation beat (0° = N–S, 90° = E–W).
3. **Slab** (with wet / glossy / icy / grooved material states), the slope line, and the grooves (a separate grooved-normal layer revealed behind the groover).
4. **Stalls:** 200 loops + neck rails + curbs on empties (one per stall, for the wave), mattresses (for the mistake), sand fill (a scale-in per stall).
5. **First closed barn** (walls, low roof, windows), then the **final barn**: trusses, roof sheets, open ridge, curtains, 24 fans, soaker line, headlocks, feed bunk, alley scrapers on cables, cross channel.
6. **Feed:** commodity shed, TMR wagon (tub with **cutaway augers + knives**), feed windrow (a scale-in strip).
7. **Bunker silo:** walls, a silage pile that can grow and compress, plastic sheet (**shape keys** for the drape: faster and steadier than a cloth sim), a tire grid (instanced), an end cutaway with a colour shift.
8. **Parlor building:** holding pen, double-8 herringbone rails, pit, 16 clusters (a **cutaway teat cup** with a liner that opens and closes), milk line with a cutaway section.
9. **Milk house:** plate cooler (cutaway, two counter-flowing streams), 3,000-gallon bulk tank (cutaway, agitator, display), compressor.
10. **Digester site:** reception pit, the ground **cutaway block** (soil layers, rocks, roots), the round tank + **inflating dome** (shape key), slow mixers, bacteria particles, gas pipe, genset container, glowing wires to the barn / parlor / house, storage lagoon, applicator rig.
11. **nature.py pieces:**
    - load every cow with `N.load_animal` (+ `recolor`);
    - the two **body windows** on Daisy (hip, left flank) with their organs: femur ball + socket; rumen `sac` + `liquid`; oesophagus `tube_organ`;
    - two **micro sets** at x = 500 (milk bacteria) and x = 520 (digester bacteria), using `clear_mat`;
    - two **3D thermometers** (barn post, milk pipe);
    - `tube_organ`-style flow curves along the milk line, gas pipe and slurry channel.
12. **2D-in-3D props:** compass rose, spirit level, ruler, `sign3d` signboards for the 10 part names + "TWO COW DAIRY".
13. Lights: sun on the camera side, `no_shadow()` on big floors and walls; **toon materials + ink** (`toon.py`). Use **Freestyle-only outlines on imported `.glb` models** (no solidify spikes, a bru3d-replica rule).

**Check:** `look_test.py` and a few **prop close-ups** in the cloud (barn, TMR cutaway, teat cup cutaway, plate cooler, digester cutaway). Every one must read as the real thing.

---

## 6. Action libraries (stage 6: `actions_cow.py`, `actions_human.py`)
**Goal:** every verb in the screenplay is a named action with wind-up → peak → settle.

1. **Cow actions** (screenplay B2): `walk, graze, eat_bunk, sort_feed, pant, sore_hoof, slip_split, get_up, get_up_slip, lie_down, chew_cud, refuse_lie, pace_heat, enter_parlor, low_head_sick`, plus always-on `idle` (tail swish, ear flick, chew, breathing).
   - Drive the model's own clips (walk, eat, idle, lie) with **`N.play(root, t, clips)`** from `nature.py`. It's a pure function of t with crossfades, safer than NLA for chunked workers.
   - Build the rest with bone keys in code.
   - **Real order matters:** lying down is **front knees first**; getting up is **rear end first** after a head lunge.
2. **Human actions** (screenplay B3): Mixamo clips where possible (walk, carry, push, crouch, sleep, phone), plus code-keyed hand placements (hands ON the pail, groover handle, cluster, phone).
3. **Machine moves** (screenplay B4): drum spin, auger spin, pulsator 1 Hz, agitator, fans, scraper crawl, dome inflate, wheels turning with distance.

**Gate:** one **close-up test frame per action** at its peak (about 15 cow + 10 human), rendered in the cloud and sent as a sheet. ✅ You approve before keying the whole video.

---

## 7. Animate (stage 7: `anim.py`, `herd.py`)
**Goal:** every frame is a pure function of time. Nothing is keyframed by hand.

1. **Actor keys + action windows** for Daisy, Rosie, the farmer, the customer, the hauler and the vet: `DAISY = [K(t, x, y, mode, hd), …]`, `DAISY_ACTS = [(E['slide'], E['down']+0.6, 'slip_split'), …]`, with hold keys around every action.
2. **The herd (`herd.py`):**
   - ~40 near-camera cows get full rigs; ~160 are instanced, each with an offset idle cycle.
   - Their positions follow the story:
     - the drop waves in the field;
     - the block on the slab;
     - 4 rows in the stalls;
     - the headlocks at feeding;
     - 16 at a time in the parlor;
     - lying in sand at night.
   - Every cow moves within 3 s.
3. **Solver** (`solid-and-real.md` + `solver_example.py`): `ground(x, y, t)` follows the slab growth, sand fill and rotation. Bodies are kept out of loops, rails, walls and each other (≥ 0.38 m apart). Use bru3d-replica's `z_foot_offset` for imported models so hooves are ON the surface. **During the barn rotation, the cows are children of the barn pivot.** **The alley scraper:** cows lift a hoof and step over the blade as it passes.
4. **nature.py animation, every frame:**
   - `N.play` for the cow clips;
   - `N.window_open` on "dislocate" and on "eight hours";
   - `N.flow` for the cud bolus, milk, gas and slurry;
   - `N.fill` for the pail and tank levels;
   - `N.therm_level` for both thermometers;
   - `N.focus_pull` + a 3-frame white flash for each micro dive.
5. **`set_state(t, st)`:** each part's ghost window → arrival move (`grow / fly_in / swing_up / pop / drop + dust`, 0.25–0.35 s, 0.05–0.15 s apart), material states (wet / icy / grooved), seasons, weather, the sun arc, the rotation, cutaways and X-rays, dome inflation, glowing wires, corn growth.
6. **Rewinds:** `st = M.rewind_time(t, REWINDS)`. The world uses `st`, the camera uses `t`.
7. **`world(t)`:** clouds, leaves, corn, swallows, the dog, cats, the hawk, passing trucks.

---

## 8. Camera (stage 8)
1. Type in the camera keys from `shot_plan.md` section E as `CAM = [C(E[...], loc, target, lens), …]`, keyed to the real event times.
2. **Re-aim every key at where the actor actually IS** at that time (read the actor keys).
3. `python sim_test.py`: **0 errors, max camera speed < 6 m/s**, few near-stops, and the last frame = frame 1.

---

## 9. Cues and 2D overlays (stage 9: `make_cues.py` → `stickers.json`, `sfx.json`, `style.json`)
1. **Stickers** from section F of the screenplay, all from `E[...]` times:
   - the `count` "parts N/10";
   - 11 yellow `label`s;
   - `tag`s with **US units**;
   - `cross` / `check`, `danger`, `pause` + `rewind`, `ff`, `inset`, `vs`, `arrow`, `subscribe`;
   - the **$ profit meter** as a `bar`, with its ▲ / ▼ moves keyed beat by beat.
2. **New overlay kinds** this video needs, so add them to `post.py` if missing:
   - the **2D thermometer**;
   - the **21-day calendar strip** with a red 12-hour window;
   - the **activity graph** line;
   - the **phone rumination bar chart**;
   - the **12-month calendar ring**;
   - the **24-hour lying ring**;
   - the **"Grade A ≤ 45 °F in 2 h" rule card**;
   - the **dotted circular loop arrow** around the farm.

   Each is a small drawing function that takes progress 0–1.
3. **`style.json`:**
   - `mode: build`;
   - grades: thaw, frost, heat, night-lights, night, golden, plus winter for the silage beat; each eases over 0.4 s;
   - `music_in` = the first "But" (≈ 7.4 s), `music_gain` ≈ 0.45, a music drop-out window on "It isn't." (0.6 s).
4. **Captions:** 1–2 lowercase words in the lower third, from `words.json`.

---

## 10. Sound mix (stage 10: `mix.py` → `mix.wav`)
Layers (visual-storytelling's 4-layer plan + the build-it-right rules):
1. **Voice**, untouched.
2. **Foley + machines**: quiet (−18 to −24 dB), on their action times from `sfx.json`.
3. **Graphics sounds** (pop, tick, ding, whoosh, rewind, stamp): quiet.
4. **Music**: in at the first "But", very quiet, ducked under the voice, drops out 0.6 s on "It isn't.", fades out at the end.

Plus the **ambience bed from 0 s**, changing with the seasons.
**Check:** `python mix.py`. The mix length should equal the voice + 0.3 s. Then listen once with headphones and once on a phone speaker.

---

## 11. Local checks before the cloud (stage 11, laptop, NO Blender)
- `python timing.py`: events in order.
- `python make_cues.py`: sticker counts (≤ 2 on screen at once except the meter and count).
- `python mix.py`.
- `python sim_test.py`: every frame runs, 0 errors, camera < 6 m/s.
- Go down the **every-thing-on-its-moment** list (screenplay rows): each noun built, hidden until its word, arriving with a move; each verb an action; each has a sound and is in a camera key.
- Push to the private repo with `CLOUD_RENDER.md` updated for this project (title, size/fps, chunking, the test-frame times below).

---

## 12. Cloud test frames (stage 12) — THE big gate before the full render
1. **Fix Blender errors** (the code has never run in Blender until now).
2. `python clip_audit.py -- 0.1`: **TOTAL pairs = 0** (no hoof in a floor, no body in a loop, rail, wall or another cow).
3. **Render ~45 test frames, post-processed** (stickers, captions, grades). One every ~4 s, plus every special moment. Suggested times, to be moved to the real event times:
   - **0–60 s:**
     - 0.0 frame 1;
     - 3.9 dairy label;
     - 8.6 the herd drop;
     - 12.5 sore hoof;
     - 15.0 slab growing;
     - 18.3 floor slope;
     - 25.0 slip;
     - 27.3 hip body window;
     - 29.5 mid-rewind;
     - 31.0 groover;
     - 35.6 boot inset;
     - 40.5 won't lie;
     - 45.6 stall wave;
     - 48.0 mattress slip;
     - 50.0 vs bars;
     - 54.5 sand + lying.
   - **60–130 s:**
     - 59.5 oven;
     - 61.0 panting;
     - 64.6 mid-rotation;
     - 67.0 open barn;
     - 69.0 fans;
     - 72.0 soakers;
     - 77.8 sorting;
     - 81.2 TMR cutaway;
     - 86.5 windrow;
     - 92.4 harvester;
     - 94.8 packing;
     - 97.5 tire grid;
     - 100.5 bunker cutaway;
     - 101.8 sauerkraut inset;
     - 109.8 parlor;
     - 112.2 teat cup cutaway;
     - 118.2 bacteria (micro set, after the flash);
     - 123.5 plate cooler;
     - 126.8 bulk tank display.
   - **130–178 s:**
     - 130.9 calendar;
     - 133.8 night pacing;
     - 137.5 collar graph;
     - 139.8 phone alert;
     - 143.0 beauty orbit;
     - 144.5 subscribe;
     - 148.0 manure mountain;
     - 151.0 WASTE stamp;
     - 154.0 scraper;
     - 157.0 bacteria in the digester (micro set);
     - 159.0 dome;
     - 162.5 farm lights up;
     - 165.8 loop arrow;
     - 167.4 digester label;
     - 172.5 rumen body window;
     - 174.5 vet;
     - 177.7 last frame (must equal frame 1).
4. Send **every frame labelled with its time + a contact sheet**, next to `examples/final_beehive_v2_contact_sheet.jpg`, and check them against `references/youtube-simulator-review.md`:
   - readable in 1 s at phone size;
   - subject ≥ 1/4 of frame;
   - no lime wall;
   - nothing blank;
   - stickers visible;
   - captions in the lower third.
5. Fix, re-render only the changed frames, and send again.

**Gate:** ✅ You approve every frame. **No full render before this.**

---

## 13. Full render (stage 13)
- **Size and length:** 1440×2560 at 60 fps → **~10,680 frames** for 178 s. (1080×1920 at 30 fps would be ~5,340 frames, each about half the pixels.)
- **Chunking** (bru3d-replica): split the frames into ~60 contiguous chunks (~178 frames each) and run many in parallel. Each worker renders its frames, runs `post.py` on them, and encodes its chunk to a near-lossless H.264 segment (`crf 13`, 1-second GOP). At the end, the segments are joined with `-c copy` and `mix.wav` is muxed once.
- **Where to render:**
  - **GitHub Actions with 12–20 parallel workers (the way Antigravity already does it): recommended for this video.**
    - A **private** repo on a free plan only includes ~2,000 Actions minutes a month, so your past renders ran with the repo **public during the render and switched back to private afterwards**. That works.
    - **While it is public, anyone can see and copy everything in it:** code, voice, models, the screenplay, and the Actions logs. Anyone who forks it keeps their copy even after you switch back.
    - **Before going public:** no secrets, tokens or keys in the repo or its history; only assets whose licence allows redistribution (CC0 / CC-BY with credit); nothing you want to keep private.
    - **Keep the public window short.** Flip it public only when the approved test frames are in and the workflow is ready. Flip it private the moment the last job finishes and `out.mp4` is downloaded: `gh repo edit OWNER/REPO --visibility private --accept-visibility-change-consequences`.
    - GitHub's Actions terms expect the compute to serve the repo's own project. Rendering this project's own video from its own code has worked for you so far, but it is your account, so keep it to that.
    - **Workers and chunk size (no compromise on quality, time is not a problem):**
      - Use **20 parallel jobs** (`max-parallel: 20`, the free plan's limit).
      - **GitHub stops any single job after 6 hours**, so a chunk must never get near that. Size chunks to take about **2–3 hours each**. Measure the seconds per frame on the test frames, then:
        chunk frames = 2.5 h × 3600 ÷ seconds per frame (e.g. 120 s/frame → 75 frames per chunk → about 140 chunks for 10,680 frames).
      - All chunks go in the matrix. GitHub runs 20 at a time and starts the next one as each finishes. One matrix can hold at most 256 jobs, so more than that means two workflow runs.
      - Each chunk uploads its finished segment as an artifact straight away, so a failed or timed-out chunk is re-run alone and nothing is lost.
      - **Expected time:** 1440×2560 at 60 fps is about 10,700 frames, much heavier than the usual 1080p/30 videos. With 20 workers expect **roughly 10–24 hours**, depending on the real seconds per frame. Antigravity's usual 4–5 hours was for lighter videos; this one has 200 cows, two microscope sets and big cutaways. That's fine: it is never sped up by lowering size, fps, samples or detail.
  - **Claude Code cloud session** ("Default" environment, Sonnet): works with the repo kept private, but it is one machine, so 1440p at 60 fps would take days. Use it as the backup.
- **Settings must match the test frames exactly:** the same Freestyle line width scaled to 1440 wide (~2.0–2.3 px) and the same caption size scaled to the width.

---

## 14. Review gate (stage 14)
1. `python review.py out.mp4`, every line PASS:
   - format 1440×2560 at 60 fps;
   - 0 % duplicate frames;
   - no camera brakes;
   - stickers visible;
   - voice sync and audio offset ~0 ms;
   - no too-dark frames;
   - the contact sheet in `review/contact_sheet.jpg`.
2. **YouTube simulator pass:**
   - watch it on a phone, full screen, three times: once with sound, **once muted (the mute test)**, once looking only at the cows (nothing passes through anything);
   - check the loop: the last frame flows into frame 1.
3. **Facts pass:** every number on screen matches `shot_plan.md` section I.
4. **Too long or sagging?** Cut whole off-title steps on silent gaps with `cut.py` + `make_cut.py` (no new voice). The first candidate is the bunker silo's "keeps all year" winter shot.

**Gate:** ✅ You watch `out.mp4` and approve.

---

## 15. Packaging and upload (stage 15)
- **Title:** "Cow manure is NOT waste". Keep it short; it shows on the Shorts shelf.
- **Thumbnail / cover frame:** the WASTE stamp cracking on the manure mountain with the green digester dome and the lit farm behind (pick the frame in the app; Shorts use a frame from the video).
- **Description:**
  - first line: "How a real 200-cow dairy should be built, from mud to methane.";
  - then the sources from `shot_plan.md` section I;
  - then credits for any CC-BY models and sounds (`assets/LICENSES.md`).
- **Hashtags (3–5):** #dairyfarm #cows #farming #howitsmade #shorts.
- **Pinned comment:** a question that invites answers, e.g. "Farmers: sand or mattresses in your freestalls?" (this one will start debate).
- **Upload time:** when your US viewers are online. Check **YouTube Studio → Analytics → Audience → "When your viewers are on YouTube"**.
- **Settings:** made for kids = No; a category such as Education. For the "altered or synthetic content" question, read YouTube's current rule. Clearly animated cartoon content usually doesn't need the label, but check it.

---

## 16. After upload (stage 16): measure and learn
- **After 1 hour, 24 hours and 7 days**, open Studio → this Short. Note:
  - "Viewed vs swiped away";
  - average percentage viewed (above 100 % means loops);
  - the retention graph.
- **Find the drop points:** where the retention graph falls, note the time and the beat. That beat is the lesson for the next video (too slow? unclear picture? off-title?).
- Write 3 lines into the skill's lessons list (like the rabbit and beehive lessons), so the next video starts better.
- If one stretch clearly loses people, make a tighter cut with `cut.py` and test it as a new upload only if the first one stalls.

---

## 17. Quality gates in one table
| # | Gate | Pass when |
|---|---|---|
| 1 | Screenplay | you approve `shot_plan.md` |
| 2 | Voice | calm, correct words, ≤ 2:58, pauses in place |
| 3 | Timing | every action fits its words |
| 4 | Assets | the 2-frame inspection test passes for every hero model |
| 5 | Actions | a close-up frame of every action looks real |
| 6 | Local | `sim_test.py` 0 errors, camera < 6 m/s |
| 7 | Solid | `clip_audit.py` TOTAL pairs = 0 |
| 8 | Test frames | you approve all ~45 frames + the contact sheet |
| 9 | Final | `review.py` all PASS + phone watch + mute test + facts |
| 10 | Upload | title, cover frame, description with sources and credits |

## 18. Risks for THIS video and how to avoid them
| Risk | Fix |
|---|---|
| 200 rigged cows too heavy | 40 rigged near the camera + 160 instanced with offset cycles; lower detail far away. |
| Barn rotation looks fake or cows slide | Parent everything on the slab to one pivot; ease in-out over 0.9 s; film from 30 m high so it reads like a clock hand. |
| Plastic sheet cloth sim jitters | Pre-made shape keys for the drape, no live sim. |
| Ghosts of 200 stalls make a lime wall | Ghost one stall row only, filmed along the row from above; the rest arrive without ghosts. |
| nature.py has never been rendered | `animal_look_test.py` + `cow_look_test.py` in the cloud before any scene code uses it (stage 4.4). |
| A micro dive feels like a cut | Push in until the subject fills the frame, a 3-frame white flash, the same speed and direction on the other side, and the same trick back out (animal-facts-mode.md). |
| Body windows / cutaways hide what they show | One cutaway at a time, the camera side-on, the active part glowing, everything else dimmed. |
| Too many stickers at once | Max 2 besides the meter and the count; move a tag to the next beat if needed. |
| The voice runs long | Shorten line 15 first, then speed 0.90; never cut an action short. |
| Mispronounced words | Spell them phonetically in `script.txt` and remake. |
| Cloud minutes or time run out | Chunked, resumable render on 12–20 Actions workers; a failed chunk is re-run alone. |
| Repo left public | Flip it to private as the very last step of the render job, and check its visibility afterwards (`gh repo view --json visibility`). |
| A wrong fact in the comments | Every number has its source in section I; keep the careful wording ("about", "up to"). |
