head=f8c046b00ea9049e6255fa4e5139c344820fcd5d
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=490ede0d313bce8b918d652c5cb2550266fc8041
run.sh rc=0 MODE: SCOPED -- 42 script(s) run, 2 scoped out.
selftests rc=1 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## The one red: self-test step `self-tests-outside-seat` (1 of 85 replayed steps)

`python3 -I tools/audit/enumerate.py d1-inputs` refuses `config_flow.py:1216: an entity selector outside an `_F` row is in no census`. Run alone it exits 2 at this head and 0 at main c2f41ca8, so the pull request introduces it: the diff moves CONF_WEATHER_ENTITY's `_entity_of('weather')` out of its `_F` row into `_FIRST_SCREEN_WIDGETS`.

Last 60 lines of its log:
```
ok D5 mode=cells seats=10 universe=1122 [s1:17f/0loc/0u, s2:620f/0loc/0u, s3:64f/46853loc/0u, s4:66f/70821loc/0u, s5:88f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:34f/0loc/0u, s9:68f/0loc/0u, s10:66f/0loc/0u]
ok D6 mode=files seats=11 universe=430 [s1:13f/0loc/0u, s2:70f/0loc/0u, s3:1f/0loc/0u, s4:1f/23434loc/0u, s5:166f/0loc/0u, s6:96f/67181loc/0u, s7:43f/0loc/0u, s8:2f/0loc/0u, s9:2f/0loc/0u, s10:1f/0loc/0u, s11:35f/27059loc/0u]
ok D7 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4969loc, s2:6f/4969loc, s3:6f/4969loc]
ok D9 mode=cells seats=3 universe=130 [s1:130f/117674loc, s2:130f/117674loc, s3:130f/117674loc]
ok D10 mode=cells seats=3 universe=151 [s1:151f/117674loc, s2:151f/117674loc, s3:151f/117674loc]
ok D11 mode=cells seats=3 universe=1770 [s1:1770f/0loc, s2:1770f/0loc, s3:1770f/0loc]
ok D12 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
ok D17 mode=cells seats=3 universe=136 [s1:136f/94240loc, s2:136f/94240loc, s3:136f/94240loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
ok D0 mode=cells seats=3 universe=3 [s1:3f/22865loc, s2:3f/22865loc, s3:3f/22865loc]
ok D1 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
FAIL D2 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/arbiter_record.py', 'M3', None)
ok D3 mode=cells seats=3 universe=216 [s1:12f/32179loc, s2:18f/18910loc, s3:186f/66585loc]
ok D4 mode=cells seats=3 universe=18 [s1:18f/27814loc, s2:18f/27814loc, s3:18f/27814loc]
ok D5 mode=cells seats=10 universe=1122 [s1:17f/0loc/0u, s2:620f/0loc/0u, s3:64f/46853loc/0u, s4:66f/70821loc/0u, s5:88f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:34f/0loc/0u, s9:68f/0loc/0u, s10:66f/0loc/0u]
ok D6 mode=files seats=11 universe=430 [s1:13f/0loc/0u, s2:70f/0loc/0u, s3:1f/0loc/0u, s4:1f/23434loc/0u, s5:166f/0loc/0u, s6:96f/67181loc/0u, s7:43f/0loc/0u, s8:2f/0loc/0u, s9:2f/0loc/0u, s10:1f/0loc/0u, s11:35f/27059loc/0u]
ok D7 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4969loc, s2:6f/4969loc, s3:6f/4969loc]
ok D9 mode=cells seats=3 universe=130 [s1:130f/117674loc, s2:130f/117674loc, s3:130f/117674loc]
ok D10 mode=cells seats=3 universe=151 [s1:151f/117674loc, s2:151f/117674loc, s3:151f/117674loc]
ok D11 mode=cells seats=3 universe=1770 [s1:1770f/0loc, s2:1770f/0loc, s3:1770f/0loc]
ok D12 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=129 [s1:129f/94240loc, s2:129f/94240loc, s3:129f/94240loc]
ok D17 mode=cells seats=3 universe=136 [s1:136f/94240loc, s2:136f/94240loc, s3:136f/94240loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
   D16 and D17 arms: 5/5 held
   coverage arm drop D10's universe: refused=True names ['custom_components/heatpump_optimizer/py.typed']=True
   coverage arm strip tests/ and blueprints/ globs: refused=True names ['tests/closure.py', 'blueprints/automation/notifications.yaml']=True
   coverage arms dead/unreasoned exclusion: refused=True/True
   coverage arm exclude a covered path: refused=True; null control custom_components/heatpump_optimizer/optimizer.py covered=True
   harness-citation arms: True, null True
   harness-citation arm over 19 briefs: True
   ledger arms: live True, cap refused True, line refused True/True/True/True; D5 at its cap True, one under refuses s7 True
   D5 comment-line arms: plant measured True, outside refused True, D6 null refused True, no line refused True, narrow refused True, unstatic refused True
   default verdict: live True, no D10 refused True, uncited refused True
   default invocation: live rc=0, blueprints dropped rc=1
   yardstick records: covered=True, refused without the exclusion=True
   evaluation arms: 68/68 held; --round 1 rc=1; --open-cards rc=2, marked rc=0, unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']
   population arms: 28/28 held
SELF-TEST passed (every perturbed scope refused)
leaving out d12-installs: tests/doc_claims.py runs its arms
SELF-TEST FAILED: live d1-inputs {}: config_flow.py:1216: an entity selector outside an `_F` row is in no census; live d1-inputs {}: got (False, True, True), want (True, True, True); live briefs: D1 cites `enumerate.py d1-inputs`: config_flow.py:1216: an entity selector outside an `_F` row is in no census
```

## Notes

- The head already contained main c2f41ca8, so the merge was a no-op.
- The self-tests, structure and closure no-copies ran in a second worktree at the same commit, because some self-tests write into the checkout and the gate was running. SELFTEST_TRACE was empty, as on a pull request. The replayed steps include `launch` and `unread`.
- structure ran beside the self-tests; run.sh ran it again and passed. brief_lint's first run was cut by the seat's own 200 s limit; the rc above is a complete re-run.
- owed-reds (print only) rc=0:
```
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
```
TOKENS input_tokens=55 output_tokens=16573 cache_creation_input_tokens=108013 cache_read_input_tokens=2552806 turns=29
METER started=2026-12-23T03:16:19Z finished=2026-12-23T04:40:06Z wall_s=5027 logs_bytes=2967730 model=withheld (this seat's environment forbids model ids in pushed artifacts)
