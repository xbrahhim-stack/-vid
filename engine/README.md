# Engine map

`python3 -m engine <command> <P>` (see `__main__.py`). Before running, every command checks the project folder and stops with a one-line message if something is missing: the folder, the voice, the `.srt`, `story.json`, `timing.json`, or `work/video.mp4` / `work/mix.wav` for `final`.

## Version files are layers, not copies

Files with `_extra`, `_pro`, `_pro2`, `_hd`, `31`, `4` or `2` in their names were added by later releases (3.0, 3.1, 3.2, 4.0). They are **not** old copies of the base file. Each one either registers new entries into a shared registry, or adds a feature that the base file calls into. Old stories render exactly as before, because nothing in the base file was replaced.

| Registry | Base file | Layers that add to it (in load order) |
|---|---|---|
| `ICONS`, `DOCS` (icons and table documents) | `props.py` | `props_extra` → `props_world` → `props_pro2` (which pulls in `props_pro`; it never overrides an existing name) → `props_hd` (detailed vehicles; old vehicle names are aliased to the HD versions) |
| `SETS` (places) | `sets.py` | `scenery` (desert, sea, castle...) → `scenes_modern` (hospital, court, cities...) → `scenes_pro` (alley, mall, prison...) |
| `KINDS` (shot kinds) | `shots.py` | `shots_extra` (+ `shots_ai` chapter/tech cards) → `shots_geo` (`geomap`, `map`) → `shots_pro` (`stage`) |
| outfits, hats, items, roles | `kit.py` | `kit_extra` (+ `kit_roles2`, `kit_mil`) → `kit_pro` (builds, hair, faces, emotions, actions) |
| SFX | `audio.py` | `audio_extra` (moods, ambience, effects) → `audio_pro` (world-event sounds) |

Feature layers (the base file calls them; they replace nothing):
- `geo.py` → `geo31.py` (geography data), `shots_geo.py` → `shots_geo31.py` (the 3.1 dynamic map renderer, used when a spec asks for a 3.1 feature).
- `kit.py` mouth → `lipsync4.py` (mouth shapes from the real voice).
- `artext.py` → `typo.py` (advanced typography built on top of artext).
- `fx.py` → `fx_pro.py` (world-space per-frame effects).

The three `norm` functions (`timing.py`, `story_ai.py`, `context.py`) look alike but differ in detail (which letters they fold, whether punctuation is stripped). Cue matching, text-to-story keywords and scene-logic checks each depend on their own version, so merging them would change results. Keep them separate.

## By job

| Job | Files |
|---|---|
| CLI and checks | `__main__.py`, `assets.py` (registry, validator, edit/undo), `panel.py` (control panel) |
| Timing | `timing.py` (SRT → units and word times), `timeline.py` (shot times, cues, silent cards) |
| Text | `artext.py` (HarfBuzz shaping, RTL/LTR runs), `typo.py`, `i18n.py` |
| Characters | `kit.py` (`draw_char`, joints, legs, lighting, grade), `kit_extra.py`, `kit_roles2.py`, `kit_mil.py`, `kit_pro.py` (`ACTIONS`: walk, sit, stand_up, lie, drive...), `continuity.py`, `lipsync4.py` |
| Props and icons | `props*.py` |
| Places | `sets.py`, `scenery.py`, `scenes_modern.py`, `scenes_pro.py` |
| Shots | `shots.py` (base `Shot`, `camera()`), `shots_extra.py`, `shots_ai.py`, `shots_geo*.py`, `shots_pro.py` (the `stage` shot: events compiled into time segments) |
| Camera | `cine.py` (angles, headroom, prop framing), `atmos.py` (moves, weather, grades, transitions, captions) |
| Effects and marks | `fx.py`, `fx_pro.py`, `marks.py` (arrows and signs on any shot) |
| Speed (4.27) | `fastpix.py`: numba one-pass kernels for the light layers, `finish`, grades and grain, and OpenCV resampling of the background / light / glow images; `kit.py` / `atmos.py` keep the numpy maths as fallback and reference (`TS_NO_FAST=1` uses it) |
| Journey kit | `journey.py` (sets `river`, `landing`, `walled_city`, `mosque`, `berber_camp`; `draw_pre` for `sail` / `fire`; registered by sets.py or by itself; `draw_post` paints the front water over swimmers; `swim_y`) + `work.py` recipe `swim` (LOOP_ONLY; `dir` from the walk) + `shots.WORLD_SETS` / `vworld_layout` (narrow frames keep actor x and frame them with the camera); journey maps: `shots_geo31.journey_routes` turns story `journey.stops` + a geomap's `journey` (upto/from/future/view) into past / leg / future routes and a camera; new cities in `geo.py` |
| Historical maps | `geo_hist.py` (REALMS rings + colours, REGIONS / SEAS names; `prepare` turns modern layers off, `draw_land` one colour + coast, `draw_realms` clipped to land, `draw_names`, `legend_rect` / `draw_legend`), hooked from `shots_geo31.Dyn` when the spec has `era` |
| Epic kit | `epic.py`: FACTIONS / `banner_color`; riders (`ride_opts`, `rider_frame`, `draw_ride_back`, `draw_reins`, `dust`; hooked in `Actor.draw`); `Battle` (cached `_sprite`s stamped per row); `draw_flag`; inserts `_ins_poster/letter/ring/counter`; `search_torches` / `search_dark`; `meet_ov` (per-frame `Actor.ov`); `year_spans` / `draw_years`; `EPIC_ROLES` registered into kit_extra.ROLES. Hooks: `setup` (Shot.__init__), `draw_pre` / `draw_post` (Wide.world), `screen` (Shot.screen) |
| Epic kit 2 | `epic2.py` (chained from epic.py): `embrace` (POSES embrace_*, ARM wrap / lift / pledge), `duel_ov` / `duel_sparks`, `pursuit_*`, `_seated` + `pledge_draw`, `silhouette_*` (actors layer in Wide.world) / `blackout`, set `open_sea` + `voyage_*`; `Actor.ov['arms']` overrides the arms; atmos grade `chronicle`; audio_extra moods `lament` / `war`; `approach_draw` + `_pole_banner` (4.19); `shots_geo31.Dyn._city_flag` (place flag / capture) |
| Modern war kit | `modern.py` (chained from epic2 setup / draw_pre / draw_post): `tank` / `humvee` / `draw_vehicle`, `convoy_*`, `vehicles_draw` + `_muzzle`, `statue_*` + `_chain` + `statue_crowd`, `hole_*`, `ins_countdown` (registered as epic `_ins_countdown`), `raid_*` (search light flashlight), `nightvision` (atmos grade), `combat_helmet` hat, `MODERN_ROLES` |
| Modern war kit II (4.21) | `modern2.py` (chained from modern setup / draw_pre / draw_post): `draw_dates` + `date_spans` (called first by epic `draw_years`), `skyline` + `victory_arch`, `bombing_*`, `firefight_*`, `aircraft_draw` / `heli_pos` / `heli_light`, `flag_cloth` (used by epic `draw_flag` when a flag has `design`) + `mini_flag` (vehicle `flag`), `court_room` / `court_front`, inserts `ins_news` / `ins_cards` / `ins_tally` / `ins_board` (registered as epic `_ins_*`); `audio_modern.py` sounds registered into `audio.SFX` / `AX.AMB`. 4.22: `podium_back` / `podium_front`, `siege_draw` (uses `rifleman`), `statue_drape` (called inside modern `statue_draw`), `ins_medical` |
| Modern war kit III (4.23) | `syria.py` (chained from modern2 setup / draw_pre / draw_post, imported by modern.py so its roles / vehicles / insert register early): `howitzer` + `pickup` (into `modern.VEH`, `modern.RECOILS` passes recoil), `shelling_plan` / `shelling_draw`, `cargo_shape` / `cargo_draw` (called by modern2 `aircraft_draw` for type cargo), `ins_radar` (`epic._ins_radar`), `cellblock_*`, `gate_draw`, `city_skyline` (aleppo / hama / damascus / moscow; takes over `shot.skyline` as `shot.city_sky`), `day_chip` (called by modern2 `draw_dates`), `verdict_draw`, `SYRIA_ROLES`. Flags `syria` / `syria_rev` / `russia` / `iran` live in modern2 `flag_cloth`; factions `regime` / `opposition` / `russia` / `iran` in epic carry a `design` that shots_geo31 `_city_flag` paints; sounds in audio_modern. |
| Modern war kit IV (4.24) | `syria2.py` (chained from syria setup / draw_pre / draw_post; imported at the end of syria.py so its roles replace the old assad look): `flag_state` (epic `draw_flag` swap), `flags_setup` (`on: citadel`), `map_control` (called by shots_geo31 `Dyn.draw` in map space), `map_setup` / `map_extras` (spotlight + sneak, screen space), `narrow_box` (shots_geo GeoMap 9:16 frame), `occ_rects` (labels keep off the calendar), `FLAG_K`, `boarding_draw`, `celebration_draw`, `office_draw`, `subscribe_zones` (typo / label obstacles, only with `clear`). `publish.py`: `cut` (parts + subscribe overlay, ffmpeg; `_busy` + `_pick` time the button into a text-free gap) and `thumbs`. kit `draw_char` reads `neck` / `forehead`; geo `bbox_for_places(ar=)` gives 9:16 maps their own aspect; shots_geo31 places names after all pins / flags. |
| Provinces (4.25) | `syria2.py`: `gov_data` (`data/syria_gov.json`, Natural Earth admin-1), `prov_setup` (Dyn init), `prov_state`, `map_provinces` (map space, before `map_control`, which it switches off) and `map_prov_names` (screen space, after labels, keeps off `occ`). |
| Yemen kit (4.26) | `yemen.py`: Yemeni roles, scenes `tower_house` / Sanaa / Saada / Aden (`SKY_YEMEN`), `protest`, `dialogue_hall`; `kit_yemen.py`: maawaz, jacket + belt + jambiya, shal; `yemen2.py`: chapters (`chapter_spans`, `chapters_txt`, ribbon, card), timeline, fact stamps + source chip, `contrast`, `alliance`, `fuel` / `chart` / `wallet`, `flashback` (hooks `setup` / `draw_pre` / `draw_post` chained from syria2 → yemen → yemen2; `screen_pre` before captions, `screen` after); `data/yemen_gov.json`; `publish.thumbs_wide` (16:9). |
| Series parts | `series.py` (story `parts`: `spans` / `active` from the shot cuts, `draw` the top-right part card from `Shot.screen`, `bottom` keeps the narrow tag / labels under it, `cuts` -> `out/cuts.txt`; `render.whip_flags` hard-cuts into each part) + 4.14 `prison.py` overlays `coats` / `debris` / `search_boats`, morning `cell`, `work.py` recipe `stuck`, `shots_extra.comment_icon` |
| Prison-break kit | `prison.py` (sets `cell` / `catwalk` / `alcatraz`, registered by sets.py or by itself; shot overlays `draw_pre` (searchlight, dummy) / `draw_post` (bars) / `setup` (sounds); `beam_setup` + `draw_beam` for a guard's flashlight) + `work.py` recipes `dig`, `fake_head`, `make_raft`, `paddle` (painters may carry `.back` and `.bob`) + `kit_pro` moves `sneak`, `crawl` (PROFILE), `climb` |
| Work recipes | `work.py` (`mix_chem` / `cook` / `fix` / `write` poses: `Job` timing (steps squeezed, loop, result on `result_at`), `reach()` two-bone arms as `('at', elbow, hand, show, shape)` specs for `kit._arm`, the table and its things painted in the actor's frame by `draw_front`; `TS_WORK=0` off; the draft picks them via `draft.find_work`) |
| Shorts | `shorts.py` (`shorts`: scores shot-aligned 30-60 s windows, builds `P/shorts/short_N/` sub-projects, renders them 9:16 with `captions.mode = "keywords"` drawn by `atmos._keyword_caps`) |
| Set looks | `setvar.py` (6 variants per set: knobs, wall / floor repaint, tone; wraps every entry of `SETS`; `Shot.prepare` sets the shot's variant; `TS_SETVAR=0` off) |
| Hands | `hands.py` (hand shapes per arm pose, gesture poses, talking hands; drawn by `kit.draw_char`; `TS_HANDS=0` turns it off) |
| Idle life | `idle.py` (uneven blinks, breath, weight shift with planted feet, glances; used by `shots.Actor` and the crowd; `TS_IDLE=0` / `"idle": false` turns it off) |
| Direction from text | `draft.py` (`draft`: timing.json → a story.json built unit by unit), `story_ai.py` (`ai --scenes`: text → stage scenes), `context.py` (scene-logic fixes before render), `suggest.py` (proposes maps and cards) |
| Maps | `geo.py`, `geo31.py` |
| Render and sound | `render.py` (parallel segments, contact sheets, concat), `audio.py`, `audio_extra.py`, `audio_pro.py` |

## Rules for new code

- Register new things in the shared registry (`ICONS`, `SETS`, `KINDS`, `ACTIONS`) from a new or existing layer. Don't fork a base function.
- All text goes through `label()` / `text_w()` / `wrap()` in `kit.py`, never `canvas.drawString`.
- Static drawing goes into the per-shot caches built in `Shot.prepare()`. Full-frame effects go through numpy (`finish`, `multiply_into`, `add_into`, `hblur`).
- Anything drawn at eye level on a face (glasses, masks, tears...) must place itself with `kit.eye_x(ex0, face)`, so it stays on the eyes when the head turns.
- Run the tests in `tests/` before committing (`run_qa.py`, `run_qa31.py`, `test_*.py`).
