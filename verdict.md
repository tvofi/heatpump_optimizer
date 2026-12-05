Fix review: blocked 8a3b2bf1455a412ac09465f31c95cc58d30e6455 code-defect: a cursor paused by the pre-window mirror crashes with KeyError 'window' when resumed under --full

bus-nonce: 33541f25904ab1ae0a02e1b056d884b0

Round 1 (first review of this PR).

## Block

- `tools/audit/seat/corpus_mirror.py` `Mirror.scan` (lines 794-815 at this head): `saved = self.cur.get("window", {"spec": "full", "since": None})` treats a cursor written before this change as a `full` one, as its comment intends ("a cursor from before the window read every row"). When that cursor's state is `paused` or `running` and the run asks `--full`, `saved["spec"] == self.window`, so the new-pass block is skipped and `self.cur["window"]` is never set; line 814 `self.since = self.cur["window"]["since"]` then raises `KeyError: 'window'`. The mirror exits with a traceback, and `owner_only.py launch` refuses to start a session (`the corpus mirror exited 1`). The trigger is the upgrade case this PR creates: a full pass left paused by a rate limit before the merge, then resumed with `--full`, which is the flag the body names for restoring the whole-history read. Probe `ev/legacy_resume.py` (built by this reviewer, not the finder's: no finder harness is named): stub scan under `full` pauses, the `window` key is removed from `cursor.json`, and the scan is resumed. Result: `window=full -> KeyError: 'window'`. `window=days:30 -> rc=0` (a new pass, as documented). Null control `ev/null_resume.py`, the same with the key kept: `rc=0` under both. Output: `ev/resume_probe.txt`. Suggested fix: set `self.cur["window"] = saved` (or `setdefault`) on the resume path, and add a self-test arm that resumes a cursor without the key under `--full`, with a mutant.
- Same commit: the docstring ("THE WINDOW") says that for the issue, comment and review-comment lists, "rows the list still serves before it are dropped here too". The code drops early rows only from `issues` (`s3`: `issues = [i for i in listed if not self.early(i, "updated_at")]`). The two comment lists are stored as served. Either drop the rows or narrow the sentence to the issue list. This is not a block on its own. Fix it with the defect above. Carry: dismissed: settled in this PR with the block above

## Findings

none

## Evidence

- RESULT mutation proof: `python3 -I tools/audit/seat/corpus_mirror.py --self-test` at the head: `ok (with mutants)`, 75 arms ok, 94 `mutant killed:` lines, 20 of them `window:` (body: 75 arms, 94 killed, 20 new; re-derived and equal). `owner_only.py --self-test`: `ok (with mutants)`, 0 FAIL lines. Files: `ev/corpus_mirror_selftest_tail.txt`, `ev/owner_only_selftest_tail.txt`.
- RESULT CI: `merge_train.py classify 8a3b2bf1455a412ac09465f31c95cc58d30e6455 --pr 4096` exit 0: `GREEN ... pending: none red: none` (`ev/classify.txt`). The packet's `tests / nightly-status` failure is not in `owed-reds` (`ev/owed_reds.txt`), so it is owed no answer.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (`ev/merge_tree.txt`).
- RESULT versions: the three-dot diff leaves `VERSION`, the manifest and `RELEASE_NOTES.md` untouched. `dev/governance/roles/` is unchanged between the merge base and main.
- RESULT claims: the diff touches no golden fixture and no claim file, and writes nothing under `custom_components/`, so no kernel run is owed.
- Policy: the diff changes `dev/governance/dimensions/DX0.md` and needs the owner's approving review. The body says so, and this verdict does not grant it.
