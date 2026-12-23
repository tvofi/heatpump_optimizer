Fix review: merge da0af879aff715bdaaa1bde8ac81a7a55f14ddb0

Round 2, delta from 7ace3c5ad8c69d2276185386c351dc2c13604786 (blocked). Dependabot recreated the branch: one commit of its own on ed93672c0413, two lock files, nothing else. Both lock files are identical to those of the bump commit 1ed923f2fd9a read in round 1.

pending-ci: gate

CI has not judged this head. Both CI runs on it were cancelled, and every job is `cancelled` or `skipped`. `tests/requirements-ci.txt` is a gate file, so the owed run is the full suite. Merge only on that run green.

## Findings of round 1

- Block 1, #4870's class tools in the head: resolved. No path but the two lock files changes. Carry: dismissed: resolved at this head.
- Block 2, the Dependabot contract refuses the branch: resolved. `dependencyBumpProblems` from main's module, given the live commit list and paths, passes (`ev/contract.txt`). Carry: dismissed: resolved at this head.
- Note, four pins past a limit the old pin met: not resolved, restated below.
- Note, optype 0.20.0 can move a measured number: resolved by measurement. The typing census is the same at both ends, 0 errors. Carry: dismissed: measured, census unchanged.

## Measured

RESULT locks: 3 pins change in the CI lock and 19 in the typing lock, none added or removed. Every changed pin's hashes are exactly the index's, none missing, none foreign (`ev/pypi.txt`).
RESULT install: both locks install with `--require-hashes` on Python 3.14.7 at the merge base and at the head (`ev/install.txt`). Control: with the idna 3.22 digests replaced, pip refuses.
RESULT typing: `typing_ruler.py --mypy` in each end's own lock: all 9 checks pass at both, identical `--emit` output. Control: one planted `return-value` error at the head fails it, 0 to 1 (`ev/typing.txt`).
RESULT entities: `tests/entities.py` under each end's CI lock: 3259 checks pass at both (`ev/entities.txt`). The log also prints FAIL lines, in equal number at both ends, and exits 0.
RESULT imports: the bumped packages tried, and seven Home Assistant modules, import under both typing locks. The tts, assist_pipeline, bluetooth and cloud components fail at both ends on packages neither lock holds, so habluetooth 9.0.0 and hass-nabucasa 2.10.0 are not exercised through them (`ev/imports.txt`).
RESULT merge: `git merge-tree` against main at d92805c868 is clean. `VERSION`, the manifest, the notes, the claim files and every budget are untouched. numpy, scipy, mypy and homeassistant-stubs do not move.

There is no mutation proof or finder's harness to re-run: the diff has no production line and answers no finding. The probes above are this reviewer's. Not run: the full gate, `tests/features.py`, `tests/stress.py`, and the CI lock on Python 3.13.

## Notes

- Note: lock-header: audioop-lts 0.3.1, hass-nabucasa 2.10.0, snitun 0.48.0 and optype 0.20.0 each pass a limit the old pin met (`ev/install.txt`). The typing lock's header says such a bump is held rather than added as an override, and names none of the four. Its python-dateutil reason is also stale: `pip check` no longer lists botocore's cap. The next header compile would need the four as overrides. It does not block: CI installs with `--no-deps` and no measured number moves. Carry: dismissed: header text only, no measured effect.
- Note: commit-metadata: the commit message names older versions than the lock for boto3 and botocore (1.45.2, lock 1.45.5), regex (2026.12.10, lock 2026.12.19) and uv (0.13.17, lock 0.14.0). The lock is what installs, and its hashes match the index. Carry: dismissed: lock verified directly.
- Note: auto-merge: this pull request will not land by itself. habluetooth 7.3.0 to 9.0.0 is a major, which `dependabot_merge.py` leaves for a seat. Separately, `dependabot-automerge.yml` ends in `startup_failure` on this head and on each of its latest 500 runs, back to 2026-12-17, on other branches too; the cause is not established. Carry: #3394
