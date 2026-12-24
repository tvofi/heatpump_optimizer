# Architect note: R12-GOV-selftest-policy

Base `3ed506859c`; no `after` edge, so no predecessor head. `origin/main` at `dc1c212439` adds only the v11.0.8 stamp and moves none of these files. Shape approved by ADR-R12-016 (`dev/audit/rounds/round12/plan/ADRS.md` on `plan/r12`): one live row per refusal plus a null row, as light carries. All 13 findings of the 9 issues reproduce at the base (`spike/readings.md`), so none closes as NOT-REPRODUCED.

## 1. Owning seam

One concern, "a refusal whose deletion stays green". Each instrument owns its own control; no control moves to another file and no shared harness is added.

| finding (issue) | owner of the control |
|---|---|
| D11-k1-4, k3-2, k3-3, k3-4 (#4613), k3-5 (#4614) | `tools/policy/policy_lint.mjs` `assertAcceptance`, with `tools/policy/policy_lint_mutants.mjs` `jobs` |
| D11-k1-7 (#4617) | `tools/release/stamp.py` `self_test` |
| D11-k1-8, k1-9 (#4618) | the self-tests of `tools/pr/app_push.sh`, `tools/pr/approve_held_runs.sh`, `tools/pr/app_comment.sh` |
| D11-k1-10 (#4619) | `tools/pr/dependabot_merge.py` `self_test` |
| D11-k3-6 (#4620) | `tools/audit/archscore/gate.py` `self_test` |
| D11-k3-29 (#4640), k3-30 (#4641) | `.claude/hooks/pre-bash.sh`, `.claude/hooks/session-start.sh` self-tests |
| D11-k3-33 (#4644) | `tools/policy/check-wave-script.mjs` |

## 2. Shape

**Invariant.** Every tool's exit, message and side effect is unchanged on every input, with one exception: the `ledger-growth` refusal (#4614). All else is test code. `stamp.py` outside its self-test stays AST-identical.

**A. Linter (#4613).** Proven by `spike/lint_spike.patch`.
1. `assertAcceptance` calls `lintFile(rel, derived)` instead of repeating its three checks.
2. `LOOP_CHECK_NAMES` gains `checkCitations`, `checkNoGh`, `checkSunset`, `lintFile`, `applyKnownBad` and the function behind `stats`. The mutator's signature pattern must accept parentheses in a default argument.
3. A `CHECKS` entry without `fn` gets an `arm` field naming its function. `fn` stays absent, because the acceptance compares `fn` with the corpus sweep. The lane exits 1 with `UNARMED <class>` when a class maps to no job.
4. The `no-gh` pin gets a `must` substring per arm and a fixture line with a verb other than `checks`. A second drive with the path `.claude/workflows/web-fragments.md` shows that only the lossy arm fires there.
5. `applyKnownBad` is driven over a synthetic ledger through a swappable source, as `provenanceShaSource` already is: unrecorded passes, recorded is suppressed, too many refuses, absent refuses, `NEVER_SUPPRESSED` passes. The drive reads `.live ?? []`, so the emptied function reads PIN and not CRASH.

**B. Ledger growth (#4614), the one new refusal.** A corpus check `ledgerGrowthOverTree` (class `ledger-growth`, in `NEVER_SUPPRESSED`) compares `dev/governance/config/policy_known_bad.json` with its copy at `git merge-base origin/main HEAD`.
- It refuses a key the base lacks, or a larger count. `record|` keys are included: the file's own rule, "may only shrink", exempts none.
- A key that differs only in its path pairs one for one with a removed key, so renaming a policy file still passes. If the message itself names the file, it refuses: fix the defect.
- No merge base: the printed skip `checkProvenance` gives. A merge base without the ledger file counts as an empty ledger and refuses. **The spike skips there; the fixer must not copy that.**
- `tools/policy/field_coverage.mjs` needs one `DECLARED` line for the class.

**C. `stamp.py` (#4617).** Proven by `spike/stamp_spike.patch`. A table drives `main` and `stamp_run` in a throwaway repository with a local bare origin (`tests/throwaway_git.py`).
- A context manager rebinds the module globals and restores them in `finally`; `GIT_ALLOW_PROTOCOL=file` keeps every row off the network. `sh` reads `ROOT` at call time, so rebinding reaches it. Defaults bound at definition (`flush_before_tag`, `publish_stamp`, `undo_local_stamp`, `dry_run_register`) need `functools.partial`.
- Each row asserts the rule and a message substring. The null row is a clean `--dry-run` that returns 0. A last check asserts that the real checkout's HEAD, status and tags did not move.
- **Barrier:** the self-test records the line of each `Refuse` constructed and compares it with the AST's `raise Refuse(` sites outside test code; an unreached site fails by line and function. `spike/stamp_reach.py` measures it: 21 of 27 sites unreached at the base, 0 with the spike.

**D. Shell tools (#4618).** Each file's self-test gets a helper `refused <case> <substring>`: exit 1, the `REFUSE:` line holds the substring, and no POST, PATCH or push is logged. It replaces the exit-only assertion in every REFUSE arm.
- In scope: a refusal that judges an argument, a credential file or a remote answer. `approve_held_runs.sh`: all five survivors; the unreadable listing comes first, since its mutant exits 0 with "nothing to approve". `app_comment.sh`: every survivor but the three below. `app_push.sh`: usage, flag pairs, repository, branch, `main`, issue, body path, worktree, no `gh`, no answer, prose answer, no local branch, refused POST and PATCH.
- Recorded non-goal, as the issue suggests: local I/O failure (`mktemp`, writing a payload, a missing sibling script, HEAD or `origin/main` unreadable). `app_comment.sh` has three: private directory, carried body, payload. The fixer lists each with its mutant's exit. **One whose mutant exits 0 or publishes is not a non-goal and gets a row.**

**E. Small controls.**
- `dependabot_merge.py`: `main` on an empty path list and on a glob CODEOWNERS, both exit 2; null: one unowned path, exit 0.
- `gate.py`: `main` with `vector_at` rebound and one metric `None` at the head: exit 1 and "not measured on one side"; null: equal vectors, exit 0. `score.py`, `vector.py`, weights and calibration are untouched.

**F. Hooks.**
- `pre-bash.sh`: the self-test holds its own literal member list for `MOVERS`, `WRAP`, `RESERVED`, `SHELLS`, the git value options and `SEP`. It drives one refuse case per member and asserts that the list equals the parsed set. **The issue's suggestion, iterating the set itself, pins nothing: a deleted member deletes its own case.** Each drive runs under `timeout`, because removing the space from the blank skip makes the parser loop forever.
- `session-start.sh`: run the hook with `CLAUDE_PROJECT_DIR` set to fixtures whose answers are known. A `--depth 1` clone over `file://` reads `true  <-`. A full clone on a named branch **with a commit of its own**, behind main, reads `false`, the branch and the fork point; without that commit the merge base equals HEAD and the constant `base=HEAD` mutant survives. A detached checkout reads `DETACHED`.

**G. Workflow scripts (#4644).** `check-wave-script.mjs` drives `web-stamp.js`, `web-triage.js` and `web-decomp-stage.js` with stubbed agents (`spike/workflow_drive.mjs`), one row per `throw` or early `return`, asserting which agents ran after it, and one green row each. The main-gate row must pass `merged: [{ sha }]`: without a sha that gate is never asked. A `DRIVEN` table is compared with the `.claude/workflows/*.js` listing, and an undriven script fails by name.

## 3. Alternatives that lost

- **One generic refusal harness**: refused by ADR-R12-016; the inputs share no form.
- **Ledger growth in `budget_raise_gate.py`**: `file_raises` compares numeric leaves and ends in an owner approval. This ledger is a keyed list whose rule has no approval path, and `keyOf` and the ledger reader already live in the linter.
- **Injecting collaborators into `stamp_run`**: changes the release path's signature to test it, while rebinding reaches every site.
- **A new test file per tool**: a new file under `tools/` makes `tools/ci/selftest_scope.py` select every self-test, and splits a control from its owner.
- **Case in `tests/arch_score.py`**: it already runs `gate.self_test`, so a case there would leave `gate.py --self-test` blind.

## 4. Sibling sites

Enumerated by single-site mutation over the whole seam, not from the issues' lists:

| tool | sites | survive at base |
|---|---|---|
| `stamp.py` | 27 production | 19 |
| `app_push.sh` | 69 | 36 |
| `app_comment.sh` | 23 | 19 |
| `approve_held_runs.sh` | 10 | 5 |

`pre-bash.sh` survivors beyond the issue: six more `WRAP` words, seven `RESERVED`, three `SHELLS`, three git value options, four `SEP` characters, and both redirect characters before `&`. All are in scope under F.

Other self-tested scripts in `tools/pr` and `tools/policy` were **not swept**. No finding names them, and `prepr.sh` and `app_approve.sh` alone would outgrow size L. Carry: R12-CLASS-CLOSE-GOV, which closes class I1. I1's detector, `tests/mutation_table.py`, covers none of these files; the barriers in A3, C, F and G stand in. The shell tools get none, because `app_push.sh`'s self-test takes about a minute per mutant.

D12 setups: none touched; no integration code, entity or card.

## 5. Evidence, by file

Finder harnesses: `harness/` on `r12pre/find/D11-k1`, `harnesses/` on `r12pre/find/D11-k3`. Run each at both ends.

| file | failing first | harness: base, then expected | mutation target |
|---|---|---|---|
| `policy_lint_mutants.mjs` | `UNARMED citations` | `G2_2.mjs`: 3 classes, 0 | drop one `LOOP_CHECK_NAMES` entry |
| `policy_lint.mjs` | the drives in A | `replace_drive.mjs`, both arms: rc 0, rc 1 | `lintFile` return; the `out.push(...group)` line; each `checkNoGh` arm |
| `policy_lint.mjs` | planted and reseeded ledger | D11-k3-5 command: rc 0, rc 1 | growth comparison; rename pairing |
| `stamp.py` | reach check names 21 sites | `G4_1b.py`: 20 survivors, 1 (inside `self_test`) | `if why:` before rule 4 |
| `app_push.sh` | `refused mainbr` | `G4_2.sh`: 0, 1 | the `main` refusal |
| other two shell tools | `refused` arms | `G4_3.py`: 5 and 19, 0 and 3 | each `die` |
| `dependabot_merge.py` | empty list | `G4_4.sh`: 0, 1 | `if not paths` |
| `gate.py` | one-sided metric | `gate_missing.py` under its mutant: self-test rc 0, rc 1 | `if d["missing"]` |
| `pre-bash.sh` | member lists | `movers_probe.sh`, `wrap_probe.sh` | delete each member |
| `session-start.sh` | shallow fixture | `shallow_probe.sh` | constant `shallow`, `branch`, `base` |
| `check-wave-script.mjs` | undriven script | `stamp_gate_probe.mjs` under its mutant: checker rc 0, rc 1 | each guard |

Null controls: the null rows above, plus an unplanted tree at rc 0. Goldens and claim files: none move; leave both byte-identical. Cost: `stamp.py --self-test` about 1.5 s more; default linter run unchanged at about 89 s; full mutation lane 461 s, rc 0. Not run here: the full gate, `tests/entities.py`, `policy_lint_envmatrix.mjs`.

Run `app_push.sh --self-test` with `PREPR_SKIP_CODE` and `PREPR_SKIP_CLOSURES` **unset**: exported, one check fails on the unmodified base.

## 6. Position, ownership, carries

- **No p1/p2 split.** `policy-docs`, `env-matrix` and `wave-script` restore the base's graders, and the base linter passes the new `no-gh.md` (rc 0). No new tracked file and no new CI step. So those jobs do not exercise the new controls on this pull request; `graders-head-copy` runs the head's linter and `instrument-self-tests` the head's self-tests. Nothing on the pull request runs the head's `check-wave-script.mjs`: paste its local run in the body.
- **Files not needed:** `.github/workflows/governance.yml`, `tools/policy/budget_raise_gate.py`, `.github/workflows/dependabot-automerge.yml`, `tests/arch_score.py` and the ledger itself.
- **Owner review:** `tools/release/` and `.claude/hooks/` are code-owned. No policy file changes and no budget is raised.
- **Serial:** `policy_lint.mjs` goes to R12-GOV-metrics next, as the plan orders. That group's roster `after` lacks this group: the orchestrator adds the edge or confirms the overlap.
- **Text carry (ADR-R12-049):** B changes how the ledger's "may only shrink" is enforced. If a listed D5 or D6 finding describes that sentence, correct it here and name the finding. No other listed sentence changes.
- **Size:** 13 files; the two spikes are +324/-17. One pull request, one commit per letter A to G.
