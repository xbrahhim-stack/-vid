# PRO 3.0 QA results

- 1. character combos (build x outfit x emotion): 1540/1540 drawn (3.3s)
- 2. actions x builds x directions: 192/192 computed
- 3. hair x face shapes (+beard, moustache, nose, glasses): 96/96
- 4. icons drawn: 233/233
- 5. visual effects at 4 moments: 56/56
- 6. asset registry: 233 icons, duplicates [['airliner', 'airliner_hd'], ['car', 'car_hd'], ['cargo_plane', 'cargo_plane_hd'], ['cargo_ship', 'cargo_ship_hd'], ['container_ship', 'container_ship_hd'], ['fighter', 'fighter_hd', 'jet'], ['pickup', 'pickup_hd'], ['tanker', 'tanker_hd'], ['tanker_truck', 'tanker_truck_hd'], ['truck', 'truck_box', 'truck_hd'], ['warship', 'warship_hd']], broken none
- 7. every set (55) rendered through the full renderer in a stage shot, 9:16: OK
- 8. 12 camera angles x 2 moments, 9:16: OK
- 8. 12 camera angles x 2 moments, 16:9: OK
- 9. validator on the all-events story: 0 errors []
- 10. all 22 interaction events in one shot (11 frames): OK
- 11. validator catches wrong data: 12 errors, 2 warnings found in a deliberately broken story
- 13. performance 1 characters / 2 props / 1 effects, 540x960: 0.29 s per frame incl. process start (OK)
- 13. performance 5 characters / 6 props / 4 effects, 540x960: 0.31 s per frame incl. process start (OK)
- 13. performance 10 characters / 12 props / 8 effects, 540x960: 0.32 s per frame incl. process start (OK)
- 14. peak memory of the QA process: 130 MB

FAILURES: 0
