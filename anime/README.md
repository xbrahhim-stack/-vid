# Anime toolkit — 「もう一つの名前」 *The Second Name*

Procedural 2D anime renderer (pure skia-python + numpy + ffmpeg). Everything is code-drawn and original.

| File | What it does |
|---|---|
| `paths.py` | Shared paths: fonts in `fonts/anime/`, cache in `anime/work/`, renders in `anime/out/` (both git-ignored). |
| `anime_draw.py` | Characters (`CHARS`), bust rig, faces, 16 expressions (`EXPR`), eyes, mouths, hair, bandage. |
| `anime_body.py` | Full-body rigs. Front: poses, walk toward camera, `sit`, `turn` (3/4 view via a cylinder mesh warp), `reach` (two-bone IK), `arms`/`body` layering, `back=True` (seen from behind), hands with fingers (relax/open/fist/point/grip) and `tremble`, IK-built gesture poses (hands drawn over the face when needed). Side: `walk`, `run`, `sit`, `lean`, `near_arm`/`far_arm` (angles or `("ik", x, y)`), `parts` layering (hugs). Chairs. |
| `places.py` | Locations: harbour night, warehouse, fire, hospital (+ECG), corridor, neon street, news screen, office, mirror room, rain. |
| `inserts.py` | Hand close-ups: phone message 「隠したか？」, the LEFT hand writing 「俺は湊だ」, Hayate's letter 「湊へ」. |
| `music.py` | Original score → `work/music.wav` (run once before the demos). |
| `trailer.py` | The 60 s trailer. `python3 anime/trailer.py out.mp4 [t1,t2…]` (times = preview stills). |
| `walk_demo.py`, `moves_demo.py` | Motion demos (walk; run/sit/touch/3-4 view/inserts). |
| `poses_sheet.py`, `body_sheet.py`, `expr_sheet.py` | Model sheets. |
| `scene.py` | **Scene renderer**: a JSON scene file → video. Cast with keyframes (x, size, turn, sit, lean, pose blending, emotion, walk/run, hold/touch/hug), camera presets (`wide`, `full`, `medium`, `close`, `extreme`, `two`), push-ins (`to`), over-the-shoulder foreground (`ots`), depth of field, grades, fx (rain, ecg, fire / fire_back / fire_low, beams, smoke, lamp, blinds), held items (`coat`, `phone`), outfit changes, whole-body rotation (`rot`, e.g. lying down), wrapped EN/AR subtitles, voice files with lip-sync from their loudness, music ducked under speech, parallel rendering (all cores; `ANIME_JOBS=n`). Format documented at the top of the file. |
| new cast / places | `mio` (chestnut bob, cafe apron), `takamiya` (silver slick hair, three-piece suit), `extra1`…`extra8` passers-by; places `cafe`, `tower`, `cemetery`, `station`, `apartment`, `washitsu` (with ambience, footsteps and auto lighting); grades `dusk`, `flashback`. |
| `lighting.py` | Per-character lighting: each character is drawn in its own layer and an image filter adds a hard cel-shadow band away from the light, a rim light on the lit edge (both edges for fire behind), a bolder outer contour, plus a flickering warm up-light in fire scenes. Chosen from place/grade/fx; override per shot with `"light": {x, rim, shade, k, back, up}` or `"none"`. |
| `screenplay.py` | **Screenplay → scene**: write `SCENE / AT / who [emotion]: EN \|\| AR / DO / WAIT / SFX / CUE / INSERT / CARD` in a `.scr` text file; camera (establishing wide, two-shot, over-the-shoulder, close-ups on strong emotions and inner voice), shot lengths, facing and walking are worked out. Render it directly with `scene.py file.scr`. Gestures per line: `akari [sob] {face}: …` (think, face, cover_mouth, arms_crossed, hips, fists, shrug, reach_out, stop, hand_chest, hand_heart, point, wave); `DO minato view=back` turns smoothly front → 3/4 → profile → back (`turn_time`); `tremble=0..1` shakes the hands (automatic a little on sob/cry/pain/shock). Faces: eye saccades (`A.saccade`), tears that well up → first drop rolls down → streams (timed from the emotion change), and mouth visemes from the Japanese line (`A.vowels`: kana → a/i/u/e/o/n, kanji = two morae; Latin vowels as fallback). |
| `sfx.py` | Procedural sound: ambience beds (port, warehouse, fire, hospital, corridor, street, office, room, rain) and one-shots (footsteps on wet/hard/soft floors, explosion, impact, beams, body fall, cloth, heart monitor, phone, heartbeat, doors, glass). `python3 anime/sfx.py` writes a demo. |
| `score.py` | Original music cues as seamless loops: night, sad, tension, warm, mystery, climax, hospital. |
| `scenes/` | Scene files. `ep01_part1.json`: Episode 1 opening — rainy port, missed calls, warehouse, coat handoff, fire, title card, hospital (nurse, doctor, Akari) — 44 shots, ~2:34. `ep01_hospital.json`: the hospital part alone, ~39 s. |
| `story/` | Season bible (22 episodes) and the Episode 1 script (JP / romaji / Arabic). |

```bash
python3 anime/scene.py anime/scenes/test_screenplay.scr      # straight from a screenplay (cached per shot; writes .srt files too)
python3 anime/scene.py anime/scenes/ep01_hospital.json            # -> anime/out/ep01_hospital.mp4
python3 anime/scene.py anime/scenes/ep01_hospital.json --at 7.5    # preview still
python3 anime/music.py                       # once
python3 anime/moves_demo.py anime/out/moves.mp4
python3 anime/moves_demo.py x 9.6,26         # preview stills -> anime/out/_md_*.jpg
```
Rendering is cached per shot (`anime/work/shot_cache`): after an edit only the changed shots are drawn again (`--no-cache` to force). Every render also writes `.srt`, `.en.srt` and `.ar.srt` next to the video for YouTube.
Subtitles: English on top, Arabic below. Fonts: SIL OFL 1.1 (licences in `fonts/anime/`).
