#!/usr/bin/env python3
"""R10-SEAT-SELFTESTS-CI: each seat self-test step, and the wiring check, against a mutant.

    python3 dev/audit/harnesses/r10_seat_selftests_mutants.py            # all
    python3 dev/audit/harnesses/r10_seat_selftests_mutants.py M0 S07 W1  # named

Run from a clean checkout of the branch: every mutant edits the committed
file in place and restores its bytes, and a dirty file refuses first.

M0 runs every seat step in governance.yml's `instrument-self-tests` as CI
does (its `run:` text, under `bash -e`, with RUNNER_TEMP set, a throwaway
HOME and no inherited PYTHONUNBUFFERED) and must exit 0 for each. S01..S38,
and each per-file id (<file>-<n>), plant one production-line mutant in one
file -- outside that file's self-test function -- and run only the step
that names the file (or the one STEP_OF names): a killed mutant reddens the step, and the same step on
the unmutated file must pass first (NOT RUN otherwise). S04U is S04 run with
PYTHONUNBUFFERED=1 in the step's environment, as a Linux container sets it.
S35-S36 are #2444's unpinned push lines in handoff_push.sh, S38 its
unpinned `gh pr merge` line in merge_pr.sh: each line is replaced by the
carry's own mutant (`true`, and `exit 0` for the merge), and the step's
offline self-test must redden.
W1..W3 drive
the wiring step: an unwired self-testing file, a step reduced to a comment
naming its file, and a trailing comment, each of which must redden it.
Prints one line per mutant, `KILLED` or `SURVIVED`, with the step's last
line, and `RESULT survivors=<n>`; exit 1 when any survived or M0 failed.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
WF = ROOT / ".github" / "workflows" / "governance.yml"
SEAT = "tools/audit/seat"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mutant_guard  # noqa: E402 -- restores the mutated file on a kill (SIGTERM/SIGINT) and refuses a leftover mutant

# cloud_relay.sh's handoff-arm lines the hold's ordering mutants swap
_CONTAINED = 'bonly=""; if git merge-base --is-ancestor "$hs" "$head"; then\n'
_HOLD = 'if grep -qxF "$pr" <<< "$held_prs"; then echo "cloud_relay: HELD #$pr $hs"; continue; fi\n'
_FAILED = 'if [ -f "$f" ] && grep -qxF "$topic $hs" "$f"; then continue; fi\n'

# name, file, old (exactly once in the file), new
MUTANTS = [
    ("S01", "ci-watch.sh", '[ -n "$RS" ] && REQ=$(gh api', '[ -n "$RS" ] || REQ=$(gh api'),
    # r10-ci-layout-p2-u9a: A5, gate read per check suite and success only.
    ("ci-watch-1", "ci-watch.sh", 'k = ($1 == "gate") ? $1 SUBSEP $5 : $1;', "k = $1;"),
    ("ci-watch-2", "ci-watch.sh", '($2 == "completed" && $3 != "success")', '($3 == "failure")'),
    ("S02", "cloud_dispatch.py", "return len(head) == 40 and set(head) <= LOWER_HEX",
     "return len(head) != 40 and set(head) <= LOWER_HEX"),
    # r10-flow-design-stages-p2 A: the stub pins PROMPT.md's commit, keeps the footer ban,
    # re-dispatches without moving, and refuses a stub with no pin.
    ("cloud_dispatch-1", "cloud_dispatch.py", "pin=_snapshot(repo_dir, ref, prompt))",
     'pin=_tip(repo_dir, ref) or "0" * 40)'),
    ("cloud_dispatch-2", "cloud_dispatch.py", "return (_role_block(role) + _seat_line(role, repo, pr, head, topic, nonce)",
     "return (_seat_line(role, repo, pr, head, topic, nonce)"),
    ("cloud_dispatch-3", "cloud_dispatch.py", "            return parent[0]\n", "            pass\n"),
    ("cloud_dispatch-4", "cloud_dispatch.py", "if publish_ref and not is_head(pin):", "if False:"),
    # r10-flow-design-stages-p2 B: a group's carries reach its PROMPT.md.
    ("cloud_dispatch-5", "cloud_dispatch.py",
     '    parts += [f"Carry {i}: {c}" for i, c in enumerate(group.get("carry") or [])]\n', ""),
    # r10-flow-design-stages-p2 C: the fixer's step ref, its delete, the pre-handoff merge, the identity pin.
    ("cloud_dispatch-6", "cloud_dispatch.py", 'fast-forward only, to refs/heads/{WIP_NS}/{topic} before',
     'fast-forward only, to refs/heads/handoff/{topic} before'),
    ("cloud_dispatch-7", "cloud_dispatch.py", 'delete the step ref: `git push origin :refs/heads/{WIP_NS}/{topic}`. ', ""),
    ("cloud_dispatch-8", "cloud_dispatch.py", "run, `git merge origin/main`, rerun", "run, rerun"),
    ("cloud_dispatch-9", "cloud_dispatch.py", 'if role in COMMITTING_ROLES else ""', 'if False else ""'),
    # r10-flow-design-stages-p2 D: the reviewer's one CI waiter that ends.
    ("cloud_dispatch-10", "cloud_dispatch.py",
     "Wait for CI on this head only by re-running \"\n            f\"`python3 tools/audit/seat/merge_train.py classify {head}`",
     "Wait for CI on this head \"\n            f\"somehow"),
    # r10-flow-design-stages-p2 E: the setup line's toolchain check.
    ("cloud_dispatch-11", "cloud_dispatch.py",
     'f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "', '""'),
    # r10-flow-design-stages-p2 F: the roster's model ruling, enforced at the dispatch.
    ("cloud_dispatch-12", "cloud_dispatch.py", "if not ruled or _family(model) == _family(ruled):", "if True:"),
    ("cloud_dispatch-13", "cloud_dispatch.py", "if not ruled or _family(model) == _family(ruled):", "if not ruled:"),
    # r10-flow-design-stages-p2 I: the design arms #2994 merged (decision 0014), one predicate each.
    ("cloud_dispatch-14", "cloud_dispatch.py",
     'if role == "fixer" and roster_lib.needs_design(group) and not design_exempt.strip():',
     'if role == "fixer" and roster_lib.needs_design(group):'),
    ("cloud_dispatch-15", "cloud_dispatch.py", "        if not approved:\n", "        if False:\n"),
    ("cloud_dispatch-16", "cloud_dispatch.py", 'return tip if first == f"Design review: approve {tip}" else ""',
     'return tip if first.startswith("Design review: approve ") else ""'),
    ("cloud_dispatch-17", "cloud_dispatch.py", "if role in DESIGN_ROLES and not roster_lib.needs_design(group):",
     "if False:"),
    ("cloud_dispatch-18", "cloud_dispatch.py", "        if not design:\n", "        if False:\n"),
    ("cloud_dispatch-19", "cloud_dispatch.py", 'if role == "design-reviewer" and not is_head(design or ""):',
     "if False:"),
    ("cloud_dispatch-20", "cloud_dispatch.py", "topic = group_id if role in DESIGN_ROLES else _topic_of(group)",
     "topic = _topic_of(group)"),
    # r10-hotfix-nonrequired-reds-2: the reviewer and fixer prompts state who owes a red an answer.
    ("cloud_dispatch-21", "cloud_dispatch.py", "    if role in OWED_REDS_ROLES:\n", "    if False:\n"),
    ("cloud_dispatch-22", "cloud_dispatch.py", 'OWED_REDS_ROLES = ("reviewer", "fixer")', 'OWED_REDS_ROLES = ("reviewer",)'),
    ("S03", "cloud_relay.sh", 'if [ -f "$led" ] && grep -qxF "$ref $sha" "$led"; then',
     'if [ -f "$led" ] && ! grep -qxF "$ref $sha" "$led"; then'),
    ("S04", "daemonize.py", '"-u" not in run_argv[1:2]:', '"-u" in run_argv[1:2]:'),
    # r10-fly-daemonize-argv: `--self-test` selects the self-test only as argv[1].
    ("daemonize-1", "daemonize.py", 'return argv[:1] == ["--self-test"]', 'return "--self-test" in argv'),
    ("S05", "delivery_row.sh", 'if [ -n "${4:-}" ]; then', 'if [ -z "${4:-}" ]; then'),
    ("S06", "failure_logs.sh", 'if [ -z "$jid" ]; then', 'if [ -n "$jid" ]; then'),
    ("S07", "features_block.py", 'i = source.rindex("\\n", 0, source.index(start)) + 1',
     'i = source.rindex("\\n", 0, source.index(start)) + 0'),
    ("S09", "handover_prompt.py",
     "if stage not in roster_lib.CLOSED_STAGES and stage != NOT_STARTED:",
     "if stage not in roster_lib.CLOSED_STAGES and stage == NOT_STARTED:"),
    ("S09b", "handover_prompt.py",
     "if stage not in roster_lib.CLOSED_STAGES and stage != NOT_STARTED:",
     "if stage not in roster_lib.DONE_STAGES and stage != NOT_STARTED:"),
    ("S10", "merge_pr.sh", '[ "$4" = 1 ] || { echo "DRAFT:', 'true || { echo "DRAFT:'),
    ("S11", "moved_paths.py", 'e["new"] or "(retired)"', 'e["new"] and "(retired)"'),
    ("S13", "plan_table.py",
     '        ids[g] = _task_id(g, ids)\n    lanes = sorted({open_[g].get("lane") or "?"',
     '        ids[g] = _task_id(g, ids)\n    lanes = sorted({open_[g].get("lane") and "?"'),
    ("S14", "pr_args.sh", '"$*" >&2; exit 1; }', '"$*" >&2; exit 0; }'),
    ("S15", "pr_cap.py", 'a = pr.get("author") or {}', 'a = pr.get("author") and {}'),
    # R10-FLY-TRAIN-DEFAULTS part 2: the post-merge bookkeeping's failure arms and its WAIT arm.
    ("postmerge-1", "postmerge.py", "        if code != 0:\n            owed.append", "        if False:\n            owed.append"),
    ("postmerge-2", "postmerge.py", "if code == 3:  # WAIT", "if False:  # WAIT"),
    ("S16", "proof_watch.py", '_, pending, red = _train().classify(last, self.required_names())',
     '_, red, pending = _train().classify(last, self.required_names())'),
    # r10-ci-layout-p2-u9a: the watch reads the train's per-suite gate (A5), never newest-wins.
    ("proof_watch-1", "proof_watch.py", "return _train().latest_runs(_json_docs(raw))",
     'return {c["name"]: c for c in _json_docs(raw)}'),
    ("S17", "prune_refs.py", "    if sha in main_reachable:\n        return DELETE_MERGED",
     "    if sha not in main_reachable:\n        return DELETE_MERGED"),
    ("S18", "queue_pre_flight.py", "if not mt.is_sha(v):", "if mt.is_sha(v):"),
    ("S19", "record_row.py", 'if n in required and r.get("conclusion") in bad)',
     'if n in required and r.get("conclusion") not in bad)'),
    # R10-FLOW-RECORD-PITCH: the record chain's skip, the batch's event check, the pitch's age arm.
    ("record_row-1", "record_row.py", "if self_disposing and merge_sha and self_disposing(merge_sha):",
     "if False:"),
    ("record_row-2", "record_row.py", 'if event != "push":\n        return f"{event} flushes',
     'if False:\n        return f"{event} flushes'),
    ("record_row-3", "record_row.py", "if not 0 <= last_record_age_s < PITCH_S:",
     "if not 0 <= last_record_age_s:"),
    # Round 2: the CLI's exit mapping, which the nightly step keys on.
    ("record_row-4", "record_row.py", "        return 0 if why else WAIT_RC\n",
     "        return WAIT_RC if why else 0\n"),
    ("record_row-5", "record_row.py", "        return WAIT_RC if why else 0\n",
     "        return 0 if why else WAIT_RC\n"),
    # R10-FLY-TRAIN-DEFAULTS part 2: the #201 line carries the whole sha; a group is named by equality or its pr.
    ("record_beat-1", "record_beat.py", 'TEMPLATE = "Merged #{pr} {sha} ({group}).', 'TEMPLATE = "Merged #{pr} {sha:.12} ({group}).'),
    ("record_beat-2", "record_beat.py", '(grp.get("resume") or {}).get("pr") == pr:', "True:"),
    ("S20", "resume_doc.py", "done = {k for k in G if k not in open_}",
     "done = {k for k in G if k in open_}"),
    ("S21", "roster_edit.py", "    if r.returncode != 0:\n        raise Refuse(",
     "    if r.returncode == 0:\n        raise Refuse("),
    ("S22", "roster_lib.py", '    m = _ROSTER_NAME.match(path.rsplit("/", 1)[-1])\n    if not m:',
     '    m = _ROSTER_NAME.match(path.rsplit("/", 1)[-1])\n    if m:'),
    # op_set_price: the no-op arm, the validity refusal, the cite strip; roster_lib's two owner_price_why
    # arms are planted in roster_lib.py and graded by roster_edit.py's self-test (STEP_OF).
    ("roster_edit-1", "roster_edit.py", "    if old == value and g.get(roster_lib.OWNER_PRICE_CITE) == price_cite:",
     "    if False:"),
    ("roster_edit-2", "roster_edit.py", '    if why:\n        raise Refuse(f"set-price: {group}: {why}")',
     '    if False:\n        raise Refuse(f"set-price: {group}: {why}")'),
    ("roster_edit-3", "roster_edit.py", "    price_cite = price_cite.strip()\n", "    pass\n"),
    ("roster_lib-1", "roster_lib.py", "or not minutes > 0 or", "or"),
    ("roster_lib-2", "roster_lib.py", "if not isinstance(cite, str) or not cite.strip():", "if False:"),
    ("S23", "run_twins.py", '    pr = [r for r in runs if r.get("event") == "pull_request"]\n    ts = {',
     '    pr = [r for r in runs if r.get("event") != "pull_request"]\n    ts = {'),
    ("S24", "seat_venv.sh", '|| die "$VENV_HA is missing a pinned homeassistant',
     '|| true "$VENV_HA is missing a pinned homeassistant'),
    ("S25", "state_docs.py", "        if a.roster_file:\n            return roster_lib.roster_round(a.roster_file)",
     "        if not a.roster_file:\n            return roster_lib.roster_round(a.roster_file)"),
    ("S26", "tick_loop.sh", '[ "$rrc" = 0 ] && rrc=ok', '[ "$rrc" != 0 ] && rrc=ok'),
    ("S28", "offline_spy.py", "and bool(URL_RE.search(parts[2])))", "and False)"),
    ("S29", "selftest_wiring.py", 'return [COMMENT_RE.sub("", x) for x in out]', "return out"),
    ("S30", "selftest_wiring.py", "return 1 if unwired else 0", "return 0"),
    # r10-tick-relay-decouple: the relay runs detached under a lock, and the board never waits on it.
    ("S31", "tick_loop.sh", '  if kill -0 "$hp" 2>/dev/null; then rrc=running; return 0; fi  # mut:detach\n', ""),
    ("S32", "tick_loop.sh", "except BlockingIOError: sys.exit(75)\n", "except BlockingIOError: pass\n"),
    ("S33", "tick_loop.sh",
     '    [ "$rrc" = rc=holder-76 ] && { relay_reap "$out.relay" late; relay_start "$out.relay" "$relay"; }  # mut:reap\n',
     ""),
    # The base's serial relay step (0cc148b2f), the loop the fix replaced.
    ("S34", "tick_loop.sh",
     '    relay_start "$out.relay" "$relay"\n    # 76:',
     '    bash "$relay" pass; rrc=$?\n    [ "$rrc" = 0 ] && rrc=ok || rrc="rc=$rrc"\n    # 76:'),
    # #2444's fourth forward-carry: the push and merge lines their own
    # self-tests did not reach. Each mutant is the carry's, verbatim.
    ("S35", "handoff_push.sh", "push_app 2  # mut:push-update",
     "true  # mut:push-update"),
    ("S36", "handoff_push.sh", "push_app 2 > /dev/null; out=$PUSH_OUT  # mut:push-open",
     "true  # mut:push-open"),
    ("S38", "merge_pr.sh",
     "gh pr merge $PR --merge --match-head-commit $S || exit 1  # mut:merge",
     "exit 0  # mut:merge"),
    # R10-FLOW-MAIN-GATE (K15): the train's state classifier and its readers.
    ("merge_train-1", "merge_train.py", "names = [n for n in required if n not in NOT_GATING]",
     "names = list(required)"),
    ("merge_train-2", "merge_train.py", '        return "pending"\n', '        return "red"\n'),
    ("merge_train-3", "merge_train.py", 'return ("red" if red else "wait" if pending else "green")',
     'return ("wait" if pending else "red" if red else "green")'),
    ("merge_train-4", "merge_train.py", "    if required is None:\n        raise ValueError(",
     '    if required is None:\n        return "green", [], []\n        raise ValueError('),
    ("merge_train-5", "merge_train.py", '            elif state == "red":\n', '            elif state != "green":\n'),
    ("merge_train-6", "merge_train.py", 'in ("queued", "in_progress") and run_status == "completed"',
     'in ("queued", "in_progress")'),
    ("merge_train-7", "merge_train.py", "        self.unstale(h)\n", ""),
    ("merge_train-8", "merge_train.py", "        if reran:\n            red = self.wait_ci(",
     "        if False:\n            red = self.wait_ci("),
    ("merge_train-9", "merge_train.py", "if files and all(f in claim_files for f in files):",
     "if files and any(f in claim_files for f in files):"),
    ("merge_train-10", "merge_train.py", "    return lines[1:]\n", "    return lines\n"),
    ("merge_train-11", "merge_train.py", "t.required(pr_head=not a.main)", "t.required()"),
    # R10-FLOW-MAIN-GATE carries: V142's infra re-run, and #2577's reviewable-head dispatch refusal.
    ("merge_train-25", "merge_train.py", "                self.infra_rerun(latest_runs(runs), red)\n", ""),
    ("merge_train-26", "merge_train.py", "        if red and self.infra_rerun(", "        if False and self.infra_rerun("),
    ("merge_train-27", "merge_train.py", "        if not hit:\n", "        if not hit and not matched:\n"),
    ("merge_train-28", "merge_train.py", '[lines[i][len("FAIL "):], *lines[i + 1:end]]', '[lines[i][len("FAIL "):]]'),
    ("merge_train-29", "merge_train.py", "    if attempt != 1 or not failed:", "    if not failed:"),
    ("merge_train-30", "merge_train.py", 'if code or att.strip() != "1":', "if code:"),
    ("merge_train-31", "merge_train.py", "            if self.wall() < due:", "            if False:"),
    ("merge_train-32", "merge_train.py", "all(m and m.group(1) in infra for m in named)", "all(m for m in named)"),
    ("merge_train-33", "merge_train.py", "    if epochs:\n        return float(", "    if False:\n        return float("),
    ("bus-1", "bus.sh", '    1) die "dispatch: #$pr\'s head $h is not reviewable', '    1) : "dispatch: #$pr\'s head $h is not reviewable'),
    # card C8: a WAIT head dispatches only once its cheap checks concluded.
    ("bus-2", "bus.sh", '[ -z "$cheap" ] || die "dispatch: #$pr\'s head $h has cheap checks', 'true || die "dispatch: #$pr\'s head $h has cheap checks'),
    ("bus-3", "bus.sh", '    *) die "dispatch: cannot classify', '    *) : "dispatch: cannot classify'),
    # R10-FLY-RELAY-REVIEW-FF: push-verdict's refusals before review/<pr> moves, and the push buffer.
    ("bus-4", "bus.sh", '  why=$(carry_gate "$v") || die "push-verdict: $why"\n', ''),
    ("bus-5", "bus.sh", '  why=$(python3 -I "$ROOT/tools/audit/seat/ref_privacy.py" body-lines "$v") \\\n', '  why=$(true) \\\n'),
    ("bus-6", "bus.sh", 'git -c http.postBuffer=524288000 push -q "$REMOTE"', 'git push -q "$REMOTE"'),
    # card C4: the reviewed head is derived from verdict/<pr> when the caller names none.
    ("bus-7", "bus.sh", '    [ "$rh" != "$h" ] || die "dispatch: #$pr\'s head $h already holds a merge verdict', '    true || die "dispatch: #$pr\'s head $h already holds a merge verdict'),
    ("bus-8", "bus.sh", 'if [ -n "$holder" ] && kill -0 "$holder" 2>/dev/null; then  # mut:watchlock', 'if false; then'),
    ("bus-9", "bus.sh", '  rm -f "$b"; [ "$rc" != 1 ]  # mut:landed', '  rm -f "$b"; true'),
    ("bus-10", "bus.sh", 'if [ "$(git rev-parse "$tip^{tree}" 2>/dev/null)" = "$tree" ]; then  # mut:sametree', 'if false; then'),
    ("bus-11", "bus.sh", 'if [ -n "$holder" ] && kill -0 "$holder" 2>/dev/null; then  # mut:confirmlock', 'if false; then'),
    ("bus-12", "bus.sh", '    [ "$v" != merge ] || die "dispatch: #$pr\'s head $h already holds a merge verdict, so no second reviewer is dispatched"  # mut:mergehead', '    true'),
    ("bus-13", "bus.sh", 'if [ -n "$fixing" ]; then  # mut:autofixhold', 'if false; then'),
    ("bus-14", "bus.sh", """select(.status != "completed") | .name' 2>>"$err"); then  # mut:completedfilter""", """select(true) | .name' 2>>"$err"); then  # mut:completedfilter"""),
    ("bus-15", "bus.sh", """sed 's/^/bus: check-runs read: /' "$err" >&2; rm -f "$err"; return 1""", """rm -f "$err"; return 0"""),
    ("bus-16", "bus.sh", 'if [ -z "$holder" ] && [ "$blank" -lt "${HPO_BUS_PID_SETTLE:-10}" ]; then  # mut:pidsettle', 'if false; then'),
    # #3245 repair 2 (card C8): a cheap check whose ci.yml caller needs more than prelude.
    ("bus-17", "bus.sh", '  "tests / typing"  ', '  "pr-contract / pr-contract"\n  "tests / typing"  '),
    # P43: the pre-flight reads each pull request's destinations with its head as the extra ref
    ("queue_pre_flight-1", "queue_pre_flight.py", "extra_ref=head or None)", "extra_ref=None)"),
    # carry_audit.py check reads no roster for a verdict with no finding item (bus.sh's step grades it:
    # its scratch origin holds no roster until the carry rows plant one).
    ("carry_audit-1", "tools/audit/carry_audit.py",
     '            if not finding_rows(body, comments)[0]:\n                return report({"rows": []})', '            if False:\n                pass'),
    # Round 2: GitHub's merge under a local driver, and the reviewer's R1-R4.
    ("merge_train-12", "merge_train.py",
     '    drivers = text_merge(run)\n    if drivers is None:\n        return None\n',
     '    drivers = []\n'),
    ("merge_train-13", "merge_train.py",
     'return [x for n in names for x in ("-c", f"merge.{n}.driver=git merge-file %A %O %B")]', "return []"),
    ("merge_train-14", "merge_train.py", " or (code == 1) != (len(lines) > 1):", ":"),
    ("merge_train-15", "merge_train.py", "            if m.group(1) not in reran.values():\n",
     "            if True:\n"),
    ("merge_train-16", "merge_train.py",
     '            if runs is None:\n                self.log(f"OVERLAP:',
     '            if False:\n                self.log(f"OVERLAP:'),
    ("merge_train-17", "merge_train.py", "    if code not in (0, 1):\n        return None\n    names",
     "    if False:\n        return None\n    names"),
    ("merge_train-18", "merge_train.py", "        if drivers is None:\n            raise Stop(\"build\"",
     "        if False:\n            raise Stop(\"build\""),
    # r10-ci-layout-p2-u9a (A5): gate per check suite, success only, and GitHub's own evaluation.
    ("merge_train-19", "merge_train.py", "    if suites:\n        out[GATE] = min(", "    if False:\n        out[GATE] = min("),
    ("merge_train-20", "merge_train.py", "(GATE_GREEN if cr.get(\"name\") == GATE else GREEN)", "GREEN"),
    ("merge_train-21", "merge_train.py", "        if GATE in req:\n            self.cross_check(", "        if False:\n            self.cross_check("),
    ("merge_train-22", "merge_train.py", "    if not gates or other:\n", "    if not gates:\n"),
    ("merge_train-23", "merge_train.py", "    if commit.get(\"oid\") != head:\n", "    if False:\n"),
    ("merge_train-24", "merge_train.py", "    return sorted(set(required) | set(owed))", "    return required"),
    # R10-FLY-TRAIN-DEFAULTS part 2, round 2: `add --priority` / `--front` from the CLI into the
    # spool and the drain (P312 x P112).
    ("merge_train-34", "merge_train.py", '**({"priority": True} if a.priority else {})}', "}"),
    ("merge_train-35", "merge_train.py", '"--state-dir", a.state_dir, *rest], front=a.front)',
     '"--state-dir", a.state_dir, *rest], front=False)'),
    ("merge_train-36", "merge_train.py", '"verdict_comment", "issues", "priority")', '"verdict_comment", "issues")'),
    ("merge_train-37", "merge_train.py", "if a.priority else {})}", "if False else {})}"),
    ("merge_train-38", "merge_train.py", '(e.get("priority") or e.get("front"))', 'e.get("priority")'),
    ("merge_train-39", "merge_train.py", '{**json.loads(ln), "front": True}', "json.loads(ln)"),
    ("merge_train-40", "merge_train.py", '            entry["front"] = True\n', "            pass\n"),
    ("merge_train-41", "merge_train.py", 'key=lambda e: (not (e.get("priority") or e.get("front")), not crit(e)))',
     'key=lambda e: (not crit(e), not (e.get("priority") or e.get("front"))))'),
    # Round 3: train_add's start path orders a stopped train's spool plus the entry by drain_order.
    ("merge_train-42", "merge_train.py",
     "queue = t.drain_order([entry] + spooled + others if front else spooled + [entry] + others)  # mut:start",
     "queue = [entry] + spooled + others if front else spooled + [entry] + others  # mut:start"),
    ("merge_train-43", "merge_train.py", "return bool(tree) and tree == self.tree(tip)", "return bool(tree)"),
    ("merge_train-44", "merge_train.py", "                status, step, pf_why = t.preflight_entry(item)\n",
     '                status, step, pf_why = "PASS", "", ""\n'),
    # r10-train-merge-loop round 2: the one job-log reader (carry 2), the
    # same-tree fetch (R5), carry 19's drain, carries 14 and 15.
    ("merge_train-45", "merge_train.py",
     'logs = {j.get("id"): job_log(self.run, self.repo, j.get("id")) for j in failed}',
     'logs = {j.get("id"): (lambda c: None if c[0] else c[1])(self.run(["gh", "api", '
     'f"repos/{self.repo}/actions/jobs/{j.get(\'id\')}/logs"])) for j in failed}'),
    ("merge_train-46", "merge_train.py",
     '    if code and f"unknown flag: {ESCAPES_FLAG}" in text:\n',
     '    if False:\n'),
    ("merge_train-47", "merge_train.py",
     '        if self.run(["git", "fetch", "-q", "origin", f"verdict/{n}"])[0]:\n',
     '        if False:\n'),
    ("merge_train-48", "merge_train.py",
     "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK)",
     "READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY)"),
    ("merge_train-49", "merge_train.py",
     '        others = t.ready_batch(ready, {int(e["pr"]) for e in spooled} | {entry["pr"]})\n',
     '        others = []\n'),
    ("merge_train-50", "merge_train.py",
     "            if not self.stamp and record_pr([f.get(\"path\", \"\") for f in pr.get(\"files\") or ()]):\n",
     "            if False:\n"),
    ("merge_train-51", "merge_train.py",
     "        return HELD_FOR_STAMP if code == 0 and record_pr(o.split()) else None\n",
     "        return None\n"),
    ("merge_train-52", "merge_train.py",
     "all(stamp.record_class_paths([p]) or PROGRAMME_RECORD.match(p) for p in paths)",
     "all(stamp.record_class_paths([p]) for p in paths)"),
    ("merge_train-53", "merge_train.py",
     "        if self.stamp:\n            return None\n        code, o = self.run([\"gh\", \"pr\", \"view\"",
     "        code, o = self.run([\"gh\", \"pr\", \"view\""),
    ("merge_train-54", "merge_train.py",
     '        log = job_log(train.run, train.repo, c.get("id"))\n',
     '        log = train.run(["gh", "api", f"repos/{train.repo}/actions/jobs/{c.get(\'id\')}/logs"])[1]\n'),
    ("merge_train-55", "merge_train.py",
     'scripts |= set(FAILED_SCRIPT.findall(job_log(self.run, self.repo, c["id"]) or ""))',
     'scripts |= set(FAILED_SCRIPT.findall(self.run(["gh", "api", f"repos/{self.repo}/actions/jobs/{c[\'id\']}/logs"])[1]))'),
    # r10-ci-layout-p2-u9a: the merge-main bot's pin chain under ci.yml's names.
    ("merge_main_bot-1", "tools/pr/merge_main_bot.py", 'PIN_CHAIN = re.compile(r"^tests / (?:',
     'PIN_CHAIN = re.compile(r"^(?:'),
    # R10-FLOW-JIDOKA (p2): prepr.sh's ref_privacy step, wave-script trigger, D6
    # claims register (6g), body-push figure lint and --fill-red. prepr-9 and
    # prepr-10 plant in another file; STEP_OF names the step that grades them.
    # prepr-10 is the import 6g's comparison must not need: on a python3 with
    # no voluptuous (CI's) it also reddens the text-keyed refusal arms.
    ("prepr-1", "tools/pr/prepr.sh",
     'PRIVACY_LINE=$(privacy_line)\nstep "ref privacy" $? "$PRIVACY_LINE"\n',
     'PRIVACY_LINE=""\nstep "ref privacy" 0 "$PRIVACY_LINE"\n'),
    ("prepr-2", "tools/pr/prepr.sh",
     'echo "REFUSE ref_privacy: $vline"; fi\n  [ "$r" -ne 0 ] || r=$vr\n',
     'echo "REFUSE ref_privacy: $vline"; fi\n'),
    ("prepr-3", "tools/pr/prepr.sh",
     "groups.json\ndev/governance/roles/*.md\ndev/governance/dimensions/*.md'\n", "groups.json'\n"),
    ("prepr-4", "tools/pr/prepr.sh",
     '  CLAIMS_REG=$(claims_reg_line "$CR.paths" "$CR")\n  case $? in\n',
     '  CLAIMS_REG=""; (exit 3)\n  case $? in\n'),
    ("prepr-5", "tools/pr/prepr.sh",
     '  for f in claims.json claims.md; do cmp -s "$2/.was/$f" "$d/$f" || stale="$stale $f"; done\n', ''),
    ("prepr-6", "tools/pr/prepr.sh",
     'echo "REFUSE figures: $(tail -1 <<<"$fout")"; fi\n  [ "$r" -ne 0 ] || r=$fr\n',
     'echo "REFUSE figures: $(tail -1 <<<"$fout")"; fi\n'),
    ("prepr-7", "tools/pr/prepr.sh",
     '  case "$sec" in *mutation*) echo "\\`## Red checks\\` already names mutation; nothing written"; return 3 ;; esac\n', ''),
    ("prepr-8", "tools/pr/prepr.sh",
     '  [ "$n" -gt 0 ] || { echo "the diff adds no unpinned mutation site; nothing written"; return 3; }\n', ''),
    ("prepr-9", "tools/audit/seat/body_push.sh",
     '  (cd "$ROOT" && bash "$HERE/../../pr/prepr.sh" --fill-red "$ABS")\n', ''),
    ("prepr-10", "tests/harness_headers.py",
     'sys.path.insert(0, "tests")\n', 'sys.path.insert(0, "tests")\nfrom harness import Results\n'),
    # R10-FLOW-JIDOKA (p2, round 3): 6g copies only what the generator reads,
    # so a renamed entry must refuse the copy; and --fill-red asks the
    # predictor one arm. prepr-12 plants in ci_predict.py; STEP_OF names the
    # step that grades it.
    ("prepr-11", "tools/pr/prepr.sh",
     "CLAIMS_INPUTS='README.md\nDISCLAIMER.md\nLICENSE\nNOTICE\n",
     "CLAIMS_INPUTS='README.md\nDISCLAIMER.md\nLICENSE\nNOTICE_MOVED\n"),
    ("prepr-12", "tools/pr/ci_predict.py",
     '"left-inert", "mutation", "self-test-reads",',
     '"left-inert", "self-test-reads",'),
    # R10-ORCH-REVIEW-PACKET (P229, P256): the handoff-not-applied signal, the
    # handoff refusals and body_push's call of them; body_push-1/2 are graded by
    # prepr's self-test (STEP_OF), which drives body_push.
    ("review_packet-own", "review_packet.py", "    this_pr, note = own_pr(open_prs, topic, is_ancestor)  # mut:ownpr", "    this_pr, note = 0, None"),
    ("review_packet-1", "review_packet.py",
     "return None if is_ancestor(tip, head) else", "return None if not is_ancestor(tip, head) else"),
    ("review_packet-2", "review_packet.py",
     "        refusals.append(f\"handoff-not-applied: {facts['handoff']}\")\n", "        pass\n"),
    ("review_packet-3", "review_packet.py",
     "if not re.search(rf\"\\bcarry", "if False and re.search(rf\"\\bcarry"),
    ("review_packet-4", "review_packet.py",
     '[t, t[:-len("-pr")]] if t.endswith("-pr") else [t]', "[t]"),
    ("review_packet-5", "review_packet.py",
     '    out += [f"hot-file: {w}" for w in hot]\n', ""),
    # R10-ORCH-REVIEW-PACKET carries 10/13 (#2962's red paths), 11 (head-note repair), 9 (closing self-audit).
    ("review_packet-6", "review_packet.py", '"--paths-file", str(pf), ', ""),
    ("review_packet-7", "review_packet.py", '"--existing-file", str(ef),', '"--base", base,'),
    ("review_packet-8", "review_packet.py", '"--diff-filter=a", ', ""),
    ("review_packet-9", "review_packet.py", 'if rc and re.search(r"ERROR', 'if False and rc and re.search(r"ERROR'),
    ("review_packet-10", "review_packet.py", '    if not branch:\n        return ""\n', '    if False:\n        return ""\n'),
    ("review_packet-11", "review_packet.py", '"## Before you return the verdict (P275)",', '"## Close",'),
    # R10-ORCH-REVIEW-PACKET carry 12 (L5): the carry-landed signal's two tests and its handoff arm.
    ("review_packet-12", "review_packet.py", "        if not on_roster(sha):\n", "        if False:\n"),
    ("review_packet-13", "review_packet.py", "        elif carries_at(sha) < n:\n", "        elif False:\n"),
    ("review_packet-14", "review_packet.py", "    return out + (unlanded or [])", "    return out"),
    ("review_packet-15", "review_packet.py", '    refusals += facts.get("unlanded", [])\n', ""),
    ("body_push-1", "tools/audit/seat/body_push.sh",
     '  if [ "$prc" = 1 ]; then\n    echo "body_push: the review packet refuses',
     '  if false; then\n    echo "body_push: the review packet refuses'),
    ("body_push-2", "tools/audit/seat/body_push.sh",
     '  if [ "$prc" = 1 ]; then\n    echo "body_push: the review packet refuses',
     '  if [ "$prc" != 0 ]; then\n    echo "body_push: the review packet refuses'),
    # R10-FLOW-BODY-ONLY carry 13 (V147): a PR body names its code head; graded by prepr's self-test
    ("body_push-3", "tools/audit/seat/body_push.sh", '[ -z "$HREF" ] || MSG=', '[ -n "$HREF" ] || MSG='),
    ("body_push-4", "tools/audit/seat/body_push.sh", '  if [ "$lrc" = 1 ]; then  # mut:landed', '  if false; then'),
    # #3245 round 2's block: the identity guard outranks head-stale. body_push-5 drops the
    # guard; body_push-6 re-plants the reviewed head's order (a ## Head check before the
    # guard). Both are graded by ref_privacy's self-test (STEP_OF), whose fixture body names no ## Head.
    ("body_push-5", "tools/audit/seat/body_push.sh",
     '  python3 -I "$HERE/ref_privacy.py" guard --ref "handoff/$TOPIC"',
     '  true || python3 -I "$HERE/ref_privacy.py" guard --ref "handoff/$TOPIC"'),
    ("body_push-6", "tools/audit/seat/body_push.sh",
     '  ABS=$(cd "$(dirname "$BODY")" && pwd)/$(basename "$BODY")\n',
     '  ABS=$(cd "$(dirname "$BODY")" && pwd)/$(basename "$BODY")\n'
     '  case $(awk \'/^## Head[[:space:]]*$/ { f = 1; next } /^## / { f = 0 } f\' "$BODY") in *"$HREF"*) ;; *) exit 1 ;; esac\n'),
    # #2853's review: the class the copy enumeration missed is a link to an
    # in-tree file it does not name. prepr-11 renames a LISTED entry (the
    # pathspec arm); prepr-13 stops the copy taking the generator's own link
    # targets, which the unlisted-target arm grades.
    ("prepr-13", "tools/pr/prepr.sh",
     '    done < <(cd "$2" && python3 -I "$CLAIMS_GEN" --print-link-targets 2>/dev/null)\n',
     '    done < /dev/null\n'),
    # r10-ci-layout-p2-u9a (B3): the stamp reads the push gate; Tests is the pre-umbrella fallback only.
    ("stamp-1", "tools/release/stamp.py", "    if not ci:\n        return None\n", "    return None\n"),
    ("stamp-2", "tools/release/stamp.py", 'concl = g[0].get("conclusion") if g else', 'concl = r.get("conclusion") if g else'),
    # R10-FLOW-RECORD-PITCH round 2: rule "flush" -- nothing owed dispatches nothing; the default path flushes.
    ("stamp-3", "tools/release/stamp.py", '    if not owed:\n        return [], "record flush: nothing owed',
     '    if False:\n        return [], "record flush: nothing owed'),
    ("stamp-4", "tools/release/stamp.py", "owed = [] if args.no_flush else owed_rows(last_tag)", "owed = []"),
    ("merge_pr-1", "merge_pr.sh", 'python3 -I "$PWD/tools/audit/seat/merge_train.py" unstale', "true"),
    ("orchestrator_tick-1", "orchestrator_tick.py", "req_bad = mt.classify(latest, req)[2]", "req_bad = red"),
    ("orchestrator_tick-2", "orchestrator_tick.py", "            if req_red:\n", "            if False:\n"),
    ("orchestrator_tick-3", "orchestrator_tick.py", "mt.dirty_repair(files, CLAIM_FILES) if files else",
     '"absorb main locally with the claimnotes driver" if files else'),
    ("orchestrator_tick-4", "orchestrator_tick.py", 'getattr(self, "_req_pr", None) or required', "required"),
    # r10-ci-layout-p2-u9a: a unit's red under the gate ruleset is REQUIRED (DESIGN-P2 9 item 11).
    ("orchestrator_tick-5", "orchestrator_tick.py", "gating = mt.gating_names(req) or []", "gating = req or []"),
    # r10-hotfix-nonrequired-reds-2: `RED unanswered` reads only the owed set (merge_train owed-reds');
    # -6 drops the filter, -7 gating_names, -8 judged, -9 the unreadable-set fallback (every red).
    ("orchestrator_tick-6", "orchestrator_tick.py", "owed_red = [r for r in red if r in owed]", "owed_red = red"),
    ("orchestrator_tick-7", "orchestrator_tick.py", "owed = mt.judged(mt.gating_names(req)) if", "owed = mt.judged(req) if"),
    ("orchestrator_tick-8", "orchestrator_tick.py", "owed = mt.judged(mt.gating_names(req)) if", "owed = mt.gating_names(req) if"),
    ("orchestrator_tick-9", "orchestrator_tick.py", "if req is not None else red\n", "if req is not None else []\n"),
    # r10-ci-layout-p2a-up: the namespace guard, the rate-limit refusal, the owner check and the explicit --repo.
    ("ci_probe-1", "ci_probe.py", 'REF_RE = re.compile(r"^ci-probe/', 'REF_RE = re.compile(r"^(ci-)?probe/'),
    ("ci_probe-2", "ci_probe.py", "if frac < MIN_REMAINING:", "if frac < 0:"),
    ("ci_probe-3", "ci_probe.py", "if login != OWNER:", 'if login == "":'),
    ("ci_probe-4", "ci_probe.py", "if repo != REPO:", "if False:"),
    # route B (P2a): git owns the SHA shape; the exact-name test and review's re-check after the fetch.
    ("ci_probe-5", "ci_probe.py", "return r.returncode == 0 and r.stdout.strip() == sha", "return r.returncode == 0"),
    ("ci_probe-6", "ci_probe.py", "            self.fetch(self.remote, self.num(pr))\n        if not self.commit(sha):\n",
     "            self.fetch(self.remote, self.num(pr))\n        if False:\n"),
    ("ci_probe-7", "ci_probe.py", "        if not self.commit(sha):\n            raise Refuse(f\"'{sha}' is not the full SHA",
     "        if False:\n            raise Refuse(f\"'{sha}' is not the full SHA"),
    # r10-ci-layout-p2b U6: the three added writes. -8/-9 the SARIF's commit and category shapes, -10 its ref,
    # -11 the dismissal reason list, -12 the dismissal comment's host-path refusal, -13 the disable endpoint,
    # -14 the workflow-name guard of workflow-disable alone (dispatch's twin guard is untouched).
    ("ci_probe-8", "ci_probe.py", "        if not SHA_RE.match(commit):\n", "        if False:\n"),
    ("ci_probe-9", "ci_probe.py", "        if not CATEGORY_RE.match(category):\n", "        if False:\n"),
    ("ci_probe-10", "ci_probe.py", '"ref": f"refs/pull/{self.num(pr)}/merge"', '"ref": "refs/heads/main"'),
    ("ci_probe-11", "ci_probe.py", "        if reason not in DISMISS_REASONS:\n", "        if False:\n"),
    ("ci_probe-12", "ci_probe.py", "        why = ref_privacy.body_refusal(comment)\n", "        why = None\n"),
    ("ci_probe-13", "ci_probe.py", 'self.r(f"actions/workflows/{workflow}/disable")', 'self.r(f"actions/workflows/{workflow}/enable")'),
    ("ci_probe-14", "ci_probe.py", "def do_workflow_disable(self, workflow: str) -> str:\n        if not re.match(",
     "def do_workflow_disable(self, workflow: str) -> str:\n        if False and re.match("),
    # r10-flow-body-patch: retry exhaustion of the read-back never reports the body patched.
    ("body_patch-1", "body_patch.sh",
     '[ "$rbok" = 1 ] || die "#$pr could not be read back',
     '[ "$rbok" = 1 ] || : "#$pr could not be read back'),
    # R10-FLOW-TOOLKIT-MEASURE: the path walk, the per-run cache, the absorb count, the record split.
    ("ci_critpath-1", "ci_critpath.py", "n = max(live, key=lambda x: ends[x])", "n = min(live, key=lambda x: ends[x])"),
    ("ci_critpath-2", "ci_critpath.py", "        if f.exists():\n", "        if False:\n"),
    ("ci_critpath-3", "ci_critpath.py", 'q = "".join(f"&{k}={v}" for k, v in (("event", event), ("branch", branch)) if v)',
     'q = ""'),
    ("ci_critpath-4", "ci_critpath.py", "p.stdout if p.returncode == 0\n", "p.stdout if False\n"),
    ("flow_metrics-1", "flow_metrics.py", "n += any(p in mainline for p in line.split())", "n += 0"),
    ("flow_metrics-2", "flow_metrics.py", 'fixes = [m for m in ms if not m["branch"].startswith(record)]',
     "fixes = list(ms)"),
    # r10-ci-layout P2a U9c: the ruleset cut-over instrument lives in tools/ci/,
    # so its file is named from the repository root. -1 skips the read-back's
    # second half, -2 its first, -3 the staged-hash precondition.
    ("ruleset_cutover-1", "tools/ci/ruleset_cutover.py",
     "    if without_checks(after) != without_checks(six(rollback)):", "    if False:"),
    ("ruleset_cutover-2", "tools/ci/ruleset_cutover.py",
     "    if put != want or contexts(after) != NEW_CHECKS:", "    if False:"),
    ("ruleset_cutover-3", "tools/ci/ruleset_cutover.py",
     'out.append(("staged-hash", a == b,', 'out.append(("staged-hash", True,'),
    # R10-FLOW-RELAY-HOLD: the handoff arm's hold file, one mutant per arm
    ("cloud_relay-1", "cloud_relay.sh", 'if grep -qxF "$pr" <<< "$held_prs"; then',
     'if ! grep -qxF "$pr" <<< "$held_prs"; then'),
    ("cloud_relay-2", "cloud_relay.sh", 'held_prs=$(hold_list) || {', 'held_prs=$(hold_list || true) || {'),
    ("cloud_relay-3", "cloud_relay.sh", "*[!0-9]*|0*) echo \"cloud_relay: refused: malformed hold file $f: '$l'",
     "0*) echo \"cloud_relay: refused: malformed hold file $f: '$l'"),
    ("cloud_relay-4", "cloud_relay.sh", 'if grep -qxF "$pr" <<< "$held_prs"; then',
     'if grep -qF "$pr" <<< "$held_prs"; then'),
    ("cloud_relay-5", "cloud_relay.sh", 'while IFS= read -r l || [ -n "$l" ]; do', 'while IFS= read -r l; do'),
    ("cloud_relay-6", "cloud_relay.sh",
     'level_line handoff-hold-malformed "$(hold_file)" - >> "$state/cloud-level-hold.$$"; level_set',
     'level_set'),
    ("cloud_relay-7", "cloud_relay.sh", '  held) shift; held "$@"; exit $?;;\n', ''),
    # the two orderings the hold is a design choice of: after the contained test, before the failed ledger
    # (the freeze now sits between hold and ledger, so the mutant puts a silent ledger test first)
    ("cloud_relay-8", "cloud_relay.sh", "    " + _HOLD, "    " + _FAILED + "    " + _HOLD),
    ("cloud_relay-9", "cloud_relay.sh", "    " + _CONTAINED, "    " + _HOLD + "    " + _CONTAINED),
    # the refusal is a level (#2547): the pre-merge event-log line, and a level never cleared
    ("cloud_relay-10", "cloud_relay.sh",
     'level_line handoff-hold-malformed "$(hold_file)" - >> "$state/cloud-level-hold.$$"; level_set',
     'logline OWED "handoff-hold-malformed $(hold_file)"; level_set'),
    ("cloud_relay-11", "cloud_relay.sh",
     'return 2; }\n  level_set handoff-hold-malformed "$state/cloud-level-hold.$$"\n',
     'return 2; }\n  rm -f "$state/cloud-level-hold.$$"\n'),
    # R10-FLY-RELAY-REVIEW-FF: the confirm arm (P-O), the non-fast-forward re-apply, the remote tip,
    # the probe arm's transient retry and its owed refusal
    ("cloud_relay-12", "cloud_relay.sh", '[ -z "${CONFIRM:-}" ] || confirm_arm; ', ''),
    ("cloud_relay-13", "cloud_relay.sh", 'if grep -qxF "$pr $tree" "$bus/posted-signed" 2>/dev/null || ! grep', 'if ! grep'),
    ("cloud_relay-14", "cloud_relay.sh", 'if [ "${n:-0}" -ge "$max" ]; then', 'if false; then'),
    ("cloud_relay-15", "cloud_relay.sh", 'if ! awk -v p="$pr" -v h="$head" -v n="$nonce"', 'if false && ! awk -v p="$pr" -v h="$head" -v n="$nonce"'),
    ("cloud_relay-16", "cloud_relay.sh", "grep -Eq 'non-fast-forward|fetch first' \"$d/push.err\" || return 1", 'return 1'),
    ("cloud_relay-17", "cloud_relay.sh", 'if tip=$(review_tip "$pr") && [ -n "$tip" ] && [ "$(git rev-parse "$tip^{tree}")" = "$wt" ]; then\n      echo',
     'if false; then\n      echo'),
    ("cloud_relay-18", "cloud_relay.sh", '= "$wt" ] && sha2=$tip', '= "$wt" ] && sha2=$(printf \'%s\\n\' "$out" | awk \'END { print $NF }\')'),
    ("cloud_relay-19", "cloud_relay.sh", 'if [ $rc = 2 ] || [ "$n" -ge "$max" ]; then', 'if true; then'),
    ("cloud_relay-20", "cloud_relay.sh", 'level_line probe-refused "$ref" "$sha" "$why" >> "$state/cloud-level-refused.$$"; echo', 'echo'),
    ("cloud_relay-21", "cloud_relay.sh", '"confirm failed: $(last_line "$out")"', '"confirm failed"'),
    # R10-FLOW-ROSTER-FREEZE (a): the freeze dropped, each of its reads, the release, its level
    ("cloud_relay-22", "cloud_relay.sh", '    if [ -z "$bonly" ] && ! grep -qxF "$pr" <<< "$released" && why=$(review_freeze',
     '    if [ -z "$bonly" ] && false && ! grep -qxF "$pr" <<< "$released" && why=$(review_freeze'),
    ("cloud_relay-23", "cloud_relay.sh", '    case $v in "merge $2") echo VERDICT; return 0;; "blocked $2") return 1;; esac\n', ''),
    ("cloud_relay-24", "cloud_relay.sh", '"blocked $2") return 1;; esac', 'esac'),
    # P288 (#3065) left the dispatch record the freeze's only read: 25 drops its head test; the
    # worktree arm 26 mutated is gone, and #3065's cloud_relay-39 pins its absence.
    ("cloud_relay-25", "cloud_relay.sh", "  v=$(awk -v p=\"$1\" -v h=\"$2\" '$1 == p && $2 == h { n = $4;",
     "  v=$(awk -v p=\"$1\" -v h=\"$2\" '$1 == p { n = $4;"),
    ("cloud_relay-27", "cloud_relay.sh", '    if [ -z "$bonly" ] && ! grep -qxF "$pr" <<< "$released" && why', '    if [ -z "$bonly" ] && why'),
    ("cloud_relay-28", "cloud_relay.sh",
     'level_line handoff-held "refs/heads/handoff/$topic" "$hs" "#$pr $why" >> "$state/cloud-level-held.$$"; continue',
     'continue'),
    ("cloud_relay-34", "cloud_relay.sh", '|| { echo UNREAD; return 0; }', '|| { return 1; }'),
    # R10-FLOW-BODY-ONLY carry 13 (V147): the stale-body refusal, and a failed update's reason
    ("cloud_relay-35", "cloud_relay.sh", 'if [ -n "$code" ] && [ "$code" != "$hs" ]; then', 'if false; then'),
    ("cloud_relay-36", "cloud_relay.sh",
     'level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; rm -rf',
     'level_line handoff-update "refs/heads/handoff/$topic" "$hs" >> "$state/cloud-level-update.$$"; rm -rf'),
    ("cloud_relay-37", "cloud_relay.sh", 'why=$(grep REFUSE "$bd/update.out" | tail -n 1); [ -n "$why" ] ||', 'why=; [ -n "$why" ] ||'),
    ("cloud_relay-38", "cloud_relay.sh", 'END { print w }\' "$f.why" 2>/dev/null)', 'END { print w }\' /dev/null)'),
    # R10-FLOW-BODY-ONLY part (c), ids 50-57 (39-49 are #3065's): a contained head's new body is applied body-only, once per body
    # move, never on the seeding pass; a failed one is keyed on the body sha; #3037's review
    # survivors M2 (the first REFUSE line read as the last) and M5 (no replay of the update's output).
    ("cloud_relay-50", "cloud_relay.sh", '      grep -qxF "$topic $bs" "$bf" && continue\n', '      false && continue\n'),
    ("cloud_relay-51", "cloud_relay.sh", '[ -z "$seed" ] || { echo "$topic $bs" >> "$bf"; continue; }', ':'),
    ("cloud_relay-52", "cloud_relay.sh", '"$([ -n "$bonly" ] && echo - || echo "$hs")"', '"$hs"'),
    ("cloud_relay-53", "cloud_relay.sh", 'why=$(grep REFUSE "$bd/update.out" | tail -n 1);', 'why=$(grep REFUSE "$bd/update.out" | head -n 1);'),
    ("cloud_relay-54", "cloud_relay.sh", '    cat "$bd/update.out" >&2\n', ''),
    ("cloud_relay-55", "cloud_relay.sh", '[ -z "$bonly" ] || key="$key $bs"', ':'),
    ("cloud_relay-56", "cloud_relay.sh", 'rm -rf "$bd"; echo "$topic $bs" >> "$bf"  #', 'rm -rf "$bd"  #'),
    # #3089 review mutant B: a body-only move is not held by the review freeze
    ("cloud_relay-57", "cloud_relay.sh", 'if [ -z "$bonly" ] && ! grep -qxF "$pr" <<< "$released" && why=', 'if true && ! grep -qxF "$pr" <<< "$released" && why='),
    # #3089 review round 2: the body-only move no longer tells update_pr.sh to keep the head
    ("cloud_relay-58", "cloud_relay.sh", '    HPO_UPDATE_BODY_ONLY=$bonly pr_own_group', '    pr_own_group'),
    # R10-UPDATE-PR-SIGNALS (#2549): the update in the loop's own process group again
    ("cloud_relay-29", "cloud_relay.sh", '$bonly pr_own_group "${upd[@]}" "$br"', '$bonly "${upd[@]}" "$br"'),
    # R10-UPDATE-PR-SIGNALS carry 6 (P163): the STUCK andon's age, its bound, its held test, its wiring
    ("cloud_relay-30", "cloud_relay.sh", '    run, start = int(w[0]), int(w[2])\n',
     '    run, start = int(w[0]), int(os.fstat(f.fileno()).st_mtime)\n'),
    ("cloud_relay-31", "cloud_relay.sh", '  if now - start <= lim: continue\n', ''),
    ("cloud_relay-32", "cloud_relay.sh", '  if not held(f): continue\n', ''),
    ("cloud_relay-33", "cloud_relay.sh", 'confirm_arm; stuck_arm; noreturn_arm; [ -z "$loop" ]', 'confirm_arm; noreturn_arm; [ -z "$loop" ]'),
    # R10-FLY-RELAY-REVIEW-FF P288: the worktree arm restored holds the #2953 shape again;
    # the evidence dropped from the HELD line fails its row.
    ("cloud_relay-39", "cloud_relay.sh", '  [ -n "$v" ] || return 1\n  echo "REVIEW dispatch=',
     '  [ -n "$v" ] || git worktree list --porcelain | awk -v h="$2" \'$1 == "HEAD" { at = ($2 == h) } $1 == "detached" && at { f = 1 } END { exit !f }\' || return 1\n  echo "REVIEW dispatch='),
    ("cloud_relay-40", "cloud_relay.sh", '#$pr $hs${why#"${why%% *}"} (head', '#$pr $hs (head'),
    # P283: the relay's own checkout's update_pr.sh again; no dirty test; no busy test; no levelling.
    # P-E: the no-return line: its age window, its moved test, its wiring into the pass
    ("cloud_relay-45", "cloud_relay.sh", '[ "$age" -gt "$lim" ] && [ "$age" -le "$win" ] || continue  # mut:noreturnage', '[ "$age" -le "$win" ] || continue'),
    ("cloud_relay-46", "cloud_relay.sh", '-gt "$t" ] && { moved=1; break; }  # mut:noreturnmoved', '-gt "$t" ] && { break; }'),
    ("cloud_relay-47", "cloud_relay.sh", 'stuck_arm; noreturn_arm; [ -z "$loop" ]', 'stuck_arm; [ -z "$loop" ]'),
    ("cloud_relay-48", "cloud_relay.sh", '[ "$age" -gt "$lim" ] && [ "$age" -le "$win" ] || continue  # mut:noreturnage', '[ "$age" -gt "$lim" ] || continue'),
    # P332: the confirm arm's skip of a review on a PR that is not open
    ("cloud_relay-49", "cloud_relay.sh", 'if [ -n "$open" ] && ! grep -qxF "$pr" <<< "$open"; then  # mut:closedskip', 'if false; then'),
    ("cloud_relay-41", "cloud_relay.sh", 'upd=(bash "$why/update_pr.sh")  # mut:toolsseat', 'upd=(bash "$HERE/update_pr.sh")'),
    ("cloud_relay-42", "cloud_relay.sh", 'if [ -n "$(git -C "$tw" status --porcelain --untracked-files=no 2>/dev/null)" ]; then', 'if false; then'),
    ("cloud_relay-43", "cloud_relay.sh", 'if [ -n "$o" ] && kill -0 "$o" 2>/dev/null; then echo', 'if false; then echo'),
    ("cloud_relay-44", "cloud_relay.sh", '  git -C "$tw" checkout -q --detach origin/main 2>/dev/null \\\n', '  true \\\n'),
    # R10-DISPATCH-AT-HANDOFF part 2: Carry 0 (the handoff reviewer, its re-key and its held verdict), Carry 4
    # (the generated brief lines), Carry 8 (the roster-read model), Carry 11 (the Dependabot commit list).
    ("cloud_dispatch-21", "cloud_dispatch.py", 'if role == "reviewer" and (carry_only or record_pr):', "if False:"),
    ("cloud_dispatch-22", "cloud_dispatch.py", "    if fixer and roster is not None:  # the generated lines, after everything the roster wrote", "    if False:"),
    ("cloud_dispatch-23", "cloud_dispatch.py", "        at_handoff = not pr\n", "        at_handoff = False\n"),
    # R11-DISPATCH-STOP-TEXT: each role's stop sentence and the design routes that read the design roles' stops.
    ("cloud_dispatch-24", "cloud_dispatch.py", 'return first if first.startswith("Design blocked:") else ""', 'return ""'),
    ("cloud_dispatch-25", "cloud_dispatch.py", "return sum(not verdict_first(repo_dir, c).endswith(SEAT_REFUSED) for c in shas)",
     "return len(shas)"),
    ("cloud_dispatch-26", "cloud_dispatch.py", 'if role == "designer" and verdict[1].endswith(SEAT_REFUSED):', "if False:"),
    ("cloud_dispatch-27", "cloud_dispatch.py", '"body), repair the body as the refusal line names and re-run `body_push.sh`, "', '"body), "'),
    ("cloud_dispatch-28", "cloud_dispatch.py", 'KERNELS_LINE + " " + FOREGROUND_LINE)', "KERNELS_LINE)"),
    ("cloud_dispatch-29", "cloud_dispatch.py", '"not print your commit. " + FOREGROUND_LINE)', '"not print your commit.")'),
    ("cloud_dispatch-30", "cloud_dispatch.py", '"`PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so "',
     '"rather than stopping, and say so "'),
    ("cloud_dispatch-31", "cloud_dispatch.py", 'f"{STOP_CHANNEL}.")', '"report it in your result instead.")'),
    ("cloud_dispatch-32", "cloud_dispatch.py", '    _git(repo_dir, "fetch", "-q", "origin", sha)\n    r = subprocess.run(["git", "-C", repo_dir, "show", f"{sha}:design.md"]',
     '    r = subprocess.run(["git", "-C", repo_dir, "show", f"{sha}:design.md"]'),
    ("bus-16", "bus.sh", '  [ "$tip" = "$h" ] || die "dispatch-handoff: handoff/$t is at ${tip:-nothing}, not $h; a reviewer is dispatched at the handoff tip"  # mut:handofftip', "  true"),
    ("bus-17", "bus.sh", """  if awk -v k="topic:$t $h " 'index($0, k) == 1 { f = 1 } END { exit !f }' "$S/dispatched" 2>/dev/null; then  # mut:handoffdup""", "  if false; then"),
    ("bus-18", "bus.sh", """  done < <(awk -v k="topic:$t " 'index($0, k) == 1' "$S/dispatched" 2>/dev/null)  # mut:rekeyfilter""", "  done < /dev/null"),
    ("bus-19", "bus.sh", """  rec=$(awk -v n="$n" '$4 == n && $1 !~ /^topic:/ { print $1, $2; exit }' "$S/dispatched" 2>/dev/null)  # mut:bindtopic""", """  rec=$(awk -v n="$n" '$4 == n { print $1, $2; exit }' "$S/dispatched" 2>/dev/null)"""),
    ("cloud_relay-50", "cloud_relay.sh", """  [ -z "$topic" ] || { key=$topic; ref=refs/heads/probe/revt-$topic-$(printf '%s' "$nonce" | cut -c1-8); }  # mut:relaytopic""", "  true"),
    ("cloud_relay-51", "cloud_relay.sh", '  if [ -z "$pr" ]; then  # mut:topicheld', "  if false; then"),
    ("cloud_relay-52", "cloud_relay.sh", '  if [ "$rc" != 0 ]; then  # mut:topiccarry', "  if false; then"),
    ("body_patch-2", "body_patch.sh", '    args+=(--commits-file "$d/commits") # mut:commitsarg', "    :"),
    ("cloud_relay-53", "cloud_relay.sh", """  if grep -q '^pending-ci: ' "$d/verdict.md"; then  # mut:pendingci""", "  if false; then"),
    ("cloud_relay-54", "cloud_relay.sh", """    [ "$live" = "$head" ] || { die "the head moved under a pending-ci draft: drafted at $head, #$pr is at $live; it is not posted, and the PR is re-dispatched at its head"; return; }  # mut:pendinghead""", "    true"),
    ("ledger-1", "ledger.py", '"confirm-owed": "derived", "push-stuck": "derived",', '"confirm-owed": "derived",'),
    ("pr_args-1", "pr_args.sh", 'p = os.getppid(); start = int(time.time())', 'p = os.getppid(); start = 0'),
    # R10-FLOW-BODY-ONLY parts (a) and (b), graded by update_pr.sh's step (pr_args.sh's fixture):
    # main merged only when DIRTY or conflicting; an unmoved head is re-bodied with no push.
    ("update_pr-1", "update_pr.sh", 'git merge-tree --write-tree origin/main HEAD >/dev/null 2>&1 || MAIN=1', 'MAIN=1'),
    ("update_pr-2", "update_pr.sh", '[ "$ST" != DIRTY ] || MAIN=1', ':'),
    ("update_pr-3", "update_pr.sh", 'if [ "$H" = "$LIVE" ]; then', 'if false; then'),
    ("update_pr-4", "update_pr.sh", 'git merge-base --is-ancestor "$HT" "$H" || pr_refuse', 'true || pr_refuse'),
    ("update_pr-5", "update_pr.sh", '[ "$rc" = 0 ] || pr_refuse "body-only:', 'true || pr_refuse "body-only:'),
    # #3089 review mutant A: merge-tree's conflict merges main when gh does not say DIRTY
    ("update_pr-6", "update_pr.sh", 'git merge-tree --write-tree origin/main HEAD >/dev/null 2>&1 || MAIN=1', 'git merge-tree --write-tree origin/main HEAD >/dev/null 2>&1 || :'),
    # #3089 review round 2: a relay body-only run that would move the head (DIRTY merge, added row) refuses
    ("update_pr-7", "update_pr.sh", '[ -z "${HPO_UPDATE_BODY_ONLY:-}" ] || [ "$H" = "$LIVE" ] || pr_refuse', 'true || pr_refuse'),
    ("tick_loop-3", "tick_loop.sh", 'pass --confirm </dev/null', 'pass </dev/null'),
    # r10-flow-andon: ids are per file (tick_loop-N, heartbeat-N), never a new S number.
    ("tick_loop-1", "tick_loop.sh", '  timeout 60 bash "${HPO_TICK_HEARTBEAT:-$HERE/heartbeat.sh}" --once --message "TICK-PASS $now relay=$rrc tick=$trc"  # mut:heartbeat\n', ""),
    ("tick_loop-2", "tick_loop.sh", '[ $? = 0 ] || echo "HEARTBEAT NOT PUSHED: heartbeat.sh did not finish cleanly"', "true"),
    # R10-FLY-RELAY-REVIEW-FF P14: the freshness check, one mutant per self-test row.
    ("tick_loop-4", "tick_loop.sh", 'behind_count "$top" "${CODE_PATHS[@]}")', 'behind_count "$top" .)'),
    ("tick_loop-5", "tick_loop.sh", '[ "$behind" -gt "$bound" ] || [ "$self" -gt 0 ] || return 0  # mut:bound', 'true'),
    ("tick_loop-6", "tick_loop.sh", 'elif ! python3 -I -c "$LOCK_FREE" "$1.relay.lock"; then', 'elif false; then'),
    ("tick_loop-7", "tick_loop.sh", 'elif [ -n "$(git -C "$top" status --porcelain --untracked-files=no)" ]; then', 'elif false; then'),
    ("tick_loop-8", "tick_loop.sh", 'git -C "$top" show origin/main:tools/audit/seat/tick_loop.sh | bash -n 2>/dev/null', 'true'),
    ("tick_loop-9", "tick_loop.sh", '    HPO_TICK_RESTARTED=1 exec bash "$top/tools/audit/seat/tick_loop.sh" "${ARGV[@]}"  # mut:exec\n', ''),
    ("tick_loop-10", "tick_loop.sh", '  if [ -n "$stale" ]; then\n    rrc=stale', '  if false; then\n    rrc=stale'),
    ("tick_loop-11", "tick_loop.sh", 'if [ -n "${HPO_TICK_RESTARTED:-}" ]; then why=', 'if false; then why='),
    ("heartbeat-1", "heartbeat.sh", 'git -C "$HERE" push -q --no-verify -f "$remote"', 'git -C "$HERE" push -q --no-verify "$remote"'),
    ("heartbeat-2", "heartbeat.sh", '  if [ "$age" -gt "$max" ]; then', '  if [ "$age" -gt $((max * 100)) ]; then'),
    ("heartbeat-3", "heartbeat.sh", '|| { echo "HEARTBEAT NOT PUSHED: $(printf', '|| { echo "$(printf'),
    ("heartbeat-4", "heartbeat.sh", '  python3 -I "$HERE/ref_privacy.py" guard --ref "$REF" --message "$msg" >/dev/null 2>&1 \\\n',
     '  true \\\n'),
    # R10-CI-LAYOUT P2a U0a: tools/ci/, named repo-relative (a file with a `/`); the
    # steps that run their self-tests are P2a's glue, so these run once it is wired.
    ("gate-1", "tools/ci/gate.py", "        summary(outcome, why)\n        return 3\n",
     "        summary(outcome, why)\n        return 0\n"),
    ("gate-2", "tools/ci/gate.py", 'if int(r.get("run_attempt", 1)) >= ATTEMPT_CAP:', "if False:"),
    ("gate-3", "tools/ci/gate.py", 'return sweep.main(["--run", str(a.run)], get, post)', "return 0"),
    ("ghapi-1", "tools/ci/ghapi.py", 'if status in (403, 429) and "rate limit" in text and "exceed" in text:',
     'if status == 429 and "rate limit" in text and "exceed" in text:'),
    ("ghapi-2", "tools/ci/ghapi.py", "        if not nxt:\n            return out\n", "        return out\n"),
    # P2a glue: the extra request headers alert_list's SARIF read is bound through.
    ("ghapi-3", "tools/ci/ghapi.py", "        req.add_header(k, v)\n", "        pass\n"),
    # R10-FLY-GH-READ-RETRY carry 7 (#2859): a GET retries a transport failure like a 5xx;
    # one mutant per TRANSPORT member, the arm, the budget's raise and the retry itself.
    ("ghapi-4", "tools/ci/ghapi.py", "        except TRANSPORT:\n", "        except ():\n"),
    ("ghapi-5", "tools/ci/ghapi.py", "(urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError)",
     "(http.client.HTTPException, ConnectionError, TimeoutError)"),
    ("ghapi-6", "tools/ci/ghapi.py", "(urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError)",
     "(urllib.error.URLError, ConnectionError, TimeoutError)"),
    ("ghapi-7", "tools/ci/ghapi.py", "(urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError)",
     "(urllib.error.URLError, http.client.HTTPException, TimeoutError)"),
    ("ghapi-8", "tools/ci/ghapi.py", "(urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError)",
     "(urllib.error.URLError, http.client.HTTPException, ConnectionError)"),
    ("ghapi-9", "tools/ci/ghapi.py", "            if nap is None:\n                raise\n", "            if False:\n                raise\n"),
    ("ghapi-10", "tools/ci/ghapi.py", "    for nap in RETRY_5XX + (None,):\n", "    for nap in (None,):\n"),
    ("prelude-1", "tools/ci/prelude.py", 'return (KP if ctx.get("label") == KP else "label")', 'return "code"'),
    ("prelude-2", "tools/ci/prelude.py", 'if r["id"] < ctx["run_id"] and r["status"] in UNFINISHED)',
     'if r["status"] in UNFINISHED)'),
    # r10-ci-layout-p2a-u0b: the sweep driver's own block (per-file ids; the step is the glue's).
    ("sweep_driver-1", "sweep_driver.py", "if n > 1 and not self.chain:", "if n > 1 and self.chain:"),
    ("sweep_driver-2", "sweep_driver.py", "if status in (403, 429):\n            reset", "if status in (429,):\n            reset"),
    ("sweep_driver-3", "sweep_driver.py", "POLL_FLOOR, IDLE_S, LOW_FRACTION = 60, 900, 0.20", "POLL_FLOOR, IDLE_S, LOW_FRACTION = 60, 900, 0.0"),
    # r10-ci-layout-p2-u9d: the harness and CI readers. failure_logs' unit-prefix join, the
    # merge_throughput series join, and (steps owed by the coordinator) the predictor's carry
    # arm and the local alert read.
    ("failure_logs-1", "failure_logs.sh", "sed 's# / #-#g' | ", ""),
    ("merge_throughput-1", "tools/audit/merge_throughput.py", "            rows += json.load(fh)\n",
     "            rows = json.load(fh)\n"),
    ("ci_predict-1", "tools/pr/ci_predict.py", 'for r in res["rows"] if r["status"] != "routed"]',
     'for r in res["rows"] if False]'),
    ("ci_predict-2", "tools/pr/ci_predict.py", '"closures": "tests / closures",', '"closures": "closures",'),
    # #3245's countermeasure: the STEP REPLAY arm selects, and its base control excuses only a shared red.
    ("ci_predict-3", "tools/pr/ci_predict.py",
     'hit = {n: r for n, r in head.items() if names_changed(root, r, changed)}', 'hit = {}'),
    ("ci_predict-4", "tools/pr/ci_predict.py", '                if b:\n', '                if True:\n'),
    ("ci_predict-5", "tools/pr/ci_predict.py", '        if any(n in text for n in names):\n', '        if False:\n'),
    # R10-RCA-OPEN-PREPR-SLOW C4: the STEP REPLAY budget leaves the steps past it to CI.
    ("ci_predict-6", "tools/pr/ci_predict.py", '        if spent >= budget:\n', '        if False:\n'),
    ("local_alerts-1", "tools/pr/local_alerts.py", "        if not prs:\n            return 3,",
     "        if False:\n            return 3,"),
    ("local_alerts-2", "tools/pr/local_alerts.py", 'and j.get("conclusion") == "success")', ")"),
    # r10-closeout-cleanup: the roster gate, the step gate, the keeps, the push arm, the topic refusal.
    ("closeout-1", "closeout.py", "    if blockers:\n        out(", "    if False:\n        out("),
    ("closeout-2", "closeout.py", "        if problems and apply:\n            break",
     "        if False:\n            break"),
    ("prune_refs-1", "prune_refs.py", "    if name.startswith(CLAUDE_PREFIX):\n        return KEEP_SESSION",
     "    if False:\n        return KEEP_SESSION"),
    ("prune_refs-2", "prune_refs.py", "name[len(pre):] in open_groups:", "name[len(pre):] in frozenset():"),
    ("prune_refs-3", "prune_refs.py", "        if age is None or age < limit:", "        if age is None:"),
    ("prune_refs-4", "prune_refs.py", "    if missing:\n        raise ApplyRefused", "    if False:\n        raise ApplyRefused"),
    ("prune_refs-5", "prune_refs.py", 'return any(line.startswith("+") for line',
     'return any(line.startswith("@@") for line'),
    ("prune_refs-6", "prune_refs.py", "    return fam == \"dispatch\" and bool(rn.search(tail))",
     "    return False"),
    # #3085 verdict: every delete leased at the planned sha, atomic per chunk;
    # the api arm's read-back and abort; step 3's local old-value delete.
    ("prune_refs-7", "prune_refs.py",
     '*[f"--force-with-lease=refs/heads/{n}:{s}" for n, s in part],', ""),
    ("prune_refs-8", "prune_refs.py", 'err = push(["--atomic", ', "err = push(["),
    ("prune_refs-9", "prune_refs.py", "            if now.returncode != 0 or now.stdout.strip() != sha:",
     "            if now.returncode != 0:"),
    ("prune_refs-10", "prune_refs.py", '        if done[-1][0].endswith("FAILED"):\n            return done',
     '        if False:\n            return done'),
    ("closeout-3", "closeout.py", '"update-ref", "-d", f"refs/heads/{b}", sha)',
     '"update-ref", "-d", f"refs/heads/{b}")'),
    ("worktree_gc-1", "tools/audit/worktree_gc.sh", '    if [ "$up" != 0 ]; then', "    if false; then"),
    ("worktree_gc-2", "tools/audit/worktree_gc.sh", "      1) printf 'keep  %s  cwd-inside", "      9) printf 'keep  %s  cwd-inside"),
    ("worktree_gc-3", "tools/audit/worktree_gc.sh", '  [ "$FETCH_OK" -eq 1 ] || return 1', "  true"),
    ("worktree_gc-4", "tools/audit/worktree_gc.sh", 'git update-ref -d "refs/heads/$branch" "$head" 2>',
     'git update-ref -d "refs/heads/$branch" 2>'),
    # #3085 round 3: the worktree removal is leased at the HEAD the read gave, in both tools.
    ("worktree_gc-5", "tools/audit/worktree_gc.sh", 'update-ref --no-deref -d HEAD "$2" 2>',
     'update-ref --no-deref -d HEAD 2>'),
    # #3085 class C: the orphaned-seat rm -rf is leased at the orphan's own HEAD read.
    ("worktree_gc-6", "tools/audit/worktree_gc.sh", 'update-ref --no-deref -d HEAD "$ohead" 2>',
     'update-ref --no-deref -d HEAD 2>'),
    ("closeout-4", "closeout.py", '"update-ref", "--no-deref", "-d", "HEAD", head)',
     '"update-ref", "--no-deref", "-d", "HEAD")'),
]

# Mutants run with extra step environment: (name, base mutant, env).
ENV_MUTANTS = [("S04U", "S04", {"PYTHONUNBUFFERED": "1"})]

# A mutant planted in a file whose self-test is another instrument's step.
STEP_OF = {"prepr-9": "tools/pr/prepr.sh", "prepr-10": "tools/pr/prepr.sh",
           "prepr-12": "tools/pr/prepr.sh", "body_push-1": "tools/pr/prepr.sh",
           "body_push-2": "tools/pr/prepr.sh", "body_push-3": "tools/pr/prepr.sh", "body_push-4": "tools/pr/prepr.sh",
           "body_push-5": "tools/audit/seat/ref_privacy.py", "body_push-6": "tools/audit/seat/ref_privacy.py",
           "carry_audit-1": "tools/audit/seat/bus.sh",
           "roster_lib-1": "roster_edit.py", "roster_lib-2": "roster_edit.py"}

# The wrappers' own line is the dispatch to the self-tests they delegate.
# S08 (handoff_push.sh's delivery_row dispatch) retired with the row push (#3245, card C5).
WRAPPERS = [
    ("S12", "open_pr.sh",
     'bash "$(dirname -- "$0")/pr_args.sh" --self-test || exit 1; exit $r; }',
     'exit $r; }'),
    ("S27", "update_pr.sh",
     '[ "${1:-}" = --self-test ] && { bash "$(dirname -- "$0")/delivery_row.sh" --self-test; r=$?',
     '[ "${1:-}" = --self-test ] && { r=0'),
]


def steps() -> list[tuple[str, str]]:
    """(name, run text) of each step in instrument-self-tests."""
    text = WF.read_text()
    job = text[text.index("\n  instrument-self-tests:\n"):]
    job = job[:re.search(r"\n  [a-z][\w-]*:\n", job[1:]).start() + 1]
    out = []
    for blk in job.split("\n      - name: ")[1:]:
        name = blk.split("\n", 1)[0]
        m = re.search(r"\n        run: \|\n((?:          .*\n|\s*\n)+)", blk + "\n")
        if m:
            out.append((name, "\n".join(x[10:] for x in m.group(1).splitlines())))
        else:
            m = re.search(r"\n        run: (.*)", blk)
            if m:
                out.append((name, m.group(1)))
    return out


def rel(file: str) -> str:
    """A seat file by its name; any other instrument by its repo-relative path."""
    return file if "/" in file else f"{SEAT}/{file}"


def step_for(file: str) -> tuple[str, str]:
    pat = re.compile(re.escape(rel(file)) + r" --self-test")
    hits = [s for s in steps() if pat.search(s[1])]
    assert len(hits) == 1, f"{file}: {len(hits)} steps"
    return hits[0]


def run_step(run: str, extra: dict | None = None) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp, "step.sh")
        script.write_text(run + "\n")
        # A throwaway HOME, as on a runner, and python3 the interpreter running
        # this harness: a seat shim on PATH finds its venv under the real HOME,
        # and without it every step exits 127.
        pybin = Path(tmp, "pybin")
        pybin.mkdir()
        for name in ("python3", "python"):
            (pybin / name).symlink_to(sys.executable)
        env = dict(os.environ, RUNNER_TEMP=tmp, HOME=tmp, PYTHONDONTWRITEBYTECODE="1",
                   PATH=f"{pybin}{os.pathsep}{os.environ.get('PATH', '')}")
        env.pop("PYTHONUNBUFFERED", None)
        env.update(extra or {})
        p = subprocess.run(["bash", "-e", str(script)], cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=900)
    lines = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode, lines[-1] if lines else ""


def clean(path: Path) -> bool:
    return subprocess.run(["git", "diff", "--quiet", "--", str(path)], cwd=ROOT).returncode == 0


def mutate(path: Path, old: str, new: str, fn) -> tuple[int, str]:
    orig = path.read_bytes()
    text = orig.decode()
    if text.count(old) != 1:
        return -1, f"PATTERN FOUND {text.count(old)} TIMES"
    path.write_text(text.replace(old, new))
    try:
        return fn()
    finally:
        path.write_bytes(orig)


def main(want: list[str]) -> int:
    unknown = set(want) - {"M0", "W1", "W2", "W3"} - {m[0] for m in MUTANTS + WRAPPERS + ENV_MUTANTS}
    if unknown:  # a name that selects nothing would read as survivors=0
        print(f"unknown mutant(s): {sorted(unknown)}", file=sys.stderr)
        return 2
    pick = lambda n: not want or n in want  # noqa: E731
    mutant_guard.arm({rel(m[1]) for m in MUTANTS + WRAPPERS} | {str(WF.relative_to(ROOT))},
                     scratch=[ROOT / SEAT / "zz_unwired_probe.py"])
    survivors = 0
    baseline: dict = {}
    if pick("M0"):
        bad = 0
        for name, run in steps():
            if SEAT not in run:
                continue
            rc, last = run_step(run)
            bad += rc != 0
            print(f"== M0 rc={rc} {name} | {last}", flush=True)
        print(f"== M0: {bad} seat step(s) red")
        survivors += bad
    by_name = {m[0]: m for m in MUTANTS + WRAPPERS}
    plan = [(*m, {}) for m in MUTANTS + WRAPPERS] + [
        (name, *by_name[base][1:], env) for name, base, env in ENV_MUTANTS]
    for name, file, old, new, extra in plan:
        if not pick(name):
            continue
        path = ROOT / rel(file)
        if not clean(path):
            print(f"== {name}: {file} has uncommitted edits; the restore would erase them")
            return 2
        _, run = step_for(STEP_OF.get(name, file))
        # The null control per mutant: the same step on the unmutated file
        # must pass, or a red below says nothing about the mutant.
        key = (run, tuple(sorted(extra.items())))
        if key not in baseline:
            baseline[key] = run_step(run, extra)
        base = baseline[key]
        if base[0] != 0:
            survivors += 1
            print(f"== {name} {file}: NOT RUN, the step is red unmutated | {base[1]}", flush=True)
            continue
        rc, last = mutate(path, old, new, lambda: run_step(run, extra))
        verdict = "NOT RUN" if rc == -1 else ("KILLED" if rc else "SURVIVED")
        survivors += rc <= 0
        print(f"== {name} {file}: {verdict} rc={rc} | {last}", flush=True)
    _, wiring = [s for s in steps() if "selftest_wiring.py --check" in s[1]][0]
    if any(pick(w) for w in ("W1", "W2", "W3")) and run_step(wiring)[0] != 0:
        print("== W: NOT RUN, the wiring step is red unmutated")
        return 1
    if pick("W1"):
        extra = ROOT / SEAT / "zz_unwired_probe.py"
        extra.write_text("import sys\nif sys.argv[1:] == ['--self-test']:\n    print('ok')\n")
        try:
            rc, last = run_step(wiring)
        finally:
            extra.unlink()
        survivors += rc == 0
        print(f"== W1 an unwired self-testing file: {'KILLED' if rc else 'SURVIVED'} rc={rc} | {last}")
    for name, old, new, what in (
        ("W2", "          bash tools/audit/seat/tick_loop.sh --self-test",
         "          # bash tools/audit/seat/tick_loop.sh --self-test", "a step reduced to a comment"),
        ("W3", "          bash tools/audit/seat/tick_loop.sh --self-test",
         "          true  # bash tools/audit/seat/tick_loop.sh --self-test", "a trailing comment"),
    ):
        if not pick(name):
            continue
        rc, last = mutate(WF, old, new, lambda: run_step(wiring))
        survivors += rc <= 0
        print(f"== {name} {what}: {'KILLED' if rc > 0 else 'SURVIVED'} rc={rc} | {last}")
    print(f"RESULT survivors={survivors}")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
