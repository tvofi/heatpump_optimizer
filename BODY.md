Nightly `slow` has been red on `null: with the switch off a fire suppresses discretionary hot water (#3862)` since the 2026-11-27 schedule (runs 45919083139, 46089932383, 46208530028; on 11-29 `fire 15.923 kW-steps, no fire 15.923`). The slow lane's only `tests/features.py` run is its "Zone-sensitive scripts under Asia/Kolkata" step (`.github/workflows/nightly.yml`, `HASTUB_TZ`/`TZ` = `Asia/Kolkata`). d75c04ad77 pinned the block's clock at 19:30 **UTC** so the no-fire plan has a discretionary slot in its first two hours; the hot-water windows read the configured zone's wall clock, and 19:30 UTC is 01:00 in Kolkata, where the no-fire plan has no such slot, so fire and no-fire plans are equal and the null reads red. This pins the instant at 19:30 in the configured zone (`_x62_dt.DEFAULT_TIME_ZONE`). Test defect only; no production line moves. Line-neutral: `tests/features.py` is frozen (`dev/audit/harnesses/features_freeze.py`, cap 105810 lines, unchanged).

## Head

`abbc423704896e83feeb09ee15eea12134b88f0e`, one commit on origin/main `b34a7a2386`.

## Mutation proof

n/a: no production code changes. The revert is the control below: the block at origin/main under `Asia/Kolkata` is red with the nightly's own figures.

## Null control

origin/main `b34a7a2386`, the #3862 DHW block run alone (driver below), per zone:
- `Asia/Kolkata`: `FAIL null: with the switch off a fire suppresses discretionary hot water (#3862)  [fire 15.923 kW-steps, no fire 15.923]` -- the nightly's line, figure for figure.
- `UTC`: both #3862 DHW checks `ok` -- why every UTC lane stayed green.

At this head, both checks `ok` under `Asia/Kolkata`, `UTC` and `America/Chicago`.

## Figures

- Driver: a slice of `tests/features.py` that runs every import, def, class and plain-name constant before the `# 3. The DHW block: the fire plan` section, then the section strictly up to `# --- #1955 planner power` (`SLICE_KEEP` adds ten call-built names the section's helpers read). Command: `SLICE_KEEP=<names> PYTHONPATH=tests/hastub HASTUB_TZ=<zone> TZ=<zone> python3 features_slice.py "# 3. The DHW block: the fire plan" "# --- #1955 planner power" [features.py]`. It is a scratch driver (a full `tests/features.py` run is ~45 min a zone); the full run is CI's nightly slow step, dispatched below.
- Freeze: `wc -l tests/features.py` = 105810 at the base and here, the manifest cap `tests/features_frozen_budgets.json` `lines`.
- Scope: `python3 tests/closure.py select --files tests/features.py`: `MODE: SCOPED -- 3 script(s) run, 32 scoped out` (`doc_claims.py`, `entities.py`, `features.py`). This head: `tests/doc_claims.py` `ALL 445 checks PASSED`, `tests/structure.py` rc 0; `entities.py` and the full `features.py` are CI's.

## Red checks

none at this head. The red it repairs is Nightly `slow` (not a required check); the cheaper detector exists: the zone sweep `dev/audit/harnesses/host_zone_features.py --suite`, run by hand. A block that pins a UTC instant for a local-hour property passes every UTC lane, and only the nightly Kolkata step reads it; d75c04ad77's PR ran no zone sweep. Cost of running the Kolkata `features.py` on every PR that touches it: one more full `features.py` run (~45 min CI) per such PR, against one nightly red found within a day -- not taken; recorded here.

## Forward-carry

none

## Friction

none
