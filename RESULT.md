# composed record at 1482198b

head=1482198b4657f1c12480ac8984bd4d99700bf03b
main=bb113e71a625d0147772f1ef50977e09192b802e
tree=8bb307b691d814a7d6b5427824180838bf23b956

VERDICT: PASS

part a: brief_lint rc=0 (GitHub job 160562938775, tests / briefs, this head) -> PASS
part b: fast rc=0 (GitHub jobs 160563671884, 160563671874, 160563671867, 160563671856, tests / fast (3.14, 1-4/4), this head) -> PASS
part c: mutation rc=0 (GitHub job 160562938760, tests / mutation, this head) -> PASS
part d: closures rc=0 (GitHub job 160563671805, tests / closures, this head) -> PASS
part e: policy-docs rc=0 (GitHub job 160562938749, governance / policy-docs, this head) -> PASS
part g: typing rc=0 (GitHub job 160563671807, tests / typing, this head) -> PASS
part h: arch-score rc=0 (GitHub job 160562938799, arch-score / arch-score, this head) -> PASS
part i: codeql rc=0 (GitHub jobs 160562938747, 160562938756, 160562938804, codeql / Analyze actions/js-ts/python, this head) -> PASS

- closures rc=0 (GitHub job 160563671805, tests / closures, this head)
- mutation rc=0 (GitHub job 160562938760, tests / mutation, this head)
- typing rc=0 (GitHub job 160563671807, tests / typing, this head)
- briefs rc=0 (GitHub job 160562938775, tests / briefs, this head)
- closure-scope rc=0 (GitHub job 160562938784, tests / closure-scope, this head)
- browser rc=0 (GitHub job 160563671786, tests / browser, this head)
- arch-instrument rc=0 (GitHub job 160563671801, tests / arch-instrument, this head)
- arch-score rc=0 (GitHub job 160562938799, arch-score / arch-score, this head)
- env-matrix rc=0 (GitHub job 160562938752, governance / env-matrix, this head)
- wave-script rc=0 (GitHub job 160562938816, governance / wave-script, this head)
- policy-docs rc=0 (GitHub job 160562938749, governance / policy-docs, this head)
- hassfest rc=0 (GitHub job 160562938741, hassfest / hassfest, this head)
- validate-hacs rc=0 (GitHub job 160562938765, validate / validate-hacs, this head)
- budget-raise-gate rc=0 (GitHub job 160562938820, budget-raise-gate / budget-raise-gate, this head)
- Analyze rc=0 (GitHub job 160562938747, codeql / Analyze (actions), this head)
- Analyze rc=0 (GitHub job 160562938756, codeql / Analyze (javascript-typescript), this head)
- Analyze rc=0 (GitHub job 160562938804, codeql / Analyze (python), this head)

Notes:
Tests / coverage (job 160563671790) was cut at its 90-minute limit with no failed figure, and tests / coverage-ratchet (job 160594510157) had no artifact to grade. Both passed at 1ef62960777c (jobs 160492252958 and 160515401653), from which custom_components differs only in two version strings. Both are named in CIPROXY_NAMED.
Governance / instrument-self-tests (job 160562938731) was cut at its time limit. At bc3b69f9c3e5 (ciproxy/batch-outside-f2-bc3b69f9 e16a17019a76) all 145 other self-tests exited 0, and mutant-driver-anchors exited 0 at 1482198b (ciproxy/batch-outside-1482198b b16e1f27f98c).
On cloud box ciproxy/batch-outside-1482198b (b16e1f27f98c), features_cycle, features_actuation, ledger_check, and mutant_driver_anchors exited 0; entities hit 1 of 3400 (mtime-second race in worker-swap check), while GitHub tests / fast (3.14, 1/4) job 160563671884 ran tests/entities.py cleanly at this head.
