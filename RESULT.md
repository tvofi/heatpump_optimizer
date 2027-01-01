INCOMPLETE
1. Capped fuse, #5065: a leg runs where the pump control would run it (`planned_draw_runs`), at whatever power, and a quarter that is over is held to that level, hot water as heating. A quarter partly over is open for the part that is left; nothing is compared with the pump's size and no half quarter is given up.
2. #5079 (note 2) is in it, as commits of its own: the control judges a planned run by the length the plan gave it, not by what is left; its shortest run carries a late one into the next quarter. Plans and costs do not change.
3. Work head 9b59cb4acda27c376937c8313085d2e3022cb96d. Running: the scoped gate on the code of both fixes, and the mutants of the #5079 lines. Then closures, body, and the result.
