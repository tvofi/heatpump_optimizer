# R11-RCA-CLASS-I1: the nightly drain measures pre-existing survivors, and nothing receives them

The root-cause record for class I1 (#3755) as the round-11 D3 wave left it.
The wave found production mutants that the full gate does not kill. This seat
ran beside the R11-D3-PINS groups and never inside them
(`dev/governance/roles/root-cause.md`). It continues `R9-I1.md` and re-derives
none of that record's findings. That record found that the per-site ratchet
guards new sites, and that the pre-ratchet stock had "no path to a
disposition". The burn-in it found missing has since been built, as the
`mutation-ledger` lane. This record measures what that lane does with what it
finds.

**Trees.** The wave's baseline is `92d38ecb64` (2026-11-16). `origin/main` is
`fa284cd457` (2026-11-28). The fold is
`dev/audit/rounds/round11/PLAN/D3-FOLD.json` at `e8aefbb452`, and its judge is
`a826f55f8c`.

**Evidence.** All of it is in `dev/audit/rca/r11-rca-class-i1/`, and every
figure below comes from one of these scripts:

- `fold_status.py`: each fold row's ledger state at one tree. Outputs:
  `fold_status_92d38ecb64.out` and `fold_status_fa284cd457.out`.
- `fetch_drain_logs.sh`: the drain shard logs.
- `drain_replay.py`: the drain's own classes per night, and the replay of the
  countermeasure. Output: `drain_replay.out`.
- `drain_logs_index.txt`: the 55 shard logs it read, as run id, head and job.

## 1. The cause, reproduced

### 1.1 No kill was miscounted: the wave's survivors were unpinned stock

I1's mechanism has two halves: "a mutation kill miscounted, or a guard whose
deletion leaves the gate green". The wave is entirely the second half.
`fold_status.py` matches each of the 401 placed survivors to the inventory and
ledger of its own tree. The match key is the file, the stripped old text and
the mutant text, narrowed to the enclosing function.

| tree | inventory | unpinned stock | fold rows unpinned | killed_by | triaged | other |
|---|---|---|---|---|---|---|
| `92d38ecb64` (baseline) | 7768 | 2165 | **398** | 0 | 0 | 3 ambiguous |
| `fa284cd457` (main) | 8245 | 1392 | 301 | 84 (61 `guard_pins.py`, 23 `features.py`) | 0 | 9 ambiguous, 7 not generated |

At the baseline the ledger claimed no kill for any of the 401, so nothing was
miscounted. Every row was a site that no disposition covered. The 84 rows
pinned since then are the R11-D3-PINS groups' own work (ADR-011, decision 3).
The other half of the mechanism, kills that are claimed but do not reproduce,
is measured in section 3.

### 1.2 The lane built to drain that stock measured these survivors, and sent its verdicts nowhere

The `mutation-ledger` job in `.github/workflows/nightly.yml` drives 4 shards
over a seeded slice of the unpinned stock each night. It pins every kill
through `mutation-ledger-push`. For the survivors, the step's own comment
reads:

> Survivors are listed for a human verdict, never triaged here
> (ci-autofix.md); the step is green on them

The list goes to `$GITHUB_STEP_SUMMARY` and a run artifact.
`write_drain` (`tests/mutation_table.py`) calls `survivors.txt` "the human's
list". No reader of that list exists in the tree:

- every `survivors.txt` reference outside `mutation_table.py` is a self-test
  fixture (`tests/entities.py`) or a round harness;
- no role contract, rule or instrument names a seat that receives the list;
- a survivor keeps its site unpinned, so the next night's hash walk can draw
  it again (`drain_pool`).

`drain_replay.py` read the 14 non-push nightly runs from 2026-11-17 to
2026-11-27: 55 successful shards. `gh run list --limit 200` reaches back no
further than that, so every count below is a lower bound for the lane's life.

| figure | value |
|---|---|
| sites driven | 911 |
| killed, then pinned | 325 |
| `-- lives`, listed for a human verdict | **569 (62.5% of driven)**, 437 distinct |
| lives drives of a survivor an earlier night had already listed | **111** |
| runner time | 11952 min, 13.1 min per driven site |
| drawn but not started within `--budget-minutes` | 3488 |
| unpinned stock at the first and last header | 2127 to 1818 |

**The overlap with the wave.** Of the wave's 401 survivors, the drain had
printed **163** as `-- lives` inside the window: 74 boundary, 53 guard,
26 clamp and 10 constant. 147 of those came before the judge ran
(`a826f55f8c`, 2026-11-26T08:59Z). 77 came before the finder boxes landed
(2026-11-19T08:30Z), which was two days into the window. So CI had already
measured these survivors on Linux, against every script whose recorded closure
reaches the module (`drivers_for`). The audit then found them again at about
one hour of full gate per key ("a full gate is about 1 h per key on a quiet
4-core box", `D3/wave-judge/JUDGE.md`).

**Reproduction.** These are the canonical instrument's verdicts. Each
`-- lives` line comes from `mutation_table.py --drain` on a GitHub runner at
the logged head, with its baseline and comment-only null control
(`drain_logs_index.txt` names the jobs). This seat did not drive a coordinator
mutant locally. The judge's measurement puts that at about one hour per key,
and the local heavy-seat cap is 2. The reproduction cited instead is the CI
verdict, which comes from a different host than the wave's (Linux x86 against
the wave's arm64).

### 1.3 Named cause

**The nightly drain is the only process that reaches pre-existing production
sites, and it delivers half of its product nowhere.** A kill becomes a ledger
row, but a survivor becomes a line in a step summary. The ledger's survivor
dispositions (`gap`, `equivalent`) are human verdicts, which `ci-autofix.md`
rightly keeps manual ("Do not automate survivor triage"). The lane's design
stops at listing, though, and no seat or queue owns the list.

The undisposed survivors therefore stay in the stock. The stock is now
majority survivor: 437 of the 762 distinct sites the window drove (57%), and
62.5% of drives. Kills leave the stock and survivors do not, so the share can
only rise until the stock is all survivor. The window is too short to show the
rise: 18 of 45 driven sites were killed on its first night, and 26 of 74 on
its last.

The only receiver left is the next audit round's D3 dimension. Its brief
(`D3.md` step 1) takes the same stock, "the unpinned sites and surviving
mutants `python3 tests/mutation_table.py --scope full` prints", and re-measures
it from the start. The class therefore recurs every round by construction. The
number of survivors it finds is set by how much of the stock the round's
finders sample, not by any change in the code.

## 2. Process state: (c), followed and not producing the intended result

`R9-I1.md` (ii) named the missing process: "its design assumed a burn-in that
does not exist, so the 3641 pre-ratchet sites ... have no path to a
disposition". That burn-in now exists and is obeyed:

- 71 `ci: record nightly kills` commits since 2026-10-04;
- 14 of 14 drain runs in the window produced their lists;
- no seat skipped a step.

It is not (a): the process exists and covers this stock. It is not (b):
nobody was told to read the summary and failed to. Nothing names a reader, and
an instruction to "read the step summary" would be the firmer-instruction
answer that `defect-root-cause.md` warns against. It is not (d): the lane was
never designed to dispose of a survivor. What did change underneath it is the
stock's composition, which is drifting toward survivors, and that only raises
the cost of a defect the lane already had.

The intended result was "a path to a disposition" for every pre-existing site.
The lane produces that for kills and not for survivors, which are the larger
half of what it measures. That is (c): the unit of the burn-in is "drive and
pin a kill", where the intended unit is "every driven site reaches a
disposition or a queue that owns one".

The same shape is already on record:

- `R11-RCA-SELFTEST-TABLE-DRIFT` found a repair whose last step had no actor:
  "the `selftest-absorbed` artifact was uploaded and nothing consumed it".
- The round-11 D3 harvest (`dev/audit/rounds/round11/D3/harvest/pin_harvest.py`)
  states the kill-side mirror of this cause ("nothing writes them to the
  ledger, so every later round re-screens them") and fixes it for kills. For
  survivors it repeats the sink: "Survivors are listed ... for a human verdict
  and never written."

## 3. How far the class reaches

What this search covered:

- **The wave's own residue.** 301 of the 401 are still unpinned at main. The
  stock is 1392 unpinned sites, of which 77 are triaged `gap` and 145 are
  `equivalent` in the ledger. At the window's 57-62% survivor share, about
  790-870 of those 1392 are survivors that no seat holds. That is an estimate
  from the window's ratio, which is a hash-random sample of the stock.
- **The kill-side half of I1.** The `mutation-nightly` job re-drives the
  `killed_by` pins its draw hits and prints `PIN NOT REPRODUCED` for a human to
  re-pin. It printed 2, 2, 2 and 6 such lines on 2026-11-24..27 (runs
  45300031206, 45521325964, 45731557683 and 45919083139). Those lines also go
  only to the step summary: same cause, smaller volume.
- **Split anchors.** These are sites that were killed but cannot be pinned,
  because their anchor also covers a site no run killed. There were 16 in the
  window, printed and received by no one: same cause.
- **One flip.** `topology.py:1102 GUARD_OFF` was listed `-- lives` on
  2026-11-18 (run 44211136256) and killed by `tests/env_drift.py` on
  2026-11-22. That is 1 of 437 distinct survivors. A survivor verdict can go
  stale when its closure changes, and the countermeasure in section 5 has to
  expire its record.
- **Not reached by this cause.** The 68 round-11 sweep instances under #3755
  are `tools/` self-tests that stay green with the script emptied
  (`dev/audit/rounds/round11/D14/sweep-I1/`). Their population is outside
  `mutation_table.py`'s inventory by construction (`PKG` is
  `custom_components/heatpump_optimizer/`), so no drain reaches them. This
  record does not analyse them. Their cause is the population-T reach that
  `R10-RCA-MUTATION-SURVIVOR.md` section 2 and `R11-RCA-MUTATION-VACUOUS.md`
  record.
- **Seen in passing, and not this cause.** The 2026-11-28 scheduled drain
  refused on every shard because the ledger disagreed with the inventory: a
  `flow_lift.py:FlowCurveBias.observe_temps BOOLOP` pin for a site that #3931
  deleted. Main now carries `78021d06c9`, which drops that pin. It was not yet
  an ancestor of the run's head, `7b0ddc205f`.

## 4. Cost test

The test is `cost(countermeasure, recurring) < cost(defect) x P(recurrence)`.
The units are wall-clock and runner time per audit round, the cycle that
re-measures the stock.

### Defect side

- **`P(recurrence)`** is measured at 1 per round. I1 is in all 11 recorded
  rounds (`bugclasses.json` `per_round`, R1 to R11), and its D3-sourced
  production instances appear in every round. The cause in section 1.3 makes
  that recurrence structural.
- **`cost(defect)`**, this round, is a lower bound. The wave committed a gate
  log for each of its 426 judged keys, at about 1 h per key, so it spent
  roughly 426 box-hours re-establishing that the full gate is green under the
  mutant. Of those keys:
  - 147 already carried a CI `-- lives` verdict by the time of the judge;
  - 77 carried one before the finder boxes landed.

  The part this cause makes redundant is therefore **at least 77 and up to 147
  box-hours** per round on finder gates alone. That excludes the verifier and
  judge seats, which re-ran probes rather than gates.
- **The drain re-measuring its own survivors.** 111 repeat lives drives at
  13.1 min each come to **about 1456 runner-minutes in 11 nights**, roughly
  132 min a night. That figure grows as the stock becomes all survivor.

### Countermeasure side (section 5)

- **Recording.** One JSON row per `-- lives` site, written by the existing
  `mutation-ledger-push` writer in the commit it already makes, adds under a
  second a night. That is an estimate: a dict write of about 40 rows.
- **The drain filter.** A set lookup per anchor in `drain_pool` is negligible.
  Its net standing runner time is **negative**: about 132 runner-minutes a
  night return to the stock that has not yet been driven, and 3488 drawn sites
  went unstarted in the window.
- **Induced work.**
  - `loop_ledger.py` reads `unread` for every owing group, so no measured
    offspring rate exists. As an estimate, take 2 to 4 follow-up items at about
    2 seat-hours each, once. The basis is this lane's own follow-ups:
    RCA-1565's pool seconds, R9-F10.12's budget, R9-F10.13's seed and P85's
    shards.
  - Rows staled in open branches: 0 expected. The rows sit in a directory that
    only the writer touches, and a `killed_by` or triage disposition overrides
    them.
- **The D3 brief edit (section 5, part C).** It has no runtime cost. It
  removes the finder's re-gate for every key already on the queue.

### Verdict

The countermeasure costs about 0 standing seconds; its once-off cost is about
4-8 seat-hours, an estimate. Against that sits at least 77 box-hours per
round at P = 1, plus about 132 runner-minutes a night returned. **Build it.**

I1 is a `barriered` class, and section 3 counts far more than five instances
open, so `defect-root-cause.md` owes it a class-eliminating barrier. The
barrier that exists (`added_unpinned`) eliminates the class for new sites.
This countermeasure gives the pre-existing stock a path to a disposition. The
dispositions themselves stay human, as `ci-autofix.md` requires.

## 5. Countermeasure

This addresses state (c): it changes the burn-in's unit from "pin a kill" to
"every driven site reaches a disposition or a queue that owns one".

### Rungs

**Delete (taken, as part B).** Delete the re-measurement of a known survivor,
both by the drain (repeat draws) and by the audit finder (re-gating a key CI
already measured). The list itself cannot be deleted, because a survivor needs
a human verdict.

**Self-repair (taken, as part A).** The lane records its own measurement where
the next step can read it, and no verdict is automated.

**Narrow (taken, as part C).** The D3 dimension's candidate universe narrows
from "re-measure the stock" to the CI-measured queue, plus the stock that has
not yet been driven.

**New refusal (not taken).** The stock is already ratcheted down
(`ratchet_refusal`), and a refusal on a survivor's age would refuse pull
requests for sites they did not write.

### The parts

**Part A, `survivor_seen`.** This is an instrument change to
`tests/mutation_table.py` and `nightly.yml`:

- `write_drain` already writes `survivors.txt`.
- `apply_drained` also writes each listed site to
  `tests/mutation_ledger/survivor_seen/<module>.py`, keyed by anchor and pinned
  to its `old` text. Each row records the head, the drivers and the date.
- A row is **not a disposition**. `unpinned_sites` and the ratchet do not read
  it, so the stock count is unchanged and no triage is automated.
- The writer drops a row once its anchor carries a `killed_by` or triage
  disposition, or once its `old` text is gone. The `--normalize` path
  garbage-collects it.
- `drain_write_set_problems` gains the directory.

**Part B, the drain filter.** `drain_pool` skips an anchor whose
`survivor_seen` row matches its `old` text and is younger than an expiry, for
example 14 nights. The expiry answers section 3's flip: a stale survivor is
re-driven, and a kill found late is only a pin written late, never a wrong
pass. `--anchor` still drives any site on demand.

**Part C, the receiver.** This is policy and needs the owner's approval.

- `dev/governance/dimensions/D3.md` step 1 would read: the candidate universe
  is a proposed `mutation_table.py --list-survivors` (the `survivor_seen`
  rows, already measured on CI) **plus** the stock no drain has driven. A queue row needs no
  pre-screen gate. The finder writes the probe and the consequence (severity,
  "which check *should* have failed").
- Between rounds, the architect-planner folds the queue by seam into pin
  groups of ADR-011's shape, as the round-11 fold did by hand.

**Pending owner confirmation.** Whether recording a measured `-- lives`
verdict counts as "survivor triage" under `ci-autofix.md` ("Do not automate
survivor triage"). This record reads triage as the human verdict
(`gap`/`equivalent` or a killing check), and the row records only what the
machine measured. If the owner reads the rule otherwise, part A changes what a
seat must do, and only the owner moves it.

### Demonstration (`drain_replay.py`, over the logged nights)

| arm | result |
|---|---|
| defect: survivors re-drawn with no record | REPEAT 111 lives drives, about 1456 runner-min; 163 of the 401 wave survivors already printed `-- lives` (147 before the judge, 77 before the finder boxes landed) |
| countermeasure: record on first listing, skip later draws | the 111 repeat drives skipped, and those 163 on a queue before the round's D3 started measuring them |
| null control: record cleared before every night | 0 skips, 0 flips; the skip fires only on a recorded survivor |
| hidden-kill check | 1 FLIP of 437 (`topology.py:1102`, section 3), the reason for part B's expiry |

The replay runs over the recorded verdicts, not over a patched
`mutation_table.py`. Mid-round instrument changes are frozen: an instrument
carry is built at the next round's start, after round-end triage. The
prototype's own failing and passing runs are therefore owed by that group: an
offline drain over a fixture stock with one survivor, which must be re-drawn
without the row and skipped with it.

### Refused: the full-scope mutation gate on pull requests (ADR-011's alternative)

A `--scope full` gate on each pull request would drive the 1392 unpinned sites
at 13.1 min each, **about 304 runner-hours per pull request**, or the full
8245-site inventory, about 1800 runner-hours. It would also refuse every pull
request for sites it did not write. It fails the cost test by orders of
magnitude. Recorded, and nothing built.

## 6. Disposition

- **Proposal `P-R11-RCA-CLASS-I1`.** It carries parts A and B as one instrument
  group (S/M, on `tests/mutation_table.py` and `.github/workflows/nightly.yml`,
  both code-owned) and part C as a policy edit to `D3.md`. It goes to
  round-end triage under the instrument freeze; it is not built in round 11.
- **Class status unchanged.** The R11-D3-PINS groups keep closing the 301 rows
  that are still unpinned, under ADR-011.
- **Recorded on #3755:** the path to this record.
