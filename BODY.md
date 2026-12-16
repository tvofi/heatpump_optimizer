R11-REPLAY-COST-CLASS-RULE, part p1 of the approved design (design.md at 6b3d598351, section 8; `Design review: approve` at df4a1d41d2). `governance.yml`'s restore step pins `tools/policy/*.mjs` to the base, so the `replay_cuts` verdict that p2 needs must be on main before p2 declares a second synthetic cut. This part changes only that verdict: the perturbed first cut is substituted into the module's full `COST_CUTS` tuple. Before, the verdict derived the tables under the first cut alone and compared them with `COST_CLASS_BUDGETS`, which the module derives under every cut. On a tree carrying a second synthetic cut it therefore reads red on the unperturbed object. The `--self-test` drives the verdict on the module doctored with a second synthetic cut and with tables re-derived under every cut, as a re-record leaves them.

No production code changes. `custom_components/**` and `www/**` are untouched, so no D12 axis is reached and no golden moves. Both claim files are byte-identical.

## Head

8d74d80f22cbf969e66a27e701177b7415bace99, merge base 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723 (origin/main at 2026-12-16T14:09:47Z).

## Mutation proof

`mutant_run.py --list --diff 9c6f6d93eb...HEAD` draws no mutant, because it draws `.py` lines only. The site is therefore HAND-OWED and was mutated by hand: the substitution `cuts=(json.loads(sys.argv[1]),)+tuple(R.COST_CUTS[1:])` was reverted to the base's `cuts=(json.loads(sys.argv[1]),)`. `node tools/policy/field_coverage.mjs --self-test` then reads:

```
  FAIL replay_cuts: a second synthetic cut leaves the unperturbed first cut green
  ok   replay_cuts: and its emptied evidence still red
FIELD COVERAGE SELF-TEST: 1 FAILED
```

With the fix restored it reads `FIELD COVERAGE SELF-TEST ok`. The killing test fails for the reason the fix states: the verdict ignores the doctored module's second cut.

## Null control

- At the merge base, which declares one synthetic cut, `node tools/policy/field_coverage.mjs --only replay_cuts` reads `read=5 ignored=1 ... refused=0`, `FIELD COVERAGE ok`, both before and after the change. With one synthetic cut the substitution leaves the tuple unchanged.
- The emptied-evidence leg stays `red` with and without the fix, so the perturbation's detection does not depend on the substitution.

## Figures

- `node tools/policy/field_coverage.mjs --only replay_cuts`, run at the spike head d1848e39fa, which declares two synthetic cuts:
  - base grader: `REFUSED replay_cuts: the first cut of tests/replay.py COST_CUTS, unperturbed, is already red`. This is the defect.
  - this head's grader copied in: the unperturbed cut reads green, and `evidence` reads BLIND. The spike's table hand-retires the pre-2026-11-12 rows, so no level shift there needs cut 0's evidence. That table is not p2's: under D3 (i), p2 keeps the base rows. p2 re-runs this arm at its own head.
- Gate scope: `python3 tests/closure.py select --diff 9c6f6d93eb` prints `MODE: SCOPED -- 1 script(s) run`, which is `tests/entities.py`. `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head prints `ALL 3107 ENTITY CHECKS PASSED`, rc 0. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` reads rc=0, and `vacuous_probe.py` (proto/vacuous-probe) reads `PASS -- 0 changed production file(s)`.
- Class enumeration (step 8): `grep -n "cycle_cost\|cpu_ratio\|fallback" tests/replay.py`. Every seam it returns is p2's: the fallback rule, the class derivation and the `cycle_cost:*` controls. This diff touches none of them. They are carried as the split part below, not closed here.
- `Architecture score: dS` n/a: no Python is touched, and `tools/audit/archscore/` reads none of this diff.

## Red checks

none

## Forward-carry

- p2 of the approved design: (A) the nearest-outer-class fallback, (B) bounded per-class supersession, (C) the 3a96a0182a cut at factor 1.0912, and the controls. It lands without the harvest, under the D3 (i) ruling. It is a split part the approved plan names, `after:` this pull request. Its controls must kill the (B) mutants on a constructed table with post-anchor rows, never on the committed table, where they are vacuous (verdict note b-kills-under-d3i). It must also name the bound-class and final-band partitions apart at each call site (note bound-vs-band-partition). Lands in `dev/programme/rosters/wave-r11-groups.json`, group R11-REPLAY-COST-CLASS-RULE's `brief`. Carry: R11-REPLAY-COST-CLASS-RULE

Carry 0: this pull request's own p2 split, recorded on R11-REPLAY-COST-CLASS-RULE by this handoff; it dispatches from main after this merges, under D3 (i). Carry: dismissed: the split itself is already carried to R11-REPLAY-COST-CLASS-RULE
Carry 1: the fixer-step-5 note on carrying p2 to the group rather than holding WIP, recorded by this handoff; answered by Carry 0's dispatch. Carry: dismissed: already carried to R11-REPLAY-COST-CLASS-RULE

## Friction

- fixer-step-5: contradiction: fixer.md step 5 asks for a split as "a WIP handoff until p1 is on main". This seat's brief deletes the step ref after the return, and it gives the seat one topic. So p2 is carried to its own group, for dispatch from main after this merges, rather than held as WIP. Carry: R11-REPLAY-COST-CLASS-RULE

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
