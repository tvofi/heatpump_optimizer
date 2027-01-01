# D5-s6, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Scope: 119 files under `tools/` (audit, audit/seat p-z, ci, coverage, devices, merge, replay, site).

**42 findings, all low and hygiene; 8 non-findings; 1 lead.** 54 of 4314 comment units contradict the code under them, in 38 files.

## Method

Helper agents (read-only kinds) read every comment unit beside its code and proposed a verdict with a code anchor. This seat judged every reported contradiction and executed the accepted ones. 20 reported contradictions were not upheld and 4 were left unverifiable. Before the reading, 27 numbers in the packets were falsified on purpose; the readers caught 20. Most helpers wrote their rows to the scratch directory although their role is described as read-only; nothing in the repository was changed by them.

`comment_truth.py` runs one check per false unit, calling the production function where that is possible and reading comment-free source otherwise. `mechanical.py` counts bare carry citations, restatements, long sentences, unresolved flags and false strings. `ledger_anchors.py` re-runs the anchors and writes `LEDGER.tsv`. `EXPECT.json` holds every expected value.

## Findings

### D5-s6-01: carry_audit.py: owner_corpus docstring omits the rca key; landed comment omits the brief it also accepts

2 comment unit(s) of tools/audit/carry_audit.py fail criterion C1 (or C2): line 983: owner_corpus also reads key 'rca'; line 2062: landed reads group_text, which includes the brief.

- Value: 2 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/carry_audit.py -> 0
- Fix: Correct the named comment(s) in tools/audit/carry_audit.py; no code change.

### D5-s6-02: enumerate.py: si_gate docstring lists gate kinds k1-k3 and k5; the function also handles k6

1 comment unit(s) of tools/audit/enumerate.py fail criterion C1 (or C2): line 728: si_gate branches on ['k1', 'k2', 'k3', 'k5', 'k6'].

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/enumerate.py -> 0
- Fix: Correct the named comment(s) in tools/audit/enumerate.py; no code change.

### D5-s6-03: fold_ledger.py: self-test comment says day 6 adds two non-round rows; the fixture writes three

1 comment unit(s) of tools/audit/fold_ledger.py fail criterion C1 (or C2): line 1154: the day-6 fixture writes [3, 3] rows.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/fold_ledger.py -> 0
- Fix: Correct the named comment(s) in tools/audit/fold_ledger.py; no code change.

### D5-s6-04: machinery_ratchet.py: load_target docstring promises an ancestor refusal the function does not make

1 comment unit(s) of tools/audit/machinery_ratchet.py fail criterion C1 (or C2): line 327: load_target returns a document whose anchor is no ancestor.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/machinery_ratchet.py -> 0
- Fix: Correct the named comment(s) in tools/audit/machinery_ratchet.py; no code change.

### D5-s6-05: merge_throughput.py: two batches for three, ref patterns "imported" but literal, a rule said to be the last line

3 comment unit(s) of tools/audit/merge_throughput.py fail criterion C1 (or C2): line 411: the planted log holds 3 BATCH banners; line 1059: both ref patterns are literals in this function; line 673: the last line is 'sys.exit(main(sys.argv[1:]))'.

- Value: 3 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/merge_throughput.py -> 0
- Fix: Correct the named comment(s) in tools/audit/merge_throughput.py; no code change.

### D5-s6-06: prepare_baseline.sh: comment says BASELINE.md explains tracked deletions; the generated text never does

1 comment unit(s) of tools/audit/prepare_baseline.sh fail criterion C1 (or C2): line 352: the BASELINE.md text never mentions deletions or status.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/prepare_baseline.sh -> 0
- Fix: Correct the named comment(s) in tools/audit/prepare_baseline.sh; no code change.

### D5-s6-07: product_reads.py: docstring cites STATE_TOKENS, which no code defines

1 comment unit(s) of tools/audit/product_reads.py fail criterion C1 (or C2): line 2: no code defines STATE_TOKENS.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/product_reads.py -> 0
- Fix: Correct the named comment(s) in tools/audit/product_reads.py; no code change.

### D5-s6-08: plan_audit.py: docstring documents a --window option the parser refuses (coupling is fixed at 200)

1 comment unit(s) of tools/audit/seat/plan_audit.py fail criterion C1 (or C2): line 2: snapshot --window 5 exits 2: plan_audit.py: error: unrecognized arguments: --window 5.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/plan_audit.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/plan_audit.py; no code change.

### D5-s6-09: plan_page.py: resolve_batches docstring says unnamed one-group batches stay unbatched; a pr batches them

1 comment unit(s) of tools/audit/seat/plan_page.py fail criterion C1 (or C2): line 284: a one-group batch with a pr and no name gives 1 batch.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/plan_page.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/plan_page.py; no code change.

### D5-s6-10: probe_bridge.py: docstring says ok lines else the table; the code always merges both

1 comment unit(s) of tools/audit/seat/probe_bridge.py fail criterion C1 (or C2): line 78: the table is merged under the ok lines, not used only without them.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/probe_bridge.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/probe_bridge.py; no code change.

### D5-s6-11: prune_refs.py: classify and plan_topic docstrings and two comments state keep and refusal rules the code breaks

4 comment unit(s) of tools/audit/seat/prune_refs.py fail criterion C1 (or C2): line 423: a 60 s old ci-probe ref with no pull request is 'keep-young-tip'; line 784: a handoff-body tip with a '+' cherry line is planned archive-delete, not refused; line 813: a handoff-body tip with a '+' cherry line is planned archive-delete, not refused; line 1177: fix/n3 is moved before the call that pushes its tag.

- Value: 4 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/prune_refs.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/prune_refs.py; no code change.

### D5-s6-12: r10_deeplink_mutants.py: F1-F4 comment says every other plant is red; five others are expected green

1 comment unit(s) of tools/audit/seat/r10_deeplink_mutants.py fail criterion C1 (or C2): line 244: 5 other plants are expected green too.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/r10_deeplink_mutants.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/r10_deeplink_mutants.py; no code change.

### D5-s6-13: r9_rc_bus_fetchhead.sh: comments describe the retired delivery-row gate and FETCH_HEAD reads

3 comment unit(s) of tools/audit/seat/r9_rc_bus_fetchhead.sh fail criterion C1 (or C2): line 67: bus.sh's own self-test pins the opposite; line 187: the parent is the ls-remote answer; line 231: the body is read at the ls-remote sha.

- Value: 3 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/r9_rc_bus_fetchhead.sh -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/r9_rc_bus_fetchhead.sh; no code change.

### D5-s6-14: record_row.py: comments say titles go untouched and handoff_push.sh writes a row; neither holds

2 comment unit(s) of tools/audit/seat/record_row.py fail criterion C1 (or C2): line 1121: handoff_push.sh holds no row writer; line 1286: the title 'a | b' is written 'a / b'.

- Value: 2 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/record_row.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/record_row.py; no code change.

### D5-s6-15: review_packet.py: head_note_repair docstring says "no command"; it returns an update_pr.sh command

1 comment unit(s) of tools/audit/seat/review_packet.py fail criterion C1 (or C2): line 440: it returns an update_pr.sh command naming the branch.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/review_packet.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/review_packet.py; no code change.

### D5-s6-16: review_strength.py: docstring says PRs 16-18 (23 is the last) and a comment says "one fewer" where the count rises

2 comment unit(s) of tools/audit/seat/review_strength.py fail criterion C1 (or C2): line 998: it plants PRs [16, 17, 18, 19, 20, 21, 22, 23, 119, 219]; line 596: the pinned bookkeeping count goes 1 -> 2.

- Value: 2 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/review_strength.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/review_strength.py; no code change.

### D5-s6-17: roster_edit.py: structural-op list omits set-field and move-finding; sink rule wrongly counts the brief

2 comment unit(s) of tools/audit/seat/roster_edit.py fail criterion C1 (or C2): line 2: STRUCTURAL_OPS also holds ['move-finding', 'set-field']; line 3061: a group WITH a brief and files [] is refused as a sink.

- Value: 2 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/roster_edit.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/roster_edit.py; no code change.

### D5-s6-18: roster_queue.py: FAILED-readback rule, unwired() return value and --batch fallback are misdescribed

3 comment unit(s) of tools/audit/seat/roster_queue.py fail criterion C1 (or C2): line 2: a carry that did not land reports "G aaaaaaaaa n_carry=1 exact-match-index=[] last120='another'", without FAILED; line 546: unwired returns ['ISSUE-UNLISTED #9']; line 1243: the batch refuses that line in place and batches the rest.

- Value: 3 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/roster_queue.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/roster_queue.py; no code change.

### D5-s6-19: roster_sync.py: docstring says rca-done is printed as skipped; a comment names a KeyError replan never raises

2 comment unit(s) of tools/audit/seat/roster_sync.py fail criterion C1 (or C2): line 2: rca-done is in DERIVABLE_STAGES and passes the skip report; line 1705: replan raises PlanError by name before any lookup.

- Value: 2 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/roster_sync.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/roster_sync.py; no code change.

### D5-s6-20: round_metrics.py: docstring limits git reads to windows and gate checks; the coverage read uses git too

1 comment unit(s) of tools/audit/seat/round_metrics.py fail criterion C1 (or C2): line 2: the coverage read lists and shows reports through git too.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/round_metrics.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/round_metrics.py; no code change.

### D5-s6-21: session_yield.py: cloud_counts docstring says one session; without an id it counts all of them

1 comment unit(s) of tools/audit/seat/session_yield.py fail criterion C1 (or C2): line 482: with no session id it counts every session as 'cloud-batch'.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/session_yield.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/session_yield.py; no code change.

### D5-s6-22: state_docs.py: beat_pass docstring says an unchanged pass costs one ls-remote; it makes two

1 comment unit(s) of tools/audit/seat/state_docs.py fail criterion C1 (or C2): line 386: an unchanged pass reads 2 remote tips.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/state_docs.py -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/state_docs.py; no code change.

### D5-s6-23: tick_loop.sh: relay-holder comment gives a two-field .rc file; three fields are written

1 comment unit(s) of tools/audit/seat/tick_loop.sh fail criterion C1 (or C2): line 101: it writes three fields, the end epoch last.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/tick_loop.sh -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/tick_loop.sh; no code change.

### D5-s6-24: train.sh: comment says all flags but --verdict-comment reach the train; three more are kept back

1 comment unit(s) of tools/audit/seat/train.sh fail criterion C1 (or C2): line 87: add also keeps back ['--priority', '--front', '--only'].

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/train.sh -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/train.sh; no code change.

### D5-s6-25: wt_sync.sh: header names loop_effect.py as reader of its status file; no such file exists

1 comment unit(s) of tools/audit/seat/wt_sync.sh fail criterion C1 (or C2): line 2: no loop_effect.py is in the tree.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/seat/wt_sync.sh -> 0
- Fix: Correct the named comment(s) in tools/audit/seat/wt_sync.sh; no code change.

### D5-s6-26: worktree_gc.sh: comments say every removal arm asks cwd_free and class A needs MERGED; code differs in both

3 comment unit(s) of tools/audit/worktree_gc.sh fail criterion C1 (or C2): line 578: the orphan-seat arm runs rm -rf and never calls cwd_free; line 765: the orphan-seat arm runs rm -rf and never calls cwd_free; line 951: a CLOSED fix/<topic> pull request frees the seat too.

- Value: 3 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/audit/worktree_gc.sh -> 0
- Fix: Correct the named comment(s) in tools/audit/worktree_gc.sh; no code change.

### D5-s6-27: alert_list.py: fixture docstring says 422/400 for a SARIF read without Accept; it answers 404

1 comment unit(s) of tools/ci/alert_list.py fail criterion C1 (or C2): line 176: that read is answered 404.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/alert_list.py -> 0
- Fix: Correct the named comment(s) in tools/ci/alert_list.py; no code change.

### D5-s6-28: ghapi.py: docstring says it is the only tools/ci module importing urllib; ha_typing_bump.py does too

1 comment unit(s) of tools/ci/ghapi.py fail criterion C1 (or C2): line 2: urllib importers: ['ghapi.py', 'ha_typing_bump.py'].

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/ghapi.py -> 0
- Fix: Correct the named comment(s) in tools/ci/ghapi.py; no code change.

### D5-s6-29: ha_typing_bump.py: fetch_pypi_release docstring promises an sdist flag the result lacks

1 comment unit(s) of tools/ci/ha_typing_bump.py fail criterion C1 (or C2): line 223: returned keys: ['any_yanked', 'available', 'has_py314', 'has_wheel', 'http_status', 'newest_upload_iso', 'requires_dist', 'sha256'].

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/ha_typing_bump.py -> 0
- Fix: Correct the named comment(s) in tools/ci/ha_typing_bump.py; no code change.

### D5-s6-30: nightly_gate.py: docstring says five lanes; LANES holds six

1 comment unit(s) of tools/ci/nightly_gate.py fail criterion C1 (or C2): line 170: LANES holds 6.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/nightly_gate.py -> 0
- Fix: Correct the named comment(s) in tools/ci/nightly_gate.py; no code change.

### D5-s6-31: prelude.py: waits_on docstring omits runs whose title cannot be parsed

1 comment unit(s) of tools/ci/prelude.py fail criterion C1 (or C2): line 373: a later run with an unreadable title is waited on too.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/prelude.py -> 0
- Fix: Correct the named comment(s) in tools/ci/prelude.py; no code change.

### D5-s6-32: ruleset_cutover.py: comment says --disable turns enforcement off; it only drops the status-check rule

1 comment unit(s) of tools/ci/ruleset_cutover.py fail criterion C1 (or C2): line 813: enforcement stays active; only the status-check rule goes.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/ruleset_cutover.py -> 0
- Fix: Correct the named comment(s) in tools/ci/ruleset_cutover.py; no code change.

### D5-s6-33: selftest_scope.py: docstring list of recorded kinds omits git

1 comment unit(s) of tools/ci/selftest_scope.py fail criterion C1 (or C2): line 2: LIST_KINDS is ('files', 'probes', 'dirs', 'git').

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/selftest_scope.py -> 0
- Fix: Correct the named comment(s) in tools/ci/selftest_scope.py; no code change.

### D5-s6-34: sweep_selftest.py: own_completion docstring says the second sweep's posts; both sweeps' are returned

1 comment unit(s) of tools/ci/sweep_selftest.py fail criterion C1 (or C2): line 100: two sweeps posting once each return [1, 2].

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/ci/sweep_selftest.py -> 0
- Fix: Correct the named comment(s) in tools/ci/sweep_selftest.py; no code change.

### D5-s6-35: gen_device_fixtures.py: comment says three localtuya-shaped devices; the corpus holds four

1 comment unit(s) of tools/devices/gen_device_fixtures.py fail criterion C1 (or C2): line 166: the corpus holds 4 hand-shaped localtuya devices.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/devices/gen_device_fixtures.py -> 0
- Fix: Correct the named comment(s) in tools/devices/gen_device_fixtures.py; no code change.

### D5-s6-36: d6_register.py: docstring says ledger_merge.py's self-test runs its cases; it never calls them

1 comment unit(s) of tools/merge/d6_register.py fail criterion C1 (or C2): line 1: ledger_merge.self_test calls d6_register.self_test 0 times.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/merge/d6_register.py -> 0
- Fix: Correct the named comment(s) in tools/merge/d6_register.py; no code change.

### D5-s6-37: export.py: docstring says the recorder is named scheme://host/database; only its kind is named

1 comment unit(s) of tools/replay/export.py fail criterion C1 (or C2): line 2: named 'MySQL/MariaDB database' / 'SQLite database'.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/replay/export.py -> 0
- Fix: Correct the named comment(s) in tools/replay/export.py; no code change.

### D5-s6-38: build_docs.mjs: header says a third-party image fails the build; Markdown ones become words

1 comment unit(s) of tools/site/build_docs.mjs fail criterion C1 (or C2): line 1: any third-party Markdown image renders as its words; no error is pushed.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py`
- Perturbation: in memory, strike the false statement from the unit: comment_truth.py --fix tools/site/build_docs.mjs -> 0
- Fix: Correct the named comment(s) in tools/site/build_docs.mjs; no code change.

### D5-s6-39: 106 comment units cite a bare "carry N" or "P<nnn>" that names no group

106 comment units in 23 files cite a carry index or P number with no group id, issue or decision in the unit, so a reader of the code cannot resolve it (criterion C5).

- Value: 106 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Perturbation: in memory, write the owning group before each index: mechanical.py --fix bare -> 0
- Fix: Name the group (R<N>-...) beside each index, or drop the citation where the sentence stands without it.

### D5-s6-40: 3 self-test comments only restate the check label under them

3 comment units (prune_refs.py:1612, resume_doc.py:192 and 205) hold no content word the next statement lacks (criterion C3).

- Value: 3 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Perturbation: in memory, strike the three units: mechanical.py --fix restated -> 0
- Fix: Delete the three comments.

### D5-s6-41: record_row.py writes a dead path, `tools/audit/seat/row`, into the record pull request body

The record pull request body that record_row.py builds names `tools/audit/seat/row` as its generator; the tree has no such path.

- Value: 1 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Perturbation: in memory, name record_row.py instead: mechanical.py --fix strings -> 0
- Fix: Name tools/audit/seat/record_row.py in the template.

### D5-s6-42: ref_privacy.py table says two modules run no git or subprocess; both call subprocess

The reason strings for session_yield.py ('the module runs no git') and gh_read.py ('the module runs no subprocess') are false: both modules call subprocess (session_yield.py:146 runs git ls-files; gh_read.py:144).

- Value: 2 units, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Perturbation: in memory, drop the statement: mechanical.py --fix reasons -> 0
- Fix: Say that the module runs reads only.

The open `D5-k*` records on comments under tools/audit/seat, tools/ci, tools/devices, tools/merge, tools/replay and tools/site name a class, not a site, in the list this seat was given. Findings 01 to 38 may overlap with them; the judge can tell from the sites.

## Non-findings

- Every one of 3694 units rowed true has its code anchor in the code, comments blanked. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/ledger_anchors.py`: anchors_matched=3694 of 3694; against the next file instead: 68
- No tool flag cited in a comment or string is unknown to the tool it is cited with. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`: flags_checked=669 flags_unresolved=0
- Null control: 8 true statements under the same kind of check are not reported. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/comment_truth.py --controls`: control_contradicted=0 of 8
- known open D5-s6-08 still reproduces (sentences over 40 words). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s6/mechanical.py --repo <repo> --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`: long_units=171 in 92 files (counted per unit, so not the same count as the record's 404 sentences)
- ref_privacy.py:1165 "this file states no footer of its own" holds: attribution() over its own code finds none. `ref_privacy.attribution(code of ref_privacy.py), run once in this session`: []
- plan_page.group_track does use the prelude predicates its docstring names, through batch_build, which imports them. `read: batch_build.py:41 and 218`: holds
- merge_pr.sh does run postmerge.py as its docstring says; a reader had reported the opposite. `read: merge_pr.sh:660`: holds
- review_packet.py:724 is right that --diff-filter=a lists paths the base already had (lower case excludes added files). `read: review_packet.py:730`: holds

## Coverage

| step | universe | examined | evidence |
|---|---|---|---|
| D5.M1 | 0 | 0 | The enumerator prints nothing: the 119 cell files hold no document. The handed-over items concern docs/, which other seats hold. |
| D5.M2 | 0 | 0 | The enumerator prints nothing for these cells. |
| D5.M3 | 13443 | 13443 | The units are string literals (15 are whole-file rows), no documentation paragraph among them. All were enumerated, and every cited path and every tool flag in them was resolved (669 flag citations with the comments, 0 unresolved). By size and place: 702 user-facing strings of 12+ words were each read beside the code (3 contradicted); 2422 test labels and fixtures and 10304 shorter strings explain no mechanism and had the mechanical checks only. C4, C7 and C8 are examined for the docstrings of these cells (they are D5.M4 units). |
| D5.M4 | 4314 | 4314 | LEDGER.tsv passes text_ledger.py check --plant (units=4314 rows=4314 unrowed=0 malformed=0 plant_refused=1): true=3694, false=54, unverifiable=133, no-claim=433. Known open D5-s6-08 met (long sentences). C346, C348, C349 and C350 are examined for the units in these cells only; every other item names files another seat holds. |

## Not finished

- D5.M4: 133 units are unverifiable: they rest on past measurements, GitHub records or the behaviour of outside programs.
- D5.M4: A true row says that one code anchor for the main claim matches, not that every sentence of a long unit was executed. Helper readers read each unit once; of 27 numbers falsified on purpose they caught 20, so some false units are likely still rowed true.
- D5.M4: C3 and C4 were judged by reading: 81 and 26 units were flagged. Three C3 units are confirmed by word overlap; no executed check exists for C4, so it gives no finding. Issue numbers were not resolved (no GitHub).
- D5.M3: 12726 short strings, test labels and fixtures had mechanical checks only; they were not judged one by one.

## Lead

- `tools/audit/worktree_gc.sh`, class C orphan-seat arm (lines 1037-1104): The arm runs rm -rf on an orphaned seat without calling cwd_free, which the other arms call to keep a directory a live process stands in. Whether that can remove a seat in use was not executed here.

## Exposure

The brief lists the open D5 findings by id, file and title. Comments in the cells cite earlier finding ids and issue numbers. Two helper searches over the whole tree returned lines from dev/audit/rounds (round 4 D6 claims.py); no earlier report was opened.
