# Architect note: R12-GOV-selftest-policy (round 2)

Base `3ed506859c`; no `after` edge, so no predecessor head. `origin/main` at `dc1c212439` adds only the v11.0.8 stamp and moves none of these files. Shape approved by ADR-R12-016 (`dev/audit/rounds/round12/plan/ADRS.md` on `plan/r12`): one live row per refusal plus a null row, as light carries. All 13 findings of the 9 issues reproduce at the base (`spike/readings.md`), so none closes as NOT-REPRODUCED. Round 2 answers `ba72fc8b47` on `design-verdict/gov-selftest-policy`: point 1 in F and sections 4 and 5, point 2 in B and section 6.

## 1. Owning seam

One concern, "a refusal whose deletion stays green". Each instrument owns its own control; no control moves to another file and no shared harness is added.

| finding (issue) | owner of the control |
|---|---|
| D11-k1-4, k3-2, k3-3, k3-4 (#4613), k3-5 (#4614) | `tools/policy/policy_lint.mjs` `assertAcceptance`, with `tools/policy/policy_lint_mutants.mjs` `jobs` |
| D11-k1-7 (#4617) | `tools/release/stamp.py` `self_test` |
| D11-k1-8, k1-9 (#4618) | the self-tests of `tools/pr/app_push.sh`, `tools/pr/approve_held_runs.sh`, `tools/pr/app_comment.sh` |
| D11-k1-10 (#4619) | `tools/pr/dependabot_merge.py` `self_test` |
| D11-k3-6 (#4620) | `tools/audit/archscore/gate.py` `self_test` |
| D11-k3-29 (#4640), k3-30 (#4641) | the self-tests of `.claude/hooks/pre-bash.sh`, `session-start.sh`, `pre-edit.sh` and `stop-selfcheck.sh` |
| D11-k3-33 (#4644) | `tools/policy/check-wave-script.mjs` |

## 2. Shape

**Invariant.** Every tool's exit, message and side effect is unchanged on every input, with one exception: the `ledger-growth` refusal (#4614) and the reseed's warning of it. All else is test code or the ledger rule's text. `stamp.py` outside its self-test stays AST-identical.

**A. Linter (#4613).** Proven by `spike/lint_spike.patch`.
1. `assertAcceptance` calls `lintFile(rel, derived)` instead of repeating its three checks.
2. `LOOP_CHECK_NAMES` gains `checkCitations`, `checkNoGh`, `checkSunset`, `lintFile`, `applyKnownBad` and the function behind `stats`. The mutator's signature pattern must accept parentheses in a default argument.
3. A `CHECKS` entry without `fn` gets an `arm` field naming its function. `fn` stays absent, because the acceptance compares `fn` with the corpus sweep. The lane exits 1 with `UNARMED <class>` when a class maps to no job.
4. The `no-gh` pin gets a `must` substring per arm and a fixture line with a verb other than `checks`. A second drive with the path `.claude/workflows/web-fragments.md` shows that only the lossy arm fires there.
5. `applyKnownBad` is driven over a synthetic ledger through a swappable source, as `provenanceShaSource` already is: unrecorded passes, recorded is suppressed, too many refuses, absent refuses, `NEVER_SUPPRESSED` passes. The drive reads `.live ?? []`, so the emptied function reads PIN and not CRASH.

**B. Ledger growth (#4614), the one new refusal.** A corpus check `ledgerGrowthOverTree` (class `ledger-growth`, in `NEVER_SUPPRESSED`) compares `dev/governance/config/policy_known_bad.json` with its copy at `git merge-base origin/main HEAD`.
- It refuses a key the base lacks, or a larger count. `record|` keys are included: the file's own rule, "may only shrink", exempts none.
- A key that differs only in its path pairs one for one with a removed key, so renaming a policy file still passes. If the message itself names the file, it refuses: fix the defect.
- No merge base: the printed skip `checkProvenance` gives. A merge base without the ledger file counts as an empty ledger and refuses; the spike now does this too.
- **No exception path** (ruling in this round's dispatch brief: "the ledger may only shrink, without an exception path"). A later check that lands on a corpus already failing it fixes its findings first.
- **The written permission goes, in three sites.** The ledger's `_comment` and the string `cmdRecord` writes both end: "The list may only shrink: ledger-growth refuses a new entry or a larger count against the merge base. After a fix, re-record with --record-known-bad." The comment above `KNOWN_BAD_FILE` ends: "`ledger-growth` refuses a key or a count the merge base's ledger did not hold." Edit `_comment` by hand: a reseed would also move `recorded_at`. No entry changes.
- **`--record-known-bad` still writes and exits 0**, since a rename needs it. After its `+`, `-` and `~` lines it prints, for each growth, `the next run REFUSES this [ledger-growth]: <the finding's message>`. Both callers use one function, `ledgerGrowth(head)`; `ledgerGrowthOverTree` takes no argument, because the sweep passes every corpus check the file list. The warning's control goes in the record arm of `policy_lint_mutants.mjs`: `cmdRecord` driven with one planted finding must print the line, and with none must not. The spike has no such control yet.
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

**F. Hooks.** `pre-edit.sh` and `stop-selfcheck.sh` are proven by `spike/hooks_spike.patch`.
- `pre-bash.sh`: the self-test holds its own literal member list for `MOVERS`, `WRAP`, `RESERVED`, `SHELLS`, the git value options and `SEP`. It drives one refuse case per member and asserts that the list equals the parsed set. **The issue's suggestion, iterating the set itself, pins nothing: a deleted member deletes its own case.** Each drive runs under `timeout`, because removing the space from the blank skip makes the parser loop forever.
- `session-start.sh`: run the hook with `CLAUDE_PROJECT_DIR` set to fixtures whose answers are known. A `--depth 1` clone over `file://` reads `true  <-`. A full clone on a named branch **with a commit of its own**, behind main, reads `false`, the branch and the fork point; without that commit the merge base equals HEAD and the constant `base=HEAD` mutant survives. A detached checkout reads `DETACHED`.
- `pre-edit.sh`, six rows. Refused: a heading in `content`; one in `new_source` with `notebook_path`, as NotebookEdit sends it; an indented heading; `VERSION` on a detached HEAD; `VERSION` through a symlink. Allowed: a heading on `main`. The end-to-end driver calls the hook by absolute path, as `settings.json` does: `decide` reads its program from `$0` after the `cd`, so a relative path fails open.
- `stop-selfcheck.sh`, eight rows. Exit 2 on a red linter **at `tools/policy/policy_lint.mjs`**; today's stub sits at the retired path, so deleting the real branch makes the hook inert with the self-test green. Exit 2 on a policy file renamed out of the corpus: committed, staged, and intent-to-add. A mutation arm staged, and staged then modified again, is named. No node and no `origin/main` each exit 0.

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

`spike/hook_sweep.py` mutates the other two hooks: every member of each list, prefix, status pattern and change source, and each guard and exit.

| hook | mutants | survive at base | with the spike |
|---|---|---|---|
| `pre-edit.sh` | 22 | 9 | 2, both equivalent |
| `stop-selfcheck.sh` | 29 | 9 | 0 |

The two equivalents: `decide` reading the working directory instead of `CLAUDE_PROJECT_DIR` (the hook has already changed to it), and the `edits` list guard (a non-list yields no heading, or a crash, which is the same fail-open). `always-fails.sh` is a fixture that must fail. The matchers and commands in `.claude/settings.json` were not swept.

Other self-tested scripts in `tools/pr` and `tools/policy` were **not swept**. No finding names them, and `prepr.sh` and `app_approve.sh` alone would outgrow size L. Carry: R12-CLASS-CLOSE-GOV, which closes class I1. I1's detector, `tests/mutation_table.py`, covers none of these files; the barriers in A3, C, F and G stand in. The shell tools get none, because `app_push.sh`'s self-test takes about a minute per mutant.

D12 setups: none touched; no integration code, entity or card.

## 5. Evidence, by file

Finder harnesses: `harness/` on `r12pre/find/D11-k1`, `harnesses/` on `r12pre/find/D11-k3`. Run each at both ends.

| file | failing first | harness: base, then expected | mutation target |
|---|---|---|---|
| `policy_lint_mutants.mjs` | `UNARMED citations` | `G2_2.mjs`: 3 classes, 0 | drop one `LOOP_CHECK_NAMES` entry |
| `policy_lint.mjs` | the drives in A | `replace_drive.mjs`, both arms: rc 0, rc 1 | `lintFile` return; the `out.push(...group)` line; each `checkNoGh` arm |
| `policy_lint.mjs` | planted and reseeded ledger | D11-k3-5 command: rc 0, rc 1 | growth comparison; rename pairing; the reseed's warning loop |
| `stamp.py` | reach check names 21 sites | `G4_1b.py`: 20 survivors, 1 (inside `self_test`) | `if why:` before rule 4 |
| `app_push.sh` | `refused mainbr` | `G4_2.sh`: 0, 1 | the `main` refusal |
| other two shell tools | `refused` arms | `G4_3.py`: 5 and 19, 0 and 3 | each `die` |
| `dependabot_merge.py` | empty list | `G4_4.sh`: 0, 1 | `if not paths` |
| `gate.py` | one-sided metric | `gate_missing.py` under its mutant: self-test rc 0, rc 1 | `if d["missing"]` |
| `pre-bash.sh` | member lists | `movers_probe.sh`, `wrap_probe.sh` | delete each member |
| `pre-edit.sh`, `stop-selfcheck.sh` | the 14 rows in F | `spike/hook_sweep.py`: 18 survivors, 2 | each key; the `tools/policy/` linter branch; each change source |
| `session-start.sh` | shallow fixture | `shallow_probe.sh` | constant `shallow`, `branch`, `base` |
| `check-wave-script.mjs` | undriven script | `stamp_gate_probe.mjs` under its mutant: checker rc 0, rc 1 | each guard |

Null controls: the null rows above, plus an unplanted tree at rc 0. Goldens and claim files: none move; leave both byte-identical. Cost: `stamp.py --self-test` about 1.5 s more; default linter run unchanged at about 89 s; full mutation lane 461 s in round 1, rc 0 on the revised spike. Not run here: the full gate, `tests/entities.py`, `policy_lint_envmatrix.mjs`.

Run `app_push.sh --self-test` with `PREPR_SKIP_CODE` and `PREPR_SKIP_CLOSURES` **unset**: exported, one check fails on the unmodified base.

## 6. Position, ownership, carries

- **No p1/p2 split.** `policy-docs`, `env-matrix` and `wave-script` restore the base's graders, and the base linter passes the new `no-gh.md` (rc 0). No new tracked file and no new CI step. So those jobs do not exercise the new controls on this pull request; `graders-head-copy` runs the head's linter and `instrument-self-tests` the head's self-tests. Nothing on the pull request runs the head's `check-wave-script.mjs`: paste its local run in the body.
- **Files not needed:** `.github/workflows/governance.yml`, `tools/policy/budget_raise_gate.py`, `.github/workflows/dependabot-automerge.yml` and `tests/arch_score.py`. The ledger is needed for its `_comment` alone.
- **Owner review:** `tools/release/` and `.claude/hooks/` are code-owned. No policy file changes and no budget is raised.
- **Serial (ruled in the dispatch brief):** this group lands before R12-GOV-metrics. The shared files are `tools/policy/policy_lint.mjs` and `tools/pr/app_comment.sh`, where that group's p1 adds a refusal to the verdict arm; it writes the refusal's row with D's `refused` helper.
- **Text carry (ADR-R12-049):** B's three sites are corrected here. If a listed D5 or D6 finding describes them, name it in the body.
- **From the verdict's notes:** the body gives C's per-table time (ADR-R12-016), and the barrier resolves paths before comparing them (`spike/stamp_reach.py` needs an absolute path).
- **Size:** 16 files, still L: the verdict's 15 plus `stop-selfcheck.sh`. One pull request, one commit per letter A to G.
