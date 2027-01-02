Design done: 93c0c40511ccb078b4b4c4313657ef9f2d61b205
Group R13-INPUT-RANKING, on design/r13-input-ranking, measured at b98e37619a (settings table, work in progress).
- One new file, input_rank.py, holds one ordered list of sensors; setup, overview, entity and card read one result, worked out at load. Three old rankings go: prototype 150 lines in, 715 out, architecture score +0.2280.
- Needed: what a switched-on feature cannot work without. Most: indoor, power meter, hot water tank. Some: buffer, outdoor, lower floor, floor return.
- Live review: nine points, all taken in the note; decided, not built or measured. The prototype is older than they are.
- R13-FIRST-HOUR must read: offered(keys) is gone; it is missing(config, params, page).
- Prototype: plans unchanged over 57 fixtures.
- Weakest: assumed errors; no run settles meter against tank.
- Not run: the card, translations, entities.py and features_surface.py, zone groups, wood, solar, price areas, slow machine.
- The note is about 2,200 words, longer than two pages.
- Owner's questions: four, at the end of design.md, each with a recommendation.
