Fix review: blocked 1818a7e6833e1ac65244e760c19ce1816e3da720 class-open: options.step.building.sections.combi.data_description.dhw_combi_legionella_force

bus-nonce: 115ee983efe9aed1f16347afea570aab

## Block

- Round 1 (first review, full scope). The class the carried item names (#4050 body, item d1442386: "the legionella help texts state health facts in the product's voice") has a seam the PR's rule does not read and the body does not disposition: `options.step.building.sections.combi.data_description.dhw_combi_legionella_force` in `strings.json` and all three translations reads "... Drinking-water rules still expect hot water delivered at 60 °C in large systems and 50 °C in small ones." (de "Die Trinkwasserregeln erwarten dennoch Warmwasser mit 60 °C in Großanlagen und 50 °C in Kleinanlagen.", sv "Dricksvattenreglerna förväntar sig ändå varmvatten levererat vid 60 °C i stora system och 50 °C i små."). That is a jurisdiction-specific drinking-water rule with temperature values, stated in the product's voice: the same shape this diff removes from `dhw_legionella_temperature` ("60 °C is the usual recommendation"), and it names neither local guidance nor the installer. `_legionella_help` in `tests/entities.py` reads only the `dhw_legionella_enabled` and `dhw_legionella_temperature` keys, so this leaf is outside the census. The body dispositions only the prefill steps' register-read help. Present on main since c2cb6262d4 (#3225). Fix: reword the leaf in all four files to defer to local guidance and the installer, without the rule or values, and widen the census to every legionella help text (key containing `legionella` under config/options `data_description`, prefill excluded as now), or disposition the leaf in the body with its reason. Evidence: ev/class-open-combi.txt.

## Evidence

- RESULT: reviewed head 1818a7e6833e1ac65244e760c19ce1816e3da720 (ev/HEAD.txt); merge base 180261f94a3212996580a1c5b39755ccaf406769; `git diff <mb>...origin/main -- dev/governance/roles/` empty, so the contract is current.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: rc=0, all 17 new legal-string checks ok (ev/entities-head.txt).
- RESULT: mutation proof re-run with my own mutants (distinct from the fixer's), each a single base-string revert in a fresh worktree at the head, `tests/entities.py` rc=1 with exactly the named check red: sv.json config.step.user.description (notice) KILLED; en.json options hot_water temperatures dhw_min_temperature back to "guaranteed" KILLED (1 leaf); strings.json options legionella dhw_legionella_temperature back to "60 °C is the usual recommendation." KILLED (ev/mut-*.txt).
- RESULT: null control reproduced: base strings from fe7c7b1689 under the head's test, rc=1; notice missing in all four files, "no UI text guarantees an outcome" at 9 leaves per file, all four legionella texts red per file, and the docs label line for hot_water.dhw_schedule_enabled, as the body states (ev/mut-null.txt).
- RESULT: class enumeration for promises: the stem rule and a wider synonym grep (gewährleist, sichergestellt, säkerställ, ensure) over the four string files at the head return no outcome promise beyond the sv warranty noun the body names.
- RESULT: `git merge-tree --write-tree origin/main 1818a7e6833e1ac65244e760c19ce1816e3da720` rc=0, no conflict (ev/merge-tree.txt).
- RESULT: VERSION, manifest and RELEASE_NOTES.md untouched in the three-dot diff.
- RESULT: PNG figure re-derived: docs/img/setup/01-first-screen.png IHDR 1360x1906, matching docs/index.html width/height (ev/png-size.txt).
- RESULT: CI at block time: `merge_train.py classify 1818a7e6833e1ac65244e760c19ce1816e3da720 --pr 4066` prints `WAIT 1818a7e6833e1ac65244e760c19ce1816e3da720 pending: gate red: none` (ev/classify.txt); the block is on the class, not CI, so I did not wait for green.
- RESULT: scope figure `MODE: SCOPED -- 14 script(s) run` and the 14-line docs grep figure were not re-derived by me; I cite them from the body.
