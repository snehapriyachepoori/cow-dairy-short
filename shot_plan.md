# COW MANURE IS NOT WASTE — Screenplay (bru3D BUILD mode, business-style US dairy farm)

> **Format:** vertical 9:16 Short · **length ≈ 2:58** (YouTube Shorts limit is 3:00) · 533 words of voice-over · one continuous camera, no cuts · comic-ink bru3D look · calm voice (`am_puck`, ~3.4 words/s) · **US audience: US farm, US facts, US units (°F, inches, gallons, tons, $).**
> **The story in one line:** two cows in a pasture become a modern 200-cow American dairy business. Each "usual way" shows its upside and then its problem, a modern tool fixes it, and the manure everyone thinks is waste ends up powering the farm and feeding the corn.
> **Title (names the last surprising step):** **Cow manure is NOT waste**
> Other titles: *Why dairy barns face east to west* · *Never put mattresses in your freestalls* (stronger hook, but mattresses are widely used, so expect pushback in the comments) · *How a 200-cow dairy should really be built*

**How to read this file.** Section A is the world. Section B covers the characters and their actions, and section C the props and parts. **Section D is the screenplay**: every row is one word or phrase → what the viewer SEES at that moment, plus the camera, stickers and sound. Section E lists the camera keys, F the stickers, G the sound, H the rules checklist and the mute test, and I the facts and sources.

**Times** are estimated at 3.4 words/s. After the voice is made (`words.json`), move every row to its real word time. **The picture follows the words, never the other way round.** If an action needs more time than its words give, add a pause in the voice; never rush the action. **If the final voice runs past 2:58, shorten line 15 to "She needs twelve hours lying down."**

**Units:** the voice-over and stickers use US units. The layout below is in **metres** because that is what the 3D build uses (1 m ≈ 3.3 ft).

---

## A. THE WORLD

### A1. Place, scale and layout (top view, metres)
A big family dairy in the rolling Midwest countryside (Wisconsin feel). **Origin = centre of the finished barn. +X = east, +Y = north, Z = up.** Real-world scale everywhere: a Holstein is ~1.5 m (58 in) at the hips and ~2.4 m long, a man ~1.8 m.

```
                               N (+Y)
     alfalfa field, wooded hills, neighbour farm with a silo on the hill
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ BUNKER SILO (-75..-45, 25..43)   COMMODITY SHED + TMR WAGON (-60..-45, 15..22)   │
 │                                                                               │
 │ CORNFIELDS   ┌────────── FREESTALL BARN (-35..35, -14.25..14.25) ──────────┐ PARLOR BUILDING │
 │ (x < -80)    │ back alley │ stalls ▷◁ stalls │ feed alley │ headlocks        │ holding 38..44  │
 │              │ ══════ DRIVE-THROUGH FEED LANE (centre) ══════              │ parlor  44..52  │
 │ RECEPTION    │ headlocks │ feed alley │ stalls ▷◁ stalls │ back alley        │ milk house 52..56 │
 │ PIT (-38, 0) └──────────────────────────────────────────────────────────────┘  driveway y=0 → │ ROAD x = 78
 │                                                                               │
 │ DIGESTER tank (-20, -40) r 10 m · ENGINE container (-5, -38)                  │  OAK TREE (60, -40)
 │ STORAGE LAGOON (-60..-35, -65..-50)                                           │  PASTURE (40..75, -55..-20)
 │ cornfields south (y < -70)                       OLD RED BARN (45, -58) · FARMHOUSE (62, -60) · FARM STAND (76, -42)
 └───────────────────────────────────────────────────────────────────────────┘
```

**The freestall barn, in its final form (a real 4-row barn, 200 stalls). Cross-section N→S:**
`sidewall curtain | back alley 3.0 m | stall row (cows face south) 2.4 m ▷◁ stall row (cows face north) 2.4 m | feed alley 4.3 m | headlocks + feed bunk | DRIVE-THROUGH FEED LANE 4.3 m | feed bunk + headlocks | feed alley 4.3 m | stall row 2.4 m ▷◁ stall row 2.4 m | back alley 3.0 m | sidewall curtain` ≈ 28.5 m (94 ft) wide, 70 m (230 ft) long (50 stalls per row × 1.22 m / 48 in + 2 crossovers).
- Concrete floors sloped ~2 % toward the cross channel at the west end; grooves ½ in deep, 4 in apart.
- Stalls: steel loops (dividers) with a neck rail, a brisket locator, and deep sand up to the curb.
- Roof: gable with an **open ridge** (a 0.6 m gap), eaves 4.3 m (14 ft), sidewalls open with roll-up **curtains**, 1.2 m (4 ft) overhang.
- Fans: big 1.2 m (48 in) fans every ~9 m over every stall row and over both feed alleys. **Soakers** (sprinkler line) along the feed alleys above the headlocks.
- Alley scrapers: cable-driven steel blades in the back alleys and feed alleys.
- **Important for beat 9:** the floor and the first (closed, low) barn are built with the long axis **north–south** (x −14.25..14.25, y −35..35). They are **turned to east–west on "you turn the barn east to west"**. Everything built before that line uses the N–S position; everything after uses the final E–W layout above.

### A2. Surroundings: CLEAN AND SIMPLE (A0 look wins over the long list below)
**Rule:** each shot's background is **2–4 big, readable shapes**, never a crowd of small props:
- **Close shots:** one wall, fence or barn side, plus the ground, plus the sky. Nothing else.
- **Medium shots:** add **one landmark** (the oak, the red barn or the digester dome) and one soft hill line.
- **Wide shots:** the whole farm in big simple blocks: fields as flat colour areas with a few soft stripes, trees as 3–5 round blobs, the far hills as 2 pale layers.
- **Fine detail only near the camera:** a few grass tufts, a pebble, a flower or two. Small far props (power poles, mailbox, church steeple, grain bins, round bales) appear **only when the camera is wide**, and then as simple shapes.
- **Big flat colour areas** carry the "nothing blank" rule. A calm sage field with three tufts in front is NOT blank. An empty grey void IS.

(older, busier list, use only as a menu of things to choose from:)
- **Ground:** green grass with clover and dandelions, gravel drives, tyre ruts, and mud patches in spring; grass tufts, rocks and wildflowers along every edge, denser in the foreground (fine grass in the `NOINK` collection).
- **Trees:** the big **oak tree** in the pasture (the hero landmark from frame 1), sugar maples, a woodlot on the hills, and a pine windbreak along the north edge.
- **Farm life:** the old red bank barn with a white gambrel trim, a white farmhouse with a porch and swing, a blue glass-lined silo and a grey concrete stave silo by the old barn, grain bins, a machine shed, a red pickup truck, a skid steer, a line of white-wrapped round bales ("marshmallows"), a red mailbox at the road, a roadside **farm stand** with glass milk bottles and a cash box, power poles along the county road, a white church steeple and a neighbour farm on a far hill.
- **Fields:** corn (west and south), alfalfa (north), and fence lines with white wooden board fence near the house and wire fence elsewhere.
- **Sky:** big cumulus that drift all the time; colour changes with the season (A4).

### A3. What moves ALL the time (nothing is ever a still photo)
Leaves and corn sway; clouds drift; **barn swallows** swoop in and out of the barn; a **border collie** trots around the farmer and lies down at his feet; barn cats sit on the bunk wall; a red-tailed hawk circles high; a pickup passes on the county road every ~20 s. Every cow, every time it is visible: tail swish, ear flicks and slow chewing, with a step, head turn or eat at least every 3 s (`idle` + `walk` / `eat`).

### A4. Light and seasons (grades ease over 0.4 s)
| Time | Look |
|---|---|
| 0–9.4 s hook | early summer morning, warm sun, long soft shadows, dew |
| 9.7–19.4 spring thaw | grey-brown overcast, melting snow patches, mud and puddles, drips |
| 19.7–28.9 icy morning | pale blue dawn, frost on everything, glossy icy floor |
| 30.4–57.2 | clear spring/early summer day |
| 57.5–75.2 July heat | hot yellow-orange grade, heat shimmer, hard short shadows; cools to clear after the fans and soakers |
| 75.5–88.4 | clear day |
| 88.7–105.2 seasons | summer → late-summer harvest (golden corn tassels) → ⏩ 1 month → mid-winter snow on the plastic |
| 105.5–128.8 | 4 a.m. milking under barn lights → sunrise |
| 129.1–142.1 | evening → night blue (bedroom scene) → phone glow |
| 142.4–147.1 | golden late afternoon (beauty wide shot), then the manure |
| 147.4–168.0 | golden hour; the farm lights come on at dusk powered by the digester |
| 168.3–177.8 | soft early-summer morning, matching frame 1 for the loop |

### A0. THE LOOK — APPROVED 11 Dec 2026 (look gate 1): the rabbit-Short look
**This block wins over the old A0/A5 text below.** The user rejected the flat pastel Blueprintoon look and a glossy toy-3D look, and approved the look of the rabbit-hutch Short:
- `farm.LOOK = 'rabbit'` (the default): `toon.py` defaults exactly as in the rabbit Short: bright saturated colours, two-tone toon shading (`shade=0.72`), thin black ink lines (Freestyle 1.6 px at 1080 width + `T.ink` hull on built props), paper grain.
- Palette = `farm.RABBIT` (sky `#8EC9F0`, pasture `#6DBE45`, barn red `#B22222`, white trim `#F7F5F0`, Holstein `#222226`/`#F7F5F0`, Jersey `#C98B4E`, cap `#3C7A3C`, denim `#4A6FA5`, jeans `#34507A`, black boots).
- A bright, FULL world like the rabbit garden (lots of colourful readable props), not calm empty backgrounds.
- Approved stills: `cow_look_test.py -- look_gate1 0.5` at commit 2929687.

### A0 (OLD, replaced above). THE LOOK: learned from Blueprintoon (craft only, nothing copied)
Studied 11 Dec 2026: Blueprintoon (46K subs, "Every setup fails first. Then we fix it."). Its corn snake Short has 9.8M views, its raccoon / chicken wire Short 209K. It uses the same build format as us; the look is what lifts it.
- **Flat cartoon shading:** colours are almost flat, with one soft shadow tone and no shiny highlights or gradients. Use `T.toon(..., shade=0.86)` (lighter shadow than our usual 0.72) and no specular. Paper grain is very light.
- **Even, bold dark outlines on everything,** the background included, not only the hero: Freestyle line about 2.2 px at 1080 width, ink colour warm near-black `#2A2426`.
- **Soft, slightly muted pastel palette with warm accents** (A5 below is updated). The backgrounds are calm and low-contrast (sage, cream, pale teal sky, tan wood), so the animals and the parts being built pop in warmer, more saturated colours.
- **Close framing:** the subject usually fills 50–70 % of the frame. Often only part of a structure is in shot (a corner of the coop, one wall, the mesh). Wide shots are rare and short; use them for the herd drop, the barn turn and the farm reveal only.
- **Clean, simple backgrounds that are still not blank:** a few big readable shapes (a board fence, a wall with a window, a shelf, one tree, a hill line), big flat colour areas and little clutter. Our "nothing blank" rule is met with a few strong shapes, not with lots of small props. Far detail is simplified.
- **Animals:** real proportions but soft and rounded, simple clear markings, expressive eyes, a "?" or "!" bubble over the head when confused or surprised. They move a lot.
- **Stickers:** yellow arrows with a value label (e.g. "72 °F"), a white ◀◀ rewind / ▶▶ fast-forward icon with a dark outline top-left, and a bold white lowercase caption with a dark outline in the lower third.

### A5. Palette (soft pastel world, warm saturated heroes, sRGB)
**Updated for the A0 look:** world = sky pale teal `#BFE3E0`, grass sage `#9CC58A` (deep `#7FB06E`), barn red muted `#C0574A`, cream / white trim `#F4EBD7`, wood tan `#D9B27C`, concrete warm grey `#CFC8BC` (wet `#A49D92`), sand `#EBD3A0`, steel `#D5DCE0`, digester green `#5E8C61`, corn `#7FB06E` / tassels `#E8C468`. Heroes (more saturated): Holstein black `#2B2B30` + white `#F6F2EA` + pink muzzle `#E9A3A0`, Jersey fawn `#C98B4E`, ear tags `#F5C518`, the farmer's cap `#3C7A3C` and shirt `#4A6FA5`, red ✗ `#E04A3A`, ghost lime `#C6F21E`. Ink `#2A2426`. The older list below is kept for reference; where they differ, this line wins.

(older palette)
Barn red `#B22222` with white trim `#F7F5F0`, pasture green `#6DBE45`, corn green `#58A83A` / golden tassels `#E1B84A`, sky `#8EC9F0`, freestall-barn steel roof light grey `#C9CED3` with a green trim `#2E7D4F`, curtains translucent white `#EDEDED`, concrete `#B8B4AC` (wet `#7F7B74`, icy with blue highlights), sand `#E2C98F`, stainless steel `#D8DDE2`, digester dome forest green `#2F5D3A`, silage plastic white top / black under, tires black, ear tags yellow `#F5C518`, the farmer's cap faded plain green with no logo `#3C7A3C`, his shirt blue denim `#4A6FA5`.

---

## B. CHARACTERS AND THEIR ACTION LIBRARY

### B1. Cast
| Name | Look (real markings) |
|---|---|
| **Daisy** (hero cow, the "her" and "she" of the script) | Holstein: black-and-white patches, a mostly white face with a black patch around the left eye, pink muzzle, **no horns** (US dairy Holsteins are dehorned or polled), a full udder, yellow ear tags "101" in both ears. Later: a black activity collar with a counterweight and a box on the left side of her neck. |
| **Rosie** (second cow in the hook) | Jersey: fawn-brown, darker face and legs, big dark eyes with pale rings, a black nose with a white ring around it, no horns. |
| **The herd (198 more)** | About 85 % Holstein (black-and-white, a few red-and-white), 10 % Jersey, 5 % Brown Swiss (grey-brown, fuzzy ears). Size varies ±8 %, all with yellow ear tags, no horns, and no clones side by side. |
| **The farmer ("you")** | American man ~35, short beard, faded green cap, denim work shirt with rolled sleeves, jeans, **black rubber muck boots** (their tread is the inset at 33.9 s), work gloves in his back pocket, phone in his shirt pocket. |
| Farm-stand customer | Woman in a sun hat who buys a glass bottle of milk (hook only). |
| Milk hauler | Driver of a stainless milk tanker truck; grey work shirt, a sample bottle and a clipboard. |
| Vet | Woman in coveralls, arriving in a white pickup with a vet box (end only). |

### B1b. ANIMATION STYLE: expressive and alive, like Blueprintoon (applies to every character)
- **Animals are soft and rounded with expressive faces:** the cow model is smoothed (subdivision), eyes are big and readable, and the face area stays clean. Every reaction shows on the face and the ears.
- **Every action has wind-up → action → follow-through:** a cow about to slip braces first; after a fall she shakes her head; a part that lands squashes a little and settles. Bigger and snappier on excited lines (D0), calmer on calm lines.
- **Secondary motion all the time:** tail swish, ear flicks (one ear at a time), a head turn toward any new sound or object, chewing, breathing in the flank, a blink every 3–5 s. The farmer shifts his weight, glances at the part he's talking about, and wipes his hands.
- **Reaction on every problem beat:** the character looks at the problem, then a **"?" or "!" bubble pops** over its head (white, bold dark outline, `M.sign3d`), with a little head jerk: "?" on confusion (picky cow staring at the hay, the farmer at the 21-day calendar), "!" on danger (the slip, the oven, the hot milk, the manure pile).
- **Happy payoff on every fix:** after "That's the ___" the cow shows relief (ears forward, a contented chew, a slow blink, the tail relaxed); the farmer gives a small nod or thumbs-up. Short, never the same twice in a row.
- **Props act too:** buckets wobble when set down, fans ramp up with a little shake, the mixer rocks as it starts, plastic billows before the tires press it flat.
- **Timing comes from the voice:** reactions land on the stressed word; the energy map (`energy.json`) makes them bigger on excited lines.

### B2. Cow action library (each one is a named action with wind-up → peak → settle, 0.5–1.5 s, matched to real cow video)
| Action | How a real cow does it |
|---|---|
| `walk` | 4-beat walk; the hind hoof lands in the front hoof's print; the head bobs with each front step. |
| `graze` | Tongue sweeps grass into the mouth, a head tug tears it, and the jaw grinds sideways. |
| `eat_bunk` | Head through the headlock, tongue sweeps feed in, the head pushes feed forward. |
| `sort_feed` | Nose pushes the long hay aside and digs out the grain; hay piles up at the bunk edge. |
| `pant` | Mouth open, tongue out, fast shallow flank breathing, head low and forward, drool strands. |
| `sore_hoof` | Shifts weight, lifts one hind hoof and puts it down again, stands with legs slightly apart. |
| `slip_split` | Turning on the icy floor, both hind legs slide outward → hindquarters drop → she sits down hard; the front legs brace. |
| `get_up` | Real order: she **lunges her head forward**, the **rear end rises first**, she stands on her front knees, then the front comes up. |
| `get_up_slip` | Same as `get_up`, but a hind hoof skids on the mattress as the rear rises; she drops back down and tries again. |
| `lie_down` | Sniffs the stall → bends **front knees first** → kneels → lowers the hindquarters → settles to one side, legs tucked. |
| `chew_cud` | Lying down; a bolus travels UP the throat (a visible bump), then 40–60 sideways jaw grinds, a swallow (bump travels down), pause, repeat. |
| `refuse_lie` | Stands in the stall with her front feet in, shifts and doesn't lie down; stands half in the stall. |
| `pace_heat` | Fast restless walking, tail half raised, sniffing and mounting attempts with others, head up. |
| `enter_parlor` | Walks in a line into the angled herringbone stall, stops at the rail and stands still. |
| `low_head_sick` | Head low, ears droop, no chewing, back slightly hunched. |

### B3. Farmer and human action library
`hand_milk` (on a stool, a pail between his knees, alternating squeezes), `hand_bottle` (passes a glass bottle over the farm stand), `drop_cash` (bills into the cash box), `scratch_head` (cap pushed up), `pour_concrete` (guides the chute of a ready-mix truck), `float_concrete` (pulls a bull float), `drive_skid_steer`, `run_groover` (pushes a walk-behind concrete groover), `carry_mattress`, `shovel_sand`, `throw_switch`, `drive_tmr`, `load_loader` (tractor loader dumps into the wagon), `drive_packing_tractor`, `pull_plastic`, `toss_tire`, `dip_teats` (pre-dip cup), `attach_cluster` (one cup per teat, twist-up motion), `check_tank`, `sleep_bed`, `wake_read_phone`, `cover_nose`, `call_phone`, and the milk hauler's `take_sample`.

### B4. Machine action library (real mechanics)
| Machine | Real moves |
|---|---|
| Ready-mix truck | Drum turns, the chute swings, concrete slides out. |
| Skid steer | Drives with a rubber-edged scraper blade pushing manure. |
| Walk-behind groover | A spinning blade cuts grooves with a spray of dust and water. |
| Fans (48 in) | Spin up over 0.5 s; streamers on the guards flutter. |
| Soakers | Low-pressure nozzles spray big droplets for ~30 s, then switch off while the fans dry the cows. |
| Curtains | Roll down / up on a winch. |
| TMR mixer wagon | Vertical augers with **knives** turn inside the tub; a scale display counts up; the side door opens and a conveyor lays a long windrow of feed along the bunk as the tractor drives. |
| Forage harvester | Self-propelled chopper cuts corn rows and blows chopped silage through a spout into a truck beside it. |
| Packing tractors | Heavy tractors drive up and down the pile. |
| Milking parlor | Double-8 herringbone: an entry gate opens, cows angle in, the farmer stands in the pit with the udders at chest height; the **pulsator** clicks 60/min; **automatic take-offs** pull the cluster off when flow stops; an exit gate lifts. |
| Plate cooler + bulk tank | Milk zig-zags between thin steel plates while cold well water runs the other way; a 3,000-gallon stainless tank with an **agitator** turning, a compressor unit with a spinning fan, a temperature display and a chart recorder. |
| Milk tanker truck | Rolls in, backs up to the milk house, a hose connects, its pump runs. |
| Alley scraper | A steel blade on a cable crawls down the alley, pushing a wave of manure ahead of it; it reverses at the end. |
| Digester | Round concrete tank with a flexible dome that slowly **inflates** as gas fills it; inside, slow mixers turn; the engine-generator in a container starts (puff from the stack, vibration), with a gauge and a power meter. |
| Manure applicator | A tanker or drag hose with an injector toolbar running across the cornfield. |

---

## C. PROPS AND BUILD PARTS (everything real, nothing is a plain block)

| Part | How it must look | Arrival move (on its word) |
|---|---|---|
| Oak tree | Thick trunk with rough bark, wide spreading limbs, lobed leaves, roots at the base | already there |
| "TWO COW DAIRY" sign | Hand-painted wooden board, red letters on white, on the farm stand | `pop` on "dairy" |
| Milk pail, stool, glass bottles, cash box | Turned (`lathe()`) steel pail with a rolled lip and a dent; glass quart bottles with paper caps; a green metal cash box | in hand / on the stand |
| Concrete slab (N–S first) | 28.5 × 70 m, 0.2 m thick with an exposed edge, real concrete grain; wet = darker and glossy; icy = blue sheen | `grow` from the ground up, lifting the cows on it (0.3 s) |
| Slope line | Dotted line on the slab edge in cutaway | drawn on |
| Grooves | ½ in wide × ½ in deep, 4 in on centre, across the walking direction | cut by the groover in a fast pass |
| Freestall loops | Galvanised steel loops, a neck rail, a brisket locator board, a concrete curb | loops `swing_up` in a wave down each row, 0.05 s apart |
| Rubber mattresses | Black, with a tread pattern and a cover sheet | `drop` in a fast row |
| Sand | Deep, light tan sand with a rough raked surface, mounded to the curb | pours in from a bedding dumper, filling each stall in a wave |
| First barn (the "usual" one) | Low closed barn: solid steel walls, a low roof with no ridge opening, small windows | walls `grow`, roof sheets `fly_in` 0.1 s apart |
| Compass rose | Painted on the gravel: N / E / S / W, red north arrow | `pop` |
| Final barn shell | Steel trusses (real triangle webs), a green-trimmed roof with an **open ridge**, roll-up curtain sidewalls | the old walls fall away; trusses `swing_up` in a wave, sheets `fly_in`, curtains roll up |
| Fans (24) | 48 in, grey cages, streamers | `pop` one after another, 0.05 s apart |
| Soaker line | PVC pipe with nozzles over the headlocks | `fly_in` along the barn in one sweep |
| Headlocks + feed bunk | Galvanised self-locking headlocks, a smooth concrete bunk with a curb | `swing_up` as a wave |
| TMR mixer wagon | Red vertical twin-auger tub on a trailer, side discharge door, scale display; augers with real knife sections | drives in |
| Bunker silo | 3 concrete walls 3.6 m (12 ft) high, 30 × 18 m | walls `grow` |
| Chopped corn silage | Thousands of small green pieces (NOINK) | blown from the harvester spout, dumped from trucks |
| Silage plastic + tires | White-on-black plastic, wind-wrinkled; old car tires **touching each other** over the whole surface | plastic `fly_in` and drapes (cloth); tires `drop` in a fast grid wave with dust |
| Sauerkraut jar (inset) | Glass mason jar of sauerkraut | inside the inset card |
| Parlor building | Steel building with a holding pen, rapid-exit gates, a pit with steps, cluster arms | walls `grow`; stall rails `swing_up` |
| Milking clusters | 4 shells + liners, a clear claw bowl, long milk hose, pulsator tube | in hand |
| Plate cooler | Stack of thin stainless plates in a frame, with in/out pipes | `pop` |
| Bulk tank | 3,000-gallon stainless tank (horizontal capsule), agitator motor, manhole lid, compressor box with a fan grille, display | `grow` + sparkle |
| Milk tanker truck | Stainless tank, chrome, "MILK" on the side | drives in |
| Activity collar | Black strap, a box on the left side, counterweight at the bottom | `pop` on the neck |
| Phone | Smartphone; screen shows the alert (cow icon + "HEAT – #101") | in hand |
| Manure | Real manure texture with a wet sheen and sand/straw bits | waves pushed by the scrapers |
| Alley scrapers | Steel V-blade on a cable, corner wheels at the ends | `drop` into the alleys |
| "WASTE" stamp | Red rubber-stamp-style 3D slab | `drop` + thud |
| Reception pit | Concrete pit with a grate and a pump | carved (`boolean` wipe) |
| Digester | Round concrete tank 20 m wide, 5 m tall, a green flexible gas dome, pipes, a heat exchanger | the ground cuts away (cutaway), tank `grow`, dome inflates |
| Engine-generator | Green shipping-container genset with a stack and a radiator | `drop` + dust |
| Power lines (glowing) | Glow dashes along the wires | drawn on |
| Storage lagoon | Lined earthen basin with brown liquid | carved |
| Applicator | Tanker with an injection toolbar behind a tractor | drives across the field |

---

## D0. VOICE DYNAMICS → PICTURE DYNAMICS (the picture breathes with the voice)
**Locked voice:** `python tts.py liam_puck 1.08 1.5`: 70 % am_liam + 30 % am_puck, one steady pitch (+1.5 semitones), excitement from speed, volume and pauses only. **Length 142.4 s (2:22), 509 words.** The script is `script.txt` (v3, "inventor" style).
**The times in the tables below are still from the old 178 s voice.** In the timing stage every row is re-timed from `words.json`; the moods come from `energy.json` (`python make_energy.py`).

Every line has a mood. The camera, the arrivals and the action follow it:

| Mood | Lines | Camera | Arrivals / action | Extras |
|---|---|---|---|---|
| **excited** (line ends with "!") | skating rink, both "Rewind!", limping cows, oven, hot tub, "Every single day!", "paid by it!", "burp out gas!", "powers the whole farm!" | moves **~1.6× faster** between its keys: quick push-in or snap toward the action (still a smooth spline, no cuts, max ~8 m/s for these moments only) | arrivals **0.20 s, 0.05 s apart**; actions hit on the stressed word with a bigger overshoot | 0.15 s **impact shake** (0.04 m) on the peak word; sticker pops bigger; whoosh / hit SFX |
| **problem** ("But …") | each new problem | a **steady push in** toward the problem, ~1.2× pace | 0.25 s arrivals | music dips slightly, tension sound |
| **strong** ("That's the ___", "That can dislocate her hip", "Now the farm has everything", "Until you count the manure", "Most farms pay…", "call the vet") | every part name + punch lines | camera **eases to a stop and HOLDS** (speed ×0.35) framing the finished part; a slow 2–3 % push at most | nothing new arrives during the line; the part already landed | yellow label + ding; the word hits on the beat |
| **calm** | explanations, fixes | normal BUILD glide | 0.30 s arrivals, 0.12 s apart | normal |

Rules:
- **Energy contrast is the point:** a fast excited line followed by a still "That's the ___" hold. Never the same pace for 10 s.
- The faster voice (3.6 words/s) means every action window is shorter. Actions still play completely; if one can't fit, trim the motion (fewer steps, a closer camera), never cut the action mid-way.
- `anim.py` reads `energy.json`: `mood_at(t)` and `cam_speed_scale(t)` set the camera time-warp between keys, the arrival duration and stagger, and the shake.

## D. THE SCREENPLAY (beat by beat, word → action)

Columns: **t** (s) · **WORD(S)** (voice-over) · **ON SCREEN** (the primary visual; must read on mute) · **CAMERA** · **STICKERS / GRAPHICS** · **SOUND**.
Every action starts **on its word**. ⓖ = the lime ghost appears first (fades in over 0.5 s, max alpha 0.5, shown from above/along the edges, never a lime wall), then the solid part arrives with its move and the ghost fades.

**The business layer (hybrid 2D, the whole video):** a small **profit meter** (`bar`, top-left, a green bar with a **$** icon and ▲/▼ arrows, no numbers). It drops on every problem and rises on every fix, so the viewer follows the business on mute. It goes **max green at the digester**.

---

### BEAT 1 — HOOK: starts on an ACTION (milk squirting into a pail) (0.0–3.6 s) · Mode: 3D + light 2D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 0.0 | "If you **squeeze milk from a cow**" | **Frame 1 is ACTION:** an extreme close-up, already moving on the first frame: the farmer's hands `hand_milk` Daisy's teats and **two white jets squirt** into a steel pail, foam rising. Early summer morning; Daisy (Holstein) chews and swishes her tail; the oak tree and the white board fence are soft behind. | macro 3/4 low at the pail, 0.9 m away; hands + jets + pail fill the lower half, Daisy's flank the top | — | milk squirts hitting steel (loud, first sound), a cow huff, birds (no music) |
| 2.2 | "**into a bucket**," | The pail fills with a splash and foam; the camera pulls back fast to show Daisy, the stool, the farmer and Rosie grazing in the pasture at the oak. | quick pull-back and rise to 1.6 m, 8 m away | — | splash, pail clank |
| 3.0 | "you already have **a dairy**." | A hand-painted "ONE COW DAIRY" sign **pops** onto the fence post; the farmer lifts the full pail and grins. **Profit meter** fades in at a small green level. | ease to the wide pose | `label` **"a dairy"** (yellow); `bar` profit meter appears | soft ding, a quiet "ka-ching" |

### BEAT 2 — SCALE UP (7.4–9.4 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 7.4 | "**But** now you want" | The farmer looks west over the big empty field. | starts craning up and back | — | **music fades in over 1 s** (gain 0.45, ducked) |
| 8.4 | "**two hundred cows**." | **198 cows `drop`** onto the field in 8 fast waves (rows of ~25, 0.04 s stagger in a row, 0.15 s between rows), each landing with a squash and a dust puff, mixed breeds. They graze, swish and wander at once. Daisy and Rosie walk over to join. The farmer `scratch_head`s. | crane up to 25 m high, looking down 45°: the whole herd fits, the herd ≥ 1/4 of frame | `tag` **"200 cows"** | a rolling drum of soft thuds, a chorus moo |
| 9.6 | "And big farms run on **clever tricks**!" | **Trick preview (excited, ~2 s):** five round `inset` cards pop in a row across the upper third, 0.3 s apart, each a tiny looping picture of a trick coming up: **grooved floor** (a hoof gripping), **sand stall** (a cow lying down), **fans** (spinning over cows), **collar** (a phone pinging), **digester** (the green dome glowing). Below them the herd keeps grazing. On "tricks" all five flash once and shrink into the `count` pill ("tricks 0/10"). | quick push-in toward the herd, then hold | 5 `inset` cards → `count` **"tricks 0/10"** | five quick pops + a whoosh, music lifts |

### BEAT 3 — SPRING MUD (11.4–13.8 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 11.4 | "**First**, **spring mud**" | Grade to grey-brown overcast in a fast time-lapse; the green field turns to churned mud with puddles; cows' legs get brown mud "socks" up to the fetlock (mud is colour + a thin translucent layer, hooves stay ON it). | dropping fast toward the herd, then low beside Daisy's legs (0.6 m) | grade `thaw` | drip, squelch steps |
| 12.8 | "**softens their hooves**." | Daisy does `sore_hoof`: she lifts a hind hoof; it is dark and soggy with a red sore at the heel; she puts it down unsteadily. | close 3/4 on the hind hoof (fills 1/3 of frame) | `danger` **"soft hooves"**; profit ▼ | wet squish, a low moo |

### BEAT 4 — FLOOR SLOPE (14.1–19.4 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 14.1 | "So you **pour concrete**," | The herd shuffles into a tight block while ⓖ the lime ghost of the slab (28.5 × 70 m, **N–S**) fades in under them. A **ready-mix truck** rolls up, its drum turning, chute swinging; concrete slides out and the **slab grows** up 0.2 m in a wave from the truck to the far end, lifting the cows on it (hooves on top). The farmer `float_concrete`s the edge. | rising to a high 3/4 (15 m) so the ghost reads as one flat shape | `pop` on the ghost; `sparkle` along the slab | drum rumble, concrete slide, whump |
| 15.9 | "sloped **about two percent**" | A spirit level `pop`s on the slab; the bubble slides; a dotted slope line appears on the slab edge in cutaway. | slide down to look along the slab's edge (side profile) | `tag` **"2 % slope"** with a small slope triangle | level click |
| 17.1 | "**so it drains**." | Rain and meltwater sheet across the slab toward a cross channel at the end and drain away; the mud socks fade off the cows' legs. | 3/4 low along the floor, water flowing away from camera | `arrow` (blue) along the flow | water rush, gurgle |
| 18.3 | "That's the **floor slope**." | "FLOOR SLOPE" painted in perspective along the slab. | settle wide, the whole slab | `label` **"floor slope"** · `count` **parts 1/10** appears top-right; profit ▲ | ding |

### BEAT 5 — WELL-MEANT MISTAKE 1: the smooth floor (19.7–28.9 s) · Mode: 3D + X-ray
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 19.7 | "But you made it **smooth**," | A power trowel spins across the slab; the concrete turns **glossy** in wide arcs (specular streaks). | low, 0.8 m, along the floor so the shine reads | — | trowel whine |
| 21.1 | "so it's **easy to scrape**." | The farmer `drive_skid_steer`s with a rubber blade: one clean pass pushes manure off the shiny floor. | follow the skid steer | `check` ✓ "easy to scrape" (the pro) | skid steer engine, scrape |
| 23.0 | "**One icy morning**," | Grade to pale blue dawn with frost; the floor is wet and icy, mirror-glossy. | drifting toward Daisy | grade `frost` | cold wind, a creak |
| 24.0 | "her **back legs slide apart**," | Daisy turns to walk out and does `slip_split`: both hind legs skid outward (hooves stay ON the floor). | rear 3/4, 1.2 m high, the whole hindquarters in frame | — | rubbery hoof squeak, skid |
| 25.4 | "and **down she goes**." | Her hindquarters drop and she sits down hard, front legs braced. | a small camera shake (0.2 s), stays framed | `cross` red ✗ | thud, a pained low moo |
| 26.8 | "That can **dislocate her hip**." | **Body window (`N.body_window` + `N.window_open`):** a round window irises open on her hip (pink rim, closed cavity, so you never see through her) and shows the pelvis socket and femur ball inside; the **ball pops out of its socket** with a red flash. The window moves with her body. | close side-on to the hip | `danger` **"hip"**; profit ▼▼ | bone clunk, low sting |
| 28.3 | (pause) | Everything freezes. | hold | `pause` icon 0.4 s | music ducks |
| 28.6 | "**Rewind**." | **3× backwards:** she gets up in reverse, the frost lifts, the skid steer reverses, the trowel arcs un-shine back to **fresh, matte concrete**. | camera keeps real time, eases out to a 3/4 of the floor | `rewind` ≪ + white VHS streaks | tape rewind whir |

### BEAT 6 — GROOVED FLOOR (30.4–38.3 s) · Mode: 3D + inset
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 30.4 | "You **cut grooves**," | The farmer `run_groover`s: a spinning blade cuts straight grooves across the alley with a spray of dust and water; a row of grooves races down the slab (time-lapse). | low and close behind the groover, moving with it | — | blade whine, grinding |
| 31.6 | "**half an inch deep, four inches apart**." | A ruler `pop`s into a groove (cutaway section) to show the depth, then lies across the grooves to show the spacing. | macro on the grooves, raking light | `tag` **"½ in deep · 4 in apart"** | ruler click ×2 |
| 33.9 | "They **grip her hooves**" | Macro: Daisy's hoof lands on the grooves, its edge catching; she turns and the hind legs stay put. | very low macro side view of the hoof | — | firm clop |
| 35.4 | "like the **tread on your boots**." | **Inset card** (round, top-centre): the tread of the farmer's black muck boot, matched side by side to the grooved floor. | hold | `inset` boot tread | soft pop |
| 37.2 | "That's the **grooved floor**." | "GROOVED FLOOR" painted across the alley; Daisy turns again, steady. | rise to a 3/4 wide of the slab with the herd | `label` **"grooved floor"** · `count` 2/10 · `check` ✓ · profit ▲ | ding |

### BEAT 7 — WELL-MEANT MISTAKE 2: mattresses → FREESTALL (38.6–57.2 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 38.6 | "But **concrete is hard**," | Daisy steps onto bare concrete, sniffs it, bends a knee… and stops. | low 3/4, her front legs and head | — | knuckle tap on concrete |
| 40.0 | "so she **won't lie down**." | `refuse_lie`: she stands and shifts; across the herd, almost every cow is standing; a 2D clock above the herd spins. | widen to see many standing cows | `cross` ✗ | restless hooves |
| 41.6 | "And she needs **twelve hours a day lying down**." | Time-lapse: a sun arc crosses; a 2D 24-hour ring fills **half** in blue ("lying"). | hold medium-wide | `tag` **"12 h / day lying"** | soft tick |
| 45.1 | "So you buy **soft rubber mattresses**." | ⓖ then the **freestall loops `swing_up`** in a wave down every row (0.05 s apart) and **black rubber mattresses `drop`** into each stall in a fast row. The farmer `carry_mattress`es the last one in and pats it. Cows walk in and lie down. | high 3/4 (8 m) along one stall row so the wave reads | `check` ✓ "soft" (the pro) | clang wave, soft thumps |
| 47.2 | "But **getting up, she slips**," | Daisy does `get_up_slip`: lunges forward, rear rises, a hind hoof **skids on the slick mattress**, she drops back down and tries again. | side-on at stall height, the whole cow in frame | — | rubber squeak, thump |
| 49.3 | "and mattress farms have **twice the lame cows**." | 2D bar pair: **mattress** bar twice as tall as the **sand** bar (red vs green); a few cows nearby limp (`sore_hoof`). | hold | `vs` red → green bars: "mattress 2×" | down-blip |
| 51.6 | (pause) | Freeze. | hold | `pause` 0.4 s; `cross` ✗ | music ducks |
| 51.9 | "**Rewind**." | **3× backwards:** the cows get up and back out, the mattresses fly back out of the stalls into a stack, the farmer walks backward. The loops stay. | real-time camera eases to a top-down-ish 3/4 over the empty stalls | `rewind` ≪ + VHS streaks | rewind whir |
| 53.7 | "Instead, you fill each stall with **deep sand**." | A bedding dumper drives down the back alley and **sand pours** into every stall in a wave, mounding up to the curb; the farmer rakes one level. Daisy walks in, sniffs, and `lie_down`s easily; then she gets up easily too (`get_up`, no slip); she lies back down and starts `chew_cud`. | lower to stall height, Daisy fills 1/3 | `sparkle` along the row | sand pour hiss, contented sigh |
| 56.3 | "That's the **freestall**." | "FREESTALL" painted on the curb of the row. | settle 3/4 down the full sand row with lying cows | `label` **"freestall"** · `count` 3/10 · profit ▲ | ding |

### BEAT 8 — JULY HEAT → EAST–WEST + FANS + SOAKERS (57.5–75.2 s) · Mode: 3D + 2D thermometer
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 57.5 | "But **in July**," | Grade to hot yellow-orange; heat shimmer; the pasture grass browns at the tips. | rising wide | grade `heat`; `tag` **"JULY"** | cicadas, hot wind |
| 58.4 | "**the barn**" | The usual closed barn builds: solid steel **walls `grow`** around the stall rows (N–S), the **low roof** sheets `fly_in` (0.1 s apart), small windows. | high 3/4 so the sheets land readably | `check` small ✓ "closed in" | sheet clatters |
| 59.2 | "turns into **an oven**." | Inside: heat waves, an orange haze fills the barn; the low morning sun beams in through the long east wall's windows onto the cows. | push in through the open end | a **3D thermometer** (`N.thermometer` + `N.therm_level`) stands on the feed-alley post in the scene; its red column climbs | rising hiss |
| 60.5 | "Even at **seventy degrees and humid**," | The 3D thermometer's column stops at **70 °F**, with a humidity drop icon beside it; Daisy `pant`s, tongue out, flanks pumping. | close 3/4 on her head | `tag` **"70 °F + humid"** | fast panting |
| 62.4 | "**her milk drops**." | Beside her, a milk-pail gauge drops a notch; she turns away from her feed. | tilt to the gauge | profit ▼▼ | down-blip |
| 64.0 | "So you **turn the barn east to west**," | A **compass rose** `pop`s on the gravel. The **whole slab with barn, stalls and cows rotates 90°** on its centre like a turntable (0.9 s, ease in-out). The cows ride it (parented), nobody slides. It ends in the final **E–W** position. | crane up high (30 m), angled down 60°, so the turn reads like a clock hand | `arrow` curved, showing the rotation | big stone grind + whoosh |
| 66.4 | "so **the sun stays on the roof**." | Time-lapse: a 3D sun travels east → west **along the barn's length** on a dotted arc; it shines on the roof the whole arc while the inside stays cool-blue shaded. Then the old closed shell **falls away**: trusses `swing_up` in a wave, sheets `fly_in`, the **open ridge** gap appears, the **curtain sidewalls roll up**, so the wind blows through. | wide 3/4 from the south, whole barn + sun arc, then closer as the shell rebuilds | 2D dotted sun path | soft whoosh, rapid clack-snap |
| 68.7 | "Then **fans over the stalls**," | ⓖ then **fans `pop`** in a fast wave over every stall row and spin up; streamers flutter. | dolly in under the roof along a stall row | — | fan hum rising |
| 70.4 | (same phrase, 0.3 s after the stall fans) | A second line of fans `pop`s over the feed alleys. | glide across to the feed alley | — | more hum |
| 71.4 | "and **sprinklers soak her back**." | The **soaker line `fly_in`s** above the headlocks; big droplets soak the cows' backs for a few seconds, then stop while the fans dry them; the coats darken wet, then dry with steam wisps. Daisy stops panting, closes her mouth, and goes back to eating. The thermometer drops to blue. | close 3/4 on Daisy's wet back at the headlock | thermometer → blue; profit ▲ | spray hiss, relieved huff |
| 73.4 | "That's the **fan and soaker line**." | "FAN & SOAKER LINE" painted on a truss. | settle under the roof, looking down the feed alley | `label` **"fan and soaker line"** · `count` 4/10 | ding |

### BEAT 9 — TMR MIXER (75.5–88.4 s) · Mode: 3D + cutaway
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 75.5 | "But **cows are picky**." | The farmer forks long hay and a scoop of grain separately into the feed bunk; the cows lock their heads in. | 3/4 along the bunk at cow-head height | — | fork swish, headlock clanks |
| 77.1 | "She **eats the grain** and **leaves the hay**." | Daisy does `sort_feed`: her nose pushes the long hay aside and digs out the grain; the hay piles up untouched along her section. | close on her muzzle in the bunk | `cross` ✗; profit ▼ | snuffling, grain rattle |
| 79.3 | "So everything goes into **a wagon**" | ⓖ then the red **TMR mixer wagon** drives in behind a tractor and stops at the commodity shed. | swing to the commodity shed, 3/4 high | — | tractor engine |
| 80.9 | "with **spinning augers and knives**." | **Cutaway (bru3D):** the tub wall turns transparent to show the **two vertical augers with knife sections** spinning. | push in to the tub cutaway (fills 1/3) | — | heavy auger churn |
| 82.9 | "**Hay, corn and grain**," | A loader drops each ingredient in **on its word**: a bale of hay, a bucket of corn silage, a scoop of grain; the scale display climbs. | hold on the cutaway from above-side | 3 quick `tag` pops: hay · corn · grain | 3 dump sounds |
| 85.0 | "**chopped and mixed**," | The knives cut the long hay into short pieces and everything blends into one even mix. | hold | — | churn speeds up |
| 86.0 | "so **every bite is the same**." | The wagon drives down the centre feed lane and lays a **windrow** of mixed feed along the bunk; Daisy eats every bit, no hay left behind. | follow the wagon along the feed lane, then to Daisy | `check` ✓; profit ▲ | conveyor whir, contented chewing |
| 87.3 | "That's the **TMR mixer**." | "TMR MIXER" painted on the wagon's tub. | 3/4 on the wagon with the cows eating | `label` **"TMR mixer"** · `count` 5/10 | ding |

### BEAT 10 — BUNKER SILO (88.7–105.2 s) · Mode: 3D + cutaway + inset
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 88.7 | "But **corn grows in summer**," | The cornfield to the west grows tall and green in fast time-lapse, tassels turning gold. | high wide over the cornfield + farm | — | corn rustle |
| 90.2 | "and **cows eat all year**." | A 2D 12-month calendar ring spins; the cows eat in every month while snow passes over the field; the field is bare. | hold wide | `danger` **"no fresh corn in winter"**; profit ▼ | wind |
| 92.0 | "So you **chop it green**," | A **forage harvester** roars down the corn rows, blowing a green stream of chopped corn through its spout into a truck driving beside it. | 3/4 following the harvester | — | harvester roar, crop blowing |
| 93.4 | "**pile it high**," | ⓖ then the **bunker silo** walls `grow`; trucks back in and dump; the green pile rises above the walls. | high 3/4 into the bunker | `sparkle` | truck dumps |
| 94.5 | "and **drive tractors over it**." | Two heavy tractors drive up and down the pile, pressing it down (`drive_packing_tractor`). | low side view up the pile, the tractors cresting | — | tractors labouring, crunch |
| 96.1 | "**Plastic on top**," | A huge white plastic sheet `fly_in`s over the pile and drapes (cloth). | high 3/4 | — | plastic flap |
| 97.3 | "**tires touching tires**," | Old car tires **drop** onto the plastic in a fast grid wave, each one touching its neighbours, with dust puffs. | hold | — | rapid rubber thuds |
| 98.3 | "so **no air gets in**." | Blue 2D "air" arrows push against the edges and bounce off. | hold | `check` ✓ | soft pings |
| 99.6 | "In **a month**," | A calendar flips quickly through 30 days; **cutaway of the bunker** (the end slices open): the green turns olive-yellow, tiny bubbles. | push to the bunker end cutaway | `ff` ⏩ **"~1 month"** | page-flip ripple |
| 101.3 | "it turns **sour like sauerkraut**," | **Inset card:** a mason jar of sauerkraut beside a handful of olive silage. | hold | `inset` sauerkraut jar | soft pop |
| 102.7 | "and **keeps all year**." | Fast winter: snow falls on the plastic, then the farmer peels back the plastic at the face, and a loader takes a bucket straight to the TMR wagon; cows eat. | follow the loader to the wagon | — | snow hush, loader beep |
| 104.1 | "That's the **bunker silo**." | "BUNKER SILO" painted on the bunker wall. | 3/4 showing bunker + wagon + barn | `label` **"bunker silo"** · `count` 6/10 · profit ▲ | ding |

### BEAT 11 — MILKING PARLOR (105.5–115.3 s) · Mode: 3D + cutaway
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 105.5 | "But **milking two hundred cows by hand**" | 4 a.m., barn lights on. The farmer on his stool `hand_milk`s cow 1; a long line of cows waits behind. | 3/4 at 1.3 m, farmer + line of cows | grade `night-lights` | squirts, impatient moos |
| 107.4 | "would **take all day**." | Time-lapse: the sun crosses the whole sky and sets; he's only on cow 12, wiping his brow; the line is still long. | hold, time-lapse | `tag` clock spinning; profit ▼ | fast ticking |
| 109.1 | "So she **walks into a parlor**," | ⓖ then the **parlor building** walls `grow` at the east end and the stall rails `swing_up`; the entry gate opens and Daisy and 7 others `enter_parlor` at an angle (herringbone). The farmer stands **in the pit**, udders at chest height. | inside the parlor, 3/4 from the pit at 1.5 m | `sparkle` | gate clank, hooves on rubber |
| 111.1 | "and **four cups**" | The farmer `dip_teats` then `attach_cluster`es: **one cup per teat**, 4 quick moves. | close behind-side on the udder (fills 1/3) | — | 4 soft sucks |
| 111.9 | "**pull and rest**," | **Cutaway of one teat cup (bru3D):** the shell goes transparent: the **rubber liner opens (milk flows, a white pulse down the tube)… then collapses (rest)**, repeating. | push into the cup cutaway | — | pulsator "tsh-tsh" |
| 112.7 | "**sixty times a minute**." | The pulse locks to 1 per second; milk pulses through the clear claw; a whole row is milking now, and the automatic take-off pulls one cluster off when it's done. | ease out to see the row of 8 | `tag` **"60 / min"** blinking each pulse | tick on each pulse |
| 114.1 | "That's the **milking parlor**." | "MILKING PARLOR" painted on the pit wall. | hold wide in the parlor | `label` **"milking parlor"** · `count` 7/10 · profit ▲ | ding |

### BEAT 12 — BULK TANK (115.6–128.8 s) · Mode: 3D + cutaway
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 115.6 | "But milk leaves her at **about a hundred degrees**," | Milk flows out of the claw into a pipe (milk dots travel along it with `N.flow`); a **3D thermometer** on the pipe bracket reads **~100 °F**, in red. | follow the milk line from the claw into the wall | `tag` **"~100 °F"** | warm flow |
| 117.9 | "**perfect for bacteria**." | **Microscope dive (`N.setup_micro`, `N.clear_mat`, `N.focus_pull`):** the camera pushes into the clear pipe until the milk fills the frame, a 3-frame white flash, and it carries on into the micro set (built far away at x = 500): rod-shaped bacteria in a milky haze **split in two, then two again**, with a focus pull as it arrives. Same flash trick back out. | push into the pipe → flash → micro set → flash → back out | `danger` **"bacteria"**; profit ▼ | bubbling, a squelchy multiply sound |
| 119.4 | "**By law**, it must be **under forty-five degrees within two hours**." | A 2D clipboard rule card pops ("Grade A: ≤ 45 °F in 2 h"); a 2-hour clock starts ticking beside the thermometer. | hold | `tag` **"≤ 45 °F in 2 h"** + clock | stamp, ticking |
| 122.9 | "So it **runs through a cooler**" | ⓖ then the **plate cooler `pop`s** in the milk house. **Cutaway:** milk zig-zags one way between the thin steel plates while cold well water runs the other way; the milk's colour shifts from warm to cool blue. | 3/4 into the plate cooler cutaway | thermometer drops fast | flowing water, metal tick |
| 124.9 | "and **into a steel tank**" | The **3,000-gallon bulk tank grows** from its base (sparkle); milk pours into it. | widen to show the tank in the milk house | `sparkle` | pouring |
| 126.1 | "that **keeps stirring**." | **Cutaway of the tank:** the agitator paddle turns slowly; the compressor fan spins; the display drops to **38 °F**; the clock stops green under 2 h. The milk tanker truck backs up outside, the hose connects, the hauler `take_sample`s and gives a thumbs-up. | push to the display, then ease to the milk-house door with the truck | `check` ✓; profit ▲▲ | compressor hum, truck back-up beeper |
| 127.6 | "That's the **bulk tank**." | "BULK TANK" painted on the tank side. | hold | `label` **"bulk tank"** · `count` 8/10 | ding |

### BEAT 13 — ACTIVITY COLLAR (129.1–142.1 s) · Mode: Hybrid (3D + 2D calendar and graph)
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 129.1 | "But she can **get pregnant**" | Evening grade. Daisy in the barn's back alley. A **2D 21-day calendar strip** slides in above her. | 3/4 on Daisy, 2 m high | calendar strip | soft whoosh |
| 130.7 | "for only **twelve hours**" | One tiny **12-hour window** on the strip glows red. | hold | `tag` **"~12 h"** | heartbeat-like pulse |
| 132.0 | "**every three weeks**." | The window repeats every 21 days along the strip. | hold | `tag` **"every 21 days"** | tick |
| 133.2 | "**Miss it**," | Night (blue). Through the farmhouse window the farmer is asleep (`sleep_bed`); in the barn, Daisy `pace_heat`s along the alley; the red window on the strip passes and goes grey. | from the farmhouse window toward the barn, then a side-on of Daisy (silhouette readable, lightened "black") | `cross` ✗ | crickets, a snore |
| 134.3 | "and you **wait three more weeks**." | The calendar flips 21 days fast; the profit meter dips. | hold | `ff` ⏩ **"21 days"**; profit ▼▼ | page flips |
| 135.9 | "So she **wears a collar**." | Day. The black **activity collar `pop`s** onto Daisy's neck. | close 3/4 on her neck and head | — | click |
| 137.2 | "**In heat, she walks more**," | Daisy walks fast up and down the alley; a dotted step trail follows her; a **2D activity graph** beside her climbs steeply. | wider 3/4 so the walk + trail read | 2D graph line up | quick hooves, graph blips |
| 139.3 | "and it **pings your phone**." | Night: the phone on the nightstand buzzes and lights up — **cow icon + "HEAT – #101"**; the farmer wakes (`wake_read_phone`) and swings his legs out of bed. | push to the phone screen, then out to his face | in-scene phone screen | ping-ping, buzz |
| 140.9 | "That's the **activity collar**." | "ACTIVITY COLLAR" on a small sign3d tag above the collar box. | back to Daisy with the collar | `label` **"activity collar"** · `count` 9/10 · profit ▲ | ding |

### BEAT 14 — FAKE ENDING + SUBSCRIBE (142.4–145.4 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 142.4 | "**Now the farm has everything**." | Golden late afternoon. **The beauty shot:** the whole farm: E–W freestall barn with fans turning and curtains up, cows at the headlocks and lying in sand, the parlor and milk house with the tanker leaving, the bunker silo under plastic and tires, the TMR wagon on the feed lane, the oak in the pasture, the red barn and farmhouse, cornfields and hills. Barn swallows dart across. | **slow orbit crane** from 12 m to 35 m high, ¼ turn; the barn fills ≥ 1/4 of frame at start and end | `count` 9/10 stays | music full (still quiet), birdsong |
| 143.9 | (1.5 s pause) | Calm orbit continues; nothing arrives. | orbit | `subscribe` pop-up (x 0.5, y 0.66) for 2.2 s | `click` at 45 %, `ding` at 50 % |

### BEAT 15 — THE MANURE (145.6–150.1 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 145.6 | "**Until you count the manure**." | In the back alleys, manure piles up behind the cows. | drop from the orbit into the barn's back alley, 2 m high | — | squelch |
| 147.4 | "**Two hundred cows make about fifteen tons a day**." | Manure piles up along every alley in a fast wave, then is pushed out into a mountain at the barn's west end, taller than the farmer. Flies swarm; cows swish their tails hard; the farmer `cover_nose`s. | 3/4 with the pile + farmer for scale | `tag` **"~15 tons / day"**; profit ▼ | wet slaps, fly buzz swelling |

### BEAT 16 — TITLE PAYOFF: DIGESTER (150.4–168.0 s) · Mode: Hybrid (3D cutaway + 2D flow loop)
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 150.4 | "**Most people think manure is waste**." | A big red **"WASTE" stamp `drop`s** onto the pile (thud, dust). | 3/4, pile + stamp | — | heavy stamp thud |
| 152.4 | "**It isn't**." | The stamp **cracks in two and falls off**. The farmer stops and looks. | small push-in | — | **music drops out for 0.6 s** (the twist), crack |
| 153.3 | "A **scraper pushes it**" | ⓖ then steel **alley scrapers `drop`** into the alleys and crawl along on their cables, each pushing a wave of manure ahead of it (the cows step over the blade as it passes, like real cows do). The manure falls into a cross channel at the west end. | low 3/4 at the scraper, following it down the alley | — | **music returns**; cable hum, scraper grind |
| 155.2 | "into **a sealed tank**." | The channel leads to the **reception pit**, which pumps to the digester: the ground **cuts away** (soil layers, rocks, roots) to reveal the big round concrete **tank growing** with its green dome, and the manure slurry pours in. | crane to the digester site, side-on to the cutaway, tank ~1/3 of frame | `sparkle` | earth rumble, pump, slurry glug |
| 156.8 | "With **no air**, **bacteria eat it**" | Inside the cutaway the slow mixers turn; then a **microscope dive** (same flash trick as the milk beat, a second micro set at x = 520): round bacteria in brown slurry eat fibre bits, focus pull on arrival. | push into the cutaway → flash → micro set | — | soft bubbling |
| 158.6 | "and **breathe out gas**." | In the micro set, tiny gas bubbles leave the bacteria and rise; flash back out: bubbles rise in the tank, the **green dome slowly inflates** as gas fills it, and a gauge needle rises. | flash back out, tilt up to the dome | — | bubble pops, a long inhale-like stretch |
| 160.1 | "The gas **runs an engine**" | A gas pipe `fly_in`s to the **engine-generator container**, which `drop`s with dust and starts: a puff from the stack, vibration, the radiator fan spinning. | 3/4 on the genset | — | engine start, steady drone |
| 161.9 | "that makes **the farm's electricity**." | Glow dashes race along the wires to the barn (the fans speed up), the parlor (its lights come on), the bulk tank (the compressor hums), and the farmhouse (the porch light turns on at dusk). | crane up to a high wide: digester → barn → parlor → house in one 3/4 | — | electric hum, lights clicking on |
| 163.6 | "And **what's left feeds the cornfield**," | Out of the digester, liquid flows into the storage lagoon; an applicator tractor injects it into the cornfield; the corn **grows** tall and green in a wave. | glide south-west over the lagoon to the field, ~12 m high | — | liquid flow, growth shimmer |
| 165.4 | "**which feeds the cows**." | Harvester → bunker → TMR wagon → feed bunk → cows eat → manure → scraper → digester: a **2D dotted loop arrow** draws itself around the whole farm, closing the circle. | high wide (45 m) over the whole farm | 2D loop arrow | rising chime |
| 167.2 | "That's the **digester**." | "DIGESTER" painted on the tank wall. | settle on the digester with the lit farm behind | `label` **"digester"** · `count` **10/10** · profit meter **MAX** (glow) | big ding |

### BEAT 17 — TIP: the collar counts cud (168.3–175.1 s) · Mode: 3D + X-ray + 2D phone graph
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 168.3 | "And that collar also **counts how long she chews her cud**." | Daisy lies in her sand stall doing `chew_cud`: a bolus bump travels up her throat, sideways jaw grinds; a phone card shows a **rumination bar chart**. | low 3/4 close on her head + collar (fills 1/3) | 2D phone bar chart | slow rhythmic chewing |
| 171.9 | "**About eight hours a day**." | **Body window** on her left flank irises open (`N.window_open`): inside, the big **rumen** (`N.sac` with `N.liquid`, churning) and the oesophagus (`N.tube_organ`), with a **cud bolus travelling UP it** (`N.flow`) in time with her chewing. The phone bar reaches "8 h". | side-on, the whole cow in frame | `tag` **"8 h / day"** | soft whoom |
| 173.6 | "If **it drops**, **call the vet**." | The bar falls red; Daisy stops chewing, `low_head_sick`. The farmer taps "call"; the vet's white pickup pulls up at the barn. | ease toward the barn door with Daisy still in frame | `check` ✓ | dial tone, truck door |

### BEAT 18 — LOOP OUT (175.4–178.1 s) · Mode: 3D
| t | WORD(S) | ON SCREEN | CAMERA | STICKERS | SOUND |
|---|---|---|---|---|---|
| 175.4 | "And that's how **one cow and a bucket**" | The camera glides back to **the frame-1 pose** at the oak tree. Early summer morning like frame 1. the camera pushes into the farmer's hands milking Daisy into the pail, exactly the frame-1 close-up, the jets just starting. (The big barn is behind, out of frame, so the last frame matches frame 1.) | **exactly the frame-1 camera** on the last frame | stickers clear; `count` fades | music fades out over the last 0.6 s |
| 178.1 | (cut to frame 1) | Loops into "If you **put** two cows…" | — | — | — |

---

## E0. FRAMING RULES: CLOSE, like Blueprintoon (these win over the keys in E)
- **Default = close or medium-close:** the subject (a cow, the farmer's hands, the part being built) fills **50–70 % of the frame**. Often only part of a structure is in shot: one stall, a corner of the barn, the mixer's auger, the tank valve.
- **Wide shots are rare and short (≤ 1.5 s each)**, used only where the story is about size or layout: the herd drop ("two hundred cows"), the barn turning east to west, the trick-preview hold, the fake-ending farm reveal ("Now the farm has everything"), and the digester powering the farm. Every other key in E that is high or far (> ~10 m from its subject) is pulled in until the subject fills half the frame.
- **Lens:** 35–45 mm for close shots (less wide-angle stretch, rounder animals); 28 mm only for the rare wides.
- **Eye-level or slightly above (0.8–1.8 m)** for animal and people moments, the way a person on the farm would see it. High crane views only for the wides above.
- **Moves stay small between close keys:** a slow push, a slide along the stall row, a tilt with a rising part. The voice dynamics in D0 still apply: faster pushes on excited lines, holds on "That's the ___".
- **Re-check every key in E against these rules in the timing stage.** Where a key breaks them, move it closer, keep its target, and keep the camera speed limits.

## E. CAMERA KEYS (one continuous camera, `SHOTS = [('A', 0, END)]`)
Catmull-Rom spline through every key; no stopping; speed < 6 m/s (the beauty orbit and big crane moves are long, so keep them under that); subject ≥ 1/4 of frame at the start and end of every move. Positions are approximate (x, y, z) in metres, aiming at the named target. Re-aim whenever an actor key moves.

| t | Pose | Aim at |
|---|---|---|
| 0.0 | (60.2, -40.9, 0.55) | the pail + milking hands at Daisy's udder (59.6, -40.2, 0.45): macro, moving from frame 1 |
| 2.2 | (66, -47, 1.6) | fast pull-back to Daisy, farmer, Rosie and the oak (59, -40, 1.0) |
| 5.3 | (66.5, -46, 1.6) tilt up 15° | oak canopy |
| 7.4 | (70, -52, 8) | the big field to the west |
| 8.4 | (40, -60, 25) | herd centre (0, 0, 0) |
| 11.0 | (6, -10, 0.6) | Daisy's legs |
| 12.5 | (3, -6, 0.5) | her hind hoof |
| 14.1 | (30, -55, 15) | slab centre (N–S) |
| 15.9 | (16, 0, 0.7) | slab edge, side profile |
| 17.1 | (8, -30, 0.8) | floor, water flowing north |
| 18.3 | (35, -60, 18) | slab |
| 19.7 | (4, -12, 0.8) | trowel arcs |
| 21.1 | (6, -16, 2) | skid steer |
| 24.0 | (2, -6, 1.2) | Daisy's hindquarters |
| 26.8 | (3.5, -3, 1.1) | hip (X-ray) |
| 28.6 | (12, -20, 4) | the fresh floor (real-time during the rewind) |
| 30.4 | (1, -10, 0.6) | groover blade (moves with it) |
| 31.6 | (1.5, -8, 0.3) | groove macro |
| 33.9 | (2.2, -5, 0.25) | hoof macro |
| 37.2 | (25, -45, 12) | slab + herd |
| 38.6 | (6, -3, 0.9) | Daisy's front legs |
| 41.6 | (14, -20, 6) | standing herd |
| 45.1 | (12, -30, 8) | a stall row (wave) |
| 47.2 | (9.5, -4, 1.0) | Daisy in a stall, side-on |
| 51.9 | (14, -10, 7) | empty stalls (rewind) |
| 53.7 | (9.5, -4, 0.9) | Daisy lying in sand |
| 56.3 | (12, -22, 3) | the sand row |
| 57.5 | (35, -60, 18) | slab + stalls |
| 59.2 | (0, -38, 2.2) | inside through the open end |
| 60.5 | (2, -3, 1.4) | Daisy's head |
| 64.0 | (20, -35, 30) | barn centre (rotation) |
| 66.4 | (10, -70, 12) | whole E–W barn + sun arc |
| 68.7 | (-20, -8, 3) → (10, -8, 3) | stall row fans |
| 70.4 | (0, -5, 3) | feed-alley fans |
| 71.4 | (-2, -3.2, 1.7) | Daisy's wet back at the headlock |
| 73.4 | (-30, -4, 3.5) | down the feed alley |
| 75.5 | (4, -4.5, 1.4) | bunk + headlocks |
| 77.1 | (1.5, -3.0, 1.0) | Daisy's muzzle |
| 79.3 | (-42, 8, 6) | commodity shed + wagon |
| 80.9 | (-50, 16, 3.5) | tub cutaway |
| 86.0 | (-25, 2, 3) moving east | wagon on the feed lane → Daisy |
| 87.3 | (5, -5, 2.5) | wagon + cows eating |
| 88.7 | (-120, -60, 40) | cornfield + farm |
| 92.0 | (-110, -10, 5) moving | harvester |
| 93.4 | (-50, 5, 14) | bunker |
| 94.5 | (-60, 20, 1.5) | tractors cresting the pile |
| 96.1 | (-50, 5, 14) | plastic + tire grid |
| 99.6 | (-80, 34, 2) | bunker end cutaway |
| 102.7 | (-55, 18, 4) moving | loader → wagon |
| 104.1 | (-30, 10, 12) | bunker + wagon + barn |
| 105.5 | (34, -6, 1.3) | farmer + waiting cows |
| 109.1 | (48, -3, 1.5) | parlor from the pit |
| 111.1 | (47, -1.2, 1.2) | udder |
| 111.9 | (46.8, -0.9, 1.0) | teat cup cutaway |
| 112.7 | (48, -4, 2) | row of 8 |
| 115.6 | (50, -2, 1.6) | milk line into the wall |
| 117.9 | (52.5, -1, 1.6) | pipe cutaway |
| 122.9 | (54, 2, 1.8) | plate cooler |
| 124.9 | (53, 5, 2.6) | bulk tank |
| 126.1 | (55, 3, 1.6) → (60, -5, 2.2) | display → milk-house door + truck |
| 129.1 | (6, -15, 2) | Daisy in the back alley |
| 133.2 | (60, -58, 3) → (8, -15, 1.2) | farmhouse window → Daisy pacing |
| 135.9 | (3, -12, 1.3) | Daisy's neck |
| 137.2 | (10, -16, 3.5) | walk + trail |
| 139.3 | (61, -59, 1.0) | phone → farmer (bedroom) |
| 140.9 | (4, -12, 1.5) | Daisy with the collar |
| 142.4 | (60, -40, 12) → orbit → (-50, -60, 35) | barn centre |
| 145.6 | (-25, -11, 2) | back alley |
| 147.4 | (-42, -10, 4) | manure mountain + farmer |
| 150.4 | (-43, -6, 3) | pile + stamp |
| 153.3 | (-10, -11.5, 0.8) moving west | scraper blade |
| 155.2 | (-20, -24, 6) | digester cutaway, side-on |
| 156.8 | (-20, -33, 2) | inside the tank |
| 158.6 | (-20, -28, 6) | dome |
| 160.1 | (-2, -30, 3) | genset |
| 161.9 | (-30, -80, 35) | digester → barn → parlor → house |
| 163.6 | (-60, -60, 12) moving south-west | lagoon → cornfield |
| 165.4 | (0, -110, 45) | whole farm |
| 167.2 | (-10, -62, 8) | digester + lit farm |
| 168.3 | (9.5, -4, 0.7) | Daisy lying, head + collar |
| 171.9 | (9.5, -7, 1.4) | whole cow X-ray, side-on |
| 173.6 | (25, -18, 2.5) | Daisy + barn door + vet truck |
| 178.1 | (66, -47, 1.6) | **= frame 1** |

---

## F. STICKERS (`stickers.json`), one or two on screen at a time
- `count` "parts N/10", top-right, from 18.3 s to the end: 1 floor slope · 2 grooved floor · 3 freestall · 4 fan and soaker line · 5 TMR mixer · 6 bunker silo · 7 milking parlor · 8 bulk tank · 9 activity collar · 10 digester.
- `label` (yellow) on every "That's the ___", plus "a dairy" at 3.9 s.
- `bar` profit meter with a **$** icon, top-left, the whole video (▲ / ▼ as in the beats).
- `cross` / `check`: on every problem and fix, plus the PROS card in the hook.
- `danger` (red words): soft hooves, hip, no fresh corn in winter, bacteria.
- `tag` (number + unit, **US units**): 200 cows, 2 % slope, ½ in deep · 4 in apart, 12 h/day lying, 70 °F + humid, hay · corn · grain, ~1 month, 60/min, ~100 °F, ≤ 45 °F in 2 h, ~12 h, every 21 days, ~15 tons/day, 8 h/day.
- `vs`: mattress 2× vs sand (lame cows).
- `pause` + `rewind`: 28.3 / 28.6 s and 51.6 / 51.9 s.
- `ff` ⏩: ~1 month (99.6), 21 days (134.3).
- `inset`: boot tread (35.4), sauerkraut jar (101.3). `arrow`s: water flow, rotation, air bouncing off.
- `subscribe` (channel SPH Builds): 143.9 s for 2.2 s at x 0.5, y 0.66.
- **Captions:** 1–2 lowercase words, lower third (y = 0.77), white with a thick dark outline, never over the subject.

## G. SOUND
- **Voice:** calm, warm, friendly American teacher voice (`am_puck`, ~3.4 words/s). Never hyped.
- **Ambience from 0 s:** a country morning (songbirds, a distant rooster, wind in the oak, a far-off tractor); it changes per season (meltwater, cicadas in July, crickets at night, snow hush in winter).
- **Music:** NOT in the hook. Fades in over 1 s on the first "But" (7.4 s); very quiet (`music_gain` ~0.45, ducked under the voice); one 0.6 s drop-out on "It isn't." (152.4 s), then back; fades out in the last 0.6 s.
- **SFX:** quiet and literal, as listed in each row: pop on each ghost, click/clack on each part landing, ding on "That's the ___" (skip every other one if it gets busy), whoosh on big camera moves, and real cow sounds (moo, huff, chewing, panting).
- Master at −14 LUFS.

## H. RULES CHECKLIST (check every test frame) + MUTE TEST
- [ ] **Screenplay first:** every row's picture happens ON its word; no line is left without a picture.
- [ ] **Nothing passes through anything:** hooves ON floors, sand and mud (never sinking); cows never inside loops, headlocks, walls or each other (≥ 0.38 m apart); feed on the bunk; the farmer's hands ON the pail, groover, cluster and phone. During the barn rotation the cows are parented to the slab. The alley scraper: cows lift and step over the blade as it passes (real behaviour), never letting it cut through a leg. The rewinds play the exact same frames backwards.
- [ ] **Everything real:** no plain boxes. Real cows (rigged models, real markings, **no horns** on the Holsteins and Jerseys), real machines with their inner parts (augers with knives, liners, plates, agitators), turned pails and bottles, thousands of silage pieces, real sand, real manure texture.
- [ ] **Nothing blank:** grass tufts, clover, rocks and flowers in every foreground; full farm surroundings.
- [ ] **Nothing idle:** every cow moves within every 3 s; swallows, dog, cats, hawk, leaves, corn and clouds are always alive.
- [ ] **Every action complete:** each cow action has wind-up → peak → settle and is filmed close.
- [ ] **Builds are fast:** parts arrive in 0.25–0.35 s, 0.05–0.15 s apart; a whole structure in ~1–1.5 s; the ghost before every new part.
- [ ] **One camera, no cuts**, < 6 m/s, the last frame = frame 1.
- [ ] **Music** comes in on the first "But", very quiet.
- [ ] **BUILD checklist:**
  - "If you…" in frame 1 with its picture.
  - A new problem roughly every 10–15 s.
  - 2 well-meant mistakes, each with a rewind (the smooth floor, the mattresses).
  - "That's the ___" + label for all 10 parts.
  - The fake ending at ~80 % (later than the usual 55–65 %, on purpose: a business farm needs its 9 working parts before it can be "complete").
  - The title myth answered at ~85–94 %.
  - Everyday comparisons: boot tread (grooves), sauerkraut (silage).
  - The tip and the loop line.
- [ ] **MUTE TEST:** with the sound off, a viewer must see:
  - cheap start → 200 cows → mud → sloped floor → slip (✗, rewind) → grooves
  - won't lie down → mattresses → slip + lame (✗, rewind) → sand freestalls
  - heat → turn + open barn + fans + soakers → sorting → TMR wagon → no winter corn → bunker silo
  - hand-milking too slow → parlor → warm milk + bacteria → cooler + tank → missed heat → collar
  - manure mountain → "WASTE" breaks → scraper → digester → power + fertilizer → corn → cows → cud tip

  The $ profit meter tells the business story without words.

## I. FACTS AND SOURCES (for the description)
| Claim in the voice-over | Source |
|---|---|
| Floor slope not more than ~2 % | [UW Hoof Health housing factsheet](https://dairy.extension.wisc.edu/files/2020/10/Hoof-Health-Housing-Factsheet-Blonde-2-1.pdf) |
| Grooves ½ in wide × ½ in deep, 4 in on centre | [Penn State Extension](https://extension.psu.edu/dont-let-floor-resurfacing-slip-your-mind), [MSU Extension](https://www.canr.msu.edu/news/concrete-grooving-in-cattle-barns-keeping-your-cows-in-the-groove-and-on-all-fours) |
| Healthy cows lie ~12 h/day; lameness 24 % on mattresses vs 11 % on sand; sand herds lie longer | [AABP study](https://bovine-ojs-tamu.tdl.org/AABP/article/view/4947/4837), [Dairyland Initiative – stall surface](https://thedairylandinitiative.vetmed.wisc.edu/adult-cow-housing/stall-surface/) |
| Milk starts to drop at THI 68 (≈ 70 °F and humid); fans over stalls + feedline; soakers wet then fans dry | [UKY heat stress](https://afs.ca.uky.edu/files/dairy_feeding_and_management_considerations_during_heat_stress.pdf), [OSU Buckeye Dairy News](https://dairy.osu.edu/newsletter/buckeye-dairy-news/volume-27-issue-3/cool-tips-managing-heat-stress-dairy-cows), [UMN Extension](https://extension.umn.edu/dairy-milking-cows/heat-stress-dairy-cattle) |
| East–west barns: the sun stays on the roof, summer winds cross the barn | [UW–Madison natural ventilation](https://dairy.extension.wisc.edu/articles/natural-ventilation-in-dairy-buildings), [Purdue AE-97](https://extension.purdue.edu/extmedia/AE/AE-97.html), [K-State EP76](https://bookstore.ksre.ksu.edu/download/freestall-barn-design-and-cooling-systems_EP76) |
| Cows sort out long forage; chopping and mixing (TMR) reduces sorting | [UKY TMR management](https://afs.ca.uky.edu/files/managing_the_total_mixed_ration_to_prevent_problems_in_dairy_cows.pdf), [PMC TMR study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8698189) |
| Bunker: pack, cover with plastic, tires touching; ferment 3–4 weeks before feeding | [UW Forage – bunker silos](https://fyi.extension.wisc.edu/forage/managing-forage-in-bunker-silos), [UKY bunker management](https://afs.ca.uky.edu/files/bunker_silo_and_drive-over_silage_pile_management.pdf) |
| Pulsation ~50–65 per minute; the liner opens (milk) and closes (rest) | [USPTO pulsation patent](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6553934), [US Dairy](https://www.usdairy.com/content/2016/how-do-you-milk-a-cow) |
| Grade A: cool to 45 °F or less within 2 hours of milking | [2013 PMO Section 7 (Purdue)](https://www.extension.purdue.edu/4-H/_docs/2013-pmo-final-section-7-grade-a-standards.pdf) |
| Heat lasts ~12 h every ~21 days; collars detect it by activity and also track rumination | [USPTO heat detection](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10952411), [MDPI collar study](https://www.mdpi.com/1424-8220/25/17/5245), [DairyNZ](https://www.dairynz.co.nz/animal/reproduction-and-mating/automated-heat-detection) |
| ~150 lb of manure per Holstein per day → ~15 tons for 200 cows | [Dairy Herd](https://www.dairyherd.com/news/nutrition-reduce-excretion), [UMD manure table](https://extension.umd.edu:443/sites/extension.umd.edu/files/2021-04/Updated%20Manure%20Production%20Sheet%20Aug%202018.pdf) |
| Cable alley scrapers are the most common automatic option | [Ontario OMAFRA](https://www.ontario.ca/page/manure-handling-options-robotic-milking-barns), [Missouri Extension](https://extension.missouri.edu/publications/g2531) |
| Dairy digesters make biogas → electricity for the farm; digestate goes on fields | [EPA AgSTAR](https://epa.gov/agstar/anaerobic-digestion-dairy-farms), [USDA Rural Development](https://www.rd.usda.gov/sites/default/files/rr217.pdf) |
| Healthy cows chew cud ~8–9 h/day; a pause of more than a few hours is a warning sign | [DTN Ask the Vet](https://www.dtnpf.com/agriculture/web/ag/news/article/2018/02/01/inside-story-cows-cud), [Merck Animal Health](https://www.merck-animal-health-usa.com/newsroom/bolster-herd-health-with-rumination-data/) |

**Notes on rough numbers (said carefully in the voice-over):**
- "About a hundred degrees" for fresh milk: cow body temperature is ~101 °F, so milk leaves her close to that.
- "Electricity for the farm" (not "all of it"): how much a digester covers depends on its size; many farms also sell power to the grid.
- **Honest caveat on the digester:** most US dairies do NOT have one (EPA counted ~220 dairy digesters in 2021), because they are expensive. The video shows the smart version, which fits the "perfect modern farm" promise. Sand bedding is hard on digesters in real life, but real farms run a sand-separation lane first, so you can show a small sand-settling lane next to the reception pit if you want that extra realism.

## J. THUMBNAIL AND PACKAGING
- **Thumbnail frame:** the "WASTE" stamp cracking on the manure mountain, with the lit farm and the green digester dome behind, plus the title "Cow manure is NOT waste". Alternative: Daisy doing the splits on the icy floor with a red ✗.
- **Description:** one line on the farm, then the sources from section I.
