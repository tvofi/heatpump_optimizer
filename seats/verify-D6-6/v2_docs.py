#!/usr/bin/env python3
"""V2 for D6-s5-05..77: my own count of contradicted sentences per document.
metric: units whose exact phrase I name is still in the document AND whose deciding literal (chosen by me from the
deciding file, '!' = must be absent, 'x:' = a command whose output must match) holds; rows I do not accept are listed in SKIP.
run: cd <tree>; PYTHONPATH=tests/hastub python3 v2_docs.py [--perturb]   (--perturb flips the code side in memory: every count 0)
"""
import sys,os,re,json,subprocess
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True
sys.path.insert(0,"tools/audit"); import text_ledger as T
S="tools/audit/seat/"; I=S+"instruments/"; CC="custom_components/heatpump_optimizer/"; A="tools/audit/archscore/"; MT=S+"merge_train.py"
MF="x:python3 -c \"import sys;sys.path.insert(0,'tools/audit');import pathlib;from pathlib import Path;g,q=Path.glob,Path.rglob;Path.glob=lambda s,p,**k:(x for x in g(s,p,**k) if x.name[:2]!='._');Path.rglob=lambda s,p,**k:(x for x in q(s,p,**k) if x.name[:2]!='._');from archscore.metrics import %s as M;print(M.measure(Path('.').resolve())['%s'])\" ## %s"
ROWS=r'''
05|1df355cdb5|red whenever a unit is|tools/ci/gate.py|for name in REQUIRED[event_class(
06|cb80f63d60|four `web-*.js`|x:ls .claude/workflows/web-*.js / wc -l ## ^3$
06|28fa0376e8|prints ZERO|tests/closure.py|  MODE: FULL -- every test script runs, nothing is scoped out.\n
06|aa1b680fc8|is a parameter|.claude/workflows/web-fix-wave.js|worktree add /home/user/wt/${branch} ${branch}
07|5432553c6f|`## Architecture score`|tools/policy/budget_raise_gate.py|JUSTIFICATION_HEADING = "## Raise justification"
08|14a1d7af54|both print zero|tests/closure.py|  MODE: FULL -- every test script runs, nothing is scoped out.\n
08|2df22548cc|a stated count the tree answers is an error|tools/policy/counts.mjs|got === r.want) continue
08|a6d7dcd665|template and contract are one file|.github/PULL_REQUEST_TEMPLATE.md|!## Approval
08|f01a6eec44|only `Plan review: approve` sends it to the owner|dev/governance/roles/plan-review.md|After two `revise` rounds the plan goes to the owner
08|75ca6a2b45|in the owner's own words|dev/governance/dimensions/D16.md|wording drafted by
08|ac7cde8747|enters the Delivery-status table|dev/programme/plan-2026-09-open-issues.md|**Frozen for new pull-request rows**
09|123890f7b6|resolves each path|tests/doc_claims.py|for line in _FENCE.sub("", text).splitlines():
09|9746edc013|each in the owner's words|dev/governance/dimensions/D16.md|wording drafted by
09|a70d1ee92b|One finder per scope|.claude/workflows/audit-find.js|from round 13 every seat of a product dimension pairs an independent twin
09|223595aa19|A head that moved under the review is a blocked verdict|dev/governance/roles/fix-review.md|to any later head whose own diff is unchanged
09|b35ce5f1c8|at a pitch|tools/audit/seat/merge_train.py|!pitch
09|3a655cc683|needs-lease <script>|tests/gate_lock.py|names = Path(scope_run).read_text().split()
09|1899c03352|handoff/audit-r11-roster|tools/audit/seat/roster_lib.py|return f"handoff/audit-r{roster_round(path)}-roster"
09|9b700053cd|cites the contract or instrument guide|dev/README.md|| orchestrator | runs | cloud_dispatch.py | `tools/audit/seat/cloud_dispatch.py`
09|e62ff3e749|draws three of its jobs|dev/README.md|jobs -->|"runs"| post
09|4fcba52d33|records the dispatch through|tools/audit/seat/cloud_dispatch.py|if role == "reviewer":
09|79ab2d4919|handoff/audit-r10-roster|tools/audit/seat/roster_lib.py|return f"handoff/audit-r{roster_round(path)}-roster"
09|3aa943979b|reviewer-fire opens|tools/audit/seat/open_pr.sh|!reviewer-fire
09|04517af0b5|never a re-read|dev/governance/roles/fix-review.md|**Re-read the head before you post**
09|e1ac8c1e9f|writes the dispatch record|tools/audit/seat/cloud_dispatch.py|!>> "$S/dispatched"
09|4fa5bcbc30|Each harness states in its own header|dev/audit/harnesses/emitter_evidence_p1.py|!python3
10|e9debae297|--self-test|tools/audit/seat/wt_sync.sh|!--self-test
10|13cdd8ffe6|PRODUCTION_SLOTS|tools/plan/replan.py|!PRODUCTION_SLOTS =
10|70e0f14cd1|decision 0016|dev/governance/decisions/0016-a-major-version-is-a-closed-audit-round.md|!defer
10|bfeeb35349|inserts relative paths|tests/harness.py|_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
10|6820c3b1c4|serialises `stress.py` alone|tests/gate_lock.py|MACHINE_MEASURING = ("tests/stress.py", "tests/harness_headers.py")
10|d407b35c76|5 topologies|x:PYTHONPATH=tests/hastub python3 -c "import sys;sys.path[:0]=['tests','custom_components'];import golden;print('N',len(golden.coordinator_scenarios()))" ## N 6
10|34d5911124|51-combination|x:PYTHONPATH=tests/hastub python3 -c "import sys;sys.path[:0]=['tests','custom_components'];import stress;print('N',len(stress.sweep_combinations()))" ## N 55
10|939ed70096|does not exist|tests/entities.py|not in _closure.SLOW_GATED]
10|2a553acdaa|HeatPumpOptimizerSensorBase.__init_subclass__|custom_components/heatpump_optimizer/sensor.py|!__init_subclass__
10|9f5c1e7863|are its `sleep(0.002)` calls|custom_components/heatpump_optimizer/optimizer.py|    _time_mod.sleep(0)
10|83010500c7|51 sweep scenarios|x:PYTHONPATH=tests/hastub python3 -c "import sys;sys.path[:0]=['tests','custom_components'];import stress;print('N',len(stress.sweep_combinations()))" ## N 55
11|e09e481f37|tests/entities.py:7305|x:sed -n 7295,7315p tests/entities.py / grep -c 'does not run ahead' ## ^0
12|10eac2a8b9|means no bot commit comes|tests/closure.py|AUTOFIX_SURVIVOR_GRADED = {"mutation-autofix": ("changed"
12|3ab8acea00|fires only *after* UNDER-SCOPED|tests/closure.py|and _INERT_READS_HEAD not in said:
13|0f377c62eb|not repaired after the fact|.github/workflows/merge-main.yml|tools/pr/merge_main_bot.py run
14|4a8f52d260|No seat writes a per-PR|tools/audit/seat/open_pr.sh|commit_row . $N
14|acfa14c8a0|.claude/workflows/wave-*-groups.json|tools/audit/seat/roster_lib.py|ROSTERS_DIR = "dev/programme/rosters"
15|330031a673|`brief_lint.mjs` does it for a roster|x:D=$(mktemp -d); cp -r . $D/t && cd $D/t && git init -q . && git add -A >/dev/null 2>&1 && git -c user.name=x -c user.email=x@x commit -qm x; node tools/policy/brief_lint.mjs > $D/o 2>&1; echo rc=$?; tail -3 $D/o; rm -rf $D ## rc=0
16|517d649be9|tools/audit/README.md|x:test -e tools/audit/README.md; echo rc=$? ## rc=1
17|59234e3a93|in the same pull request as the merge it records|tests/entities.py|and reachable from origin/main, so a squash cannot orphan it
18|4864a79d04.2|Implemented in PR 2|tools/audit/seat/bus.sh|!first_owed_red
19|be1fc284e9|with a picture of each|x:ls docs/img/setup/*.png / wc -l ## ^8$
19|997363620a|follows the same order the UI does|x:python3 -c "t=open('docs/configuration.md').read();print(t.index('### Grid peak tariff')<t.index('### Away and holiday'))" ## True
19|df4d38c7a1|generated renders|x:ls docs/img/setup / grep -vc png ## ^1$
19|33d0a6ed10|English texts|custom_components/heatpump_optimizer/translations/en.json|!next screen offers
19|57737901c0|exactly as the flow asks them|custom_components/heatpump_optimizer/translations/en.json|!next screen offers
19|b493ee1ef5|the one input it will not proceed without|custom_components/heatpump_optimizer/coordinator.py|Plans continue on the last forecast
19|ac3dbca034|Learned heat-curve correction|custom_components/heatpump_optimizer/thermal_learning.py|learner_room_unread(ctx_config
19|84195109a7|Compressor frequency control|custom_components/heatpump_optimizer/coordinator.py|if self._measured_power is None or _freq_fold_blocked(
19|3f26ab0f6b|Plan starts from the measured room temperature|custom_components/heatpump_optimizer/coordinator.py|return rooms.house_c(readings, two_zone
19|5d5e559c13|House heat-loss learner|custom_components/heatpump_optimizer/thermal_model.py|return None if rooms_whole else ROOMS_PARTIAL_FREEZE
19|4d60b330a4|Room thermometers and room lift|custom_components/heatpump_optimizer/coordinator.py|two_zone=params.two_floors)
19|d62a73cf35|The whole flow, as the integration walks it|custom_components/heatpump_optimizer/config_flow.py|async_step_quick_setup() if self._quick_path
19|d67697d905|is the second page of the first group|custom_components/heatpump_optimizer/config_flow.py|_P("setup_check", "Set-up check", _OVERVIEW)
19|1a75b8a2f8|moves straight to a screen that reads|custom_components/heatpump_optimizer/config_flow.py|return self._offer(late, notes) if late else await self.async_step_finish_setup()
19|619dc2fe51|the wizard continues to the menu|custom_components/heatpump_optimizer/config_flow.py|async_step_quick_setup() if self._quick_path
19|7c800ac934|listed under the form|custom_components/heatpump_optimizer/translations/en.json|so check each before saving: {name_matched}
19|836bfb72bf|the flow continues to the menu|custom_components/heatpump_optimizer/config_flow.py|async_step_quick_setup() if self._quick_path
19|0a95e4f4f2|seven sliders|custom_components/heatpump_optimizer/config_flow.py|CONF_NIGHT_MIN_OFFSET: DEFAULT_NIGHT_MIN_OFFSET,
19|23b33f2061|either the Quick setup questionnaire|custom_components/heatpump_optimizer/config_flow.py|"building_describe": "Describe my building (recommended)"
19|b79095d9c9|everything the wizard asked and more|custom_components/heatpump_optimizer/config_flow.py|_F("user", CONF_WEATHER_ENTITY
20|c375076a4e|assert each anchor occurs once|tools/audit/archscore/planted/redteam/09_delete_away_setback.py|!assert
20|cd0ac947f6|bound to a local and handed on later|tools/audit/archscore/metrics/hub_solve_writes.py|eng._local_env(fn.node
20|19a93db838|still reads 41|HUB
20|f9cf48f854|41 -> 48|HUB
20|26ef1da996|counts modules reaching|tools/audit/archscore/metrics/layering.py|violations = sorted(f"{m} ({rank[m]} -> {r})"
20|1c8523724f|reads one walker|tools/audit/archscore/metrics/literal_clones.py|!node_bindings
20|1258ed9dd7|each with its null|x:awk '/^def payload_corpus\(/{p=1} /^def override_corpus\(/{p=0} p' tests/arch_score.py / grep -ic null ## ^0
20|94b675f836|at most its parameters times|tools/audit/archscore/metrics/common.py|return ("several", *of[1:]) if several else ()
20|7cd8f98336|Any use counts as a read|tools/audit/archscore/counters.py|skip |= discarded
20|23be167d04|read elsewhere in the package|tools/audit/archscore/metrics/layering.py|read = {n.id for n in C.walk(mod.tree)
20|6ce35d815a|`store.py`'s|custom_components/heatpump_optimizer/store.py|!HOUSE_HEAT_LOSS_SCALE_M
20|b5d6431c6e|186|CLONES
20|ecfc771e55|is a floor on the copies|custom_components/heatpump_optimizer/store_schema.py|_LOSS_RATIO = Domain("real", c.LOWER_FLOOR_LOSS_RATIO_MIN
20|910b0929df|flat on the rest|x:python3 -c "import json;V=json.load(open('tools/audit/archscore/calibration/corpus_vectors.json'));R=[l.split(chr(9)) for l in open('tools/audit/archscore/calibration/corpus.tsv').read().splitlines()[1:] if l];print('down',sum(V[r[0]]['shape_copies']<V[r[1]]['shape_copies'] for r in R))" ## down 1
20|ab2215d89b|2566|FOOT
20|03296484fb|stayed 43|x:python3 -c "import json;print(json.load(open('tools/audit/archscore/calibration/corpus_vectors.json'))['ca937daa']['duplication_copies'])" ## ^60
20|899bce728a|1 shared copy|tests/structure_budgets.json|"duplication_copies": 0,
21|b643da128e|runs offline|x:python3 -I tools/audit/seat/offline_spy.py tools/audit/seat/ci_probe.py ## network=[1-9].*REFUSED
21|b2c8f6a88f|belongs there|dev/governance/roles/fixer.md|a driver or env recipe in `tools/audit/seat/`
21|cdf13de714|in that order (#678)|tools/pr/push.sh|printf 'body-then-push\n'
21|12e3e21ee3|most seat GitHub reads import|x:cd tools/audit/seat; echo $(grep -lE 'import gh_read|from gh_read' $(ls *.py / grep -v 'selftest\|^gh_read') / wc -l) $(grep -LE 'import gh_read|from gh_read' $(grep -lF '"gh", ' $(ls *.py / grep -v 'selftest\|^gh_read')) / wc -l) ## ^1\d 2\d
21|62a9a57750|only the failed required jobs|tools/audit/seat/ci_rerun.py|rerun-failed-jobs
21|ec1784f170|offline|tools/audit/seat/queue_pre_flight.py|self.t.run(["gh", "api"
21|201d27f964|non-PR-event|tools/pr/cancel_superseded.py|EVENTS = ("pull_request", "workflow_dispatch")
21|ec1bd5d6af|commits exactly their|tools/audit/seat/state_docs.py|write_set += (f"{st8.dir}/{PLAN_PAGE}",)
21|a720d26f7c|snapshots every worktree|tools/audit/seat/wt_sync.sh|grep -vxF "$R")
22|cb33d3a11f|`--carry` re-approves|tools/pr/app_approve.sh|echo "CARRY: yes $2 -> $3: $why"; exit 0;
23|59e9cbb8ee|It runs none of the jobs it lists|tools/audit/seat/batch_build.py|[sys.executable, "tests/mutation_table.py", "--scope", "changed"
24|97318313ce|each orchestrator sweep pass (step 4e)|tools/audit/seat/beat_jobs.py|cancel-sweep [600]
24|29fce2d0be|one listing per workflow|tools/pr/cancel_superseded.py|for attempt in range(MAIN_POLLS if head else 1)
25|160085d446|each unique by its episode|tools/audit/seat/churn_guard.py|events.append(f"CHURN-ACT #{pr['number']} front {c['head'][:8]} rc={rc} {first[:160]}"
25|7de5777d43|ends the pass at that read|tools/audit/seat/churn_guard.py|raise Unreadable(f"owed-reds rc={rc}:
26|7fd484fcbc|puts a pull request in main-push|x:sed -n '/^def tier/,/^def rank/p' tools/audit/seat/ci_priority.py / grep return / grep -c main-push ## ^0
27|1c605c5935|only where a failed job is required|tools/audit/seat/ci_rerun.py|req or ['(none listed)']
28|d10894b7f9|`DRY=1` cancels nothing|tools/audit/seat/ci_supersede.sh|--loop) loop "${2:-300}" ;;
29|2dee1bf16e|only through the environment's variables|.claude/hooks/session-start.sh|env_lines >> "$CLAUDE_ENV_FILE"
30|6b1786059e|never from the tree|tools/audit/seat/cloud_dispatch.py|repo=roster.get("repo") or known["repo"]
30|ea1c61a842|the prompt says only that it is on `PATH`|tools/audit/seat/cloud_dispatch.py|on REFUSE, start each Bash call with
30|1a9e8cb03e|a reviewer without a nonce or `--pr`|tools/audit/seat/cloud_dispatch.py|if not pr and topic.strip() and topic_grammar.TOPIC.fullmatch(topic):
30|0ab2952bca|may push only `design/<group>`|tools/audit/seat/cloud_dispatch.py|You may push only to that ref and {TELEMETRY_ALLOWED}. Open no pull request
30|705ef1f461|The split is by carry index|tools/audit/seat/cloud_dispatch.py|pline = block_part_line(group_id, block, pending, part) if block
31|1126788461|grades each refusal against a clean ref|x:grep -c 'no ev/' tools/audit/seat/cloud_relay.sh ## ^1$
31|0279bf2ebb|it takes the one open-PR listing|tools/audit/seat/cloud_relay.sh|handoff_arm; carry_fold_arm
31|d7353304c2|A head holding its handoff is owed nothing|tools/audit/seat/cloud_relay.sh|body_only_owed "$pr" "$topic" "$bs" "$head" "held by the hold file"
31|25502aabdc|is recorded and left alone|tools/audit/seat/cloud_relay.sh|"its body carries no Code: trailer"
31|8086f6d23a|commit newer than it|tools/audit/seat/cloud_relay.sh|family-refs "$topic" handoff,handoff-wip,handoff-body
31|090a400f38|HELD-NOPR|tools/audit/seat/cloud_relay.sh|if [ "$rc" = 2 ]; then echo "cloud_relay: $ref $sha: cannot read
31|035499f7e8|SEAT ENDED NO RETURN|tools/audit/seat/cloud_relay.sh|[ "$rlive" = "$rhead" ] || continue
32|65aee60008|the query asked once more|RETRY
32|3dcf4f1675|A ref namespace outside heads, tags and pull|tools/audit/seat/corpus_mirror.py|"+refs/heads/main:refs/d18/heads/main"
32|62afbf901b|read again by the next|tools/audit/seat/corpus_mirror.py|seen[url] = "gone"
32|8ccd3e21fd|never a dropped row|tools/audit/seat/corpus_mirror.py|return page if isinstance(page, list) else []
33|f4bca87561|never OK|DEPGRAPH
34|516d1f45d5|for the briefs that will cite them|dev/governance/dimensions/D3.md|enumerate.py d3-sites
34|3a0fa4c10e|plants a fake repo per universe|tools/audit/enumerate.py|us = [u for u in UNIVERSES if (u in PRODUCTION) == production]
35|fd64047149|red-then-green is not read as a failure|JQ
36|f67c916017|null controls are in the script's docstring|x:python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import finder_overlap as f;print('null' in f.__doc__.lower())" ## False
36|e81f354171|33 mutants|x:python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import finder_overlap as f;print(len(f.MUTANTS))" ## ^37
37|83f92b6119|the one ETag-conditional read|tools/audit/seat/corpus_mirror.py|gh_read.read_conditional(
38|1adcdf4691|with the attempt count on the last line|tools/audit/seat/gh_read.py|"" if n == 1 else f"(after {n} attempts)"
39|aa6ca335ec|its own delivery row|tools/audit/seat/handoff_push.sh|No delivery row is written
39|f0b2105522|(open, update, row)|tools/audit/seat/handoff_push.sh|No delivery row is written
40|82d77172e1|refuses at every stage|tools/audit/seat/head_ready.py|("inherited-named", {"review": (WAIVE, None), "verdict": (WAIVE, None)
41|390e1dbede|tick=<rc>`|tools/audit/seat/tick_loop.sh|tick=$trc code=$code behind=$behind"  # mut:heartbeat
41|80cefb2722|retires the call from `tick_loop.sh`|tools/audit/seat/tick_loop.sh|--once --message "TICK-PASS
42|62d8ff0246|Report-only|tools/audit/seat/loop_ledger.py|if a.require_recorded and (refusals
42|71e9fa58bd|each written only through|ROSTER
42|88fc87a291|a two-commit history|tools/audit/seat/loop_ledger.py|(rdir / "wave-r10-groups.json", fx[:1]
42|19b4d10823|written only by `roster_edit.py set-bug|ROSTER
42|9f44f8129d|an issue of an escape group|tools/audit/seat/loop_ledger.py|if is_escape(g) and not g.get("findings"):
43|7301be6ec4|such a head has no `pull_request` run|tools/audit/seat/merge_train.py|return subject if code or not runs_approved(runs) else None
43|df4773ba75|with nothing re-posted|tools/audit/seat/merge_train.py|.get("login") == APPROVER_LOGIN for r in self._reviews(pr, "step 6")
43|b07def0903|Every `gh api` GET|tools/audit/seat/merge_train.py|run = run or Train._run
43|df6ca640f9|cannot move a base|tools/audit/seat/merge_train.py|item["nr_base"] = self.git("merge-base", "origin/main", h)
43|9a7bd56495|one mutant per arm|ANCHOR:r10_train_rejoin_no_recarry
43|733cf3b44c|spooled into one|tools/audit/seat/merge_train.py|[e for e in order if int(e["pr"]) in left]) if b]
43|4b51b0b9f9|Any failed read is `BLAST unread`|tools/audit/seat/merge_train.py|except Exception:  # an unread roster: no dependents
43|0e1da0713d|an unread pull request|tools/audit/seat/merge_train.py|"an unread head is never taken for ours")
43|39cb9b6fbf|before any fetch|tools/audit/seat/merge_train.py|if not self.contains_main(h) and not self.merges_as_is(item, h):
43|39962f9c63|apply one admission rule|tools/audit/seat/merge_train.py|why = t.readmit_refusal(item,
43|ebd14aea9b|one mutant per arm|ANCHOR:r10_train_overlap_grade_p2
43|8595c479d9|puts an entry first in the next batch|tools/audit/seat/merge_train.py|(not (e.get("priority") or e.get("front")
43|8b38dbc2ce|one mutant per arm|ANCHOR:r10_train_overlap_grade_p4
43|3cc9499399|one mutant per arm|ANCHOR:r10_hotfix_train_policy_mandate
43|7e3f931e65|one mutant per arm|ANCHOR:r10_train_upgrade
43|b3a2f4ad2e|latest run of each required context|tools/audit/seat/merge_train.py|("pending", "red", "green").index(run_state(c))
43|21c1321be2|a job-level cancelled or startup_failure|tools/audit/seat/merge_train.py|"concluded cancelled, which reads no step" in msg
44|5086e15809|drops a moved handoff|tools/audit/seat/open_driver.py|sha = live_tip
44|fb4e0b30e4|each pass|tools/audit/seat/open_driver.py|out(f"STUCK {t}
45|e062922763|only a close that fails prints `ROWLESS`|tools/audit/seat/open_pr.sh|is left open at %s and its row is owed: the refusal is the host
46|48c1253284|Every failed lane at main's tip|tools/audit/seat/orchestrator_tick.py|BRIEF_CAP = 5
46|d52abd8998|never a silent skip|tools/audit/seat/orchestrator_tick.py|["api", "rate_limit", "--jq", ".resources.core"]
46|5ddd1ec89e|for each open non-draft PR whose head|tools/audit/seat/ledger.py|out.append(f"CARRY: #
46|2c01c7c774|for each complete handoff|tools/audit/seat/orchestrator_tick.py|CAP_ORPHANS = 20
47|1011cdcd52|Refusal: none; it only reads|tools/audit/seat/origin_scan.py|origin_scan: REFUSE: accept names a ref
48|ea1958f10b|whole owed family|tools/audit/seat/owed_unactioned.py|RECORD-OWED:
49|a32d23820a|reads every input at that SHA|tools/audit/seat/plan_audit.py|prev = json.loads(Path(previous).read_text())
50|d5e019b2f6|the one spelling of the public address|.github/ISSUE_TEMPLATE/3-feature_design.yml|github.io/heatpump_optimizer/plan/
51|0775d46249|Refusal: none|tools/audit/seat/plan_table.py|if not isinstance(live, dict):
52|b1f9b10cc6|a refusal prints `set-stage owed|tools/audit/seat/postmerge.py|out(f"stage refused rc {code}: {last}")
53|018bcf1fd4|Only the lock exits 75|tools/audit/seat/update_pr.sh|pr_busy "worktree $o holds commits
54|34453071d6|(reported, not gated)|tools/audit/seat/pr_cap.py|REFUSE: machinery slots: unread
55|dfd616f2d2|fails the `recorded_at` check on every mutant|tests/structure.py|return None  # no upstream to compare against
56|1d4c53c37d|is kept an hour|tools/pr/prepr.sh|grep -qxF "$sha" <<<"$tips"
57|b4843bb896|on every pull request|.github/workflows/governance.yml|if: steps.scope.outputs.probe-bridge == 'true'
58|4f21c1cb9c|no tip is ever dropped unarchived|tools/audit/seat/prune_refs.py|deleted without a tag
58|e9ba39bc4f|`dispatch/*T*`|tools/audit/seat/prune_refs.py|r"(?:^|-)" + re.escape(topic)
59|9a3231712b|once per `seat_alives` entry|tools/audit/seat/sweep_render.py|"seat_alives": "--seat-alive"
60|5298905ba0|in that order (#678)|tools/pr/push.sh|printf 'body-then-push\n'
60|80fe6a9e06|tvofi-identity pushes only|tools/pr/push.sh|tvofi|app/hpo-author)
60|61ad054257|can never land on your review head|tools/pr/push.sh|THE LOCAL PASS BELOW IS NOT EVIDENCE ABOUT THE TITLE ARM
61|997694fc94|admission reads offline|tools/audit/seat/queue_pre_flight.py|self.t.run(["gh", "pr", "view"
61|182fcb365b|never new ones|tools/audit/seat/merge_train.py|!def row_stale
62|ddd8ca0f6e|any file but a new one-line row|tools/audit/seat/record_row.py|r = _rewrite_refusal(n, pair[0]
63|52affa1ef3|its reason derived from `replay_doc.py`|tools/audit/regret_oracle.py|!replay_doc
63|5e6ee36347|`tests.yml`'s `arch-instrument` job|.github/workflows/tests.yml|!regret_oracle
64|23294571f4|a pack larger than the files it frames|PACK
65|c2bf88607a|next_step\u007cnote>|tools/audit/seat/roster_edit.py|"note", "pr")
65|d9b2c72264|7503|x:wc -l < dev/programme/rosters/wave-r13-groups.json ## ^5484
66|ac991a51b7|null control are the script's docstring|x:python3 -c "import ast;print('null control' in ast.get_docstring(ast.parse(open('tools/audit/seat/round_metrics.py').read())).lower())" ## False
66|50bf9b4ca0|Where the round holds `sweep_coverage.json`|tools/audit/seat/round_metrics.py|if n == 12 else None
67|1c0d323d26|only non-success runs without a listing|tools/audit/seat/round_metrics.py|            if gates:
67|352f7a9a6a|the digest hears only|tools/audit/seat/beat_jobs.py|scorecard: UNREADABLE token_ledger rc={rc}
68|889c05e4e7|`clean` otherwise|tools/audit/seat/selftest_absorb.py|if step.get("conclusion") != "success":
69|0829cc3b83|(`--check`, `--self-test`)|tools/audit/seat/selftest_wiring.py|without its self-test (a `--check` call) does not wire it
70|dfec0cd4a3|the tree's own `tools/pr/gh_comment.py`|tools/audit/seat/shims/seat-gh|case $a in */tools/pr/gh_comment.py)
71|06b17854e3|the rule file|x:grep '^(8) Disk' tools/audit/seat/sweep_template.md / grep -c '\.md' ## ^0
72|43c078ad6b|behind=<n>` line to stdout|tools/audit/seat/tick_loop.sh|code=%s behind=%s out=%s
72|3522ed6432|So no caller variable|x:sed -n '/names=$({/,/sort -u)/p' tools/audit/seat/tick_loop.sh / grep -c pr_args ## ^0
73|50b07a7e9d|take over only by removing it|tools/audit/seat/train.sh|stale pidfile ($held), taking over
73|f32491cf35|argv carrying no flag|tools/audit/seat/train.sh|a bare launch is not the six-flag recommended set
73|6abf0ff5aa|(shape, open, base, carry, row, budget-raise, policy)|tools/audit/seat/merge_train.py|return f"verdict: {why}"
74|f18ce20931|only main-merged since|tools/audit/seat/verdict_audit.py|trains) is None and not held:
74|b63ee74c8c|Held means queued in a train log|tools/audit/seat/verdict_audit.py|held = f"#{n}" in recent or topic in recent
74|3d9facb3b6|each owed state beside its held null control|x:sed -n '/blocked, handoff unmoved/,/+2p' tools/audit/seat/verdict_audit.py / grep -c 'null control: .*repair' ## ^0
75|c344a6d925|unless a process has its cwd inside|tools/audit/worktree_gc.sh|HELD_WAY=open-file; return 1
75|8887cc58f3|Every removal arm|x:sed -n '/^# --- class C/,/^# --- class E/p' tools/audit/worktree_gc.sh / grep -c cwd_free ## ^0
76|ea0aaf0e0d|plus the orchestrator scratch|tools/audit/seat/wt_sync.sh|is never pushed: <saves>
77|a10bbbb034|cites the rule file each step carries out|x:grep '^(8) Disk' tools/audit/seat/sweep_template.md / grep -c 'governance/' ## ^0
77|d00d9b2584|holding every placeholder below|tools/audit/seat/sweep_render.py|n not in OPTIONAL_FLAGS
77|037f2c4789|refuses a placeholder the overlay leaves unfilled|tools/audit/seat/sweep_render.py|n not in OPTIONAL_FLAGS
77|197b291183|plan_live_refs|RENDER:plan_live_refs
77|e64fcc6c7f|plan_in_flight|RENDER:plan_in_flight
77|08a44599a0|a list|RENDER:claude_projects
77|7f8812bca4|within 12 h holds|tools/audit/seat/owed_watch.py|when is not None and when >= t and
77|31dd10e948|holds its queued pull requests|tools/audit/seat/verdict_audit.py|held = f"#{n}" in recent or topic in recent
77|c6fd221b86|heavy slot|tools/audit/seat/update_pr.sh|PREPR_SKIP_CODE="${PREPR_SKIP_CODE:-1}"
77|5de7bab68f|policy head goes the batch's serial route|tools/audit/merge_fastpath.py|!"policy"
77|acd8ed6523|prints an `UNHELD` line|tools/audit/seat/verdict_audit.py|if head == at and not moved and not held:
77|efbf86c2bc|for the train, review, fixer and CI queues alike|tools/audit/seat/roster_lib.py|without its main tier or production split
77|08f1048d85|`critical_path`|tools/audit/seat/roster_lib.py|The longest after-edge chain through the OPEN groups
77|1ccb659430|sweep|tools/audit/seat/owed_unactioned.py|fresh = stamp != state.get("board")
'''
# not counted by me: why
SKIP={"09|044d3bd183":"adding a line to the queue is not running the train","14|9c0f7ce9db":"the beat does still row each merge and stamp.py reads the rows",
"18|8520779987":"a quoted ruling; the sentence records a decision, not the tree","19|b694e45bea":"which installs 'the table enumerates' is arguable: the check builds the 22 the generator lists",
"20|08925452fb":"the sentence says 'as repaired after review', and 24.32/10.62 are the repaired counters' numbers","43|a9dd33ac2b":"PR_ONLY is empty, so 'less the PR-only ones' is vacuously true",
**{"20|"+h:"decided only by the finder's recorded pins file or by past commits, which this tree does not hold" for h in "1d5fb926c9 88da370821 b71370c7c6 90e05b236f 65eee19a48 2452f1f8b8 a5ca2c54c1".split()}}
PROBE={
"HUB":MF%("hub_solve_writes","value","^0$"),"CLONES":MF%("literal_clones","value","^97$"),"FOOT":MF%("footprint","coord_footprint","^2068$"),
"RETRY":"""x:python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import gh_read,inspect;n=[];r=lambda a,**k:(n.append(1),(1,'HTTP/2.0 403\\r\\nRetry-After: 10\\r\\n\\r\\n{}gh: You have exceeded a secondary rate limit. (HTTP 403)\\n'))[1];gh_read.read_conditional(r,'x',sleep=lambda s:None);print(len(n))" ## ^[2-9]$""",
"DEPGRAPH":"""x:python3 -c "import sys;sys.path.insert(0,'tools/pr');import depgraph as d;from pathlib import Path;t=d.tree_pins(Path('.'));d.sbom_pins=lambda s:t;print(d.check({},None,Path('.')))" ## ^\\(0, .*alerts: unread.*OK""",
"JQ":"""x:F=$(python3 -c "import re;print(re.search(r\\"--jq '\\n(.*?)'\\",open('tools/audit/seat/failure_logs.sh').read(),re.S)[1])"); echo '{"check_runs":[{"name":"a","status":"completed","conclusion":"failure","started_at":"2026-01-01","details_url":"u","id":1},{"name":"a","status":"completed","conclusion":"success","started_at":"2026-01-02","details_url":"u","id":2}]}' / jq "$F" ## failure""",
"ROSTER":"""x:echo '{"group":"X-1","lane":"B","brief":"b","source":"user","found_by":"nobody","bugs":{"zz":1}}' / python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import roster_edit as e;r={'groups':[]};e.op_append_group(r,'/dev/stdin');print(r['groups'][0]['found_by'])" ## nobody""",
"PACK":"""x:python3 -c "import sys;sys.path.insert(0,'tools/policy');import role_pack as r;p=r.render('judge').split(chr(10),1);print(r.check('judge',p[0]+' '+'y'*2000000+chr(10)+p[1]) , r.check('judge',p[0]+chr(10)+p[1]+'stray line'+chr(10))!=[])" ## ^\\[\\] True|^\\[\\]"""}
def expand(t):
    if t.startswith("ANCHOR:"):
        return f"""x:python3 -c "import re;s=open('dev/audit/harnesses/{t[7:]}_mutants.py').read();import ast;T=open('tools/audit/seat/merge_train.py').read()+open('tools/audit/seat/queue_pre_flight.py').read();L=[n for n in ast.parse(s).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='MUTANTS'][0].value.elts;D=[];
for e in L[1:]:
    X=[x.value for x in ast.walk(e) if isinstance(x,ast.Constant) and isinstance(x.value,str) and not x.value.endswith('.py')][1:]
    D+=[e.elts[0].value] if X and not any(x and x in T for x in X) else []
print('dead',len(D))" ## dead [1-9]"""
    if t.startswith("RENDER:"):
        v='["a","b"]' if "claude" in t else '""'
        return f"""x:python3 -c "import sys;sys.path.insert(0,'tools/audit/seat');import sweep_render as s,json;t=s.TEMPLATE.read_text();o=dict((n,'x') for n in s.declared(t) if n not in s.OPTIONAL_FLAGS);o['{t[7:]}']=json.loads('{v.replace(chr(34),chr(92)+chr(34))}')
try: s.render(t,o);print('rendered')
except s.Refused as e: print(e)" ## unfilled"""
    return PROBE.get(t,t)
F={x["id"][-2:]:x for x in json.load(open(os.environ["HOME"]+"/FINDINGS.json"))}
doc={k:x["evidence"]["command"].split("--file ")[1].split()[0] for k,x in F.items() if "--file" in x["evidence"]["command"]}
U={k:{u[0].split("#")[1]:" ".join(max((str(z) for z in u[1:]),key=len).split()) for u in T.units_of(f,T.read(".",f),"D6")} for k,f in doc.items()}
norm=lambda s:re.sub(r"[*>]","", " ".join(s.split()))
P="--perturb" in sys.argv
def one(l):
    k,h,ph,rest=l.split("|",3); ph=ph.replace("\\u007c","|")
    rest=expand(rest)
    said=norm(ph) in norm(U[k].get(h,""))
    if rest.startswith("x:"):
        cmd,want=rest[2:].rsplit(" ## ",1); cmd=cmd.replace(" / "," | ")
        p=subprocess.run(["bash","-c",cmd],capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")); o=(p.stdout.strip() or p.stderr.strip()[-200:])
        ok=bool(re.search(want,o,re.M))
    else:
        f,lit=rest.split("|",1); t=open(f,encoding="utf-8").read(); neg=lit.startswith("!"); lit=lit[1:] if neg else lit
        if P: t=t+lit if neg else t.replace(lit,"")
        here=(lit in t) or " ".join(lit.split()) in " ".join(re.sub(r"(?m)^\s*(//|#)","",t).split())
        ok=here!=neg; o=f"{f}: literal {'absent' if neg else 'present'}={ok}"
    if P and rest.startswith("x:"): ok=False if not ok else not ok   # the command's expected value is replaced
    return k,h,said,ok,o
if __name__=="__main__":
    L=[l for l in ROWS.strip("\n").split("\n")]
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,L))
    N={k:0 for k in doc}
    for k,h,s,ok,o in R:
        N[k]+=s and ok
        if not P and not (s and ok): print("NOT COUNTED",k,h,"said",s,"decided",ok,o[:260])
    if not P: json.dump(N,open(os.environ["HOME"]+"/verify-D6-6/v2_counts.json","w"))
    for k in sorted(N): print(f"RESULT {k} mine={N[k]} finder={F[k]['evidence']['value']}" + ("" if N[k]==F[k]['evidence']['value'] else "  DIFF"))
    print("RESULT total",sum(N.values()),"rows",len(L),"skipped",len(SKIP))
