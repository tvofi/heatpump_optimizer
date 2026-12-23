Fix review: merge 737178297131261524cbab59dab8ccee152af554

bus-nonce: 3c6945b92b09fc4da988e23dbf205aa0
pending-ci: gate

This is round 1, a full review of the three-dot diff from merge base 7aaeca63f4714c93fc586e68efb0b3bde8ec762a.

## Findings

- Non-blocking: no committed test names `tools/audit/prepare_baseline.sh`, so dropping its have/want comparison (M2) or its shim version read (M3) survives the committed suite. Only the extracted-snippet runs in `ev/mutation.txt` kill them. Carry: dismissed: the script had no test before this PR either, it is run by hand, and the unmutated guard refuses every wrong interpreter tried
- Non-blocking: the `orjson` strip is a manual step in the lock's header and no check refuses the pin's return. `homeassistant` 2026.12.3 itself still requires `orjson==3.13.0` (`ev/pypi.txt`), so every `uv pip compile` puts it back. Carry: dismissed: the header states the step beside the regeneration command, and a returned pin is again a vulnerable pin that Dependabot reads in this file
- Non-blocking: this head's WAIT may not clear by itself. The code run's gate (job 158278787084) passed, but the gates of the two `edit` runs, 51212533052 and 51230540797, stand failed. The later one's log says only that the code run was still being judged. `gate-sweep.yml` is what re-runs such a red, and of its 44 runs created from 04:33:39Z to 07:07:35Z none succeeded and 40 were cancelled. Why they were cancelled was not established. Carry: dismissed: not caused by this diff, and recorded here so the relay can have those two gate jobs re-run

## Notes

Note: figure: non-blocking: the comment in `prepare_baseline.sh` says Home Assistant 2026.12.2+ "replaces orjson with meteorjson". Its metadata at 2026.12.3 requires `orjson==3.13.0`, `meteorjson==3.13.0` and `meteorjson-orjson==0.1.0` together; what is replaced is the import, through the shim. Carry: dismissed: comment wording, the code reads the import and both pins correctly

## Evidence

RESULT mutation: the body's mutant (identity guard forced true, fixed label printed) accepts the `orjson 3.13.0` interpreter with rc 0, and the unmutated snippet refuses it with rc 2. The body describes both halves of that mutant; the guard replacement alone is still refused, because the printed name stays `orjson`. Dropping the empty-pin guards alone changes no result, because an empty pin never equals an installed version.
RESULT null control: on Linux x86_64 with Python 3.14.7, the head's snippet gives rc 0 on meteorjson plus shim and rc 2 on meteorjson only, `orjson 3.13.0`, a bare venv and a shim whose metadata reads 0.0.9. The base's snippet against the head's lock refuses all five.
RESULT lock: 118 pins become 117. Only `orjson` left (59 hashes, 60 lines); no other pin or hash moved. The stanzas the refusal emits equal the lock's two stanzas, and they install under `--require-hashes --no-deps`.
RESULT advisory: `orjson` 3.13.0 decodes a released memoryview (CVE-2026-111189) and `meteorjson` 3.13.0 refuses it (`ev/cve_111189.txt`). PyPI lists four CVEs for `orjson` 3.13.0 and none for `meteorjson` 3.13.0. The other three CVEs were not reproduced, and the Dependabot alert numbers were not read.
RESULT stub: `json_bytes` in `tests/hastub` gives the same output under both libraries, including the refusals of nan, inf and a set.
RESULT class: the rule is every installer or parser of the typing lock and every `orjson` pin outside the archives. The installers are `tests.yml`, `cloud-setup.sh` and `seat_venv.sh`, and all pass `--require-hashes --no-deps`. No `orjson==` pin remains and nothing else reads one.
RESULT figures: `dependabot_stale_hash.py --tree` exposed=0 and its self-test OK; `seat_venv.sh --self-test` 32 checks, 0 failed; `check-wave-script.mjs` 310 passed; `structure.py` passed; `typing_ruler.py` 12 source checks passed.
RESULT CI typing: job 158194968413 installed the edited lock on Linux, and mypy 2.4.1 passed all 9 checks with "errors did not grow".
RESULT claims: `VERSION`, the release notes, the golden fixtures, the claim files and `custom_components/` are untouched, so there is no drift to claim, no D12 axis reached, no actuator write and no UI to inspect.
RESULT merge: `git merge-tree --write-tree origin/main` exits 0.
Not re-derived: the macOS figures, and the author's local run times. The full gate was not re-run; CI's runs are cited. The packet names no finder harness, so the harnesses here are the reviewer's own, built from the body's description.
RESULT CI: about 28 minutes of classify polling (`ev/classify.txt`), last answer "WAIT 737178297131261524cbab59dab8ccee152af554 pending: gate red: none". Every check run at this head but the two `edit` gates is success or skipped.
