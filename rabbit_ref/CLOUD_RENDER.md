# Rabbit Short: cloud render steps

Title: "That wooden hutch is NOT your rabbit's home" (149.5 s, 30 fps, 1080x1920).
Blender 5.3 is the Python package bpy: run /opt/bvenv/bin/python script.py -- args, never blender.exe.
Setup: see the one-time setup at the top of render_cloud.sh (venv + bpy==5.3.* + Mesa EGL + ffmpeg).

## Step 1: test frames FIRST (the user must approve them before the full render)
```bash
CHECK_TIMES="0.8,2.5,5.0,6.4,9.9,12.0,16.5,19.8,22.5,25.0,27.2,29.2,31.2,35.8,38.8,41.5,46.5,51.8,56.5,64.0,70.5,77.5,85.8,89.0,93.5,98.5,104.5,108.0,113.5,117.8,120.8,128.5,134.5,136.4,139.5,146.5" bash render_cloud.sh check
```
- Fix any Python error in scene.py / anim.py first (they were written without being run inside Blender).
- Then run post.py on those frames too (stickers, captions, grades) so the user sees finished-looking frames:
  copy frames_check/NNNN_A.png into frames/, run `python post.py N N` for each, collect final/NNNN.png.
- Send the user EVERY test frame (all ~36, labelled with time) plus a contact sheet. Do not start step 2
  until the user says the frames are approved. Apply their fixes, re-render only the changed frames, send again.
- Check each frame yourself too: subject big and readable, rabbits visible (not hidden by mesh or walls),
  nothing idle, garden bright and full, ghosts not a lime wall, captions not covering the subject.

## Step 2: full render (only after approval)
```bash
python make_cues.py           # stickers.json, sfx.json, style.json (already committed; rerun only if timing changes)
bash render_cloud.sh 2 1.0    # every frame, 100 %, crash-safe; progress in render_status.txt
python review.py out.mp4      # fix every FAIL
```
Run it as a tracked background command and relaunch at each timeout (see references in the skill:
cloud-render.md). Check progress every 2 hours with send_later. Send the user the final out.mp4 +
review/contact_sheet.jpg. Commit code fixes only (never frames or mp4).
