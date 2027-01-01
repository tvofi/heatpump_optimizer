# verify-D6-6: audit round 13, D6, scope s5

77 findings: 74 verify, 3 weaken, 0 refute, 0 unresolved. All low: none changes what the house does.

The finder's harness gives its reported count for 72 of the 73 documents; ABOUT.md gives 23 instead of 25, because two checks need past commits (HPO_GIT), which this seat may not use. All counts are load-independent.

My own count over the 73 documents is 219 sentences against the finder's 232. I leave out 6 rows as not contradicted and 7 rows of ABOUT.md as undecidable here; the list with reasons is SKIP in v2_docs.py.

Helpers of the cheap kinds gathered quotations; every row was then read, decided and measured here.

## Harnesses

- `rerun_all.sh`, `tabulate_v1.py`, `v1_table.json`: the finder's harness, base and perturbed, per document
- `v2_code.py`: own measurements for 01 to 04
- `v2_docs.py`: own measurement of 05 to 77; `--perturb` flips the code side
- `v2_brief_lint.sh`: 15
- `v2_probes.py`: first probes of doubtful rows (its brief_lint line reads the exit code of `tail` and is superseded by `v2_brief_lint.sh`)
- `sample30.py`: the ledger sample

## Ledger sample (seed 13)

dev/audit/rounds/round13/D6/s5/LEDGER.tsv: 30 of its 2868 `true` rows. **1 of 30 is false or unsupported, a miss rate of 3.3 %.**

- `tests/README.md#18c904d82a` (L135): the printed example gives the closure of tests/stress.py as 61 files; `closure.py select`, the row's own command, prints 76. The finder rowed it `true` with 76 in the result cell. Recorded as a lead, not a finding. It is an example of output, so a lenient reading makes the miss rate 0 of 30.

The 30 rows, in draw order:

- `docs/setup.md#9947320892` L282: holds
- `tools/audit/archscore/ABOUT.md#be1caf883b` L3: holds
- `tools/audit/seat/sweep_template.md#740f37642b` L3: holds
- `tools/audit/seat/instruments/worktree_gc.sh.md#95231e36dd` L3: holds
- `dev/programme/HANDOVER.md#ae0f7a06d3` L24: holds
- `tools/audit/seat/instruments/shims_seat-gh.md#f83880573e` L3: holds
- `docs/setup.md#1141bbe156` L62: holds
- `tools/audit/seat/instruments/tick_loop.sh.md#e2f23db2a9` L3: holds
- `dev/governance/rules/claim-files.md#cc406d6157` L8: holds
- `dev/programme/RULINGS.md#829a723ce9` L560: holds
- `tools/audit/seat/instruments/seat_gen.py.md#784ed83e2e` L3: holds
- `dev/programme/HANDOVER.md#0a7e6e1301` L69: holds
- `dev/audit/README.md#dd0903f77a` L229: holds
- `dev/README.md#1cc3701d3e` L3: holds
- `tools/audit/seat/instruments/machinery_ratchet.py.md#79fa8f51c4` L3: holds
- `dev/programme/RULINGS.md#d3b82fc21e` L202: holds
- `tools/audit/archscore/ABOUT.md#7847b88ed9` L46: holds
- `CLAUDE.md#b8dbcf0c97` L178: holds
- `tools/audit/seat/instruments/bus.sh.md#44ded8362e` L71: holds
- `dev/audit/README.md#aded8b98c6` L185: holds
- `tools/audit/seat/instruments/worktree_gc.sh.md#c0c9a9df79` L3: holds
- `tools/audit/seat/instruments/pulse.py.md#9d38a86da9` L3: holds
- `CLAUDE.md#3ccba0234c` L49: holds
- `tests/README.md#18c904d82a` L135: stale
- `dev/governance/rules/claim-files.md#993e60851a` L6: holds
- `dev/README.md#d636f6287e` L207: holds
- `docs/setup.md#106e218db1` L301: holds
- `tools/audit/seat/instruments/ci_supersede.sh.md#08e651d39e` L3: holds
- `tools/audit/seat/instruments/cancel_superseded.py.md#aee958f0ca` L16: holds
- `dev/governance/rules/ci-autofix.md#6afbd5cd01` L13: holds

## Note on the tree

Five `._*.py` files (archive leftovers of the baseline copy) lie in custom_components/heatpump_optimizer. The archscore metrics fail to decode them, so both the finder's commands and mine filter them out.

## Votes

### D6-s5-01: verify, low

- Number: 8 of 8 convertible flow units
- Metric: flow units for which a reading of 3.0 returns a converted value while the same call logs that no reader converts the unit
- Method: Finder's message_probes.py, base and --perturb; my v2_code.py one: own reading value and 12 units, three of them outside the table.
- Reproduced: 8 base, 0 under --perturb, null 0 (load1 1.87, thread_factor 1.00)
- Independent: 8 false denials, 3 true denials
- Attacks: House effect: none; the value is converted correctly and the line is DEBUG, which Home Assistant does not show unless the user turns it on. Null control holds: a °C reading logs nothing. Second control: gal/min, ft³/min and gal/h log the line and return no value, so there the line is true. The line has no once-only guard, so with DEBUG on it repeats each cycle. Same family as D6-s5-02.
- Reachable: Yes: any flow meter entity; read_flow_kg_s reads state and unit_of_measurement, which the stub models as Home Assistant does.
- Class: P2 (one fact decided twice: the log tests three unit tables, the reader a fourth); the finder said I5
- Seam rule: Yes: it gives the 2 readers that convert after read(), power (1423) and flow (1442); only flow has its table missing from the log test.

### D6-s5-02: verify, low

- Number: 1 write overstated at each budget (2, 4, 6, 10)
- Metric: budget printed in the refusal line less the service calls production sent that day before it
- Method: Finder's probe, base and --perturb; my v2_code.py two drives _write_persistent_target repeatedly and counts real service calls.
- Reproduced: 1 at budgets 4, 8, 12; 0 under --perturb (load1 1.87, thread_factor 1.00)
- Independent: 1 (1 of 2, 3 of 4, 5 of 6, 9 of 10 writes sent)
- Attacks: House effect: none; the last write is rightly kept for the restore. One INFO line a day, guarded by refused_day. Leave-one-out over budgets: 1 in every one of 2, 4, 6, 8, 10, 12. The reading "the budget, reserve included, is used up" softens the sentence but it still says N writes were reached when N-1 were made. The finder gives no null control; its perturbation (+2 to +1) gives 0.
- Reachable: Yes, with the persistent heat-curve option and a small daily budget.
- Class: I5
- Seam rule: Yes: 1 hit, heat_curve.py:660, the only refusal with the reserve.

### D6-s5-03: verify, low

- Number: 0 guards armed by the default, sensor adopted at 3 of 3 solar source settings
- Metric: fuse guards armed by an empty configuration; solar source settings at which the coordinator adopts an assigned radiation sensor
- Method: Finder's fuse_default.py, base and --perturb; my v2_code.py three: EntryConfig of an empty mapping, and a coordinator update with a 321 W/m² sensor at the unset, weather and open_meteo sources. The finder measured only the fuse half.
- Reproduced: 0 base, 1 under --perturb, control 11.04 kW (load1 1.87, thread_factor 1.00)
- Independent: fuse_kw None; radiation 321.0 at all three settings
- Attacks: House effect: none; the strings are reasons in a table whose keys alone are used (FACTORY_KEPT), never shown or logged. The reset keeps the keys either way. Only a developer reads them. Control: 16 A gives 11.04 kW.
- Reachable: The deciding code runs in real Home Assistant; the text itself reaches no user.
- Class: I5
- Seam rule: Yes: the sed range is the whole _WIRING table, which holds both strings.

### D6-s5-04: verify, low

- Number: 25 of 47 scripts
- Metric: gate scripts for which the command line, given the script name, prints another answer than for a file listing that script
- Method: Finder's needs_lease_arg.py, base and --perturb; my v2_code.py four runs the real command line as a subprocess, 94 calls.
- Reproduced: 25 base, 0 under --perturb (load1 1.87, thread_factor 1.00)
- Independent: 25 of 47, understated 0
- Attacks: What a developer meets: a lease or slot taken that is not owed. In none of the 25 does the wrong answer name less than the gate does, so no timing run is spoiled; the cost is waiting. run.sh itself passes a file and is right. One dev/README.md row of D6-s5-09 (3a655cc683) is this same fault.
- Reachable: Development tool only; not in Home Assistant.
- Class: I5
- Seam rule: Nearly: the grep covers dev/README.md, dev/governance and gate_lock.py and finds the one text that passes a script name (dev/README.md) and gate-scoping.md, which names the command without an argument; it does not search tests/README.md, which also names it, without an argument.

### D6-s5-05: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file .claude/skills/steward/SKILL.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.67, thread_factor 1.21; 3 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1df355cdb5 "red whenever a unit is". The sentence holds for every required unit; it fails only for kernel-points (never required) and for arch-score outside custom_components. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-06: verify, low

- Number: 3 contradicted sentences (finder 3)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file .claude/workflows/web-fragments.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 3 base, 0 under --perturb (load1 1.67, thread_factor 1.13; 0 checks of other rows undecided without HPO_GIT)
- Independent: 3 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: cb80f63d60 "four `web-*.js`"; 28fa0376e8 "prints ZERO"; aa1b680fc8 "is a parameter". The weakest row is the worktree root: it is worded as a rule for briefs, and web-fix-wave.js hard-codes the container root. The MODE: FULL row repeats in D6-s5-08. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-07: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file .github/PULL_REQUEST_TEMPLATE.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.67, thread_factor 1.10; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 5432553c6f "`## Architecture score`". The template names a heading no check reads; budget_raise_gate.py wants `## Raise justification`, so a fixer who follows the template is refused once and told the right heading. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-08: verify, low

- Number: 6 contradicted sentences (finder 6)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file CLAUDE.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 6 base, 0 under --perturb (load1 1.67, thread_factor 1.86; 2 checks of other rows undecided without HPO_GIT)
- Independent: 6 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 14a1d7af54 "both print zero"; 2df22548cc "a stated count the tree answers is an error"; a6d7dcd665 "template and contract are one file"; f01a6eec44 "only `Plan review: approve` sends it to the owner"; 75ca6a2b45 "in the owner's own words"; ac7cde8747 "enters the Delivery-status table". The MODE row repeats D6-s5-06, the owner's-words row D6-s5-09. The template row is partial: `## Approval` is owed only on a policy diff. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-09: verify, low

- Number: 15 contradicted sentences (finder 16)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/README.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 16 base, 0 under --perturb (load1 1.67, thread_factor 2.70; 1 checks of other rows undecided without HPO_GIT)
- Independent: 15 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 123890f7b6 "resolves each path"; 9746edc013 "each in the owner's words"; a70d1ee92b "One finder per scope"; 223595aa19 "A head that moved under the review is a blocked verdict"; b35ce5f1c8 "at a pitch"; 3a655cc683 "needs-lease <script>"; 1899c03352 "handoff/audit-r11-roster"; 9b700053cd "cites the contract or instrument guide"; e62ff3e749 "draws three of its jobs"; 4fcba52d33 "records the dispatch through"; 79ab2d4919 "handoff/audit-r10-roster"; 3aa943979b "reviewer-fire opens"; 04517af0b5 "never a re-read"; e1ac8c1e9f "writes the dispatch record"; 4fa5bcbc30 "Each harness states in its own header". The title says 15 and the evidence 16. I do not count "no beat job runs the train": adding an entry to the queue is not running the train. That gives 15. The needs-lease row is the same fault as D6-s5-04. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-10: verify, low

- Number: 11 contradicted sentences (finder 11)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/audit/README.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 11 base, 0 under --perturb (load1 1.86, thread_factor 1.80; 5 checks of other rows undecided without HPO_GIT)
- Independent: 11 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: e9debae297 "--self-test"; 13cdd8ffe6 "PRODUCTION_SLOTS"; 70e0f14cd1 "decision 0016"; bfeeb35349 "inserts relative paths"; 6820c3b1c4 "serialises `stress.py` alone"; d407b35c76 "5 topologies"; 34d5911124 "51-combination"; 939ed70096 "does not exist"; 2a553acdaa "HeatPumpOptimizerSensorBase.__init_subclass__"; 9f5c1e7863 "are its `sleep(0.002)` calls"; 83010500c7 "51 sweep scenarios". I executed the two counts: 55 sweep combinations, 6 coordinator topologies. The 51 stands in two rows of one cause. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-11: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/brief-citations.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.67, thread_factor 1.29; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: e09e481f37 "tests/entities.py:7305". An example, but it is labelled GOOD and says the phrase is still at the range. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-12: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/ci-autofix.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 1.67, thread_factor 1.40; 1 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 10eac2a8b9 "means no bot commit comes"; 3ab8acea00 "fires only *after* UNDER-SCOPED". The same file says the opposite a paragraph later. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-13: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/claim-files.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.67, thread_factor 1.21; 3 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 0f377c62eb "not repaired after the fact". Only the frontmatter description is false; the body describes the repair. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-14: weaken, low

- Number: 2 contradicted sentences (finder 3)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/delivery-status-tracking.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code, lower count because some rows fall or cannot be decided here.
- Reproduced: 3 base, 0 under --perturb (load1 1.67, thread_factor 1.12; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 4a8f52d260 "No seat writes a per-PR"; acfa14c8a0 ".claude/workflows/wave-*-groups.json". Not counted: the nightly row still does row each merge and stamp.py still reads the rows; that the retiring group is done does not make it false. Related: D6-s5-39. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed. Severity stays low; the finding stands with the smaller count.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-15: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/finding-propagation.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.86, thread_factor 1.21; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 330031a673 "`brief_lint.mjs` does it for a roster". Executed: a scripted edit that matches nothing leaves brief_lint at rc 0; a broken file gives rc 1, so the linter does read the file, not the write. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-16: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/ratchet-budgets.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.86, thread_factor 1.41; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 517d649be9 "tools/audit/README.md". dev/audit/README.md stands beside the dead glob in the same list, so the rule still loads; the dead line costs nothing today. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-17: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/governance/rules/writing-for-agents.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 1.86, thread_factor 1.13; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 59234e3a93 "in the same pull request as the merge it records". updated-for must already be on origin/main, so a pull request cannot name its own merge. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-18: weaken, low

- Number: 1 contradicted sentence (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file dev/programme/RULINGS.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code, lower count because some rows fall or cannot be decided here.
- Reproduced: 2 base, 0 under --perturb (load1 1.86, thread_factor 1.77; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 4864a79d04.2 "Implemented in PR 2". Not counted: the 2026-11-15 row quotes a ruling and records a decision, which an unbuilt tool does not make false. The other row stands: first_owed_red is called by its self-test and a replay harness only, never by bus.sh. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed. Severity stays low; the finding stands with the smaller count.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-19: verify, low

- Number: 20 contradicted sentences (finder 21)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file docs/setup.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 21 base, 0 under --perturb (load1 5.47, thread_factor 2.81; 2 checks of other rows undecided without HPO_GIT)
- Independent: 20 base, 0 under my --perturb
- Attacks: A reader setting up the integration. Sentences I count: be1fc284e9 "with a picture of each"; 997363620a "follows the same order the UI does"; df4d38c7a1 "generated renders"; 33d0a6ed10 "English texts"; 57737901c0 "exactly as the flow asks them"; b493ee1ef5 "the one input it will not proceed without"; ac3dbca034 "Learned heat-curve correction"; 84195109a7 "Compressor frequency control"; 3f26ab0f6b "Plan starts from the measured room temperature"; 5d5e559c13 "House heat-loss learner"; 4d60b330a4 "Room thermometers and room lift"; d62a73cf35 "The whole flow, as the integration walks it"; d67697d905 "is the second page of the first group"; 1a75b8a2f8 "moves straight to a screen that reads"; 619dc2fe51 "the wizard continues to the menu"; 7c800ac934 "listed under the form"; 836bfb72bf "the flow continues to the menu"; 0a95e4f4f2 "seven sliders"; 23b33f2061 "either the Quick setup questionnaire"; b79095d9c9 "everything the wizard asked and more". The only reader-facing document here. Not counted: footnote [1], where "every install the table enumerates" can mean the 22 the generator lists. What a household meets: the device page comes before the Quick setup questions, the opposite of the text, and the pictures show old wording. The wizard itself leads the user, so nothing is set wrongly. For the feature table, a buyer could fit an indoor sensor the room list already replaces, or a frequency entity without the power meter it needs; no wrong control follows. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Yes: the config flow and entities it describes run in real Home Assistant.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-20: weaken, low

- Number: 17 contradicted sentences (finder 25)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/archscore/ABOUT.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code, lower count because some rows fall or cannot be decided here.
- Reproduced: 23 base, 0 under --perturb (load1 5.30, thread_factor 3.89; 11 checks of other rows undecided without HPO_GIT)
- Independent: 17 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: c375076a4e "assert each anchor occurs once"; cd0ac947f6 "bound to a local and handed on later"; 19a93db838 "still reads 41"; f9cf48f854 "41 -> 48"; 26ef1da996 "counts modules reaching"; 1c8523724f "reads one walker"; 1258ed9dd7 "each with its null"; 94b675f836 "at most its parameters times"; 7cd8f98336 "Any use counts as a read"; 23be167d04 "read elsewhere in the package"; 6ce35d815a "`store.py`'s"; b5d6431c6e "186"; ecfc771e55 "is a floor on the copies"; 910b0929df "flat on the rest"; ab2215d89b "2566"; 03296484fb "stayed 43"; 899bce728a "1 shared copy". Seven rows rest on the finder's own pins_u1.txt and pins_u2.txt or on past commits (1d5fb926c9 88da370821 b71370c7c6 90e05b236f 65eee19a48 2452f1f8b8 a5ca2c54c1): their commands grep a recorded output, so neither the re-run nor this tree decides them. One row (08925452fb) is not contradicted: the sentence says "as repaired after review" and the recorded repaired figures are 24.32 and 10.62. My run without HPO_GIT gives 23, not 25: two of the seven need history. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed. Severity stays low; the finding stands with the smaller count.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-21: verify, low

- Number: 9 contradicted sentences (finder 9)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/INSTRUMENTS.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 9 base, 0 under --perturb (load1 6.11, thread_factor 2.31; 0 checks of other rows undecided without HPO_GIT)
- Independent: 9 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: b643da128e "runs offline"; b2c8f6a88f "belongs there"; cdf13de714 "in that order (#678)"; 12e3e21ee3 "most seat GitHub reads import"; 62a9a57750 "only the failed required jobs"; ec1784f170 "offline"; 201d27f964 "non-PR-event"; ec1bd5d6af "commits exactly their"; a720d26f7c "snapshots every worktree". Same facts as D6-s5-27 (ci_rerun), -60 (push order), -61 (offline pre-flight) and -76 (wt_sync). The offline row was executed: ci_probe makes 3 refused network calls and passes. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-22: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/app_approve.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.18, thread_factor 1.08; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: cb33d3a11f "`--carry` re-approves". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-23: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/batch_build.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.18, thread_factor 1.20; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 59e9cbb8ee "It runs none of the jobs it lists". The mutation job runs with other arguments than those listed. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-24: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/cancel_superseded.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.18, thread_factor 1.17; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 97318313ce "each orchestrator sweep pass (step 4e)"; 29fce2d0be "one listing per workflow". The listing row fails only with --head-sha. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-25: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/churn_guard.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.33, thread_factor 1.15; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 160085d446 "each unique by its episode"; 7de5777d43 "ends the pass at that read". CHURN-ACT carries no ep= while the sentence says each transition is unique by it. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-26: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/ci_priority.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.33, thread_factor 1.09; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 7fd484fcbc "puts a pull request in main-push". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-27: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/ci_rerun.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.33, thread_factor 1.10; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1c605c5935 "only where a failed job is required". Same predicate as the ci_rerun row of D6-s5-21. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-28: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/ci_supersede.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.33, thread_factor 1.07; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: d10894b7f9 "`DRY=1` cancels nothing". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-29: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/cloud-setup.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.33, thread_factor 1.09; 1 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 2dee1bf16e "only through the environment's variables". session-start.sh appends the exports itself when the environment has none, a second route. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-30: verify, low

- Number: 5 contradicted sentences (finder 5)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/cloud_dispatch.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 5 base, 0 under --perturb (load1 6.33, thread_factor 1.38; 0 checks of other rows undecided without HPO_GIT)
- Independent: 5 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 6b1786059e "never from the tree"; ea1c61a842 "the prompt says only that it is on `PATH`"; 1a9e8cb03e "a reviewer without a nonce or `--pr`"; 0ab2952bca "may push only `design/<group>`"; 705ef1f461 "The split is by carry index". The carry-index row is the weakest: it holds when the design has no parts block. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-31: verify, low

- Number: 7 contradicted sentences (finder 7)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/cloud_relay.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 7 base, 0 under --perturb (load1 6.33, thread_factor 1.96; 0 checks of other rows undecided without HPO_GIT)
- Independent: 7 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1126788461 "grades each refusal against a clean ref"; 0279bf2ebb "it takes the one open-PR listing"; d7353304c2 "A head holding its handoff is owed nothing"; 25502aabdc "is recorded and left alone"; 8086f6d23a "commit newer than it"; 090a400f38 "HELD-NOPR"; 035499f7e8 "SEAT ENDED NO RETURN". The listing-order and carry rows turn on narrow cases (the unreadable-range retry, the carry fold arm). The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-32: verify, low

- Number: 4 contradicted sentences (finder 4)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/corpus_mirror.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 4 base, 0 under --perturb (load1 6.33, thread_factor 1.29; 1 checks of other rows undecided without HPO_GIT)
- Independent: 4 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 65aee60008 "the query asked once more"; 3dcf4f1675 "A ref namespace outside heads, tags and pull"; 62afbf901b "read again by the next"; 8ccd3e21fd "never a dropped row". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-33: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/depgraph.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.33, thread_factor 1.05; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: f4bca87561 "never OK". Executed: check() with an equal graph and an unread alerts read returns 0 and prints OK. Of the instrument rows this is among the few that could mislead: an unread security listing reads as clean. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-34: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/enumerate.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.33, thread_factor 1.10; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 516d1f45d5 "for the briefs that will cite them"; 3a0fa4c10e "plants a fake repo per universe". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-35: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/failure_logs.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.33, thread_factor 1.04; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: fd64047149 "red-then-green is not read as a failure". Executed with the shipped jq: a red followed by a newer green of one name is still listed. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-36: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/finder_overlap.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.33, thread_factor 1.21; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: f67c916017 "null controls are in the script's docstring"; e81f354171 "33 mutants". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-37: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/gh_read.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.09; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 83f92b6119 "the one ETag-conditional read". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-38: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/gh_read_run.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.09; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1adcdf4691 "with the attempt count on the last line". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-39: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/handoff_push.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.06, thread_factor 1.05; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: aa6ca335ec "its own delivery row"; f0b2105522 "(open, update, row)". Both rows are one cause: the delivery row was removed. Related: D6-s5-14. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-40: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/head_ready.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.07; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 82d77172e1 "refuses at every stage". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-41: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/heartbeat.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.06, thread_factor 1.06; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 390e1dbede "tick=<rc>`"; 80cefb2722 "retires the call from `tick_loop.sh`". The second row also reads as a plan; the call is still in tick_loop.sh. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-42: verify, low

- Number: 5 contradicted sentences (finder 5)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/loop_ledger.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 5 base, 0 under --perturb (load1 6.06, thread_factor 1.47; 0 checks of other rows undecided without HPO_GIT)
- Independent: 5 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 62d8ff0246 "Report-only"; 71e9fa58bd "each written only through"; 88fc87a291 "a two-commit history"; 19b4d10823 "written only by `roster_edit.py set-bug"; 9f44f8129d "an issue of an escape group". Two rows are one cause, append-group; executed, it stores found_by "nobody". The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-43: verify, low

- Number: 17 contradicted sentences (finder 18)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/merge_train.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 18 base, 0 under --perturb (load1 6.06, thread_factor 1.79; 0 checks of other rows undecided without HPO_GIT)
- Independent: 17 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 7301be6ec4 "such a head has no `pull_request` run"; df4773ba75 "with nothing re-posted"; b07def0903 "Every `gh api` GET"; df6ca640f9 "cannot move a base"; 9a7bd56495 "one mutant per arm"; 733cf3b44c "spooled into one"; 4b51b0b9f9 "Any failed read is `BLAST unread`"; 0e1da0713d "an unread pull request"; 39cb9b6fbf "before any fetch"; 39962f9c63 "apply one admission rule"; ebd14aea9b "one mutant per arm"; 8595c479d9 "puts an entry first in the next batch"; 8b38dbc2ce "one mutant per arm"; 3cc9499399 "one mutant per arm"; 7e3f931e65 "one mutant per arm"; b3a2f4ad2e "latest run of each required context"; 21c1321be2 "a job-level cancelled or startup_failure". Not counted: `--main` "less the PR-only ones" is true of an empty set. Five of the rows are one cause, mutant harnesses whose anchors are gone; executed, each of the five has at least one dead mutant beyond its M0 null row. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-44: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/open_driver.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.06, thread_factor 1.11; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 5086e15809 "drops a moved handoff"; fb4e0b30e4 "each pass". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-45: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/open_pr.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.23; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: e062922763 "only a close that fails prints `ROWLESS`". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-46: verify, low

- Number: 4 contradicted sentences (finder 4)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/orchestrator_tick.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 4 base, 0 under --perturb (load1 6.06, thread_factor 1.20; 0 checks of other rows undecided without HPO_GIT)
- Independent: 4 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 48c1253284 "Every failed lane at main's tip"; d52abd8998 "never a silent skip"; 5ddd1ec89e "for each open non-draft PR whose head"; 2c01c7c774 "for each complete handoff". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-47: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/origin_scan.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.11; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1011cdcd52 "Refusal: none; it only reads". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-48: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/owed_unactioned.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.10; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: ea1958f10b "whole owed family". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-49: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/plan_audit.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.18; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: a32d23820a "reads every input at that SHA". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-50: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/plan_public.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.09; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: d5e019b2f6 "the one spelling of the public address". The page still gets the right address; the second spelling is a literal in an issue template. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-51: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/plan_table.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.04; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 0775d46249 "Refusal: none". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-52: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/postmerge.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.11; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: b1f9b10cc6 "a refusal prints `set-stage owed". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-53: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/pr_args.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.14; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 018bcf1fd4 "Only the lock exits 75". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-54: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/pr_cap.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.08; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 34453071d6 "(reported, not gated)". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-55: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/prepare_baseline.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.04; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: dfd616f2d2 "fails the `recorded_at` check on every mutant". Executed: in a git-less copy recorded_at_unreachable returns None. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-56: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/prepr.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.05; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1d4c53c37d "is kept an hour". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-57: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/probe_bridge.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.06; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: b4843bb896 "on every pull request". The step is scoped by the diff. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-58: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/prune_refs.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.06, thread_factor 1.17; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 4f21c1cb9c "no tip is ever dropped unarchived"; e9ba39bc4f "`dispatch/*T*`". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-59: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/pulse.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.11; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 9a3231712b "once per `seat_alives` entry". One run with a repeated flag. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-60: verify, low

- Number: 3 contradicted sentences (finder 3)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/push.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 3 base, 0 under --perturb (load1 6.06, thread_factor 1.05; 0 checks of other rows undecided without HPO_GIT)
- Independent: 3 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 5298905ba0 "in that order (#678)"; 80fe6a9e06 "tvofi-identity pushes only"; 61ad054257 "can never land on your review head". push.sh refuses the very identity the sentence sends to it. The order row repeats D6-s5-21. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-61: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/queue_pre_flight.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.06, thread_factor 1.08; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 997694fc94 "admission reads offline"; 182fcb365b "never new ones". Same fact as the offline row of D6-s5-21. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-62: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/record_row.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 6.06, thread_factor 1.08; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: ddd8ca0f6e "any file but a new one-line row". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-63: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/regret_oracle.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 6.06, thread_factor 1.12; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 52affa1ef3 "its reason derived from `replay_doc.py`"; 5e6ee36347 "`tests.yml`'s `arch-instrument` job". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-64: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/role_pack.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 5.82, thread_factor 1.12; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 23294571f4 "a pack larger than the files it frames". Executed with a header line of two million characters: accepted; a stray line is refused, so the other rules work. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-65: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/roster_edit.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 5.82, thread_factor 1.15; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: c2bf88607a "next_step\u007cnote>"; d9b2c72264 "7503". The 7503 is an old roster's length used as an illustration. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-66: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/round_metrics.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 5.82, thread_factor 1.19; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: ac991a51b7 "null control are the script's docstring"; 50bf9b4ca0 "Where the round holds `sweep_coverage.json`". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-67: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/scorecard.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 5.82, thread_factor 1.24; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 1c0d323d26 "only non-success runs without a listing"; 352f7a9a6a "the digest hears only". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-68: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/selftest_absorb.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 5.82, thread_factor 1.13; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 889c05e4e7 "`clean` otherwise". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-69: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/selftest_wiring.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 5.82, thread_factor 1.06; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 0829cc3b83 "(`--check`, `--self-test`)". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-70: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/shims_seat-gh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 5.82, thread_factor 1.21; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: dfec0cd4a3 "the tree's own `tools/pr/gh_comment.py`". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-71: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/sweep_template.md.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 5.82, thread_factor 1.05; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 06b17854e3 "the rule file". Same fact as the first row of D6-s5-77. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-72: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/tick_loop.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 5.82, thread_factor 1.21; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 43c078ad6b "behind=<n>` line to stdout"; 3522ed6432 "So no caller variable". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-73: verify, low

- Number: 3 contradicted sentences (finder 3)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/train.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 3 base, 0 under --perturb (load1 5.82, thread_factor 1.09; 1 checks of other rows undecided without HPO_GIT)
- Independent: 3 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: 50b07a7e9d "take over only by removing it"; f32491cf35 "argv carrying no flag"; 6abf0ff5aa "(shape, open, base, carry, row, budget-raise, policy)". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-74: verify, low

- Number: 3 contradicted sentences (finder 3)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/verdict_audit.py.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 3 base, 0 under --perturb (load1 5.82, thread_factor 1.06; 0 checks of other rows undecided without HPO_GIT)
- Independent: 3 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: f18ce20931 "only main-merged since"; b63ee74c8c "Held means queued in a train log"; 3d9facb3b6 "each owed state beside its held null control". The held rule repeats in two rows of D6-s5-77. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-75: verify, low

- Number: 2 contradicted sentences (finder 2)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/worktree_gc.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 2 base, 0 under --perturb (load1 5.82, thread_factor 1.12; 0 checks of other rows undecided without HPO_GIT)
- Independent: 2 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: c344a6d925 "unless a process has its cwd inside"; 8887cc58f3 "Every removal arm". I looked for a reading under which the sentence is true and found none that covers its wording. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-76: verify, low

- Number: 1 contradicted sentence (finder 1)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/instruments/wt_sync.sh.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 1 base, 0 under --perturb (load1 5.82, thread_factor 1.04; 0 checks of other rows undecided without HPO_GIT)
- Independent: 1 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: ea0aaf0e0d "plus the orchestrator scratch". Same script as the wt_sync row of D6-s5-21. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.

### D6-s5-77: verify, low

- Number: 14 contradicted sentences (finder 14)
- Metric: units of the document that still hold the phrase I name while the deciding text or command output I chose still contradicts it
- Method: Finder's run_checks.py --file tools/audit/seat/sweep_template.md, base and --perturb; my v2_docs.py with my own phrase, deciding literal or executed command per sentence, base and --perturb; each sentence then read against its code.
- Reproduced: 14 base, 0 under --perturb (load1 5.82, thread_factor 1.71; 0 checks of other rows undecided without HPO_GIT)
- Independent: 14 base, 0 under my --perturb
- Attacks: Only a developer or an agent seat reads this; the house does nothing wrong. Sentences I count: a10bbbb034 "cites the rule file each step carries out"; d00d9b2584 "holding every placeholder below"; 037f2c4789 "refuses a placeholder the overlay leaves unfilled"; 197b291183 "plan_live_refs"; e64fcc6c7f "plan_in_flight"; 08a44599a0 "a list"; 7f8812bca4 "within 12 h holds"; 31dd10e948 "holds its queued pull requests"; c6fd221b86 "heavy slot"; 5de7bab68f "policy head goes the batch's serial route"; acd8ed6523 "prints an `UNHELD` line"; efbf86c2bc "for the train, review, fixer and CI queues alike"; 08f1048d85 "`critical_path`"; 1ccb659430 "sweep". The render rows were executed: an empty plan_live_refs, an empty plan_in_flight and a list for claude_projects are all refused. Overlaps D6-s5-71 and -74. The finder's --perturb only drops the sentences it counts, so its 0 follows by construction; mine flips the deciding code text instead and also gives 0. No cost or gain is claimed, so no null control is owed.
- Reachable: Development text and tooling; not part of the installed integration.
- Class: I5
- Seam rule: Partly. The harness half lists this document's rows; the grep half lists 287 rows in 84 files, every one already judged false by the finder. It enumerates recorded rows, not sentences: my sample of 30 `true` rows holds 1 stale sentence the rule cannot list.
