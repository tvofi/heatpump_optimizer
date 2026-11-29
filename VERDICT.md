Fix review: merge e93d27e79c8834cbcc8a872a0cbcd8f9c837d901

bus-nonce: a19ba8da020ea9b82f52802e7a9268cf
pending-ci: gate

## Evidence

- Round: first (no earlier verdict on this PR). Head measured: e93d27e79c8834cbcc8a872a0cbcd8f9c837d901 (`ev/HEAD.txt`), equal to `refs/pull/3945/head` read back by `git ls-remote` before the verdict. Merge base e041ac248ed15e81aa4094ce6e1fa15284149d2d; `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Merge: `git merge-tree --write-tree origin/main <head>` exit 0, no conflict (`ev/merge-tree.txt`).
- VERSION, the manifest version and RELEASE_NOTES.md are untouched in the three-dot diff, and so is `tests/golden/`. No claim file moves and no fixture is claimed, so the `env_drift.py` comparison has nothing to compare.
- RESULT head entities: `PYTHONPATH=tests/hastub python3 tests/entities.py`: ALL 2808 ENTITY CHECKS PASSED (`ev/entities-head.log`). The body's 2800 was taken at 6a53fe2094. The 8 more checks arrived with the main merges since then. This PR's own check count is unchanged.
- RESULT head config flow: `tests/config_flow_steps.py`: ALL 731 checks PASSED (`ev/cfs-head.log`).
- RESULT structure: `tests/structure.py`: STRUCTURE RATCHET PASSED. `class_excess_loc` is 17190 and `module_excess_loc` is 21589, equal to the re-recorded budgets. Each falls by one because the stale 3-line rain comment in `effective_heat_loss_coefficient` becomes 1 line while its docstring gains 1 line. The fall comes from deleting stale text, not from the instrument (step 14).
- Mutation proof, re-run by this seat. Each mutant is a detached worktree at the head; the diffs are in `ev/mutant-m*.diff`:
  - m1, dabc6d30af's narrative.py change reverse-applied: 1 of 2808 FAILED, "no dhw_preheat sentence claims a price and no dhw_window sentence claims the present, in any language" (all six claiming).
  - m3, `precipitation > 0.1` changed to `> 0.0`: 2 of 2808 FAILED (the rain-rate check and its refusal control).
  - m5, coordinator `len(prices) < 4` changed to `< 3`: 1 of 2808 FAILED, the no-prices step-count check (`runs={3: None, 4: None}`, uncut horizon 96).
  - m6, the wizard preview changed back to `_prefill_schema`: 9 of 731 FAILED, the new after-save check (`refused=False`) plus the eight preview-label checks.
  - m7, this seat's own mutant outside the body's set: the rain divisor `/ 2.0` changed to `/ 1.5`. 1 of 2808 FAILED, the rain-rate check: the 2 mm/h text no longer matches the code.
  - No survivor in any of the five.
- The base end (step 2): the body's m0 (base plus a consistent revert passes 2794) was not re-run by this seat. At the base, none of the new checks exist (they are all added by this diff). So the base reading follows from the diff and m1, m3 and m5 rather than from a re-run.
- The class (step 6): the narrative check iterates every language in `TEMPLATES` and asserts en, sv and de are among them. The rain check iterates `strings.json` plus every `translations/*.json` (de, en, sv: all three present). No language or translation file falls outside the read.
- No actuator write path is added (step 16). The production `.py` changes are docstrings and one comment only.
- Owed reds: the set is in `ev/owed-reds.txt`. The CI state at this head is in `ev/classify-log.txt` and `ev/classify.txt`. The final line is quoted below.
- CI: `merge_train.py classify e93d27e79c8834cbcc8a872a0cbcd8f9c837d901 --pr 3945` printed WAIT for about 30 minutes of polling, last line `WAIT e93d27e79c8834cbcc8a872a0cbcd8f9c837d901 pending: gate red: none`. No red was reported, so no `## Red checks` answer is owed at this reading.
- Self-audit: `carry_audit.py check` over this verdict prints 0 finding items, rc 0 (`ev/carry-audit.txt`). The PR body's own carry audit at the head, in the review packet, printed 0 finding items as well.

## Findings

none
