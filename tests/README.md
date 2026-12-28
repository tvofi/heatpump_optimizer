# Tests

These are plain scripts, not a pytest suite, so they can be run against a real
Home Assistant environment without extra tooling. They need `numpy`, `scipy`,
`voluptuous`, `aiohttp`, `pyyaml` and `threadpoolctl`; `tests/requirements-ci.txt` pins the
exact versions CI uses.

```bash
./tests/run.sh          # everything except the slow closed-loop simulation
SLOW=1 ./tests/run.sh   # including it (adds about fifteen minutes)
GATE_JOBS=1 ./tests/run.sh   # one script at a time, streaming, for watching a failure
```

`run.sh`'s own header states the lane shape and why. CI runs the same `run.sh` on every push and
pull request with `GOLDEN_MODE=drift` — the same-environment comparison
against the merge-base, for the reason `run.sh`'s header and `env_drift.py`
below state; the `SLOW=1` closed-loop runs nightly and on manual dispatch.

CI runs it from one umbrella, `.github/workflows/ci.yml`, whose single required
check is `gate`: it passes when every unit the prelude (`tools/ci/prelude.py`)
named for the run has passed, each a `<stem> / <job>` check such as
`tests / fast (3.14)` (`tools/ci/gate.py`'s `REQUIRED`). `RUN_PART=fast` skips
the arch pair (`arch_score.py`, `arch_score_head.py`) by name and
`RUN_PART=arch` runs only it, in `tests / arch-instrument`.

## The scoped gate

A full run is about forty minutes. A card change skips `stress.py` and
`frontend.py` (`python3 tests/closure.py select --files custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`).
In CI (`.github/workflows/tests.yml`, `tools/ci/prelude.py`), `GATE_SCOPE=auto`
runs on pull requests, `merge_group`, `workflow_dispatch` (`gate_scope=auto`),
and light `push`es (no production file); non-light `push`es on `main` and
releases run `GATE_SCOPE=full`:

```bash
GATE_SCOPE=full ./tests/run.sh                       # the default, everywhere
GATE_SCOPE=auto ./tests/run.sh                       # scope to the diff vs origin/main
GATE_SCOPE=auto GATE_SCOPE_BASE=v5.1.0 ./tests/run.sh   # ...vs something else
```

`GATE_SCOPE=full` is the default in every context, including this repository's
own scripts when nobody has said otherwise. Scoping has to be asked for by
name.

### The gate lock on a shared box

`tests/stress.py` measures this machine while it solves, so only one agent on
a box may run it at a time. `run.sh` takes the lease or slot
`tests/gate_lock.py needs-lease` names, or none; lease terms, queue order,
`renew` exit codes, and `take`/`renew`/`release` commands are owned by
`dev/governance/rules/gate-scoping.md`. Whoever runs `stress.py` under the lease
holds `flock` on `/tmp/hpo-gate.lock/flock`, so a crash drops it and the next
waiter takes at once (#404).

### How a closure is derived

Never by hand. `tests/closure.py`'s module docstring states how a record is
taken, which two instruments it unions, and why a hand-maintained table cannot
be trusted. Three things it does not say, because they are rules about *using*
a recording rather than about taking one:

* A single stale closure does not need a whole re-derivation:
  `./tests/derive_closures.sh --single tests/<script>.py` re-records one script
  and merges it in — the same flag "Adding a test script" below uses for a
  brand-new script, and the cheap path for an existing one.
* A Darwin node recording is a **subset** of `strace -f`. `merge --partial`
  unions a `how: node-fs-trace` record into the committed list so `--single`
  can grow a node closure without dropping files only Linux `strace` saw. Do
  **not** use Darwin `--single` to repair a CI `UNDER-SCOPED` — that job already
  recorded under `strace`, and Linux `closures` on `main` stays the
  completeness check.
* `tests/closure.py`'s `_widen` widens closures by rule where a trace of *this*
  process misses a dependency: `DRIVEN_BY_OTHERS` folds `dst_checks.py` into
  `features.py`; `PRODUCERS` gives `card.mjs`, `card_drift.mjs` and
  `setup_qa_render.mjs` `plan_view.py`'s closure (and selects `plan_view.py` to
  *run* first so the payload is never missing or stale); and **`env_drift.py`
  and `golden.py`** compare *behaviour* across checkouts in subprocesses, so
  their closure covers `custom_components/` (excluding `FRONTEND_ASSETS` under
  `www/` and `NEVER_WIDENED`'s `quality_scale.yaml`), `tests/golden/` and
  `tests/hastub/`. On top of that, `env_drift.py` **always runs whenever
  anything under `custom_components/` outside `FRONTEND_ASSETS` changed**,
  because file-name reasoning cannot skip a behavioural comparison.

### What it actually saves

Run `python3 tests/closure.py select --files <paths...>` for the live selection
and script count (`tests/closures_recorded/` holds per-script recorded seconds):

| change | `--files` argument | what the selection does |
|---|---|---|
| `RELEASE_NOTES.md` | `RELEASE_NOTES.md` | runs only `entities.py` |
| `tests/card.mjs` | `tests/card.mjs` | selects `card.mjs`, `card_drift.mjs`, `plan_view.py` (`PRODUCERS`) and test checks |
| card JS | `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` | pulls in `features.py` and `entities.py`, skips `frontend.py` and `stress.py` |
| config flow | `custom_components/heatpump_optimizer/config_flow.py custom_components/heatpump_optimizer/strings.json custom_components/heatpump_optimizer/translations/en.json custom_components/heatpump_optimizer/translations/sv.json` | reaches `entities.py`, `golden.py`, `env_drift.py` and config/feature lanes |
| `optimizer.py` | `custom_components/heatpump_optimizer/optimizer.py` | reaches nearly every selectable script (skips e.g. `frontend.py`, `open_meteo.py`) |

The last row is the point: a solver change reaches almost every script, while
a card-only change pulls in `features.py` and `entities.py` (which read the
card) and skips `frontend.py` (which does not).

### When it refuses to scope

Scoping turns itself off and runs everything whenever it cannot be sure: a
missing `tests/closures.json`, a script in `tests/` with no closure or a
closure naming a script that no longer exists, a changed file that no recorded
closure mentions and no list classifies, a change to the gate itself, a
`closure.py` failure of any kind, or a diff it cannot determine.

The classifications are `closure.py`'s own `INERT`, `GATE_FILES` and
`SLOW_GATED` tuples, each with its reason beside it — read them there, never
from prose, because prose goes stale against a tuple that gets narrowed. The
rule they encode: **"no test reads it" is not something to assume about a file
nobody measured.** The repository's top-level `README.md`, `RELEASE_NOTES.md`
and brand images all look unreadable by any test and are all closure-mapped
rather than listed, because `entities.py` and `env_drift.py` do read them.

### Adding a test script

A new runnable script in `tests/` has no closure until one is recorded, and an
unclosed script makes the gate above refuse to scope — silently, on every PR,
with only a line in the run log. The `closures` job on main therefore **fails**
when a selectable script went unrecorded: the omission costs one red main run
instead of weeks of quiet full gates. Record it with the `--single` form above
and commit the script and `tests/closures.json` together; the full arm
derives its recording set from the tree (`lane-plan --all-scripts`,
round-9 C1), so no lane entry is owed. (`golden.py` and `env_drift.py` get their cheap
recorded arguments automatically; `card.mjs` and `card_drift.mjs` record
through `strace` on Linux or `--import` on Darwin.)

### What you see when something is skipped

Both before and after the run, every scoped-out script is printed by name with
its reason and the size of the closure it was checked against:

```
      SKIP  tests/stress.py  (closure: 61 files, no changed file is in its measured closure)
...
########## NOT RUN: scoped out of this gate ##########
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 61 files)
```

This suite already has six known instances of a test that looked like it ran
and asserted nothing. A script that quietly did not run at all would be worse,
because it would look like a pass, so it is said twice and never in passing.

### What the post-merge gate guarantees

`CLAUDE.md` rule 1 states the asymmetry — scoped on a branch and a light push,
`full` on every other push to `main` — and why the mode line is the safe reading.
What that leaves for here is the second job.

`closures` runs beside the gate on a full push to `main`: it re-derives
every closure from real instrumented runs and fails if `tests/closures.json`
misses anything a run actually touched (`closure.py check`). A closure that
lists *more* than a run touched only costs time and is reported rather than
failed. So the closures cannot silently drift out of date behind a refactor;
the run that would have caught the drift is the same run that reports it.

On a pull request, `closures` runs unconditionally (`if: ${{ !cancelled() }}`);
on a `skip` diff (all changed files INERT and unrecorded), its `Fast arm` step
re-derives `tests/closure.py affected` and reports `success` without
re-deriving the table — so `skip` means the table was **not checked on this
PR**, only on a non-skip run or full push to `main`.

Three CI jobs repair mechanical failures on same-repo pull requests:
`closures-autofix` for `UNDER-SCOPED`, `claims-autofix` for `INHERITED CLAIMS`,
`mutation-autofix` for killed unpinned mutants. **Do not open a second PR, run
Darwin `--single`, hand-empty a claim file or pin by hand for any of them** — wait for the bot commit and the dispatched recheck, and key on
the job's summary line rather than its conclusion, because green covers both
"repaired and pushed" and "nothing was owed". `.cursor/rules/ci-autofix.mdc` is
the policy: which statuses mean a commit is coming, which mean none is, and
what to do in each case.

If you have changed what a test reaches — new fixture, new import, a script
that starts reading a file it did not before — push the code change and
let `closures-autofix` merge the Linux recordings. Local regenerate is
only needed when you are not on a same-repo PR, or when there is **no**
recording (a new selectable script the lanes never ran):

```bash
./tests/derive_closures.sh                # ~one full suite; rewrites tests/closures.json
./tests/derive_closures.sh --record-only  # record without rewriting it — what main does
```

A change to `tests/closures.json` runs the scripts whose entry differs from
the merge base's, and those that read the table.

## The Home Assistant stub

`tests/hastub/` is a minimal stand-in for the parts of `homeassistant` the
integration imports, so the suite runs without a Home Assistant install. It is
deliberately small, and version-controlled: a fuller stub would drift from the
real thing without anyone noticing, and the job here is to let the integration
*import* and its entities be *constructed*, not to reimplement Home Assistant.

### When your change depends on how a Home Assistant API behaves

**Read that API's real upstream source and check the stub matches. If it does
not, fix the stub in the same pull request.** Every lane here runs with
`PYTHONPATH=tests/hastub`, so a green test proves your code works against *the
stub's* behaviour — and the stub is written from what the code under test
needs, which is exactly the shape that agrees with a wrong implementation.

This is not hypothetical: divergences were found the expensive way and recorded
as `DIVERGENT` entries in `tests/ha_contract.py`'s `INVENTORY`, each carrying its
disposition issue and the upstream behaviour it misses (list them with
`PYTHONPATH=tests/hastub python3 -c 'import sys; sys.path.insert(0, "tests"); import ha_contract as h; print([(k, e.issue) for k, e in h.INVENTORY.items() if e.disposition == h.DIVERGENT])'`).

`tests/ha_contract.py` is where that reading gets written down (#536). Its
docstring states what the file is for, what its three products are and what it
deliberately does not cover; the disposition constants near the top state what
each disposition obliges. What none of that machinery does is invent a contract
nobody wrote, so the rule at the top of this section still stands.

## A test must never re-implement what it is testing

A test may build inputs and expected *values*. It must never contain its own
copy of a production formula, constant or guard, and then assert against the
copy; and one governance tool must not re-implement another.

This is a distinct failure from a test that cannot fail, and it survives the
review that catches those. The assertion *can* fail — it just fails when the
test file's arithmetic changes rather than when production's does, so it looks
convincing under a mutation proof while pinning nothing. It has been found
twice, the second time in the round that was explicitly told to fix the first:
a test with its own copy of the coordinator's confidence curve, and a test with
its own copy of its materiality guard, whose epsilon assertions all ran against
the copy — deleting the constant from the real guard left the whole suite green.

The rule: **every assertion about a computed quantity imports and calls the
production symbol.** If production is awkward to call from a test — the value
is buried in a method, or needs a coordinator to exist — that is a finding
about production's shape, not permission to copy the formula. Extract it and
test the extraction.

The corollary for reviewers: "name a single-line production mutation that
kills this assertion" is necessary but not sufficient. Also ask *which file*
the mutation has to be made in. If the answer is the test file, the assertion
is measuring itself. Ask which **operator**: line deletion killed 0 of 8 on
`validate.py` and `optimality.py`; arithmetic killed 2 of 2 on `optimality.py`.
Sample arithmetic and off-by-one; delete nothing.

## A knife-edge optimizer comparison must be measured across BLAS kernels

Before a check races two independent solves, measure each arm per kernel
and key the verdict on what does not move (#1725: the ftol check's loosened arm
read 60.54-63.48 SEK across four BLAS kernels (same tree and wheels)
against a 0.1% bound, while the production arm held 61.24-61.28: a bound
set from two environments). Instrument:
`dev/audit/harnesses/k1725_blas_kernel_gap.py`, per kernel via
`OPENBLAS_CORETYPE`; the AVX-512 point is CI's own green logs. Prefer a
same-run quantity whose basin choice cancels (`env_drift.py`'s capture-twice)
or an arm measured bit-stable across kernels. `run.sh` prints the kernel class each run, so a red coinciding with a pool
change reads off the log's first block.

## The two guards

Most of these scripts ask "is the answer good?". Two ask something different,
and between them they cover the failures that are otherwise invisible.

**`golden.py` asks "has the answer changed?"** Its docstring says what it
records and why the rest of the suite cannot see what it sees; `resolve_mode`'s
docstring beside it says which comparison an environment gets and why an unset
`GOLDEN_MODE` means `drift` rather than `strict`; `assert_invariants`' says why
a physical-possibility layer runs on record as well as on check. Three facts
outside that file: it pins the plan scenarios, coordinator captures, and
`config_flow.json` (`PYTHONPATH=tests/hastub python3 -c 'import sys;sys.path.insert(0,"tests");import golden as g;print(len(g.SCENARIOS),len(g.coordinator_scenarios()),len(list(g.GOLDEN_DIR.glob("*.json"))))'`);
`run.sh` *exports* both variables so child runs see the chosen mode; and
`run.sh`'s default is `strict`, `golden.py`'s exact fixture check (`env_drift.py --fixtures`
also checks branch captures against committed fixtures).

Five golden fixtures are non-convex valve/wood solves whose floats do not
reproduce across BLAS builds, so their exact comparison is meaningless off the
recording machine. **`env_drift.py`** is the answer: it captures scenarios
twice in the *same* environment — working tree against a worktree of a
reference commit — and requires byte-identity, so solver noise cancels and only
the branch's own footprint remains. Its docstring names the five, and states
the claim rules (`claims-for:` against `VERSION`, the refusal of a claim list
inherited from the baseline, `--claims-only`, stale versus not-evaluated), the
baseline cache and everything its key covers, and the refusal of a ref that
resolves to `HEAD`.

Two consequences of that refusal, for a run started by hand rather than by
`run.sh`: a checkout that *is* `main` needs a real baseline —
`GOLDEN_REF=HEAD^1 ./tests/run.sh` — because the default `origin/main` is there
this same commit; and a cache hit changes only where one side of the comparison
came from, never how a scenario is judged, so `DRIFT_NO_CACHE=1` must produce
an identical verdict and does (checked cold against warm across the full
scenario matrix, the five sensitive ones included).

**Are the committed fixtures still current?** Everything above compares
computed against computed, so neither side of it is the committed file, and
until #347 no CI job compared a committed fixture at all: the fixtures were
guarded against *changing* and not at all against *being wrong*. `env_drift.py`
now also judges its own branch capture against the committed files in three
levels — exact, structural, values — and the comment block above `FIXTURE_DIR`
carries each level's definition, what it fires on, which signals were cut from
the structural projection and the measurement that decided each cut.

What that comment cannot say, because it is a rule about when a person runs the
script: `python tests/env_drift.py --fixtures` runs those three levels alone,
with no reference tree and no baseline capture, and is **what to run before and
after `golden.py --record`**. Given a capture file written earlier by
`--capture` it re-reads that instead of solving again.

`--record` re-records from current behaviour. **Read the diff before doing
that.** A change here is either a bug or a deliberate decision that belongs in
a commit message; the whole value of the file is that re-recording is a choice
rather than a reflex.

**`rolling.py` asks "does it hold up in the loop?"** Everything else solves
once; its docstring states which classes of failure only appear in the
re-planning loop.

## Running one script at a time

Every lane script also runs on its own:

```bash
export PYTHONPATH=tests/hastub

python tests/features.py     # the feature modules, driven directly
python tests/entities.py     # entities, platforms, options pages, translations
python tests/manual_plan.py  # manual plan pinning: parsing, solver interaction, safety release
python tests/open_meteo.py   # the irradiance client
python tests/solar_alignment.py  # irradiance lands on the right optimizer steps
python tests/golden.py       # default drift: env_drift.py --all, the same measurement as below (#934)
python tests/validate.py     # 22 seasonal scenarios, asserts invariants
python tests/edge.py         # degenerate inputs and boundary conditions
python tests/backtest.py     # replay against alternative strategies
python tests/stress.py       # 54 combinations, 17 edge cases, economics
python tests/rolling.py      # days of re-planning against a mismatched house
python tests/optimality.py   # solution-quality floor against cheap challengers
python tests/env_drift.py    # sensitive fixtures vs origin/main, same machine
python tests/env_drift.py --fixtures  # are the COMMITTED fixtures current?
python tests/plan_view.py    # plan sensor payloads, writes HPO_PLANDATA (default /tmp/plandata-<hash>.json)
node   tests/card.mjs        # renders the dashboard card against that payload
node   tests/setup_qa_render.mjs  # setup-page SVGs off the same payload, for designer review
node   tests/card_drift.mjs       # the card's markup gate: this tree vs GOLDEN_REF, byte for byte
```

`profiles.py` holds Nord Pool SE3 price curves and Swedish weather profiles for
winter, summer and shoulder season, used by the end-to-end scripts.
`harness.py` holds the fakes the unit-style scripts share.

## What each script is for

Most scripts here carry a module docstring stating what they drive and why they
exist. Read it in the file; what follows is only what a script does not say
about itself.

- **validate.py**, **edge.py** and **plan_view.py** carry no docstring, so this
  is the only description of them. `validate.py` runs single-zone and two-zone
  houses through winter, summer and shoulder conditions, with and without hot
  water, and checks solver status, power bounds, per-step comfort bounds,
  savings range, hot water availability during demand windows, how much energy
  lands in the most expensive quarter of the day, that no heating step lacks a
  reason code, and that plans do not chatter; it prints `NO ISSUES` when
  everything holds, and reports compressor starts and projected peak per
  scenario. `edge.py` covers single-step and 48 hour horizons,
  flat/zero/negative prices, -25 °C and storm conditions, starting outside the
  comfort band, an overdue legionella cycle, a 1500 L tank, and a collapsed
  comfort range. `plan_view.py` runs a winter scenario and builds the payloads
  the two plan sensors publish, checking that the slot summaries reconcile with
  the raw step schedule and that every heating step carries a reason code and
  price provenance; it writes the result to `HPO_PLANDATA`, which defaults to
  `/tmp/plandata-<sha256(tests dir)[:12]>.json` — a per-checkout path, so two
  worktrees never collide. All four Node harnesses (`card.mjs`,
  `card_browser.mjs`, `card_drift.mjs`, `setup_qa_render.mjs`) default to that
  hashed path when `HPO_PLANDATA` is unset; `card.mjs` alone also falls back to
  an unhashed `/tmp` file with a warning.
- **stress.py**'s budgets and the reasoning behind every constant in them live
  in the `#:` comments beside the constants: why the solve-time guard is
  denominated in CPU time rather than wall clock, why `STRESS_SOLVE_CEILING_MS`
  stays on the wall clock and is not redundant, why every budget is checked
  from *both* sides against `STRESS_DETECTION_TARGET`, why a budget is a
  property of the recording and an observation a property of the machine, why
  the per-scenario factor is not portable under about 2.3× where the sweep
  ratio is, and the zero-range-bound scenarios (#286/#287) that were unsampled
  rather than under-budgeted. Read them there: a second copy of a budget's
  rationale is how a budget gets widened without its reason being reread.
  `optimality.py` carries the quality half of that sampling — a plan built with
  a fixed variable in it must still meet the comfort floor, honour its pin, and
  not be routed by a trivial challenger; a gradient that returns NaN at a fixed
  variable makes the solver give up at iteration zero, which is *faster*, so
  cost alone would never see it.
- **backtest.py**'s docstring names its three baselines. Not there: it also
  reconciles the savings the integration reports with the savings the replay
  measures, so the dashboard figure is the same quantity a user would compute
  themselves.
- **frontend.py** checks how the card reaches the browser: that a missing
  resource is created, a stale cache-busting query is refreshed rather than
  left to serve a cached card, a duplicate copy installed elsewhere is
  reported, and YAML mode is left alone.
- **card.mjs** loads the Lovelace card in Node against a DOM stub and the
  payload written by `plan_view.py`. The stub *parses* `innerHTML` rather than
  merely storing it: the card queries its own output for the controls it then
  wires up, so a stub that keeps the markup as an opaque string skips every one
  of those paths and reports a pass.
- **card_drift.mjs** is the card's markup gate; its header states what it
  renders, why it is differential rather than golden-based, and that a moved
  state must be claimed in `tests/golden/card_claimed_drift.txt`. Not there:
  `card.mjs` checks that file's `claims-for:` stamp too, so a strict local run
  without a ref still sees a stale stamp, and `run.sh` skips `card_drift.mjs`
  when `GOLDEN_REF` is unreachable or is this commit, exactly as it does for
  `env_drift.py`.
- **setup_qa_render.mjs** renders the three setup-page topologies to SVGs in
  `../setup-qa/`, outside the repository, for a designer to eyeball — but it
  is a wired check, not a manual errand. It is `run` from the card lane
  (v6.x, #101), off the payload `plan_view.py` just wrote, and fails when a
  topology's setup SVG comes out empty, so a dormant renderer cannot drift
  unnoticed. It shares `card_rig.mjs` — and through it `dom_stub.mjs` — with
  `card.mjs`, and is skipped alongside them when `node` is absent.

- **house_plant.py**, **generality_matrix.py**, **setup_outcomes.py** form the
  whole-house suite (`NOT_A_TEST` in `closure.py`): shared plant, 163-row
  breadth catalog/validators, two-axis taxonomy (5 plant cells; DHW/wood/
  hybrid/room/tariff/pump tags), `refused`/`realistic`
  (`dev/audit/config/setup_curated.json`)/`synthetic_breadth` tiers,
  `SUSPECT_IDENTICAL`, and Pass 0 + 4-pass PR selector (nightly reach-map
  artifact).

Some files in `tests/` are not tests at all and are excluded from the "every
script must be wired into `run.sh`" accounting. The exclusion list lives in
`tests/run.sh`'s `UNWIRED TEST` loop, with a reason on each entry — read it
there rather than from a copy. Two entries constrain `run.sh`:
`card_browser.mjs` and `nightly_ha.py` must never run in `run.sh` (no Chromium
or Docker there); `nightly_ha.py` never gates a PR, whereas `card_browser.mjs`
gates PRs via `tests / browser` (`tools/ci/gate.py`'s `REQUIRED`; see below).
`replay.py` runs in the nightly `slow` job instead (`.github/workflows/nightly.yml`).
`derive_closures.sh` is not excluded because it was never in scope: the loop
globs `tests/*.py tests/*.mjs`, so a `.sh` is not a candidate for wiring.

## Note on browser checks

`card.mjs` renders against a DOM stub that returns a constant rectangle for
every measurement, so it cannot catch a visual overflow, a font that failed to
load, or anything else that depends on real layout. `tests/card_browser.mjs`
covers that gap: it drives the card in an actual Chromium (via Playwright,
resolved from `NODE_PATH`, under `PLAYWRIGHT_BROWSERS_PATH`) in its own
`tests / browser` job (`.github/workflows/tests.yml`) on push, pull request,
`merge_group` and `workflow_dispatch`, not in `run.sh`. The job always starts,
while `STAND_DOWN` skips its steps (reporting success) when `closure-scope` sets
`browser_skip` to `skip` or `tools/ci/prelude.py`'s `stand_down` lists `browser`
on a light run reaching neither production nor `LIGHT_LANES` / `NODE_DRIVERS`
for `browser`. That job verifies chart geometry; local runs need the same
Playwright/Chromium setup CI uses.
