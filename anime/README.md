# Anime toolkit — 「もう一つの名前」 *The Second Name*

Procedural 2D anime renderer (pure skia-python + numpy + ffmpeg). Everything is code-drawn and original.

| File | What it does |
|---|---|
| `paths.py` | Shared paths: fonts in `fonts/anime/`, cache in `anime/work/`, renders in `anime/out/` (both git-ignored). |
| `anime_draw.py` | Characters (`CHARS`), bust rig, faces, 16 expressions (`EXPR`), eyes, mouths, hair, bandage. |
| `anime_body.py` | Full-body rigs. Front: poses, walk toward camera, `sit`, `turn` (3/4 view via a cylinder mesh warp), `reach` (two-bone IK), `arms`/`body` layering. Side: `walk`, `run`, `sit`, `lean`, `near_arm`/`far_arm` (angles or `("ik", x, y)`), `parts` layering (hugs). Chairs. |
| `places.py` | Locations: harbour night, warehouse, fire, hospital (+ECG), corridor, neon street, news screen, office, mirror room, rain. |
| `inserts.py` | Hand close-ups: phone message 「隠したか？」, the LEFT hand writing 「俺は湊だ」, Hayate's letter 「湊へ」. |
| `music.py` | Original score → `work/music.wav` (run once before the demos). |
| `trailer.py` | The 60 s trailer. `python3 anime/trailer.py out.mp4 [t1,t2…]` (times = preview stills). |
| `walk_demo.py`, `moves_demo.py` | Motion demos (walk; run/sit/touch/3-4 view/inserts). |
| `poses_sheet.py`, `body_sheet.py`, `expr_sheet.py` | Model sheets. |
| `story/` | Season bible (22 episodes) and the Episode 1 script (JP / romaji / Arabic). |

```bash
python3 anime/music.py                       # once
python3 anime/moves_demo.py anime/out/moves.mp4
python3 anime/moves_demo.py x 9.6,26         # preview stills -> anime/out/_md_*.jpg
```
Subtitles: English on top, Arabic below. Fonts: SIL OFL 1.1 (licences in `fonts/anime/`).
