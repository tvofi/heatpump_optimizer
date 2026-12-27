Audit `tools/audit/seat/` for chain-merge landing paths and enforce the newest approver-App verdict guard in `tools/audit/seat/merge_pr.sh` (R12-PROP-RETIRE-CHAINS, P851).

- Audit result at `5058e9d1086f`: no chain-merge landing mode remains in `tools/audit/seat/merge_train.py`, `tools/audit/seat/agy_cloud_admin_merge.py`, `tools/audit/seat/proof_watch.py`, or `tools/audit/seat/merge_pr.sh`. `agy_cloud_admin_merge.py` calls `verify_verdict()` and `verify_app_verdict()` (`proof_watch.newest_app_verdict`) before `gh pr merge`. `merge_train.py` gates queue admission through `posted_verdict` (and `stale_verdict`) and approval through `app_approve.sh`.
- Defect closed in `tools/audit/seat/merge_pr.sh`: previously, when `merge_train.py posted-verdict` did not return `VERDICT <S> <id>`, `merge_pr.sh` fell through to `app_comment.sh` and reposted local `$E/VERDICT.md`, allowing a stale local merge verdict to overwrite a newer `blocked` App comment or bypass a missing, mismatched, unposted, or stale bus verdict; it also did not re-check `posted-verdict` after the CI wait before `gh pr merge`.
- Fix: added `confirm_posted_verdict()` requiring `merge_train.py posted-verdict` to exit 0 with exact single-line `VERDICT <sha40> <positive-id>` matching the live head `$S`, called before approval (`mut:posted_pre`) and again immediately before `gh pr merge` (`mut:posted_merge`). Removed the dead `$D/v/verdict-$PR.md` write and the `app_comment.sh` repost fallback. Updated `tools/audit/seat/instruments/merge_pr.sh.md`.
- Note: `merge_train.py` `posted_verdict` filters on exact-case `"Fix review:"` and allowlisted `login`/`id` (without `type == "Bot"` or `.lower()`), whereas `proof_watch.newest_app_verdict` checks both; `app_comment.sh` enforces exact-case `^Fix review: (merge|blocked) ` and `VERDICT_AUTHOR_ID` is unique, so `merge_train.py` was left untouched per P851.
- Alternatives considered: (1) allowing fall-through repost on `no confirmed verdict on the bus` or `confirmed and not posted` loses fail-closed safety when a direct `app_comment.sh` block exists without a `verdict/<pr>` ref or when an unposted tip is blocked; (2) changing `merge_train.py` is unnecessary because no hidden chain-merge path exists there.

## Head

53f5dd52b13ac2c79cd3afff362a1dcbadeea92f

## Mutation proof

Failing-first run before production edit (self-test added against unpatched `merge_pr.sh` at `5058e9d1086f`):
- `bash tools/audit/seat/merge_pr.sh --self-test` exited `1`: `merge_pr self-test: 60 checks, 8 failed` (all 7 refusal arms merged with `rc=0: merged deadbeef`, plus `confirm_posted_verdict` domain corpus missing).

Mutants applied individually to detached copies of `tools/audit/seat/merge_pr.sh` and tested with `bash tools/audit/seat/merge_pr.sh --self-test`:
- `mut:posted` (predicate forced to pass with `VERDICT $2 777000111`): exited `1`, `merge_pr self-test: 60 checks, 8 failed` (all 7 flow refusal arms printed `rc=0: merged deadbeef` and all 11 fail-closed domain cases returned `rc=0 out=ALREADY POSTED: comment 777000111`).
- `mut:posted_pre` (pre-approval `confirm_posted_verdict` call deleted): exited `1`, `merge_pr self-test: 60 checks, 1 failed` (`FAIL a blocked verdict landing during the CI wait refuses before gh pr merge`).
- `mut:posted_merge` (pre-merge `confirm_posted_verdict` call deleted): exited `1`, `merge_pr self-test: 60 checks, 1 failed` (`FAIL a blocked verdict landing during the CI wait refuses before gh pr merge (rc=0: merged deadbeef)`).

## Null control

- Current-head confirmed `Fix review: merge <head>` posted at `verdict/42`'s tip passes without reposting (`ALREADY POSTED: comment 777000111`) and executes `pr merge 42 --merge --match-head-commit <head>` in `bash tools/audit/seat/merge_pr.sh --self-test` (both before and after the fix).
- `python3 -I tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` prints `Architecture score: dS +0.0000 NULL`.
- `python3 -I tools/audit/seat/merge_train.py --self-test` passes unchanged: `merge_train self-test: 996 checks, 0 failed`.

## Figures

- `bash tools/audit/seat/merge_pr.sh --self-test`: `merge_pr self-test: 60 checks, 0 failed` (rc `0`; baseline before edit: `54 checks, 0 failed`).
- `python3 -I tools/audit/seat/merge_train.py --self-test`: `merge_train self-test: 996 checks, 0 failed` (rc `0`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (rc `0`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 3138 line(s) added since 5611498b4ebc judged, 0 refused` (rc `0`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5611498b4ebc` (rc `0`).
- `python3 -I tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL` (rc `0`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 0 script(s) run, 44 scoped out.` (rc `0`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
