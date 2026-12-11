# The rabbit-hutch Short: the reference project (approved by the user, Dec 2026)
"That wooden hutch is NOT your rabbit's home", 149.5 s, 1080x1920, 30 fps. The user's verdict: everything
perfect: screenplay followed word by word, timing, speed, automatic building, animal movement, no overlaps,
sounds, music and voice. Repo: snehapriyachepoori/rabbit-hutch-short, branch claude/upbeat-brahmagupta-8ondde (d81c41f).

Start every new video by copying these files next to `scripts/` + `assets/` in the new project folder and
rewriting them for the new topic (keep the structure, change the content):
| File | What it is |
|---|---|
| script.txt | the approved script, one sentence per line |
| shot_plan.md | the screenplay: the world + the word -> action table |
| words.json | word timings from tts.py (voice.wav is made again per project) |
| timing.py | event dict E from the words (`w(word, after)`), REWINDS, rewind ends |
| scene.py | the whole world built once: garden, hutch + run as pieces on empties, real props, characters, signboards |
| anim.py | actors (keys + action windows + species gait + idle), placement solver, set_state (arrival moves, ghosts, weather, rewinds), world sway, ONE camera (CAM keys) |
| make_cues.py | stickers.json, sfx.json, style.json (grades, music_in, music_gain) |
| CLOUD_RENDER.md | the instructions the cloud session follows (test frames first, user approval, full render) |
| .gitignore | keep frames, renders and mp4 out of git |
See `references/production-workflow.md` for the why behind each part.
