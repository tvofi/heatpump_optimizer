Fix review: merge 0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e

bus-nonce: df9763c6a2ad030c86ca5a0acf3d2d47

## Evidence

- Round 1, full review (no earlier verdict). Head measured: 0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e (ev/HEAD.txt); the PR's live head (REST pulls/4787) is the same SHA. Merge base 488b1e37c3; diff: tests/nightly_ha.py, tests/requirements-typing.txt, dev/programme/delivery/4787.md. Nothing under custom_components/ or www/, so no kernel run is owed.
- CI at the head: `merge_train.py classify 0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e --pr 4787` prints `GREEN 0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e pending: none red: none`, rc 0 (ev/classify.txt). The review packet's head-ready refusal was classify being unreadable over GraphQL from this seat. classify run directly over REST reads GREEN.
- Mutation proof and both ends, by the CI arm of the killing check (ev/nightly-ha-both-ends.txt). The base side has the menu_saves open as `flows.async_init`, which is the revert. Nightly jobs 156012281275 (floor) and 156012281332 (stable) at main b792ae1752 print `FAIL hb:menu_saves ... reloaded=False ... raised InvalidData: Schema validation failed @ data['next_step_id']`. At the head, jobs 156475055936 (floor) and 156475055804 (stable) print `ok hb:menu_saves ... reloaded=True (want True)`. I did not re-run the in-place mutant locally: real Home Assistant needs the fixer's out-of-tree scratch runner. The kill comes from CI's own runs at both ends.
- Class: `grep -n '"next_step_id"' tests/nightly_ha.py` at the head returns two sites (ev/class-enum.txt). Line 1957 is the chain walker `_async_open_options_step` itself. Line 2343 is the fixed loop, which now picks HB_PAGE only from the menu a save returned to. No other site sends a nested page id to the `init` menu, so this is a one-seam class.
- Typing lock: `tests/typing_ruler.py --stable-ha 2026.12.3` rc 0 at the head. The control `--stable-ha 2026.12.4` rc 1 (`pins homeassistant 2026.12.3, behind the latest stable 2026.12.4`). The bare ruler prints `ALL 12 typing-ruler source checks PASSED` (ev/typing_ruler.txt). Both new hashes match PyPI's sha256 for homeassistant 2026.12.3: whl 6c9b658b…, sdist 4a2be118… (ev/pypi-hashes.txt). CI `tests / typing` is green at the head.
- Red checks answers, against the job logs (ev/job-*.log):
  - coverage 156422910770 at 64f2e59d85 is `cancelled`. It ran `ran tests/features_plan.py exit=0 wall=2234s`, then `##[error]The operation was canceled.` at 00:36:49Z, as stated.
  - coverage-ratchet 156452779155 failed with `FAIL config_flow.py coverage 99.82 %` and `FAIL every module >= 95.0 % (2 below)` (off_restore.py 88.17 %, scenario_offer.py 88.50 %), graded on 34720/34975. Merge-base job 156418565201 read ok at 100.00 % and 0 below, on 34818/34975. Both match the body. Both checks are green at the head.
  - pr-contract 156453340592: `ERROR [pr-body] ... check `tests / coverage-ratchet` is red and `## Red checks` does not name it`, as stated. It is green at the head.
- Merge: `git merge-tree --write-tree origin/main 0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e` rc 0, no conflict (ev/merge-tree.txt).
- VERSION, the manifest version, RELEASE_NOTES and both claim files are untouched by the three-dot diff. No golden fixture moves, no budget moves.
- Figures not re-derived: the lock-compile figures (seventeen needed overrides by leave-one-out, 118 packages, 16 pip-check incompatibilities, 3185 lines) need uv with network resolution. I did not re-run them. The header's list does name seventeen packages.

## Findings

none
