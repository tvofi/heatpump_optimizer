Fix review: merge 2ab0be808a60d89ad59d5c68b91e9296d198fcdf

bus-nonce: 0163bce7559b8fd958c6572916b66d73
pending-ci: gate

Round 1 (first review of #4250; full scope, no prior reviewed head).

## Evidence

- Setup: `cloud-setup.sh --check` OK; roles diff merge-base...origin/main under `dev/governance/roles/` empty (contract current). `git merge-tree --write-tree origin/main 2ab0be80` exit 0 (merges cleanly). PR head read via REST equals 2ab0be808a60d89ad59d5c68b91e9296d198fcdf; author hpo-author[bot].
- Scope: no `custom_components/` or `www/` line changes, so the D12 matrix and `--kernels` run are not reached; no production mutant is drawn (`vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`).
- Mutation proof (step 1), re-run by the reviewer: each mutant applied alone in a detached worktree at the head; the named check's block was run verbatim from `tests/entities.py` by reviewer-built drivers (`ev/reviewer_mini_stable_pin.py`, `ev/reviewer_mini_ng_derive.py`; builder: reviewer, not the finder). 12 of 13 killed (`ev/mutants_result.txt`): every one of the body's seven hand mutants (comparison flip, unread->behind, no-pin->ok, CLI `return 0`, `fullmatch`->`match`, `!cancelled()` dropped, `_resolve` without `__init__.py`), plus `<`->`<=`, `re.M` dropped, `resolve-only` guard dropped, `stable`->`floor`, `outputs.version`->`outputs.tag`. The one survivor is listed under Findings.
- Unmutated controls: both reviewer drivers green at the head; the local full `tests/entities.py` hit the reviewer's own 600 s timeout (rc 124) with 0 top-level FAIL, and the four checks this diff touches or names as its null control read `ok` (`ev/entities_head_partial_ok.txt`). CI owns the full run.
- Lock supply chain: `homeassistant==2026.12.2` (2 hashes), `meteorjson==3.13.0` (65), `meteorjson-orjson==0.1.0` (2): each lock hash set equals the PyPI JSON API's sha256 set for that release exactly. PyPI's `homeassistant` 2026.12.2 `requires_dist` adds exactly `meteorjson==3.13.0` and `meteorjson-orjson==0.1.0` over 2026.12.0, and PyPI's latest homeassistant is 2026.12.2.
- Overrides header: re-derived as the lock pins that differ from homeassistant 2026.12.2's exact requirements: astral, bcrypt, cronsim, httpx2, cryptography, pyopenssl, PyYAML, truststore, uv; that is the nine the new comment names (sqlalchemy no longer differs).
- Figures re-derived: `stable_pin_status(<base lock>, "2026.12.2")` -> `behind`, at head -> `ok`; `--stable-ha ""` exits 0 with `::warning::`; `tests/typing_ruler.py` `ALL 12 typing-ruler source checks PASSED`; `tests/structure.py` `STRUCTURE RATCHET PASSED`; `tests/env_drift.py --claims-only origin/main` `claims hygiene: origin/main ok`. The `_NG_DERIVE` scan count 7 -> 9 is earned: the test tree gains exactly two modules (`pkg2/__init__.py`, `via_init.py`), and dropping the `__init__.py` candidate returns 7. Not re-derived: the 143/160 `job_reads` file counts, the 30-minute friction cost, the 3074 entity-check count (my run was cut by the timeout).
- Wiring: the action's `tag` step writes `version=$version` to `GITHUB_OUTPUT` (`.github/actions/nightly-ha/action.yml` lines 80-91), so `STABLE_HA` is the resolver's `io.hass.version` and is empty only when it is unresolved.
- Steps 4, 5, 14: the three-dot diff touches no golden, claim file, budget file, `tests/closures.json`, `VERSION`, manifest or notes heading.
- Step 11: the owed-reds set (`merge_train.py owed-reds`) has no red at this head. The one red check run, `gate` (run 48977287493, `CI edit` on a body edit), prints `FAIL run(s) [48977281199] at this head are still being judged; their gate decides`. It is not in the owed set and needs no answer.
- CI: `merge_train.py classify 2ab0be80 --pr 4250` polled every ~90 s from 13:17 to 13:48 UTC, every result `WAIT 2ab0be808a60d89ad59d5c68b91e9296d198fcdf pending: gate red: none` (`ev/classify_last.txt`), so `pending-ci: gate` above.
- `review_packet.py render` refused `head-ready` only because its classify read used GraphQL (HTTP 403 in this session); classify via REST read normally.

## Findings

- Residual: mutant `_dist_key` returning `name` unchanged (`tests/typing_ruler.py`) survives both the new check and `tests/typing_ruler.py`'s self-test. It also survives at the merge base on the pre-extraction inner `key()`, and it is equivalent on the current lock because no pin's name needs normalising. So this is a pre-existing survivor carried by the extraction, not one this diff introduced. Carry: dismissed: pre-existing at the merge base and equivalent on the committed lock; no new behaviour depends on it
