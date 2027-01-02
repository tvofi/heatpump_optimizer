INCOMPLETE, runs going at 5b5285381c6c5bea2af9cba95b8b26cd2b486cb8

# R13-REPLAY-HOME

Code: `refs/heads/handoff-wip/r13-replay-home`, merged with `origin/main` `307d9a2dff9`. Body and title: `BODY.md`, `TITLE.txt` on this ref. Nothing is opened, commented or pushed elsewhere.

Every finding of the group is met. #3758 is the class issue: its three tool instances are closed, its product seams belong to other groups, so the body says "Part of" and does not close it.

## The two blocking faults of the second review, at both ends

| | `08c11494b8` | this head |
|---|---|---|
| a set-point's range and step | dropped. A 47.5 target is written as 47, nine times in 8 replayed hours, and nothing says so | carried, from the entity at a download and from the registry by the exporter. Written once, 47.5 |
| an older file without them | silent | `debug_replay.py` prints `NOT STATED` and the set-point's masked id |
| 3 h of `synthetic-dhw-only.json` with the power meter's rows taken out | `booked=0`, pass, exit 0 | `booked=2`, 0 of 5 spans, the meter named, fail, exit 1 |
| the same with the rows | pass | pass, 5 of 5 spans |
| a restart or a reload inside the window | the whole comparison was skipped | only the span it cut open is left out |

A total is excused by the home's settings alone: no power meter mapped, or, for the cost, own solar. The output then says NOT JUDGED and why.

The three notes of that review are repaired too: a mapped input without a row is named in `withheld`, `startsAt` price rows are kept, and `assumed_state` is carried.

## After the approval at `632f6d5097`

- The download states a tariff by kind and year: in the replay half, in the configuration section of `diagnostics.py`, and in a file `export.py` makes. One check in each place, red before.
- The replay prices the same grid fee and the same peaks for every tariff of the catalog: it reads the numbers, not the name.
- `origin/main` is merged in, without a conflict.

## Left, by name

- **For the release notes:** going back to an older release in the middle of a debug collection drops the rows the newer one stored, because they carry `cycle`.
- **Unit:** the file does not say whether the home counts in Fahrenheit. A climate's or water heater's target is then read as Celsius in the replay. Main does the same.
- **Size:** a climate's rows grow by up to three attributes each.
- **Not run:** `tests/stress.py`, left to GitHub's run.
- **On the server, not the change:** two checks of `tests/entities.py` need what the box lacks. One builds the release ZIP and there is no `zip`; the other is `roster_lib.py --self-test`, which fails the same on main there.
- **Speed:** the cost budgets of the two replay fixtures read over on that box, as they do for main.

## Decision this job feeds

Whether group R13-REPLAY-HOME goes to review and into the release, and whether the lead can close E13-BUNDLE with one local run.

## To check on a real download (the lead, on the machine that holds one)

Run from a checkout of the head, the file as Home Assistant wrote it, not unwrapped. A download made with this version is needed for the lines marked N; the others work on one already made.

1. `PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_ingest.py --bundle FILE` reaches a verdict. `replay-present` and `stores-in-domain` are new: a fail there on a healthy home is a fault of mine, and its text names the store and field.
2. `python3 tools/replay/debug_replay.py --bundle FILE`, from a shell with no time zone set:
   - it runs to the end (main stops before the first cycle);
   - `time_zone` is the home's;
   - `learners_restarted=none`. A key named there means the two copies of the configuration did not pair for it: note the key, never the id;
   - `starts_in_window` is the number of restarts and reloads you know of;
   - `spawned=0` and `booked=0`, with `booked_energy_spans` and `booked_cost_spans` well above 0. `booked` above 0 on a home whose meter has gaps, or whose price entity's state is not the price it publishes, is worth a look before it is believed;
   - a home on its own price fetch: `price_steps_issued` above 0 and no `PRICES END` line.
3. The same with `--start` and `--end` around one evening, to see hot-water windows at the right local hour.
4. `python3 -I tools/audit/regret_oracle.py installs --bundle install-1=FILE`: `metered` is a figure of the same size as `C_real`, or `NO-READ` (no meter, no price, or no price for over 1 % of the energy). This is the run that closes E13-BUNDLE.
5. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r10_scores_envelope.py --bundle FILE`: `tree_grade` equals the grade the Health page shows.
6. `python3 tools/replay/install_replay.py --install install-1 --bundle install-1=FILE` exits 0.
7. N: a new download holds the home's hot-water windows, quiet hours and fee rules in the replay half, as times and numbers only, and `withheld` names what is missing. Read those lines once for private text before the file goes anywhere.
8. N: the pump's mode select has `options` in its rows, each set-point has its range and step, `withheld.attributes` and `withheld.unrecorded` name nothing you would expect to see, and a sensor that keeps one value has a time in the fourth cell of its row.
9. N: with pump control on, `manifest.cycles` is about the number of planning cycles and `manifest.rows` is larger.
10. N: how long the download takes. It asks the recorder once more per mapped entity, over ten days more than the collection's window. I could measure that only on a recorder with a few rows.

## What could not be shown here

- Point 10. The real recorder I ran (Home Assistant 2026.12.4, SQLite) held one entity.
- The finders' D15 figures are private, so for those nine findings the before and after are from synthetic downloads, named in the body.
- The twin harnesses of D1-s3-74, D1-s3-83, D14-s3-77 and D14-s3-78 are on no ref of origin. Their counts are re-taken by checks in the tree that state the same case.

## Findings of the first live review

The eight blocking ones are repaired at this head; of three notes two are repaired and one is named in the body. Each probe named below was run on the repaired code.

- F1, the quadratic walk: one bisect a row. A week of 10-second rows takes 0.23 s of CPU; before, 60-second rows took the reviewer 15.1 s.
- F2, each quarter priced as the one before: 30 of 30 quarters of `install-away.json` have their own price, 1 of 30 before. Main has the same fault.
- F3, two self-tests counting rows: both count cycles. Probe 7 still prints `week_solve_ms n 288` for three publishes, because it computes that figure itself; `tests/debug_collect.py` pins the product's own.
- F4 and F8, a hole in the price sensor, with an unavailable row or with no row: one order, the price written inside the quarter, else the issued one, else the one that stood. 7 of 7 and 8 of 8 quarters right.
- F5, self-tests before the first solve: they wait for this coordinator's own first solve, or in a mode that never solves for its second cycle. Right after a restart, after an options save (probe 16) and in comfort mode (probe 20).
- F6, short compressor runs: one-shot timers fire at their due time. Two 12-minute runs between cycles count 0 starts with the timers held, 2 with them fired.
- F7, a hole in the meter's record: a polled reading ends where the integration calls it stale, and `booked` compares only the spans between cycles the meter covers. Probe 12 gives no offender at 20, 30, 45 and 60 minutes, nor at 60 and 120 with no unavailable row. A meter that only ever reported on change has no such age, in the integration or here, so a hole in its record is still metered.
- Found beside F4: `home_download.metered` counted energy bought while the price was missing as free. Up to 1 % of the energy is now priced as the rest; past that the cost is not known, and the cost audit prints NO-READ.
- F9, a note, the weather past the recording: not closed. `debug_replay.py` prints WEATHER ENDS and the body names it.
- F10 and F11, notes: a row whose attributes alone changed keeps its time of change (probe 31: 0 fields differ), and a published price ahead of its sensor is not frozen (probe 29: 0 offenders).
- From probes 10 and 14, not sent as findings: two tariffs were dropped for the year in them, and `debug_replay.py` did not say that the home restarted inside the window. Both repaired.

## Notes for the lead

- `tests/ha_floor_names.json` has one new line. This seat cannot read home-assistant/core, so `ha_floor.py record` read the same files from the 2025.6.0 wheel on PyPI through its `--cache`.
- `dev/audit/config/bundles.json`: two described houses got an `unread` list, for five settings no replayed day reads in them. The reason stands in the file's `_doc`.
- `N-silent-zero` now has fewer seams than `bugclasses.json` records. I left the recorded number alone: it is a governance file.
- None of the joined repairs (`r13-repairs-joined`, `r13-hotfix-freq-split`) touches a line this branch touches, apart from `tests/closures.json`. `git merge-tree` against both is clean.

## Checks run at the head

- Scoped gate (`GATE_SCOPE=auto`, 36 scripts run, 9 scoped out), run in full once before the review repairs: one failure, `tests/features.py`, a fault of mine on the 25-hour day (`tests/dst_checks.py`). Repaired.
- After the review repairs I ran again the scripts the changed files reach most directly, not the whole gate. At this head: `tests/entities.py` 3559, `tools/replay/install_replay.py --self-test` 34, `tests/debug_collect.py` 257, `tests/dst_checks.py` 162, `tests/doc_claims.py` 493, all passed.
- At `7a86f62ecd`, one commit earlier (the last commit changes `tests/replay.py` and `tools/replay/debug_replay.py` alone): `tests/features.py` 6453, `tests/features_surface.py` 1479, `tests/finite_boundary.py` 167, `tests/typing_ruler.py` 15, `tests/class_ratchet.py`, all passed.
- `tests/structure.py` passed, no budget raised. `tests/closure.py no-copies` clean, `selftest` 188 passed. The closures of `debug_collect`, `class_ratchet` and `entities` were recorded; `tools/replay/home_download.py` was then added by hand to two lists: `entities`, where the recording names it too, and `features`, which reaches it through `tests/dst_checks.py`.
- Pins: `mutation_table.py --scope changed --pin-killed` left none unpinned, `--max 0` passed at this head.
- `regret_oracle.py --self-test` 96 arms, `release_speed.py --self-test` 16.
- The finders' harnesses for the booked cost, the °F home, the reload and the hot-water house, `m6_null_ring.py` and the 3-day bundle, run again at this head: the figures in the body. The card figures are from before the review repairs, which touch no card file.
- `tests/replay/install-away.json` at `7a86f62ecd`: 16 cycles, no offender of any kind, within its cost budget (`cpu_ratio` 798, `peak_kib` 2596).
- `prepr.sh`, scoped: rc 0 at this head, no step refused. The code steps and the closures were skipped, as its log says; `ci_predict.py` inside it predicts no red.
- Architecture score: dS +0.0007 IMPROVES (`coord_footprint` 2070 to 2069).
- The replay lane's cost check is over its budget on this box for the hot-water fixture, and on main as well (main 3.25 to 3.54, here 3.09 to 3.40, budget 2.708). CI's own runner decides that one.
