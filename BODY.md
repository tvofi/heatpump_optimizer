One live control per documented refusal in the policy linter, the stamp, the push, comment and approval tools, the architecture gate, the four hooks and the workflow scripts (`R12-GOV-selftest-policy`, ADR-R12-016). Built from the design note `23be7dd2d5`, approved at `5052e5ebed`. Before this, each refusal below could be deleted with its instrument's self-test still green.

**For tvofi: one new refusal, `ledger-growth` (D11-k3-5).** `policy_lint.mjs` now refuses an entry or a larger count in `dev/governance/config/policy_known_bad.json` that the merge base's ledger did not hold. This changes what a seat may do: until now `--record-known-bad` could silence a new finding, and the file's own text allowed growing it. By the ruling "the ledger may only shrink, without an exception path" there is no way round it: the finding is fixed. An entry whose policy file was only renamed still passes. `--record-known-bad` still writes and exits 0, and prints `the next run REFUSES this` for each growth. The ledger's `_comment`, the text the reseed writes and the comment above `KNOWN_BAD_FILE` say so; no entry changes.

Everything else is test code: every tool's exit, message and side effect is unchanged.

| issue | finding | control |
|---|---|---|
| #4613 | D11-k1-4, k3-2, k3-3, k3-4 | the acceptance calls `lintFile` itself; `applyKnownBad` is driven over a synthetic ledger; each `no-gh` arm has its own pin; the mutation lane exits 1 with `UNARMED <class>` for a check class no arm empties |
| #4614 | D11-k3-5 | `ledger-growth`, driven over synthetic ledgers and over the real merge-base reader; the reseed's warning line has a two-way control in the record arm of `policy_lint_mutants.mjs` |
| #4617 | D11-k1-7 | `stamp.py` drives `main` and `stamp_run` over a throwaway checkout with a local bare origin; a check fails by function and line for any `raise Refuse(` no row reaches |
| #4618 | D11-k1-8, k1-9 | `refused <case> <words>` in the three shell tools: exit 1, that refusal's words, nothing pushed, posted or patched |
| #4619 | D11-k1-10 | `main` on an empty path list and on a glob CODEOWNERS |
| #4620 | D11-k3-6 | `main` with a metric measured on one side only |
| #4640 | D11-k3-29 | `pre-bash.sh`: one refuse case per list member, from the test's own lists, each compared with the production list; `pre-edit.sh` and `stop-selfcheck.sh`: the rows of the note, and the fail-open exit for a project directory that does not exist in both |
| #4641 | D11-k3-30 | `session-start.sh` over a shallow, a full and a detached clone |
| #4644 | D11-k3-33 | `check-wave-script.mjs` drives each guard, and each condition of a joined guard, of the stamp, triage and decomposition scripts; a workflow script without a drive fails by name |

Closes #4613
Closes #4614
Closes #4617
Closes #4618
Closes #4619
Closes #4620
Closes #4640
Closes #4641
Closes #4644

Departures from the note, each small:

- The rows that replace the merge-base reader would stay green if the real reader always answered "cannot measure", so two pins drive the real one.
- The note lists local I/O failures as a non-goal unless the mutant exits 0 or publishes. Several do, so they have rows: two of three in `app_comment.sh`, and in `app_push.sh` both payload writes and seven more.
- `app_push.sh` rows after the push assert one push and no read-back, since the `refused` helper demands no push.
- `pre-bash.sh` bounds each drive with a python3 deadline that ends the process group, since macOS has no `timeout`.
- One file outside the note: `tests/structure_budgets.json` records `inherited_excess_loc` 810 where it held 811, a cap going down. Main's own tree measures 810 and this change has no production line. The review packet reads an export without git history, where that unrecorded gain refuses every branch; a checkout with history passes either way. Nothing is raised.
- The linter and the ledger (letters A and B) share one commit, since they share their files; so do the two small Python controls.

No integration code, card, entity or setup is touched, so no installation behaves differently. No version, release-notes or claim file is touched. None of the listed D5 and D6 text findings describes a sentence this changes.

Alternatives not taken: one generic refusal harness (ADR-R12-016 refuses it, the inputs share no form); ledger growth in `budget_raise_gate.py` (its rule ends in an approval, this ledger's has none); passing collaborators into `stamp_run` (changes the release path to test it).

## Head

`e60a7d78d35299bff178e0c47d185e79e9274137`, on `origin/main` `4c8394524d74a8aa1228baface554ea3921ca99e`.

## Mutation proof

Each mutant is one edit in a scratch clone, judged by that file's own self-test; the unedited copy is green in every run.

- `policy_lint_mutants.mjs`, whole lane: rc 0, every corpus and record check PIN, `ledgerGrowthOverTree`, `applyKnownBad`, `lintFile`, `checkNoGh`, `checkCitations`, `checkSunset`, `statsFindings` and `reseed-growth-warning` among them. One `LOOP_CHECK_NAMES` entry dropped: rc 1, `UNARMED citations`.
- `ledger-growth`: larger count let through, rename pairing off, its count bound off, one-for-one pairing off, suppressible, base reader answering nothing, absent base file unread: 7 of 7 KILLED.
- `stamp.py`: the finder's sweep leaves 1 survivor of 28 sites, the one inside the self-test (20 before).
- `app_push.sh`: 26 of the 36 sites that survived are KILLED. 10 survive: `HEAD` unreadable (5), a missing `delivery_row.sh`, an unreadable row diff, no temporary file (2), a failed `cd`. Each still exits non-zero and publishes nothing without its line.
- `approve_held_runs.sh`: 10 of 10 KILLED. `app_comment.sh`: 22 of 23 KILLED; the carried-body write survives, and the payload write behind it refuses with nothing posted.
- `dependabot_merge.py`, `gate.py`: the empty-list, glob and one-sided guards KILLED.
- `pre-bash.sh` and `session-start.sh`: 150 of 169 KILLED, every list member, separator and redirect character among them. 19 survive: three guards against malformed payloads leave a traceback and the same exit 0; the other 16 give the same answer on all 13 probe payloads.
- `pre-edit.sh`: 21 of 23 KILLED, the two survivors equivalent (the note's section 4). `stop-selfcheck.sh`: 30 of 30 KILLED, the fail-open `cd` included.
- `check-wave-script.mjs`: 9 of 9 guards and 8 of 8 single conditions KILLED; an undriven script and a drive without its script are each refused.

## Null control

The finders' harnesses at `4c8394524d`, then at the head:

- `G2_2.mjs`: 3 unarmed classes of 19 (citations, no-gh, sunset), then 0 of 20.
- `replace_drive.mjs`, lossy and general arm: rc 0 with 0 refusals, then rc 1.
- `G4_1b.py`: 20 survivors, then 1. `G4_3.py`: 5 and 19, then 0 and 1.
- `G4_2.sh`, `G4_4.sh`: mutant killed 0, then 1.
- `gate_missing.py`: the self-test under its mutant rc 0, then rc 1. `stamp_gate_probe.mjs`: the checker under its mutant rc 0, then rc 1.
- `movers_probe.sh`, `wrap_probe.sh`, `shallow_probe.sh` read the hooks' answers, which are unchanged, so they are flat at both ends; the member mutants above are the moving evidence.
- D11-k3-5, a planted `gh issue` line then `--record-known-bad`: at the base the next run holds no finding for it; at the head the reseed prints one `the next run REFUSES this [ledger-growth]` and the next run refuses with one `[ledger-growth]`. Both runs also refuse the planted line's size, two `[budgets]`.
- Unplanted, the linter gives 0 errors and 5 of 5 known-bad at the head; a reseed with nothing planted prints no warning.

## Figures

- harness sources: `harness/` on `r12pre/find/D11-k1` and `harnesses/` on `r12pre/find/D11-k3`; sha1 `2d39a824b567` (G2_2.mjs), `7f3b2167a3ee` (G4_1b.py), `b6ce49d743d4` (G4_2.sh), `120d88970575` (G4_3.py), `cf557df1b417` (G4_4.sh), `c7998842fc2c` (replace_drive.mjs), `91da7a64c199` (gate_missing.py), `e6385ab4f40d` (movers_probe.sh), `82088bda26c4` (wrap_probe.sh), `b2b8db1b8943` (shallow_probe.sh), `6a5748a1d35e` (stamp_gate_probe.mjs)
- `node tools/policy/policy_lint.mjs`: 0 errors, 317 pins
- `python3 tools/release/stamp.py --self-test`: pass, every refusal reached; the run takes 6.3 s where the base takes 2.1 s, both on a loaded four-core box. Outside the self-test the file's AST equals main's
- `bash tools/pr/app_push.sh --self-test`: 261 checks, 0 failed (238 before)
- `bash tools/pr/app_comment.sh --self-test`: 81 checks, 0 failed (70 before)
- `bash tools/pr/approve_held_runs.sh --self-test`: 42 checks, 0 failed (42 before; exit-only rows replaced)
- `bash .claude/hooks/pre-bash.sh --self-test`: 176 passed (46 before), about 15 s where it took 2 to 3 s
- `bash .claude/hooks/session-start.sh --self-test`: 33 passed (28 before)
- `bash .claude/hooks/pre-edit.sh --self-test`: 38 passed (31 before)
- `bash .claude/hooks/stop-selfcheck.sh --self-test`: 44 passed (35 before)
- `node tools/policy/check-wave-script.mjs`: 329 passed, 0 failed (310 before). No job on the pull request runs the head's copy, so this local run is its evidence
- `python3 tests/mutation_table.py --scope changed --base origin/main`: 524 unpinned sites before, 524 after; no production line is in scope
- `python3 tests/structure.py`: passed; in a `git archive` export main alone, and main merged with the self-test commits, each exit 2 on the unrecorded gain, and the head merged with main passes
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- `python3 tools/ci/selftest_scope.py static`: 135 gated steps, 0 problems
- scope: `python3 tests/closure.py select` prints `MODE: SCOPED -- 5 script(s) run`; `tests/class_ratchet.py` and `tests/doc_claims.py` (486 checks) rc 0 and `tests/entities.py` all 3335 checks passed at the head; `tests/arch_score.py` all 282 checks passed on this tree less the `app_push.sh` rows and the budget row
- the self-test counts, mutants and harness readings above were taken at `cde69fc5d3`, this head less the one budget row
- the red history was not read here

## Red checks

none

## Forward-carry

- `.claude/hooks/pre-bash.sh`: `git -C "" pull` in the orchestrator's checkout is allowed, because the parser drops the empty argument and `-C` takes `pull` as its directory. Git reads `-C ""` as no change of directory, so the checkout would move. The fix changes what the hook answers, which the approved note rules out here. Carry: dismissed: the checker cannot name a round-12 group until main holds that roster; meant for R12-CLASS-CLOSE-GOV and handed to the orchestrator with this handoff
- `tools/pr/prepr.sh` and `tools/pr/app_approve.sh`: the other self-tested scripts of `tools/pr` and `tools/policy` were not swept for refusals no row reaches. Carry: dismissed: the checker cannot name a round-12 group until main holds that roster; meant for R12-CLASS-CLOSE-GOV and handed to the orchestrator with this handoff
- `tools/pr/app_comment.sh`: a refusal added to the verdict arm takes its row through the self-test's `refused` helper. Carry: dismissed: already on the round-12 roster, whose metrics group names this file as shared and lands after this one

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
