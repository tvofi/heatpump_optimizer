The `closures` job is the last to finish in 12 of the last 30 pull-request runs. It is now recorded by up to four `closures-shard` jobs, and `closures` joins and checks what they recorded. `tests/entities.py`, the script no shard could be shorter than, takes 46 % less statement time because it no longer measures the same tree ten times.

Replayed over those 30 runs: median time to the gate 98.0 to 82.5 minutes. `coverage` is not in this pull request; it is the next part.

**How it works**

- `tests/closure.py shard-plan` computes the shards from the recorded seconds in `tests/closures_recorded/`. A script that grows moves by itself at the next recording. It draws one more shard only when that shortens the longest by more than 180 seconds: two today, four at most.
- Each shard signs a receipt: tree, shard number, count and the hash of each recording. The join draws the plan itself and refuses a missing, doubled, stale or partial shard, and a script lost, doubled or changed. On a refusal it writes no table.
- `closures` keeps its name, its conditions, its check and its artifact names, so `closures-autofix`, `ci-ratchet`, `pr-contract`, `gate.py` and the required contexts read what they read before. Full pushes to main use the same split.
- `tests/entities.py` measures the architecture score once per distinct tree; a planted tree is still measured itself. `ci_ratchet.py` is unchanged.

**What changes for a reader of CI**

- When a shard fails, `closures` is red and uploads no recordings, so `closures-autofix` cannot repair from a partial set, as it could before.
- On a full push the matrix always lists four shards; those past the plan's count stop after about a minute.

## Head

a2d563d0244d7c64c81a17beaae706b260087edb

## Mutation proof

- The join and the plan: 12 single-line mutants of `tests/closure.py`, one for each refusal, for the refusal's exit status and for the price of a script with no usable seconds. `closure.py selftest` is red on all 12.
- The measured tree: 8 mutants (growth never refused, an unnamed metrics file accepted, the memo ignoring the files it hashes, the frozen parse or its reference texts leaking between trees, and three more), each red in `tests/entities.py`.
- The wiring in `tests.yml`: 10 planted faults, each seen by the new check in `tests/entities.py`.
- On real shard output of 7c9b851d86: a shard that died without a receipt, a cancelled one, an empty artifact, a receipt of another tree and a lost recording. Each is refused with no table written; the untouched pair joins.

## Null control

Three heads recorded whole, whole again (the control), and as two joined shards; each then judged and merged by its own `closure.py`:

| head | what it shows | scripts | whole against joined |
|---|---|---|---|
| 7c9b851d86 | under-scoped | 26 | same check text (one UNDER-SCOPED), same recordings, `closures.json` equal to the byte |
| 7444da3276 | clean table, two failing scripts | 27 | same check text, same recordings with the same two failures, equal to the byte |
| 56484e2df4 | clean in CI, under-scoped in this box | 8 | `tests/class_ratchet.py` differs, and differs between the two whole runs as well; the other seven are equal to the byte |

The rosters leave out the longest scripts (`tests/entities.py`, `tests/features.py`, `tests/stress.py` and others); recording them six times was not done.

- `closure.py selftest` on the unmodified copy: 187 pins pass.
- `tests/class_ratchet.py` records a different set of files each time it runs, sharded or not (two whole recordings: 1085 and 1055 files), so its recording cannot be compared to the byte.

## Figures

- 98.0 to 82.5 minutes, median of the 30 runs (15.8 %, 95 % of resamples 4.5 to 31.4 %); quartiles 81.0 and 138.5 to 62.5 and 124.1; no run ends later than today. The nine with a green gate: 88.0 to 63.7. This is a replay from each run's own job times and per-script seconds, with 2.5 minutes for a shard's start and 2.5 for the closing job; it is not a CI run.
- Of that, the shards alone give 8.0 % (90.2 minutes).
- Runner minutes: 4.5 more per run for the second start and the closing job, and about 42 fewer from `tests/entities.py` in `closures` and `coverage`: 38 fewer in the median, more in none of the 28 runs that record.
- `tests/entities.py`: 1965 to 1069 seconds of statement time under a recorder, 2087 to 1229 seconds of wall time; load differed by about 6 %.
- Two shards by the recorded seconds: 67.7 and 54.1 minutes, against 101.0 in one. A third shortens nothing, since one script fills the longest lane; the pair also stays far inside GitHub's 20 parallel jobs.

## Red checks

`none`

## Forward-carry

- The `coverage` split is built and joins to equal figures, but it plans one shard until `tests/features.py` and `tests/features_plan.py` can be cut. Replayed with both cut the median is 67.5 minutes (31 %). Carry: R13-OWNER-CI-TIME

## Friction

`none`

## Approval

`tests/README.md`: one sentence about where the closures are recorded is corrected (`closures-shard`, joined by `closures`). Pending: the owner's approving review, which `.github/workflows/tests.yml` needs too.

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
