# BLOCKED: R11-CI-CASE-SELECT-P2 -- the design's stop rule fails for both scripts; nothing ships

Question: design b8546515c2 section 2 says "Otherwise the figures go to the orchestrator and nothing ships". The
figures below fail `saved > cost + dirty` for tests/entities.py and tests/features.py at merge base b0a4ae22de.
Does the orchestrator close R11-CI-CASE-SELECT-P2 unshipped, or rule a departure from the approved design (the only
lever found is in section 3) for a re-priced design round? No code was written; this commit only adds this file on
top of the step ref's existing tip c98ab33c44, whose code this seat did not build on. That ref has a second writer:
d98168eb94 moved to c98ab33c44 (77db6bbad7, c98ab33c44, 21:12-21:26Z) while this seat measured, so two seats hold
this topic's step ref; the orchestrator owns which one stands.

## 1. The cost floor: a recorder commit makes the pull request's CI-1 rerun FULL

tests/case_closures.json is in tests/closure.py `GATE_FILES` at b0a4ae22de (the "R11-CI-CASE-SELECT (design
25fa1f76)" entry), so every head after the recorder's commit selects every script.

- Probe: a commit on b0a4ae22de that changes only line 2 (`recorded_at`) of tests/case_closures.json, then
  `python3 tests/closure.py select --diff b0a4ae22de --workdir $D`: `MODE: FULL -- every test script runs`, reason
  `tests/case_closures.json changes the gate itself, so every closure is suspect`.
- Null control, same command: a commit changing only docs/configuration.md gives
  `MODE: SCOPED -- 4 script(s) run, 30 scoped out.`
- FULL's script-seconds: the sum of tests/closures.json `recorded` seconds over its 35 scripts, 6221.9
  (`python3 -c 'import json;print(round(sum(v["seconds"] for v in json.load(open("tests/closures.json"))["recorded"].values()),1))'`
  at b0a4ae22de prints it; entities.py 1067.1, features.py 2235.0).

## 2. The window, by the design's enumerator

`git rev-list --first-parent --merges 658fcae30b..b0a4ae22de`, mb = `git merge-base m^1 m^2`, editing iff
`git diff --name-only mb m^2 -- <script>` is non-empty:

| script | merges | editing | non-editing | editing with a concurrent table change (`git diff --name-only mb m^1 -- tests/case_closures.json`) |
|---|---|---|---|---|
| tests/entities.py | 36 | 16 | 20 | 3 |
| tests/features.py | 36 | 13 | 23 | 1 |

The last column answers the verdict's carry `concurrent-is-edit`; G14's main-edit rate (16 of 22) is the other count.

## 3. The stop rule, bounded without the replay

`saved` is at most (non-editing PRs) x (the script's full seconds), its value if every such PR ran zero spans and
every one selected the script. `cost` is at least (editing PRs) x (one FULL CI-1 rerun), with recorder overhead and
`dirty` set to 0, both of which only add.

| script | saved, upper bound | cost, lower bound | stop rule |
|---|---|---|---|
| tests/entities.py | 20 x 1067.1 = 21,342 s | 16 x 6221.9 = 99,550 s | fails |
| tests/features.py | 23 x 2235.0 = 51,405 s | 13 x 6221.9 = 80,885 s | fails |

## 4. The measured `saved` (replay), far under the bound

Instrument: dev/audit/harnesses/case_select_p2_measure.py `prs` at d98168eb94 (this ref's tip, reused as a measure
only: it plans with the selection rule `back*(i ∪ ii ∪ fwd(i ∪ ii) ∪ pick(rest))` on its own table recorded at
395ab196, whose validity arm this seat does not reuse), over the same 36 merges, `timeout 900`: it printed 117 rows
(29 of 36 merges) before the timeout. Per script, sum over non-editing rows of (full - scoped), table seconds:

| script | frac 0 | frac 0.3 (case_sample.FRACTION) | full per run (table) |
|---|---|---|---|
| tests/entities.py | 114 s over 17 PRs | 59 s | 809 s |
| tests/features.py | 16,816 s over 19 PRs | 927 s over 18 PRs | 1051 s |

Null control: the same harness prints SCOPED 0-of-252 spans for features.py on fa284cd457 at frac 0 and 211-of-252
at frac 0.3, so it reads a small plan as small and does not print FULL for every row. This upper bound also ignores
script-level selection (a PR whose closure does not reach the script saves nothing).

## 5. The one lever, outside the approved design

Taking tests/case_closures.json out of `GATE_FILES` would drop the cost floor from FULL to the script's own rerun:
features.py 13 x 2235.0 = 29,055 s, against a measured frac-0 saving of 16,816 s plus at most 7 x 2235.0 = 15,645 s
for the 7 merges the replay did not reach. That is undecided, and the approved design 25fa1f76 states "The table is a
gate file", so it is a departure for a design round, not this seat's. The main-side writer (`decision: owner`,
section 3) removes `dirty` only, never the CI-1 rerun floor above. Carry: #3885
