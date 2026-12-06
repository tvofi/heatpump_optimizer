Fix review: blocked 6235dda2dd503f704aa93c279f4c763ba97bd4d4 mutation-vacuous: NO_DRIVER's text and binary members survive (the hot-files case derives its held set from cg.NO_DRIVER itself), plus the git_read rc>1, main-merge rc!=1 and failed-window created mutants

bus-nonce: 6727e40d1b4572d16e88a1df502eb08f

## Block

Round 2, delta scope over e2fe0e4b60b8295d2ca851c6759897da22eba828 (review_packet `## Review scope: delta`). The previous verdict's survivor list is answered by new cases and the dispositions in the body. Removing the rest of the delta's own new behaviour still leaves the self-test green. Hand mutants are applied to churn_guard.py in a git-archive copy of this head and judged by the rc of `python3 -I tools/audit/seat/churn_guard.py --self-test` (ev/hand_mutants.txt, script ev/hand_mutants_script.py). These SURVIVED and change behaviour the body claims:

- `tools/audit/seat/churn_guard.py:89`: `"text"` dropped from `NO_DRIVER` SURVIVED (`nodriver_drop_text`), and `"binary"` dropped SURVIVED too (`nodriver_drop_binary`). This is the review note's fix. The body's null control says `hot files: 8 merge values plus a failed read, held unless a named driver resolves` "enumerates `unspecified`, `unset`, `set`, `text`, `binary` (held)". But churn_guard_selftest.py:351 builds that case's expectation as `{v: True for v in cg.NO_DRIVER if v}`, so the check takes its held set from the constant under test. A value removed from `NO_DRIVER` also leaves the case's domain, and the case cannot fail. With the mutant, a `merge=text` or `merge=binary` hot file is dropped from `held` again. Only `set` is pinned, by the reader fixture's bare `merge` (`nodriver_drop_set` KILLED). Repair: spell the held values as literals in the case.
- `churn_guard.py:292` (`git_read`): `if rc:` changed to `if rc > 1:` SURVIVED. The body says "a nonzero git exit is Unreadable" (the case's own name), but every planted failure is rc 128. A git read exiting 1 is then silently taken as data, the all-or-nothing UNREADABLE claim the previous verdict blocked on.
- `churn_guard.py:344`: the main-merge test `[0] == 0` changed to `[0] != 1` SURVIVED. A failed `merge-base --is-ancestor` (rc 128) then counts a commit as a main merge, and its check-runs feed RR.
- `churn_guard.py:355`: `max(created, now - WINDOW_S)` changed to `now - WINDOW_S` SURVIVED. The body claims "nothing older than the pull request ... counts"; the reader fixture's `created_at` 2026-01-15 sits far below the window, so the `created` term is never exercised. This may be read-only (counts() may filter again): if it is equivalent, it is owed an `## Unpinned sites` line saying why.

Equivalent by my reading, not blocking: `held_drop_qg` and `held_drop_neq_n` (`hot.get(None, set())` is empty, and `q == n` implies `qg == gid`), and `cp_gid_none` and `deps_gid_guard` (None never sits in an `after` list or ranks within RANK_TOP). The fixer may disposition them alongside. Carry: dismissed: equivalent mutants, evidence not a finding

Repair: a killing check per site above (literal NO_DRIVER values in the hot-files case, an rc-1 git_read case, a merge-base read failing during the per-PR log, and a pull request created inside the window with an older main merge), or an `## Unpinned sites` disposition where the mutant is equivalent. Then re-run the full diff arm.

## Findings

- Follow-up: the full diff arm at this head is not complete in my evidence. My driver run (`mutant_run.py --diff 3f27f27d60...HEAD --path tools/audit/seat/churn_guard.py --max-mutants 1000 --cmd 'python3 -I tools/audit/seat/churn_guard.py --self-test'`) was stopped by the session's 30-minute background limit after the site at :221. Up to there it printed exactly the three SURVIVED lines the body dispositions as equivalent (:75, :171, :221 CONST_SWAP; ev/driver_full.txt). The fixer's re-run after the repair is owed in full. Carry: R11-CHURN-GUARD

## Evidence

- RESULT head: measured 6235dda2dd503f704aa93c279f4c763ba97bd4d4 (= PR #4127 head via REST, ev/HEAD.txt). Its tree equals cf40f920cc's (38fe4e97...): the merge commit adds nothing.
- RESULT delta: `git diff --stat e2fe0e4b 6235dda2` names churn_guard.py, churn_guard_selftest.py and instruments/churn_guard.py.md, as the body says. No custom_components/ delta, so the scope is not widened.
- RESULT figures re-derived at the head: `--list | grep -c .` gives 298; `churn_guard.py --self-test` and `churn_guard_selftest.py` both give `churn_guard self-test: 132 checks, 0 failed`; the replay of churn_3907 at 2026-12-04T21:00:00Z prints the body's LEVEL line exactly.
- RESULT the delta's mutants that are killed: `tail_head`, `pages_keyerror_only`, `nodriver_drop_set`, `checkruns_pick` and `pages_bound_le` (ev/hand_mutants.txt).
- RESULT vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). It reads production files only, so it does not see this tools/ diff; the block rests on the hand mutants.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc 0 (ev/merge_tree.txt).
- RESULT CI: `merge_train.py classify <head> --pr 4127` printed `WAIT ... pending: gate red: none` from 19:27 to 19:55Z (ev/classify.txt). The only concluded `gate` failure (job 146168652067, run 47673047175 "CI edit") is `FAIL run(s) [47673045753] at this head are still being judged; their gate decides`: the edit run deferring to the still-queued code run, not a defect. `tests / nightly-status` is red and not in `owed-reds`, so no `## Red checks` answer is owed. review_packet's head-ready refusal was a GraphQL 403 inside its classify read.
- RESULT VERSION, manifest version and RELEASE_NOTES.md: untouched (three-dot diff empty).
- RESULT D12: no custom_components/ or www/ in the diff, so no axis is reached.
