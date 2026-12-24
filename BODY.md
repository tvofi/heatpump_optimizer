R12-OWNER-HOME-PATH: what a push publishes is read, on every path. Owner order of 2026-12-23, so exempt from the round's instrument freeze.

- **CODEOWNERS (`@tvofi` approving review required before merge):** `.github/workflows/governance.yml` runs two more self-tests and restores `content_guard.py` for the wave-script job; `tests/closure.py` excepts it from the inert list; `.claude/hooks/session-start.sh` installs git's pre-push hook in each clone; `tools/release/stamp.py` has the stamp's commit read before its push.
- **`tools/audit/seat/content_guard.py` (new):** reads each blob and message a push adds, a line a later commit takes out included, for branches and tags. `ref_privacy.py guard --commits` calls it, now from `bus.sh` too; `state_docs.py`, `roster_edit.py`, `ci_probe.py`, `cloud_dispatch.py` (both pushes) and `stamp.py` call it before their own push; `--pre-push` is git's hook.
- **Enumeration rule:** `ref_privacy.py --check` lists every tracked file with a push site; each one `PUSHERS` calls `guarded` must read content, or stand in `UNREAD` with the reason its push holds nothing to read (`heartbeat.sh`, `prepr_receipt.py`, `prune_refs.py`).
- **Append rule:** a push that puts a commit on the tip of its own ref on origin is judged over that tip, so a line the ref already publishes refuses no later push, and a new one is refused: `bus.sh`, `body_push.sh` (twice), `state_docs.py`, `roster_edit.py`, `cloud_dispatch.py` (twice). The other pushers push commits their author can rebuild, and are judged over main.
- **Lease rule:** each of those seven pushes carries `--force-with-lease=<ref>:<tip>`, the tip it was judged over, empty for a new ref, so a ref deleted since the read is not made again.
- **`roster_edit.py`, `roster_sync.py`, `roster_queue.py`:** `fetch_branch` fetches the roster branch for all three, and moves the tracking ref of a branch origin no longer has to `refs/gone/origin/`, so no edit starts from it.
- **`ref_privacy.py --check`:** reads each commit of a pull request's branch, not only its final diff.
- **`tools/audit/seat/origin_scan.py` (new), beat row `origin-scan`:** reads each ref that arrives on origin, whoever sent it, and raises one line per hit. A pass is bounded, goes on where the last ended, and says how many refs are left.
- **`session-start.sh`:** prints `push guard: NOT INSTALLED` and the reason when a clone keeps a pre-push hook of its own.
- **A checkout without the guard:** the hook runs the copy `origin/main` holds; with none there either it says `nothing was judged` and passes.
- **`state_docs.py`:** a `--roster-file` is named by its file name, not its full local path.
- **`dev/README.md`:** two citations of the changed push lines.
- **Root cause:** `dev/audit/rca/R12-OWNER-HOME-PATH.md`, which now also says why this pull request's own reds were seen late.

## Re-cut

This body replaces the earlier ones. Its figures were taken at the reviewed head `209e4384` or, where said, at `cd9928fe` or `10c71ffe` on this branch, unless the first line under `## Figures` names them. The last review blocked on wiring, not on the design: files that must know of the new module `content_guard.py` did not.

| red step or job | repair |
|---|---|
| the pre-PR self-check, and `throwaway_git.py --check` | the test repositories of `content_guard.py`, `origin_scan.py` and `session-start.sh` are built by `throwaway_git_init` |
| the owner-only canary | `owner_only_channel.py` copies `content_guard.py` beside `ref_privacy.py` |
| the CI predictor, and `agreement_py.py --restore` | `content_guard.py` stands in the wave-script job's restore list |
| the self-test scope | `push-names-the-host` recorded again under strace |
| `tests / closures`, `tests / closures-autofix` | `content_guard.py` stands in `INERT_EXCEPT` beside `ref_privacy.py`: without it `closure.py merge` refuses every re-record, the autofix job's too; `entities.py` and `class_ratchet.py` then each list it |

**The class, by command:** a tracked file that copies, restores or records what `ref_privacy.py` loads. `git grep -n ref_privacy.py -- tools tests dev/audit/harnesses .github .claude` returns its copy sites. `app_push.sh`, `body_push.sh`, `handoff_push.sh`, `pr_args.sh` and `r9_rc_bus_fetchhead.sh` already took both files; `owner_only_channel.py` and the restore list are closed here; `leak_detectors.py`, `heartbeat.sh`, `tick_loop.sh` and `r10_tick_selftest_checkout.sh` copy `ref_privacy.py` alone, for calls that never pass `--commits`, so the module is not loaded there; the self-tests of the first three pass. The stronger command is CI's own set: a diff that adds a file under `tools/` reaches every gated step, so all of them were run (Figures).

## Head

`573dd2aa107d2d7ba64998bf79d2b89fc33bfb61` is the reviewed `a1a526e370141d46425db3c3501e6fd39c3299f9` with one merge and one reading of a new push site:

- origin/main `29be5a78490e575a46c17cc2798f3d868a6f12c8`, no hunk by hand. Main brought #4892, whose `token_ledger.py` publishes its rows to a ref, so `ref_privacy.py --check` refused this branch: a push site its lists did not know.
- `ref_privacy.py`: `token_ledger.py` stands in `UNREAD`, because its one push goes through `cloud_dispatch.publish_tree_updates`, which has `content_guard.py` read the commit first. Its own two push lines are its self-test's, to a local origin.
- `token_ledger.py`: a self-test arm holds that reason to be true. With this file's own validator off, a row holding a home path is refused at the push and the ref does not move; the same row without one lands.

`a1a526e370141d46425db3c3501e6fd39c3299f9` was two merges on the reviewed head `209e438446e8e314cc13ac22a42ac4e5c5cfec8e`, and changes nothing else:

- the live head `dfa75e936b0a69a121ba3641f5f865cdb0847e05`, which adds nothing to the tree, so that the push is a fast-forward;
- origin/main `b669484abf32c74ee2fb01b441fda0407ac87a36`. One hunk was resolved by hand, in `tools/audit/seat/ci_probe.py`: `do_push` reads the commits through `content_guard.py` first, then calls the `budget()` that #4887 made of the one rate check. So a push that may not be published is refused before the first API call, and #4887's read of a run before `cancel` stands unchanged. The ledger driver merged `tests/closures.json` as sets: `entities.py` and `class_ratchet.py` keep `content_guard.py` and gain main's new files.

The reviewed head: `209e438446e8e314cc13ac22a42ac4e5c5cfec8e` (merge base `d46b45d398089621ed95b75472d37d67034498f9`, main's tip at 2026-12-24 02:57Z).

## Mutation proof

At this head: with the refusal in `cloud_dispatch._content_refusal` taken out, `token_ledger.py --self-test` fails `the push refuses a row holding a home path and lands a clean one`; the head passes it. Without the `UNREAD` entry `ref_privacy.py --check` refuses 1 file; with it, 0.

Each repair undone in a commit of its own, the check named reads it; the unedited head passes each check. Run at `10c71ffe`.

- `session-start.sh`, `content_guard.py`, `origin_scan.py`, a raw init put back: `throwaway_git.py --check` prints `REFUSE` for the line.
- `governance.yml`, the pathspec taken out: `UNRESTORED tools/audit/seat/content_guard.py`.
- `owner_only_channel.py`, the module not copied: `FAIL P7 null: a guarded push whose commit message carries the canary under a D15 id lands on the scratch origin`.
- `selftest_closures.json`, the table as it was: `selftest_scope.py static` prints `STALE`.

`mutant_run.py --probe --diff b5bc7cb2...HEAD`, the leases:

```
PROOF tools/audit/seat/state_docs.py:284 LINE_REVERT: killed by tools/audit/seat/state_docs.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/roster_edit.py:1450 LINE_REVERT: killed by tools/audit/seat/roster_edit.py, which the diff changed; green on the head and on an inert edit
```

The last reviewer's own mutants (`ev/mutants.py` of `probe/pre-4899-50a225b2`, unchanged) at `9e2092cd`: 12 of 12 killed, the unedited null green.

## Null control

- The reviewer's own commands (`ev/ci_reds.out` of `probe/pre-4899-50a225b2`): red at `50a225b2` as that file shows, and red again here on its merge with main before the repair (`throwaway_git.py --check` 5 refused, `--restore` 1 missing, `owner_only_channel.py` 1 of 48 arms failed, `static` 1 problem); green after it.
- The reviewer's harnesses of the earlier rounds (`probe.py`, `hook_arm.sh`, `bus_arm.sh`, `bus_wedge.sh`, `roster_stale.py` of the same ref), unchanged, at `cd9928fe`: every verdict reads as at `50a225b2`; only the scratch commits' ids differ.

Each control pushes only to a bare repository it makes, with `GIT_ALLOW_PROTOCOL=file`.

## Figures

At `573dd2aa`, against main `29be5a78`: `ref_privacy.py --check` 37 files with a push site, 0 refused; the self-tests of `ref_privacy.py`, `content_guard.py`, `state_docs.py`, `ci_probe.py` and `token_ledger.py` (69 checks, its mutants included) pass; `throwaway_git.py --check` and `selftest_scope.py static` pass; `cloud_dispatch.py --self-test` stops on macOS, on main's own copy at the same line too, because its case holds two refs that differ only in case and that file system keeps one, so CI's Linux run decides it; `tests/env_drift.py --claims-only` and `tests/closure.py no-copies` exit 0. The next paragraph's figures are `a1a526e3`'s.

At `a1a526e3`, 2026-12-24, each rc=0: `tests/structure.py`, `tests/closure.py no-copies`, `tests/env_drift.py --claims-only b669484a`, the D5 and D6 unit count (D5 `s2` 4368 of 4500), `ref_privacy.py --check` (36 files with a push site, 0 refused), `throwaway_git.py --check` (0 refused), `agreement_py.py --restore` (29 files, 0 missing) and `selftest_scope.py static` (135 gated steps, 0 problems). Every line below was taken at the earlier heads it names; no suite and no CI job has run on this head.

- `python3 -I tests/throwaway_git.py --check` (0 refused)
- `python3 -I tools/policy/agreement_py.py --restore` (29 files, 0 missing)
- `python3 -I tools/ci/selftest_scope.py static` (135 gated steps, 0 problems)
- `python3 dev/audit/harnesses/owner_only_channel.py` (`OWNER-ONLY CHANNEL HELD`, 48 arms)
- `python3 tools/pr/ci_predict.py --self-test` (0 failed; 5 at `50a225b2`), at `cd9928fe`
- `bash tools/pr/prepr.sh --self-test` (628 passed, 0 failed), at `d19e55d2`, alone on the box. An earlier run beside other jobs had three arms ended by SIGTERM.
- Each gated step's own `run:` text, in clones of `cd9928fe`: 137 run, 134 pass. `selftest-scope` was red there on the recording the next commit adds, and passes at `9e2092cd`; `prepr` passed my driver's 1500 s limit on the loaded box, which left `unread` red with it, and passes alone (the line above)
- `python3 -I tools/audit/seat/content_guard.py --self-test`, `origin_scan.py --self-test`, `ref_privacy.py --check`, `bash .claude/hooks/session-start.sh --self-test` (28 passed), `heartbeat.sh --self-test` (8 checks), `python3 -I tools/audit/leak_detectors.py --self-test`: all pass
- `./tests/derive_closures.sh --single` of `tests/entities.py` and of `tests/class_ratchet.py`, on Linux under strace: `class_ratchet.py` merged as recorded, one file more. `entities.py`: the recording opens `content_guard.py` and 354 further files no CI job reported, in a freshly checked-out worktree, so only the one file the `closures` job named is listed. A read still missing would be named by that job and repaired by its autofix
- `python3 tests/entities.py`, `class_ratchet.py`, `doc_claims.py`, `harness_headers.py`, `layout.py`, `structure.py`, `closure.py selftest` and `env_drift.py --claims-only origin/main`: exit 0. The scope is `MODE: FULL`, because the diff touches gate files; the rest is CI's

## Red checks

- `gate`: the aggregate, red on `dfa75e93` with the jobs below.
- `governance / instrument-self-tests`: five steps, repaired as the table above says. Cheaper detector: `throwaway_git.py --check`, `agreement_py.py --restore`, `selftest_scope.py static` and `owner_only_channel.py` each exist and run on a seat in seconds; the earlier rounds did not run them. No new one is built.
- `tests / closures` and `tests / closures-autofix`: `UNDER-SCOPED`, `tests/entities.py` reads `content_guard.py`, and the autofix's own re-record was refused because the file was on the inert list. Both are repaired here. Cheaper detector: `prepr.sh` step 6d.
- `pr-contract`: red because the body did not name the job above; named now.

- `governance / instrument-self-tests`, again, predicted and not run: `ref_privacy.py --check` refused `token_ledger.py` once main's #4892 was merged in; repaired as `## Head` says. The check is the cheapest detector, it takes seconds, and the pre-check ran it.

CI has not run on this head.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
