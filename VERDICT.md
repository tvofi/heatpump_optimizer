Fix review: blocked 8a72d142a4b45756f92ef69a968ecef92c575fe4 mutation-vacuous: unit_of dropped, sampled FULL path runs nothing, sampled scoped path runs no span, no-spans arm, argc test dropped, scope_script skip dropped

bus-nonce: fb3aa272e5e9009ce0a8fe21375e20b4

Round 1 (first review of #3956, scope full). Reviewed at head 8a72d142a4b45756f92ef69a968ecef92c575fe4, base 1059c04a8b.

## Block

The PR's 15 named mutants are all killed, but the code CI actually runs on a pull request is not pinned. `tests/run.sh` routes the two scripts to `case_select.py run --sample`, which calls `sampled()`. No check in the tree drives `sampled()`: `tests/case_select.py --self-test` tests `plan()` and `draw()` only, and entities.py's `_csel_routes` pin tests only the run.sh route string. Survivors from my driver at this head (ev/survivors.txt, ev/reviewer-mutants.txt):

- `sampled FULL path runs nothing`: `return run(script, None, note=p["reason"])` replaced with `return 0`. Self-test PASSED and routes PASS. Effect: every fail-safe FULL (no seed, header-hash move, gate file and the others) would run zero cases of features.py and entities.py on a PR, and the job would exit 0.
- `sampled scoped path runs no span`: `run(script, set(p["rules"]), ...)` replaced with `run(script, set(), ...)`. Self-test PASSED. Effect: every scoped PR would run zero spans, and the job would exit 0.
- `unit_of dropped`: `units = {closure.unit_of(f) ...}` replaced with `set(changed)`. Self-test PASSED. This mutant is not equivalent. `tests/mutation_ledger/` is in UNIT_DIRS and is recorded in tests/case_closures.json as that unit, so a change to a ledger file would then match no span's files and no `stray` entry, and the spans that read it would be sampled out. The self-test fixture has no unit dir.
- `scope_script skip dropped`: the `tests/case_select.py) ;;` arm in run.sh's scope_script removed. Routes pin PASS (24). The body says this arm keeps "the shard, lease and manifest" keyed on the script (run.sh lines 323, 392, 434 call scope_script on the rewritten argv), but no check covers that claim.
- `no-spans arm` (`if not spans` → `if False`) and `argc test dropped` (`[ "$#" -eq 2 ]` removed from cases_sampled): both survive. I judge them near-equivalent at today's call sites (zero spans runs zero spans either way, and every `run` line of the two scripts has two arguments). They are listed because the driver reports them, and they do not block on their own.

What would settle it: one self-test row that drives `sampled()` end to end over the fixture with a synthetic table: a FULL reason runs every span, and a scoped plan runs exactly `p["rules"]` (the count in the `CASES:` line matches). A fixture row with a `tests/mutation_ledger/` path in a span's files, changed as a file under it. And a routes or shard row in which the rewritten argv keeps its scope_script, shard_of and lease key on the script.

## Evidence

- RESULT setup: `cloud-setup.sh --check` OK. `role_pack.py render fix-review` rc 0. `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current. The review packet rendered with Refusals none (one advisory: required-wait).
- RESULT self-test: `python3 tests/case_select.py --self-test` → `CASE-SELECT SELF-TEST: PASSED (51 checks)` at this head (ev/selftest.txt), matching the body.
- RESULT fixer mutants: `ci3885_sampling.py mutants` → `MUTANTS: 15 of 15 killed`, each failing the row the body names (the fixer's harness, re-run by me).
- RESULT routes: `ci3885_sampling.py routes` → `ROUTES at the tree: PASS (24)`, and FAIL with the event test removed, matching the body. My own run.sh mutants `script filter dropped` and `routing never samples` are killed by the pin.
- RESULT reviewer mutants: `forward star from empty`, `no-changed-files arm` and `static needs dropped` are killed by the self-test. The survivors are listed under Block.
- RESULT merge: `git merge-tree --write-tree origin/main 8a72d142a4` exits 0, so there is no conflict.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff.
- RESULT claims: the diff moves no golden fixture or claim file, so env_drift has nothing to compare.
- Finder's harness: none is named, because this is an owner-ruled CI item (#3885 item 2). `dev/audit/harnesses/ci3885_sampling.py` is the fixer's instrument, committed in this PR, and I disclose it as the builder's.
- Figure, census: I could not re-derive it as quoted. `census 30 --ref a59a1b0d9a` (the body's main) at this head's tree printed `entities.py full 19, entities.py scoped 11, features.py full 18, features.py not selected 7, features.py scoped 5`, with a minimum scoped share of 0.93. The body says `features.py not selected 10, features.py scoped 2` and "no scoped plan under 0.97". At current origin/main: `entities full 14 / not selected 4 / scoped 12, features full 14 / not selected 11 / scoped 5`, minimum 0.94 (ev/census30*.txt). The body's measured result (no saving) still holds. Note: figure-stale: re-take the census line at the new head.
- Figures not re-derived: the 612.6 / 588.2 / 619.6 s wall times (three ~600 s runs). I did not re-run them, and I did not run the gate or the mutation table, per the rule to cite CI's heavy runs.
- Forward-carry: dev/programme/carries/carry-3885.json gains the item-2 entries with `control` and `remeasure` stated (null gain, header-hash arm, the two FULL-forcing arms). Carry: #3885.
- CI: `merge_train.py classify 8a72d142a4 --pr 3956` printed `WAIT 8a72d142a4b45756f92ef69a968ecef92c575fe4 pending: gate red: none` throughout (ev/classify.txt). The block does not depend on CI. `tests / nightly-status` reads failure in the packet digest but is not in `owed-reds`, so it is neither answered nor a block.
- The body's `## Red checks` answers the earlier fast 3/4 comment-ratchet red (detector `tests/comment_ratchet.py`), and the answer is there.
- Policy: the body flags the tests.yml `HPO_CASE_SEED` line as a gate-file and policy change owed the owner's approval before merging. That approval is not this seat's to give.

## Findings

none beyond the Block, which this PR settles.

## Friction

none
