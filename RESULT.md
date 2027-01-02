INCOMPLETE
R13-SEAM-LEARN-EVIDENCE, live review, 2 January 2027, 01:45Z. No `Fix done` yet, so no verdict.
Newest head read: d7981fe625 (01:39:22Z; 00140e7752 is the same tree in two commits). Newest head run: 5b9a3a2a3b; by its diff the later head only moves code.
Bases: f460722349 and, after the predecessor's later merges, 59395ad308 and 44c950a210. Every pair ran on one machine.

FINDINGS: twelve sent while the head moved, all blocking; time, head and check of each stand in FOUND.tsv
- OPEN, L12 (sent 01:41Z, a regression made by the answer to L11): in a house with a heat counter and the pump's COP sensor, another COP sensor voids the COP scale and keeps the house loss learned with it. Asked over needed power 1.168, 1.341 and 0.857 on the head, 0.940, 0.902 and 1.064 on the base, for a sensor that read 1.25, 1.5 and 0.8 times the truth (probes/copcounter.py; nothing replaced: equal on both trees).
- Settled by own runs: L1 L2 L3 (2328069453), L4 L5 (ba294fbd02), L6 (6507118436), L8 (ff94707f6b), L7 L9 (41318d0ff5, again at 5b9a3a2a3b), L10 (5b4420096b), L11 (5b9a3a2a3b: 0.700 of 239 samples kept, as on the base).
- The fault the design's last review names in e1dec34b16c is gone: metered space heat is no instant kind, only a standing defrost refuses it; the curve's supply figure is asked as one.

NOTES, none blocking
- LOSS_TRUST_PER_H is 0.3, the approved design says 20 % per hour. The fixer's state file gives the reason (at 0.2 the boost replay settles at 1.0615, over its bound); not run here. An 8 h opening (loss times 1.75) moves a settled house by 0.049 in the group's harness, as the guide says (5 %).
- Offline that comes at least every 3 h for over 3 h counts for nothing however long it stands: 10 minutes in every third half hour folds 57 of 60 (fault, cooling, stove 40 of 60); the design's table says 0. The value is not hurt: 0.9743 against 0.9708 with no event and 0.9726 for the others.
- A fault that stands 12 minutes and changes its code for the last 20 s is counted by the last code alone: folded (191 samples against 168), value unmoved (1.0444 against 1.0446).
- A stove on for 20 minutes every hour between reads is taken for a flapping signal after 3 h: 187 samples and 0.724 against 96 and 0.757 when refused; the base 191 and 0.724.
- A legible duty word outside the vocabulary between two reads is `asked`, the design says `missed`: a heat counter without a power reading folds 95 of 95 spans, 373.8 read of 277.8 kWh true; the base folds 47.
- A heat counter 15 minutes late: 258.0 of 293.4 kWh, scale 1.0288, on both trees. Four unread charges a day: 1.110 on both. `_resolve_away` voids only the hot-water promises, on main too.

SUSPICIONS, NOT RUN; the base voids nothing there either
- Beside a heat counter a replaced power meter voids nothing, though the draw times the COP carries the slab between the counter's steps, as in L12.
- A heat power meter exchanged for a heat energy meter is another slot, so neither replaced nor a new basis: the pair learned on the old one stays.

FROM SENSOR TO STORED VALUE, followed to the end
- House loss: reads, `_close_interval`, `_replay_gate`, `Stood.since`, `_async_learn_house`, `loss_trust`, the store with count, anchors and sensor ids; load by `without_swapped`, `_reanchor`, `taught`.
- Lower floor and zone groups: `_async_learn_splits`, `fold_splits`, `stored_splits`, `swapped`.
- COP: `_fold_cop` per interval, `close_span` per counter span, `observe_cop` for the pump's own sensor; `_cop_load_key`.
- Tanks: `async_learn_dynamics`, `StandbyCooling.load`, `async_learn_buffer`, marks since the thermometer last stepped.
- Curve, flow lift, radiators, defrost derate, draw range: `track_comfort`, `fold_flow_lift`, `_async_learn_emitters`, `_record_accuracy`, draw_range.

RUNS
- End to end with charges and rests: 12 days 871.5 of 871.4 kWh, 264 samples, 0.9994; 20 days at +10 C 751.3 of 750.6, 440 samples, 1.0010.
- Words 192 of 192 folds in every slot; duty sensor 200 of 200 in every house; two words in a row 200 of 200 at 41318d0ff5.
- The finders' harnesses: an unseen charge beside a late counter admitted 1 on the base, 0 on the head; a replaced solar sensor voids the aperture alone.
- The merge 41318d0ff5 lost no check of either side (titles compared in six test files). Structure budgets only fall.

NOT READ, NOT RUN: the predecessor's own change in 44c950a210; the group's test section to its end (stopped unfinished after 40 minutes); own mutants; the scoped gate, the mutation table and the closures.
LEFT: L12 and the two suspicions, the delta after d7981fe625, the scoped gate, mutation table and closures at the frozen head, then the one verdict.
