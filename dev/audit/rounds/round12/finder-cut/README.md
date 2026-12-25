# Round 12 finder cut

The finder scope for round 12 under the owner's ruling of 2026-12-19 (~19:07Z, shape "yes" ~19:12Z):
round 12 trims its finder scope because the r12pre intake sweep already covered D0 to D17 at
baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. This overrides the rule that every dimension
checks its whole scope each round only as far as the five points below. Everything here is
prepared before the round-11 stamp. `<BASE>` is the round-12 baseline. It is the green main sha
after the start evaluation (`dev/audit/yardstick/round12/EVALUATION.json`) and the D5/D6 re-split
(`handoff/r12-scopes-resplit`) have merged, because `check_scopes.py --round 12` refuses any
earlier sha.

## The rule, per point of the ruling

| point | dimensions | what the seat measures | encoded in |
|---|---|---|---|
| (a) | every intake issue | its own harness, run at `<BASE>`: close it with the number, or plan the fix | `REVERIFY.tsv` (365 findings, 44 class roll-ups, 21 re-verify seats) |
| (b) | D0 D2 D3 D4 D7 D8 D9 D10 D12 D14 D15 D16 D17, and D1's delta arm | scopes.json's own cells, restricted to files in W. C is `git diff --name-status -M 20d2f3a9..<BASE>` with deletions dropped. W is C plus every `tests/closures.json` script whose closure meets C. A dimension with no file axis (D14, D15) runs its steps and reports only findings whose owning file is in W. | `cut.py` -> `CUT.json`, `W.txt` |
| (c) | D5 D6 | cells whose file is in C, plus text files of the universe (md, json, html, txt, yaml) that name a changed file's path or basename | `cut.py` (mode `docs`) |
| (d) | DX0 D11 D13 | whole scope, as scopes.json draws it | `cut.py` (mode `whole`) |
| (e) | D1 | control arm: D1-s1..s3 again at full scope with unchanged briefs, rendered as round 11's twin (finding ids from 71, report under `D1/sN-twin/`) | `cut.py` `control`; runbook step 5 |

A seat that `cut.py` leaves with no in-scope cell does not fire. Every fired seat keeps round 11's
box, placement, model and window (`SEATS-<BASE>.tsv`, from `seats.py`).

## Files

- `cut.py`: the cut. It re-uses `tools/audit/check_scopes.py`'s resolver and units, so it never
  redraws a seat. It exits 1 when a D5/D6 seat is over `ledger.max_units`.
- `cut_prompts.py`: inserts one ROUND-12 SCOPE paragraph into each rendered delta or docs seat
  prompt, before `YOUR CELLS.`, and refuses a prompt where that anchor is not found exactly once.
  It prints each box's `--seats` list for `finder_box_dispatch.py`.
- `seats.py`: the seat table, built from CUT.json and round 11's `SEATS.tsv`.
- `resplit.py`, `glob_units.py`: the D5/D6 re-split, done by moving whole globs between existing
  seats, so `audit-find.js` BOXES stays as it is. `glob_units.py` prints each glob's units.
- `intake_list.py` -> `INTAKE.json`; `reverify_plan.py` -> `REVERIFY.tsv`.
- `CUT-dryrun-b29766d5.json`, `W-dryrun-b29766d5.txt`, `SEATS-dryrun-b29766d5.tsv`: a dry run at
  origin/main b29766d502 (2026-12-20). It is a proxy, never the cut. The round-11 tail (#4333, the
  process-view/two-tank stack) has not merged into it.

## Measured at the dry run (b29766d502)

| reading | value | command |
|---|---|---|
| changed / pulled by closures / W | 146 / 31 / 177 | `python3 -I cut.py --repo <wt> --base b29766d502...` |
| seats fired / not fired | 56 cloud+local finder seats (+3 D1 control, +5 DX0 owner) / 9 | `cut_prompts.py --cut CUT-dryrun-b29766d5.json --prompts <copy of r11 finder-prompts>` |
| not fired | D0-s1..s3, D3-s1, D6-s4, D6-s6, D8-s1..s3 | same |
| check_scopes at main, committed scopes | rc 1: D5 s5 4555, s8 5021; D6 s1 4766, s2 5055, s3 5190 over 4500; R11 OBJECTIVE and R12 EVALUATION absent | `python3 -I tools/audit/check_scopes.py --repo <wt> --ref HEAD --round 12` (2m23s) |
| check_scopes with the re-split | rc 0; highest seat D6-s11 4331 units, D5-s9 4460, D5-s7 4456 | `... --scopes scopes-resplit.json` and `glob_units.py --scopes scopes-resplit.json` |
| cut.py wall time | 35 s | `time python3 -I cut.py ...` |

Two D5 seats cannot be re-split by moving globs. D5-s7 is one file (`tests/features.py`, 4456
units, 44 short of the cap). D5-s9 is `rest` (4460 units). If the round-11 tail pushes either one
over the cap at `<BASE>`, the fix is a file-axis split of `tests/features.py` or a new seat, and a
new seat is an `audit-find.js` BOXES change. That is an instrument change, which is an owner
decision.

## Runbook at the stamp (bash only; every command prints the figure it is checked by)

```bash
export R12=<orch-state> PROTO=<orch-state>
export CUTDIR=dev/audit/rounds/round12/finder-cut    # on handoff/r12-finder-cut
# 0. after the round-11 stamp: re-measure the re-split at main and land it with the evaluation
python3 -I $CUTDIR/resplit.py dev/audit/config/scopes.json /tmp/s.json && \
  python3 -I tools/audit/check_scopes.py --repo . --ref origin/main --scopes /tmp/s.json; echo rc=$?   # want rc=0 on the D5/D6 rows
# 1. BASE = main after the evaluation + re-split merge, gate green
python3 -I tools/audit/check_scopes.py --repo "$CO" --ref "$BASE" --round 12; echo rc=$?            # want 0
# 2. the cut
python3 -I $CUTDIR/cut.py --repo "$CO" --base "$BASE" --out $R12/CUT.json; echo rc=$?               # want 0
python3 -I $CUTDIR/seats.py $R12/CUT.json $PROTO/../../finder-prep/SEATS.tsv > $R12/SEATS.tsv
# 3. render round 11's way (RUNBOOK sections 5-6), round 12, into $R12/finder-prompts/<box>
# 4. apply the cut, then dispatch each box with the --seats list printed here
python3 -I $CUTDIR/cut_prompts.py --cut $R12/CUT.json --prompts $R12/finder-prompts --write
# 5. D1 control: render --twin D1-s1, D1-s2, D1-s3 (B4) without the cut; box T1 --seats D1-s1-twin,D1-s2-twin,D1-s3-twin
# 6. intake re-verify seats from REVERIFY.tsv, one per R12V-<dim>-<k>, harness at $BASE
```

DX0 runs on the owner's local seats only (`owner_only`). It writes nothing to an issue or to any
public ref.

## Owner ruling 2026-12-20 ~10:20Z

E12-COVERAGE, E12-D12 and E12-D16 are accepted and do **not** gate the finders. Until `D12.md` and `D16.md` carry their ledger format, `cut_prompts.py` adds a ROUND-12 LEDGER paragraph to every D12 and D16 seat prompt. The paragraph names `tools/audit/product_reads.py` generality or operation as the oracle the seat runs before it reports. Dry run at b29766d502: 56 seats fired, each D12 and D16 seat prompt carries the paragraph once, and rc is 0.

## D11 re-cut (owner "yes", 2026-12-20)

In round 11, D11-s3 held both M4 and M5 alone and reached 66 of 229 inventory rows; it was not stopped by its window. `resplit.py` now spreads M4/M5 over all three D11 seats by tool family, with no new seat: s1 takes `tools/audit/**`, s2 `tools/{pr,ci,plan,policy,release}/**`, s3 the rest. `check_scopes.py --scopes` at 533daacf8a: rc 0.

## Seats added since round 11 (card E12-COVERAGE)

`seats.py` copies box, placement, model and window from round 11's `SEATS.tsv`, which has no row for
D2-s4, D3-s4, D7-s4 and D11-s4 to D11-s7: it prints those columns empty and exits 0. It also prints round
11's box for D3-s1 to D3-s3, which moved. When `<BASE>` contains that cut, take every seat's box from
`audit-find.js` BOXES, and before dispatch fill the other empty columns: D7-s4 owns D7.M7, which D7-s1's
round-11 row (its model and window) was set for; D3's boxes B14 to B16 run no other dimension's seat, the
condition under which round 11 drove 309 mutants a box. Null control: a seat round 11 had prints full.
