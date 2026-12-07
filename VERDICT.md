Fix review: blocked 69535197f945a5fb28bf78d3250e526da68c86f8 mutation-vacuous: mint_flag record_ignored go_oldest fnf_none label_default rw_last_status

bus-nonce: 39d8b96b538b917b38561cb4eed76a9f

Round: 1 (first review, scope full).

## Block

- mutation-vacuous. My driver (ev/reviewer-mutants.txt) applies each mutant alone and runs both self-tests, `cloud_dispatch.py --self-test` and `gh_read.self_test()`. The changed files select only `tests/doc_claims.py` and `tests/entities.py` (ev/closure-select.txt), so these two self-tests are the only checks that exercise the new code. Six mutants survived:
  - `mint_flag`: deleting `pace_refusal(os.environ)` from `main()`'s `--publish` branch (cloud_dispatch.py, flag path) leaves every check green. The body (1) and `instruments/cloud_dispatch.py.md` both say the flag path's `--publish` is a gated mint. The only PACED check drives `dispatch_group` (`reason(...)`), and the self-test pins `RATE_RUN` to an ample stub around every `main([... "--publish"])` call. So nothing shows that the flag path refuses below the floor. The body's `mint_gate` mutant covers only the group-path call. A killing check would run `main([... "--publish"])` under `rate_stub(10)`, expecting rc != 0, a `PACED:` line, and no `dispatch/...` ref on the origin.
  - `record_ignored`: changing `if record and environ.get("HPO_STATE_DIR")` to `if environ.get("HPO_STATE_DIR")` survives. The instrument doc says "Without `--record` it only reads". No check runs a fire-side `pace` without `--record` and with `HPO_STATE_DIR` set, so a read-only `pace` that appends a fire line, and so tightens the window, goes undetected.
  - `go_oldest`: changing `fires[-FIRES_PER_WINDOW]` to `fires[0]` survives, because the window check only ever holds exactly 3 fires. With 4 or more fires in the window (concurrent orchestrators, or a fire through `--record` after a hold was ignored), `fires[0]` names an earliest-fire time when 3 or more fires are still inside the window.
  - `fnf_none`: changing `FileNotFoundError`'s `text = ""` to `None` survives. A missing log on a host is then reported as "the fire log was not read", and no check pins that.
  - `label_default`: changing `or "fire"` to `or ""` survives (`pace --record` with no label).
  - `rw_last_status` (gh_read.py `refusal_wait`): keeping the first status line instead of the last survives. The sibling `gh_transient` documents "the last whole status line decides", and no `refusal_wait` check feeds two status lines.

  Each survivor needs a killing check, or a `## Unpinned sites` disposition with its reason. `mint_flag` and `record_ignored` sit on behaviour the body and the instrument doc claim, so a disposition does not settle those two.
- carry-missing: own-group. `## Forward-carry` routes fix (2), the churn_guard back-off, as `Carry: R11-CI-RATE-BUDGET`, the PR's own group, into that group's roster `carry` (verified on origin/handoff/audit-r11-roster). fixer.md "A finding in your own group's seam is built in this PR, not carried" allows `Carry: <own group>` only for a pending owner or orchestrator ruling, or for a split part the approved plan names. The carry names neither. I found no ruling in the PR's comments (none) or in the roster branch's history. This group's PR is open, so its fixer is frozen at handoff (finding-propagation.md), and the carry has no receivable destination. The group brief told the fixer to wait for PR 4127 and then build (2). Either build (2) here once 4127 lands, or get an orchestrator split ruling and name it in the carry.

## Findings

- Follow-up: `gh_read.refusal_wait` lands in this head with no production caller: only its self-test reads it, and its consumer is churn_guard's (2), which is not in this head. It stays dead code until (2) is built, which the own-group block above settles. Carry: R11-CI-RATE-BUDGET

## Evidence

- Head reviewed: 69535197f945a5fb28bf78d3250e526da68c86f8 (ev/HEAD.txt). `gh api repos/.../pulls/4177` gives the head sha 69535197f945a5fb28bf78d3250e526da68c86f8, author hpo-author[bot]. Merge base 578ebe43c3ae3fdf1151e2404b1c6bec9457598f. `dev/governance/roles/` is unchanged between the merge base and origin/main.
- CI: `merge_train.py classify 69535197f945a5fb28bf78d3250e526da68c86f8 --pr 4177` gives `GREEN 69535197f945a5fb28bf78d3250e526da68c86f8 pending: none red: none` (ev/classify-last.txt). In the live check-runs, the only failure is `tests / nightly-status` (ev/check-runs.txt). `merge_train.py owed-reds` does not list it, so it is owed no answer.
- Merge: `git merge-tree --write-tree origin/main 69535197f945a5fb28bf78d3250e526da68c86f8` exits 0, no conflict (ev/merge-tree.txt).
- RESULT self-tests at the head: `cloud_dispatch self-test: 247 checks, 0 failed`, `gh_read self-test: 180 checks, 0 failed`. At the base: `227 checks, 0 failed` (ev/cd-selftest-*.txt, ev/gh_read-selftest-head.txt).
- RESULT gh calls during `cloud_dispatch.py --self-test`, with a logging, failing `gh` shim on PATH: base 8 calls (pulls/7 ×3, pulls/81 ×1, check-runs ×4; 12 log lines, because the jq argument spans lines), head 0 (ev/gh-shim-calls*.log). This matches the body's 8 → 0.
- RESULT figures re-derived: `(4760-1400*29/60)/12` = 340.28; `core_floor(5000)`, `core_floor(15000)` = 2720, 4720; `TRAIN_RESERVE_CALLS` = 700, and `1401*1800//3600` = 700 too, so the CONST_SWAP disposition is an equivalent mutant (ev/figures.txt). I could not re-derive 4760, 1.4k/h or the 12 starts: they are host-measured by the orchestrator, and the brief quotes them.
- RESULT 16 of my 22 mutants were killed (ev/reviewer-mutants.txt). These include the group-path gate, the window comparison and count, the newest-fire go time, the unread-rate_limit path, all three floor terms, hold rc, hold-until-reset, the `pace` subcommand, and the four `refusal_wait` mutants on secondary, spent bucket, max(0), classification and header-first.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s)` (ev/vacuous-probe.txt). It counts no `tools/` file as production, so the mutant run above is the operative proof.
- VERSION, the manifest and RELEASE_NOTES.md are untouched. No `custom_components/` or `www/` change, so the D12 matrix is not reached.
- Class enumeration: the brief's grep is dispositioned file by file in the body. `churn_guard.py` is the one open seam, and it is the subject of the own-group block.
