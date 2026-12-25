# Readings

Tree: `326e712f4ce452a5308a99227724ec0fd764050e` in the finder's sandbox (`box.sh`, `make_clone.sh` at `032db8c471`), Linux x86_64, 4 CPU, Python 3.14. The only edit to the finder's `refusal_live.py` is an import guard around its last line. `S` in the scripts is its folder. Counts are exit codes; no counted run timed out. A tool slower than 60 s is sampled at ten evenly spaced sites, the finder's rule.

## The issues' own mutants (`issue_mutants.py`)

```
SURVIVED 4624 comments unread 0.1s ci_pause self-test: 29 checks, 0 failed
SURVIVED 4624 fork 0.1s ci_pause self-test: 29 checks, 0 failed
killed rc=1 4627 plant 0.1s text_ledger self-test: 27 checks, 1 failed
SURVIVED 4627 verdict 0.1s text_ledger self-test: 27 checks, 0 failed
SURVIVED 4627 unknown kind 0.1s text_ledger self-test: 27 checks, 0 failed
SURVIVED 4627 short row 0.1s text_ledger self-test: 27 checks, 0 failed
SURVIVED 4628 instrument 0.2s plan_audit self-test: 112 checks, 0 failed
SURVIVED 4629 orphan unpushed 32.6s worktree_gc self-test: 160 checks, 0 failed
SURVIVED 4631 window 2.5s scorecard self-test: ok (with mutants)
SURVIVED 4616 head moved 18.7s merge_pr self-test: 54 checks, 0 failed
SURVIVED 4380 grace row 12.8s orchestrator_tick self-test: 428 checks, 0 failed
killed rc=1 4638 reproduced 0.1s inherited_red self-test: 2 FAILED
killed rc=1 4623 compact:113 0.1s agy_compact_done self-test: 3 checks, 2 failed
SURVIVED 4623 compact:117 0.1s agy_compact_done self-test: 3 checks, 0 failed
SURVIVED 4623 compact:134 0.1s agy_compact_done self-test: 3 checks, 0 failed
SURVIVED 4623 compact:138 0.1s agy_compact_done self-test: 3 checks, 0 failed
SURVIVED 4623 compact:147 0.1s agy_compact_done self-test: 3 checks, 0 failed
SURVIVED 4623 compact:158 0.1s agy_compact_done self-test: 3 checks, 0 failed
SURVIVED 4623 compact:204 0.1s agy_compact_done self-test: 3 checks, 0 failed
```

## Other harnesses, base then spike

| harness | base | spike |
|---|---|---|
| `refusal_live.py --only tools/audit/seat/ci_priority.py` | 10 of 13 | 2 of 13 (lines 67 and 273 of the base) |
| `step_errexit.py` | 4 of 4 blind, 106 multi-command steps | 2 of 4 |
| `behaviour.py mutant_masked_fix` | 2 | 0 |
| `c1_orchestrator_tick.py` | 4 | 3 with the flag wired alone |
| `unseen_selftests.py` | 5 of 26 | not run; the spike's own list names the same five |
| `r10_roster_sync_mutants.py` | 4 `ERR` of 29, exit 0, about 47 s | not spiked |
| `r10_disinfection_setpoint_mutants.py` | aborts on `M1-no-cycle-write`, 12 of 19 anchors stale | not spiked |
| `r10_deeplink_mutants.py` | 4 of 228 anchors stale; with the payload: null green, `R4_entry_ignored` 20 `FAIL`, `R5_anchor_href` 2 | not spiked |
| `remerge_main_selftest.py`, `r10_bash_kill_hook_drive.py` | 11 checks green; 3 of 3 killed | as base |
| `class_ratchet.py --self-test` for N-finally-return, N-leaf-imports-solver, P2 | exit 0 in 33, 52 and 493 s (box busy with other runs) | as base |

## Surviving refusals, by site

### `tools/pr/push.sh`

- 168 `head_section_names` undriven: `[ -n "$pfx" ] || return 1`
- 228 `write_head` undriven: `' "$body" "$body" > "$tmp" || { rm -f "$tmp"; return 3; }`
- 229 `write_head` undriven: `mv "$tmp" "$body" || return 3`
- 275 `push_branch` undriven: `git push --set-upstream origin "$BR" || { say REFUSE "push" "git push failed"; exit 5; }`
- 603 `<main>` undriven: `[ "$st_fail" -eq 0 ] || exit 2`
- 624 `<main>` undriven: `exit 2`
- 633 `<main>` undriven: `cd "$(git rev-parse --show-toplevel)" || exit 2`
- 634 `<main>` undriven: `[ -f "$BODY" ] || { printf 'push.sh: REFUSE   no body at %s\n' "$BODY" >&2; exit 2; }`
- 649 `<main>` undriven: `exit 2 ;;`
- 654 `<main>` undriven: `[ -n "$BR" ] || { say REFUSE "branch" "HEAD is detached, so no branch of this repository is a pull request's h`
- 676 `<main>` undriven: `1) say REFUSE "head" "no \## Head\ heading to write into"; exit 3 ;;`
- 677 `<main>` undriven: `2) say REFUSE "head" "the \## Head\ section holds a code fence; this reader does not track fences, so write `
- 678 `<main>` undriven: `*) say REFUSE "head" "could not rewrite $BODY"; exit 3 ;;`
- 689 `<main>` undriven: `exit 3`
- 696 `<main>` undriven: `exit 4`
- 704 `<main>` undriven: `exit 4`
- 716 `<main>` undriven: `exit 3`
- 735 `<main>` undriven: `say REFUSE "create" "the branch reached the remote and \gh pr create\ failed, so no pull request was opened `

### `tools/audit/seat/plan_audit.py`

- 118 `run_end_to_end` undriven: `raise SystemExit(f"ARCHSCORE_ABLATE={ablated}: a gain that appears only without the "`
- 123 `run_end_to_end` undriven: `raise SystemExit(f"score.py --diff refused (rc={out.returncode}): {out.stderr.strip()[-400:]}")`
- 231 `_py` undriven: `raise SystemExit(f"measurement refused in {tree.name}: {out.stderr.strip()[-500:]}")`
- 348 `compare_snapshots` undriven: `bad.append(f"structure {metric}: missing at the stamp (was {value})")`
- 354 `compare_snapshots` undriven: `bad.append(f"tripwire {metric}: missing at the stamp (was {value})")`
- 850 `_replan` undriven: `raise SystemExit(f"replan.py refused (rc={run.returncode}): "`
- 867 `open_cards` undriven: `raise SystemExit(f"check_scopes.py --open-cards refused (rc={run.returncode}): "`
- 920 `objective_check` undriven: `return 1`
- 967 `objective_check` undriven: `return 1 if bad else 0`
- 1592 `main` undriven: `return 0 if end["verdict"] != "WORSENS" and not end["rises"] else 1`
- 1597 `main` undriven: `raise SystemExit(f"the plan names fork {stale}, the ledger was given {args.fork}")`
- 1604 `main` undriven: `return 1 if result["failures"] else 0`
- 1626 `main` undriven: `return 1`
- 1636 `main` undriven: `return 1 if bad else 0`
- 1638 `main` undriven: `return 2`

### `tools/audit/seat/agy_cloud_dispatch.py`

- 154 `resolve_model` undriven: `raise SystemExit(f"agy_cloud_dispatch: REFUSE unknown model tier {raw!r}; expected one of {sorted(MODEL_MAP)}"`
- 163 `expected_return_refs` undriven: `raise SystemExit("agy_cloud_dispatch: REFUSE reviewer requires --pr")`
- 172 `expected_return_refs` undriven: `raise SystemExit("agy_cloud_dispatch: REFUSE ci-runner requires --pr and 40-hex --head")`
- 174 `expected_return_refs` undriven: `raise SystemExit(f"agy_cloud_dispatch: REFUSE unknown role {role!r}")`
- 183 `load_config` undriven: `raise SystemExit(f"agy_cloud_dispatch: REFUSE malformed config {path}: {exc}") from exc`
- 238 `call_service` undriven: `raise SystemExit(f"agy_cloud_dispatch: ConversationService/{method} HTTP {exc.code}: {detail}") from exc`
- 240 `call_service` undriven: `raise SystemExit(f"agy_cloud_dispatch: ConversationService/{method} failed: {exc}") from exc`
- 344 `cmd_discover` undriven: `return 1`
- 374 `cmd_fire` undriven: `raise SystemExit(f"agy_cloud_dispatch: REFUSE CreateConversation returned no conversation.id: {res}")`
- 455 `resolve_repo_dir` undriven: `raise SystemExit(f"agy_cloud_dispatch: REFUSE --repo-dir omitted and {beat_tools} missing")`
- 461 `_git` undriven: `raise SystemExit(f"agy_cloud_dispatch: git {argv[0]} failed: {(r.stderr or r.stdout).strip()[:300]}")`
- 482 `_publish_queue_files` undriven: `raise SystemExit("agy_cloud_dispatch: REFUSE commit message contains host path")`
- 500 `_publish_queue_files` undriven: `raise SystemExit(f"agy_cloud_dispatch: {exc}") from exc`
- 512 `cmd_enqueue` undriven: `raise SystemExit(f"agy_cloud_dispatch: REFUSE invalid --id {args.job_id!r}")`
- 914 `main` undriven: `return 2`

### `tools/audit/seat/body_push.sh`

- 245 `<main>` undriven: `[ -f "$BODY" ] || { echo "body_push: no body at $BODY" >&2; exit 2; }`
- 246 `<main>` undriven: `[ -z "$NOTE" ] || [ -f "$NOTE" ] || { echo "body_push: no note at $NOTE" >&2; exit 2; }`
- 267 `keep_refused` undriven: `if [ -n "$kt" ]; then git fetch -q origin "refs/heads/$kref" || exit 1; kp="-p $kt"; fi`
- 272 `keep_refused` undriven: `} > "$kf" || exit 1`
- 275 `keep_refused` undriven: `kc=$(git commit-tree "$kx" $kp -m "refused body: $TOPIC") || exit 1`
- 276 `keep_refused` driven, not asserted: `python3 -I "$kdir/ref_privacy.py" guard --ref "$kref" --commits "$kc" --strict ${kt:+--over "$kt"} || exit 1`
- 304 `<main>` undriven: `[ -f "$ROOT/tools/pr/ci_predict.py" ] || { echo "body_push: $ROOT carries no tools/pr/ci_predict.py; run it fr`
- 316 `<main>` undriven: `HREF=$(git ls-remote origin "refs/heads/handoff/$TOPIC") || { echo "body_push: could not read handoff/$TOPIC f`
- 319 `<main>` undriven: `[ "$HREF" = "$(git -C "$ROOT" rev-parse HEAD)" ] || { echo "body_push: handoff/$TOPIC is at ${HREF:0:12}, this`
- 326 `<main>` undriven: `exit 1`
- 393 `<main>` undriven: `git fetch -q origin "refs/heads/$REF" || { echo "body_push: could not fetch $REF" >&2; exit 1; }`
- 426 `<main>` undriven: `"$@" || exit 1`

### `tools/audit/seat/ci_priority.py`

- 59 `check_setting` undriven: `raise SettingError("setting is not an object")`
- 65 `check_setting` undriven: `raise SettingError(f"{k}: wrong type {type(v).__name__}")`
- 67 `check_setting` undriven: `raise SettingError(f"{k}: a map is refused")`
- 70 `check_setting` undriven: `raise SettingError(f"{k}: missing")`
- 72 `check_setting` undriven: `raise SettingError(f"order: must name exactly {list(TIERS)}")`
- 76 `check_setting` undriven: `raise SettingError(f"tiebreak: must name exactly {list(TIEBREAKS)}")`
- 83 `check_setting` undriven: `raise SettingError(f"{key}: unknown tier {unknown}")`
- 85 `check_setting` undriven: `raise SettingError("major_savings_h: must be positive")`
- 96 `load_setting` undriven: `raise SettingError(f"{p}: unreadable: {e}") from e`
- 273 `queue_wait_cli.api` undriven: `raise SystemExit(f"queue-wait: gh api {path} failed: {r.stderr.strip()[-160:]}")`

### `tools/audit/seat/handoff_push.sh`

- 130 `<main>` undriven: `R=tvofi/heatpump_optimizer; M=$(cd "$(git -C "$(dirname -- "$0")" rev-parse --path-format=absolute --git-commo`
- 144 `<main>` undriven: `git fetch -q origin "handoff/$TOPIC" || { echo "no handoff/$TOPIC"; exit 1; }`
- 146 `<main>` undriven: `git merge-base --is-ancestor "$CODE" "$T" || { echo "code head $CODE is not under $T"; exit 1; }`
- 153 `<main>` undriven: `*) echo "REFUSE: the case check of $BR could not run (rc $rc); nothing pushed"; exit 1 ;;`
- 160 `<main>` undriven: `git fetch -q origin main || { echo "could not fetch origin/main to judge $CODE over it"; exit 1; }`
- 174 `<main>` undriven: `git show "$tip:BODY.md" > "$B" || { echo "no BODY.md at handoff-body/$TOPIC"; exit 1; }`
- 176 `<main>` undriven: `bf=${BODYPATH:-$(git diff --no-renames --name-only "$CODE" "$T" | grep -iE "^(tools/audit/handoff|handoff)/.*b`
- 201 `<main>` undriven: `( cd "$WT" && git fetch -q origin "$BR" && git checkout -q --force -B "$BR" "origin/$BR" && GIT_AUTHOR_NAME=tv`
- 215 `<main>` undriven: `git worktree add -q -b "$BR" "$WT" "$CODE" || exit 1`
- 218 `<main>` undriven: `merge_main_with_drivers "$WT" origin/main -q || { echo "MERGE CONFLICT merging origin/main"; exit 1; }`

### `tools/audit/seat/ci_probe.py`

- 168 `Probe.owner_check` undriven: `raise Refuse("could not read the acting account; review runs as the owner only")`
- 176 `Probe.record` undriven: `raise Refuse(f"the log line would publish this host: {why}")`
- 207 `Probe.do_push` undriven: `raise Refuse(f"could not read the commits the push publishes ({e})")`
- 223 `Probe.do_push` undriven: `raise Refuse(f"push {short}: {err[:200]}")`
- 229 `Probe.do_dispatch` undriven: `raise Refuse("workflow must be a file name or numeric id")`
- 277 `Probe.do_dismiss` driven, not asserted: `raise Refuse(f"the message would publish this host: {why}")`
- 354 `run` undriven: `raise Refuse("-f takes k=v")`
- 389 `main` undriven: `return 2`

### `tools/audit/fold_ledger.py`

- 588 `fold` undriven: `raise SystemExit(f"REFUSE: {jp} is round {j.get('round')}, not {rnd}")`
- 613 `fold` undriven: `raise SystemExit(f"REFUSE: new class {c} carries no class_mechanism")`
- 641 `fold` undriven: `raise SystemExit(f"REFUSE: {os.path.basename(sp)} sweeps class {cid!r}, which is in no class of the ledger")`
- 674 `_inline` undriven: `raise SystemExit(f"REFUSE: {SCHEMA} has a $ref this inliner cannot follow: {ref!r}")`
- 685 `_class_enum` undriven: `raise SystemExit(f"REFUSE: {SCHEMA} has no definitions.finding class_guess enum")`
- 688 `_class_enum` undriven: `raise SystemExit(f"REFUSE: class ids {bad} carry a character CLASS_GUESS would have to escape")`
- 712 `sync` driven, not asserted: `return 1`

### `tools/audit/seat/agy_dispatch_brief.py`

- 30 `resolve_repo` driven, not asserted: `raise SystemExit("agy_dispatch_brief: REFUSE --repo, HPO_REPO_DIR, or HPO_REPO must be set")`
- 37 `resolve_state` driven, not asserted: `raise SystemExit("agy_dispatch_brief: REFUSE --state-dir or HPO_STATE_DIR must be set")`
- 194 `main` undriven: `return 1`
- 215 `main` undriven: `return 2`
- 225 `main` undriven: `return 2`

### `tools/audit/seat/merge_pr.sh`

- 72 `outside_is_mains` undriven: `) || { echo "REFUSE: the train's OUTSIDE_MAIN_COPIES could not be read"; return 1; }; fi`
- 73 `outside_is_mains` undriven: `git fetch -q origin main 2>/dev/null || { echo "REFUSE: origin/main could not be fetched for the outside contr`
- 519 `<main>` undriven: `live=$(gh pr view $PR --json headRefOid --jq .headRefOid); [ "$live" = "$S" ] || { echo "HEAD MOVED: $live"; e`
- 530 `<main>` undriven: `if test -f tools/audit/app_comment.sh; then bash tools/audit/app_comment.sh $R $PR $D/v/verdict-$PR.md 2>&1; e`
- 534 `<main>` undriven: `gh pr review $PR --approve --body-file $D/approve-$PR.md || exit 1`

### `tools/audit/worktree_gc.sh`

- 112 `cwd_inside` undriven: `command -v lsof >/dev/null 2>&1 || return 2`
- 114 `cwd_inside` undriven: `[ -n "$out" ] || return 2`
- 138 `<main>` undriven: `[ -n "${WORKTREE_GC_HELD:-}" ] || { echo "worktree_gc: --held reads the path from WORKTREE_GC_HELD" >&2; exit `
- 731 `head_is_merged_ancestor` undriven: `[ -n "$ORIGIN_MAIN_SHA" ] || return 1`
- 906 `remove_worktree` driven, not asserted: `KEPT_N=$((KEPT_N+1)); return 1`

### `tools/audit/seat/bus.sh`

- 578 `unpack` undriven: `numeric "$pr" || { printf 'BUS refused %s: %s/%s is not a pull-request number\n' "$pr" "$fam" "$pr"; return 1;`
- 616 `<main>` driven, not asserted: `"$pr" "$c" "$thread" "$pr" "$c"; return 1`
- 779 `mechanical_block` undriven: `[ -n "$cls" ] || return 1`
- 808 `three_rounds` undriven: `k=$(blocked_rounds "$1") || { printf 'cannot read verdict/%s to count its review rounds' "$1"; return 1; }`
- 1165 `watch_once` driven, not asserted: `return 3`

### `tools/ci/selftest_scope.py`

- 790 `settle_index` undriven: `return 1`
- 805 `settle_index` undriven: `return 1`
- 1239 `grows_cli` undriven: `return 2`
- 1244 `grows_cli` undriven: `return 1 if lost else 0`

### `dev/audit/rca/inherited_red.py`

- 159 `gh` undriven: `raise OSError(f"gh api {path}: {(p.stderr or p.stdout).strip()[:160]}")`
- 187 `live` undriven: `raise OSError("cannot read origin/main's first-parent history")`

### `tools/audit/seat/orchestrator_tick.py`

- 1135 `Tick.last_opening` driven, not asserted: `raise ValueError(o.strip()[-100:])`
- 1813 `Tick._dispatch_age` driven, not asserted: `raise ValueError(o)`

### `tools/audit/seat/agy_compact_done.sh`

- 87 `<main>` undriven: `exit 2`

### `tools/audit/seat/mutant_run.py`

- 403 `Workspace.__init__` undriven: `raise Refusal("git archive of " + rev + " failed")`

## Options without effect (`unread_flags.py`, second note)

Output at `326e712f4c`; at `638ef80fdb` the rows are the same.

```
UNPARSED dev/audit/harnesses/drain_admission_probe.py --drain
UNPARSED dev/audit/harnesses/drain_admission_probe.py --jobs
UNPARSED dev/audit/harnesses/drain_admission_probe.py --max
UNPARSED dev/audit/harnesses/drain_admission_probe.py --scope
UNPARSED dev/audit/harnesses/drain_admission_probe.py --seed
CHOICE dev/audit/harnesses/mode_legs.py:201 --synthetic
UNPARSED dev/audit/harnesses/r10_fly_raise_reviewable.py --pr
UNPARSED dev/audit/harnesses/r10_fly_raise_reviewable.py --repo
CHOICE dev/audit/harnesses/r10_sweep_token_actor.py:121 mode
UNREAD dev/audit/harnesses/r10_tick_selftest_checkout.sh:164 --self-test ($refused)
UNPARSED dev/audit/harnesses/r11_kernel_step_agree.py --only
UNPARSED tools/audit/classes/ratchet.py --class
CHOICE tools/audit/seat/ci_probe.py:335 --approve
UNPARSED tools/audit/seat/gantt_drift.py --acks
UNPARSED tools/audit/seat/gantt_drift.py --baseline
UNPARSED tools/audit/seat/gantt_drift.py --fired
UNPARSED tools/audit/seat/gantt_drift.py --now
UNPARSED tools/audit/seat/gantt_drift.py --out
UNPARSED tools/audit/seat/gantt_drift.py --plan
UNPARSED tools/audit/seat/gantt_drift.py --prs
UNPARSED tools/audit/seat/gantt_drift.py --refs
UNPARSED tools/audit/seat/gantt_drift.py --roster
UNREAD tools/audit/seat/handover_prompt.py:157 --repo
UNPARSED tools/audit/seat/open_driver.py --once
UNREAD tools/audit/seat/orchestrator_tick.py:6227 --grace-hours
UNPARSED tools/audit/seat/plan_audit.py --target
UNREAD tools/audit/seat/plan_table.py:297 --repo
CHOICE tools/audit/seat/prune_refs.py:1713 --dry-run
UNPARSED tools/audit/seat/roster_queue.py --report
CHOICE tools/audit/seat/scorecard.py:364 cmd
CHOICE tools/audit/seat/sweep_driver.py:155 --nochain
UNPARSED tools/audit/seat/token_ledger.py --dimension
UNPARSED tools/audit/seat/token_ledger.py --group
UNPARSED tools/audit/seat/token_ledger.py --model
UNPARSED tools/audit/seat/token_ledger.py --role
UNPARSED tools/audit/seat/token_ledger.py --seat
UNREAD tools/ci/gate.py:461 --base
CHOICE tools/ci/ruleset_cutover.py:513 --apply
UNPARSED tools/pr/cancel_superseded.py --branch
UNPARSED tools/pr/cancel_superseded.py --sender
UNPARSED tools/site/build_docs.mjs --mermaid
UNPARSED tools/site/build_docs.mjs --out
UNPARSED tools/site/build_docs.mjs --root
UNPARSED tools/site/build_docs.mjs --tree
SCANNED 1073 files: 232 argparse files, 1701 options, 108 shell, 57 js, 1279 options on usage lines
```

Real: `--grace-hours`, both `--repo` in `tools/audit/seat/`, `--target`, `--once`, `--base`. Not real, by reading each:

- `CHOICE`: unread by design. The other arm of the group is read, or the switch or word is required and only acknowledges.
- `gantt_drift.py`, `token_ledger.py` and `--branch`, `--sender` of `cancel_superseded.py`: the option is added in a loop (`f"--{k}"`). `roster_queue.py` `--report`: the same. `build_docs.mjs` takes every `--name value` pair.
- `classes/ratchet.py` `--class`: `main` takes the bare ids after any `--` word, so `--class ID` selects ID.
- `r10_tick_selftest_checkout.sh`: the line is Python inside a here-document that quotes shell text.
- `drain_admission_probe.py`, `r10_fly_raise_reviewable.py`, `r11_kernel_step_agree.py`: the arguments are handed on to another program.

Controls, each on a tree with one planted edit: `grace_hours=a.grace_hours` passed to `Tick`: 0 rows for `orchestrator_tick.py`; `behind_max=a.behind_max` dropped: 2 rows; `[--target 22.7]` taken out of the usage of `plan_audit.py`: 0 rows. Not seen by the scan: an option read and then ignored further on, and a namespace handed to another file.
