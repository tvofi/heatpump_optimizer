# Round 12 plan: architecture decision records (pre-finder draft, revision 5)

Every record has the same five fields: context, decision, alternatives, consequences, and
the scenarios it serves (PLAN.md step 2, by scenario id). A record marked "approved shape"
is the approved design of the groups it names (`architect-planner.md` step 5), so
`designer.md` is not dispatched for them. Each record holds only if its findings re-verify
at the R12 baseline `<BASE>`. A record whose findings all read NOT-REPRODUCED there is
withdrawn at the re-cut.

## ADR-R12-001: drift owns every instant (approved shape: R12-SEAM-kernel-time)

- Context: #4711, #4712, #4703 and #4569 do zoned arithmetic, decode stored instants and
  compare naive times with aware ones, all outside `drift.py`'s helpers. #4497 lets
  `OverflowError` escape drift's parsers.
- Decision: every elapsed time, shift, decode and comparison goes through drift's
  existing helpers (`stored_instant`, `comparable_ts` and the UTC helpers). The parsers
  bound representable-but-huge input. No helper is added where one already exists.
- Alternatives: (a) fix each site locally. Refused: the next site repeats the defect
  (class P7, roll-up #4767). (b) A new time module. Refused: drift already owns the
  concern, so a second module would create two owners.
- Consequences: R12-SEAM-store waits on this group (its `after` edge), because the store's
  ahead-of-clock bound (#4481) reads `stored_instant`. `dup_pairs` should fall where the
  bypasses duplicate drift's arithmetic.
- Scenarios: S-D1-c, S-D7-b.

## ADR-R12-002: InputReader is the one age gate and EntryConfig the one option parser (approved shape: R12-SEAM-inputs-freshness, -inputs-guards, -entry-config)

- Context: live values are aged outside InputReader (#4563, #4490, #4488, #4493) or not
  aged at all (#4491, #4495). An unavailable source is replaced by an invented value
  (#4492, #4446, #4487). Stored options are re-parsed by raw `float()` (#4710), and the
  coordinator has ten inline readers (#4689).
- Decision: every live read passes InputReader's age and on-change limits. An unavailable
  source is reported missing, and the cycle's existing missing-input path runs. Every
  stored option is read through `EntryConfig`.
- Alternatives: (a) a freshness gate per source. Refused: it recreates the two-owner seam
  of step 1. (b) Keep the 5 degC fallback behind a repair. Refused: the plan would still
  run on a value nobody measured.
- Consequences: the two config groups wait on R12-SEAM-entry-config. `coord_footprint`
  (floor metric) and `dup_pairs` should fall as the inline readers leave the
  coordinator. Fewer inputs reach a solve while a source is down, which is the intended
  trade (S-D1-a).
- Scenarios: S-D1-a, S-D8-a, S-D7-c.

## ADR-R12-003: a load admits a record whole or refuses it loudly (approved shape: R12-SEAM-store)

- Context: #4480 raises at load when an indexed key is missing. #4496 saves a default over
  the stored record when the read fails. #4483 and #4486 drop data silently. #4481 and
  #4482 admit instants that are ahead of the clock.
- Decision: `store.DOMAINS` stays the one schema. A record that is missing an indexed key
  is quarantined, and its domain loads empty. A failed read never writes. Each scrub logs
  once per load.
- Alternatives: (a) default-fill a missing key. Refused: a reader then cannot tell a real
  zero from a filled one (N-silent-zero). (b) Fail setup. Refused: one bad record would
  take the whole entry down (#4480's harm).
- Consequences: a quarantined domain re-learns from empty, so a learner starts cold
  instead of failing the entry. Each scrub is visible in the log.
- Scenarios: S-D1-b, S-D1-c.

## ADR-R12-004: the configured plant decides which features are on (approved shape: R12-SEAM-plant-shape)

- Context: a saved setting does not turn its own feature on (#4445, #4433, #4431). A
  feature runs on a plant that lacks it (#4588, #4585).
- Decision: `topology` and `thermal_model` keep one predicate per feature. A saved answer
  turns its feature on through that predicate, and the advisor lists only what the
  predicate admits.
- Alternatives: (a) flip each flag in the flow that saves it. Refused: the flow would
  become a second owner of the feature's state. (b) Leave advisor lists static. Refused:
  #4585 shows a static list on a plant without the probe.
- Consequences: a feature can change state after an options save without a separate
  toggle. The docs describe that through R12-TEXT-docs-mechanics (ADR-R12-018).
- Scenarios: S-D12-a, S-D17-b.

## ADR-R12-005: one admission predicate per learner; events booked where they happened (approved shape: R12-SEAM-learners-admission, -learners-dhw)

- Context: a setpoint override (#4698) and a hybrid-owned tank (#4697) bypass
  `learning_freeze`. Charges and draws are booked to the wrong event (#4669, #4587, #4647,
  #4434). Overrides are lost on reload (#4457), and experiments are lost on restart
  (#4456).
- Decision: `learning_freeze` is the one predicate. Every DHW event is attributed in
  `heat_energy` or `dhw_learning` before any learner folds it.
- Alternatives: (a) a freeze check inside each learner. Refused: copies of the predicate
  drift apart (N-duplicated-rule). (b) Correct misattributed events after the fold.
  Refused: the fold has already biased the parameter.
- Consequences: learners take fewer intervals while a freeze holds. A learner that loses
  intervals this way is shown by its existing progress entity.
- Scenarios: S-D2-c, S-D12-b.

## ADR-R12-006: the ledger owns settlement (approved shape: R12-SEAM-money-settlement, -money-scenario-hybrid)

- Context: settlement has two owners (PLAN.md step 1). The coordinator books settled
  intervals (#4662, #4664) and computes plan spend four times (#4707).
  `figure_currency` omits the adopted currency (#4559).
- Decision: the ledger books every settled interval piecewise, at that interval's prices,
  fee and month. The coordinator hands the interval over and publishes the ledger's
  figure. Plan spend and the savings percentage each have one implementation.
- Alternatives: (a) fix each booking in place in the coordinator. Refused: two owners
  remain. (b) A new settlement module. Refused: the ledger already owns the receipts.
- Consequences: R12-SEAM-money-settlement waits on R12-SEAM-money-tariff (#4665's
  piecewise fee edge). `coord_footprint` and `dup_pairs` should fall. Published totals
  change by the rounding #4707 removes.
- Scenarios: S-D0-c, S-D7-a.

## ADR-R12-007: what is published is what was solved, under a declared contract; modes own their floors; the cycle owns timing (approved shape: R12-SEAM-solver-publish, -solver-dhw-legs, -modes, -cycle)

- Context: published rows and labels differ from the solve (#4661, #4660, #4657, #4362,
  #4441, #4361). A both step's legs are decided by float noise (#4401). Mode floors cross
  (#4430, #4438). A what-if pair reads two snapshots (#4479), and replay jobs share the
  live model (#4565).
- Decision: every published plan figure is read from the solve's own arrays. Each
  `coordinator.data` key that R12-SEAM-solver-publish corrects is declared in a package
  `TypedDict` on its path. `duty_legs` owns a both step's split. Each mode owns one
  floor. Each solve reads one context snapshot.
- Alternatives: (a) patch each published value at its sensor. Refused: the sensor would
  become a second producer. (b) Leave the keys untyped. Refused: the published contract
  has no owner, so P6's next instance would go unseen.
- Consequences: this is the round's one planned P6 move (`untyped_payload_keys`), and its
  size is pending-baseline. R12-SEAM-cycle's single snapshot moves `shared_inplace_writes`
  and `hub_solve_writes` (N-shared-config).
- Scenarios: S-D0-b, S-D17-a, S-D1-d.

## ADR-R12-008: a write is landed only when it is read back (approved shape: R12-SEAM-actuation-release, -actuation-lifecycle, -actuation-step)

- Context: restore and release count a call to an unavailable entity as landed (#4400).
  `heat_curve.publish` answers True on a failed send (#4406). The W3 latch never releases
  (#4407). Holds are not handed back (#4398, #4399). An unload races an armed write
  (#4478). Writes land in the wrong step (#4408, #4410, #4411).
- Decision: a write is landed when its entity reads the value back. A release hands back
  every hold the plan drops, including the holds of a cycle that failed in its reads.
  Unload restores only after each armed write has landed or failed. The READY prework
  for #4400, #4406 and #4407 is taken in that order, because they share
  `heat_curve.py` and `off_restore.py`.
- Alternatives: (a) a retry count with no read-back. Refused: it repeats
  N12-unverified-write (roll-up #4744). (b) Trust the service call's return value.
  Refused: that return value is #4400's defect.
- Consequences: a write to an unavailable entity stays owed and is retried, so the log
  shows it once (#4499). Unload can take as long as the slowest armed write.
- Scenarios: S-D16-b, S-D1-b.

## ADR-R12-009: test-oracle data lives in the tests (approved shape: R12-SEAM-dead-state)

- Context: #4674 finds production symbols that only the suite reads, and two dead
  name-kept members.
- Decision: the suite reads the owner's own structure (`_MENU_NODES`,
  `__init__.PLATFORM_LIST`). The test-only views are removed. Nothing the product reaches
  is removed. The fixer lists each symbol's production reads at the baseline (expected 0).
- Alternatives: (a) keep the views and mark them test-only. Refused: production would
  still carry test data. (b) Move the views into a `tests/` helper. This is the decision's
  own shape where the suite needs a derived view.
- Consequences: `dead_by_reachability` and `public_unused` (both floor metrics) fall by the
  number removed. Review checks the removal under `fix-review.md` step 14.
- Scenarios: S-D7-b.

## ADR-R12-010: a flow step writes only what it rendered; a source is tested before it is stored (approved shape: R12-SEAM-config-flow-input, -config-validation)

- Context: class N12-flow-discards-input (roll-up #4748): #4447, #4440, #4442 and #4435
  overwrite answers. Sources are stored without a test (#4463, #4465).
- Decision: a step's save merges only the keys that step rendered, each through
  `EntryConfig`. A source is tested by the reader the cycle uses before it is stored. The
  READY prework for #4463 (26 files) is the starting point.
- Alternatives: (a) re-apply defaults after each save. Refused: that overwriting is the
  defect. (b) Test sources at first use. Refused: the setup would accept a source that the
  cycle then rejects.
- Consequences: a flow save can refuse a source it accepted before. The refusal names the
  source.
- Scenarios: S-D4-b, S-D10-b.

## ADR-R12-011: entity metadata states the entity; a handler logs or raises, never both (approved shape: R12-SEAM-entity-metadata, -services-repairs, -blueprints)

- Context: ENUM options include the reserved `unknown` (#4363). Device class and category
  are missing (#4471, #4473). Display names repeat (#4364, #4365). Handlers log and then
  raise (#4467). Blueprints do not do what their pages say (#4459 to #4461).
- Decision: metadata follows Home Assistant's rules for the published value. Display names
  are unique per entry. A handler either logs and returns, or raises. Blueprints are
  tested against their pages.
- Alternatives: (a) suppress the duplicate log at the logger. Refused: the log-then-raise
  rule would stay broken. (b) Rename entity_ids for uniqueness. Refused: that breaks
  installs. Display names change and entity_ids do not.
- Consequences: renamed display names must keep each entity family contiguous, so
  `family_splits` (class N-name-sort) is this group's non-worsening fitness. The plan
  claims no gain on it.
- Scenarios: S-D10-a, S-D8-b.

## ADR-R12-012: the card reads at the owner's units and paints from tokens (approved shape: R12-SEAM-card-data, -card-visual)

- Context: unit and grid mismatches (#4556, #4528), unchecked config (#4426, #4418), and
  contrast, overlap and font-token misses (#4414, #4415, #4419, #4420, #4429).
- Decision: every value the card shows or writes carries the owner's unit and grid. Every
  colour and size comes from the card's tokens, at 3:1 or better for non-text contrast.
- Alternatives: (a) fix each literal colour or size in place. Refused: new literals keep
  appearing (class P9). (b) A theme override file. Refused: it would be a second owner of
  the palette.
- Consequences: if R11-OWNER-SETUP-PROCESS-VIEW is carried, it goes first on the card file
  (hot-file order). Screenshots under `docs/img/card/` are re-rendered by the TEXT group.
- Scenarios: S-D4-a.

## ADR-R12-013: a barrier recognises every spelling of its rule, each with a planted positive (approved shape: R12-SEAM-test-barriers)

- Context: nine barrier findings, each a spelling the barrier misses (#4561, #4562, #4566,
  #4567, #4568, #4572, #4578), plus two missing barriers (#4557, #4550).
- Decision: each spelling the finding names gets one planted positive, beside the existing
  null control. The two new barriers are entries in `tests/entities.py` of the same shape.
- Alternatives: (a) a general AST normaliser for every barrier. Refused for this round: it
  is untested breadth with no finding behind it. (b) Lint rules outside the suite.
  Refused: the barriers belong to the suite's ratchet.
- Consequences: the new barriers may find live instances. Each instance is fixed in the
  group, or recorded as a known-open row with the owner's review.
- Scenarios: S-D3-b, S-D14-a.

## ADR-R12-014: a sighted counter re-records with its reason; a raise is the owner's (approved shape: R12-SEAM-structure-counters)

- Context: eight `tests/structure.py` counters miss spellings. A fixed counter reads
  more, so its measured count rises.
- Decision: each counter fix re-records its row, with the reason in the commit. A
  measured value past its budget waits for the owner's confirmation before the push
  (CLAUDE.md rule 2). R12-RATCHET-LOCAL-ROWS goes first on `tests/structure.py`.
- Alternatives: (a) keep the blind counters. Refused: the budgets would measure less than
  they claim (N-structure-blind). (b) Raise the budgets quietly. Refused by rule 2.
- Consequences: the round's structure holdout reads the fork with the fork's instrument
  (`plan_audit.py snapshot --instrument <BASE>`). Each re-recorded metric is declared
  `--allow structure:<metric>` at the stamp.
- Scenarios: S-D7-b, S-D14-a.

## ADR-R12-015: nothing lands on main without a green gate and an approving review at its head (approved shape: R12-GOV-merge-integrity, -scan-coverage, -supply-chain)

- Context: #4645 (critical): the ruleset-toggle admin merge lands pull requests with a red
  gate and no review. #4596 and #4597 cover verdict and approval provenance. #4595 covers
  CODEOWNERS gaps. #4646 covers mandate grants.
- Decision: the admin-merge instrument refuses any head without a green required gate and
  an approving review at that exact head. The owner's rulings on when an admin merge is
  allowed keep their scope; this record narrows the instrument, not the rulings.
- Alternatives: (a) a policy sentence alone. Refused: the defect is in the instrument.
  (b) Remove the admin path. Refused: the owner ruled it is the remedy for CI starvation
  (2026-12-16).
- Consequences: an admin merge waits for the review at its head. CODEOWNERS, the gates and
  the workflows merge on the owner's approving review.
- Scenarios: S-D11-a, S-D11-b.

## ADR-R12-016: one live control per documented refusal; a record shape a policy states is checked by a script (approved shape: R12-GOV-selftest-seat, -selftest-policy, -ci-hazards, -record-contracts)

- Context: R12-GOV-selftest-seat (14 issues), -selftest-policy (9) and -ci-hazards (7)
  hold refusals with no live control and CI-state misreads. R12-GOV-record-contracts (4)
  holds record shapes no script checks. #4380 is a parsed flag that no caller passes
  (`orchestrator_tick.py`, line 6094 at b29766d502).
- Decision: each refusal gets a self-test row that drives it live and asserts its exit,
  plus a null row, as light carries. #4380's flag is wired or removed, with a row of its
  own. The arch-score gate's control (#4620) sits beside `gate.py`. `score.py`,
  `vector.py`, the weights and the calibration are not edited.
- Alternatives: (a) one generic refusal harness for every instrument. Refused: each refusal
  has its own inputs. (b) Document the refusals only. Refused: an unasserted refusal can
  be deleted with the gate still green.
- Consequences: self-test time grows by one row per refusal, and each row's runtime is
  printed by its group.
- Scenarios: S-D11-b, S-D13-a.

## ADR-R12-017: each mandate is stated once (approved shape: R12-GOV-policy-dedup)

- Context: the same mandates are stated in full in several policy files and in RULINGS.md
  (#4599, #4600, #4601, #4603).
- Decision: each mandate stays in the file that owns it, and every other file cites that
  file. Each change is policy and merges on the owner's approving review.
- Alternatives: (a) keep the copies and add an agreement check. Refused: the copies
  already diverge (#4599). (b) Move every mandate into CLAUDE.md. Refused: CLAUDE.md is the
  index, not the store.
- Consequences: the policy corpus shrinks. A reader follows one citation to reach the
  mandate.
- Scenarios: S-D11-c.

## ADR-R12-018: text after behaviour (approved shape: every R12-TEXT group)

- Context: round 11's ADR-010 found that a text group landing before its behaviour has to
  be re-opened.
- Decision: a TEXT group has `after` edges only to the behaviour groups that change the
  text it states. On a file it merely shares, it is placed later in the hot-file order,
  and that placement is not an edge. Comment groups follow the same rule.
- Alternatives: (a) put text inside each behaviour group. Refused: a light-text carry
  would hold a production review. (b) Text first, then a patch. Refused: the text is
  edited twice.
- Consequences: the DOCS lane forms the round's tail. R11-DOCS-TRUTH-DELTA, if carried,
  goes first.
- Scenarios: S-D5-a, S-D6-a.

## ADR-R12-019: instrument findings in the intake register are built at round 12's start (decided)

- Context: round 11 deferred its D11, D13 and tooling D14 findings to the round-end triage
  under the instrument freeze (card P11). The owner's ruling of 2026-12-19 says every
  r12-intake issue is "closed with the number, or its fix planned".
- Decision: the owner ruled on 2026-12-20, about 09:15Z (ruling P1, relayed by the round-12
  coordinator), that 11 groups with 93 issues between them are built at round 12's start:
  - the nine R12-GOV groups that hold intake issues: merge-integrity, scan-coverage,
    selftest-seat, selftest-policy, ci-hazards, metrics, record-contracts, policy-dedup
    and supply-chain;
  - R12-TEXT-comments-tooling and R12-TEXT-dev-docs.

  Their pending `owner_gate` is removed. Five of them keep their owner-review gate for the
  policy, CODEOWNERS or workflow paths they touch: R12-GOV-merge-integrity,
  -policy-dedup, -record-contracts, -supply-chain and R12-TEXT-dev-docs.
- Alternatives:
  - (a) Follow round 11's precedent and defer all 11 to the round-end triage. Ruled out;
    revision 1 projected it at 311.0 h of wall, against 313.73 h at cap 2.
  - (b) Build only #4645's group. Ruled out.
- Consequences: these 11 groups and the 16 evaluation and ruling groups share the IN and
  C lanes from the start (PLAN.md step 8).
- Scenarios: S-D11-a, S-D11-b, S-D11-c, S-D13-a.

## ADR-R12-020: a prework branch is a starting point, not a fix

- Context: 34 `origin/prework/r12/<n>` branches, all based on `346ae68de9`: 15 READY, 3
  BLOCKED, and 16 with no PREWORK.md.
- Decision: the fixer rebases a READY branch onto `<BASE>`, re-runs the harness at both
  ends and owns the pull request. A branch with no PREWORK.md is an unreviewed delta, and
  its fixer states in the PR whether it took or dropped it. A BLOCKED branch feeds its
  group's design and supplies no code.
- Alternatives: (a) open each READY branch as its own pull request. Refused: the branch is
  not re-verified at `<BASE>`, and the fix would split a seam group. (b) Ignore the
  prework. Refused: it discards measured harness runs.
- Consequences: a READY group's first commit predates `<BASE>`, so `fixer.md` steps 2-8
  re-run after the rebase.
- Scenarios: S-D1-b, S-D16-a, S-D16-b, S-D11-a.

## ADR-R12-021: the scorer's counters are fixed at round 12's start; the round is read by the `<BASE>` scorer (approved shape: R12-ARCHSCORE-COUNTERS)

- Context: six D7 findings (#4675, #4678 to #4682) are blind spots in the archscore
  counters. `architect-planner.md` step 6 forbids a planned move to edit the scorer for
  dS. The owner ruled on card C1 on 2026-12-20: build them at round 12's start as one M
  instrument group with `gates_finders: false`.
- Decision:
  - R12-ARCHSCORE-COUNTERS fixes the six counters. Weights and calibration are untouched.
  - The round's end-to-end dS is read with `score.py` taken from `<BASE>`:
    `git show <BASE>:tools/audit/archscore/...` into a scratch tree, then
    `score.py --diff <BASE> <main after the last merge>`.
  - The corrected scorer's reading of the same pair is recorded beside it, and no move
    is credited for the difference between the two.
  - The group is a findings fix, not a planned move. It carries no dS of its own, and its
    PR's `## Architecture score` block reads the change in instrument, not in code.
- Alternatives:
  - (a) Read the round with the corrected scorer. Refused: dS would then move by
    instrument, which is the metric-gamed case `plan_audit.py ledger` refuses.
  - (b) Build after the round's end-to-end reading. Ruled out by the owner (ruling 0: no
    later-round destination, and C1's start).
- Consequences:
  - `plan_audit.py end-to-end` and the ledger run with the `<BASE>` instrument tree. The
    snapshot already does this for the holdouts with `--instrument <BASE>`.
  - The second reading shows how much the blind spots hid.
- Scenarios: S-D7-a, S-D14-a.

## ADR-R12-022: the six round-11 ACCEPT groups do not gate the finders

- Context: the owner ruled on 2026-12-19, around 14:45Z, that the six ACCEPT groups have
  `gates_finders` false and are built at round 12's start.
- Decision: they go in lane IN with `gates_finders: false` and rank 2, and no `after`
  edges. Their `severity` is `medium`, the value 82 of round 11's 117 IN-lane groups carry.
  Hot-file order:
  - R12-RATCHET-LOCAL-ROWS before R12-SEAM-structure-counters (`tests/structure.py`).
  - R12-CI-STRESS-SCOPE before R12-SEAM-test-gates (`tests/stress.py`).
  - R12-INSTR-OWED-LINES before R12-DESIGN-REVIEW-READINESS (`bus.sh`).
  - R12-INSTR-REF-PRIVACY-ATTRIB before R12-GOV-scan-coverage (`ref_privacy.py`).
  - R12-GOV-merge-integrity before R12-DESIGN-REVIEW-READINESS (`merge_train.py`).
- Alternatives: (a) make them gate the finders. Refused by the owner's ruling. (b) Build
  them after the finders. Refused by the same ruling, which says "at round 12's start".
- Consequences: they share the IN lane's slots with the R12-GOV groups from the start.
- Scenarios: S-D11-b, S-D13-a.

## ADR-R12-023: stamp and record pushes are a named exemption, not a gap (approved shape: R12-GOV-identity-exemption)

- Context: #4609. Eleven of the last 30 main commits have no pull request. CLAUDE.md
  Identity routes stamps over the deploy key (`stamp.py --push --push-key`), and record
  beats push to main. The owner ruled card C2 option (a) on 2026-12-20.
- Decision:
  - CLAUDE.md Identity records an exemption naming the two commit classes, stamp pushes
    and record pushes.
  - The Scorecard reading stays as measured, and every commit it counts falls in a named
    class.
  - Null control: a planted direct push by any other identity is still counted.
- Alternatives:
  - (b) Route stamps and records through pull requests. Not chosen by the owner: every
    stamp would wait on a review.
  - (c) Route records only. Not chosen.
- Consequences: one policy PR in lane C with `gates_finders: false`, approved as ADR-R12-024
  states.
- Scenarios: S-D11-a, S-D11-c.

## ADR-R12-024: two policy groups are approved under the mandate (recorded as relayed)

- Context:
  - The source is relayed. The round-12 coordinator wrote on 2026-12-20: "tvofi,
    2026-12-20, in the round-11 session's chat, 'You approve under the mandate', relayed by
    the round-11 orchestrator".
  - It covers R12-0018-TRIM-DEFINITIONS, which holds the two decision-0018 definition
    changes, and R12-GOV-identity-exemption (card C2).
  - CLAUDE.md's policy section reads "Approval is the owner's approving GitHub review".
  - Mandate 7761231887 has scope `all` and is valid to 2027-01-15T06:14Z. Approving sound
    policy under a scope-all mandate is the standing practice the coordinator cites.
- Decision: the orchestrator approves both pull requests under mandate 7761231887 once
  their reviewer returns `merge`, and neither waits for an owner review. The plan records
  the route as relayed, with the source above. The merge seat confirms that the mandate
  is in force at the merge. Every other owner-review gate stays.
- Alternatives:
  - (a) Owner review for both. This was the plan before the addendum, and it is the
    fallback if the mandate is not in force at the merge.
  - (b) A mandate approval for every policy group. Not ruled; the addendum names these two.
- Consequences: none on the projection, because replan.py models no owner-review wait. The
  decision 0018 rows change by a mandate-approved pull request, and the round's evaluation
  reads them from the merge on.
- Scenarios: S-D11-c, S-D13-a.

## ADR-R12-025: evaluation cards are groups; only the contingent D5 seat is on the path to `<BASE>` (approved shape: every R12-EVAL group, R12-0018-TRIM-DEFINITIONS, R12-OBJECTIVE-THRESHOLDS)

- Context: the round-12 evaluation (`EVALUATION.json` on `handoff/r12-evaluation` at
  15632f0f71) accepted 17 cards. Since the owner's ruling of 2026-12-20 ~10:20Z, every one
  carries `gates_finders: false`, including E12-COVERAGE, E12-D12 and E12-D16, which were
  gating at aab7e9c93c. Until D12.md and D16.md merge, `cut_prompts.py` carries the D12 and
  D16 ledger formats in the finder prompts (`handoff/r12-finder-cut` 1ddb3cc11f).
- Decision:
  - One group per card. The two 0018 cards share one group, and the four threshold cards
    share one S group.
  - All of them build beside the finders.
  - R12-EVAL-COVERAGE-READ waits on R12-0018-TRIM-DEFINITIONS, because its intake-sweep
    rows implement option (b) of E12-TRIM-COVERAGE.
  - band_model_gap stays null.
- Alternatives:
  - (a) Keep E12-COVERAGE, D12 and D16 on the path to `<BASE>`. Ruled out by the owner on
    2026-12-20 at ~10:20Z.
  - (b) Fold the cards into the register groups. Refused: each card names its own object
    and null control.
- Consequences:
  - The path to `<BASE>` holds no plan group unless the D5 seat is needed (ADR-R12-027).
  - Each card group keys its card in the objective, so its rank is 1.
  - D11's coverage is likely to read low again (PLAN.md risk 8).
- Scenarios: S-D3-a, S-D12-a, S-D16-a, S-D13-a.

## ADR-R12-026: the coordinator cap is 3 for round 12

- Context: 17 groups list `coordinator.py` after narrowing. At cap 2 the wall is 313.73 h.
  The owner ruled cap 3 on 2026-12-20.
- Decision: the dispatch and replan.py run at `--coordinator-cap 3`.
- Alternatives: (a) cap 2, with a 313.73 h wall; (b) cut the coordinator's code first
  (ADR-R12-002, -006). That move stays planned, and it is not the lever for the cap.
- Consequences:
  - The wall is 210.73 h and closure is 2026-12-29T18:44Z. The critical path stays
    105.29 h.
  - The risk is three concurrent edits of one file, so the hot-file order on
    `coordinator.py` (PLAN.md step 8) is the merge order.
- Scenarios: S-D7-a.

## ADR-R12-027: a D5 seat over ledger.max_units at `<BASE>` gets a new seat before `<BASE>` (contingent: R12-INSTR-D5-SEAT-CONTINGENT)

- Context: at the finder-cut dry run, D5-s7 (`tests/features.py`) read 4456 units and D5-s9
  read 4460, against a cap of 4500. They cannot be re-split by moving globs. Adding a seat
  changes `audit-find.js` BOXES. The owner ruled R12-PREP-C5 on 2026-12-20.
- Decision:
  - Measure at the `<BASE>` candidate with `check_scopes.py --round 12` and
    `glob_units.py`.
  - If a D5 seat is over 4500, add a seat or split `tests/features.py` on the file axis,
    landing before `<BASE>`.
  - Otherwise the group closes with the reading.
- Alternatives:
  - (a) Raise `ledger.max_units`. Refused: no ruling covers it.
  - (b) Run an over-cap seat anyway. Refused: `audit-find.js` refuses the round at rc 1.
- Consequences:
  - With the seat, the path to `<BASE>` is 20.32 h of plan work. Without it, the path
    holds no plan group.
  - The seat is measured on scopes.json as the start evaluation and the D5/D6 re-split
    leave it. E12-COVERAGE lands later, beside the finders, so the seat has no `after`
    edge.
- Scenarios: S-D5-a.

## ADR-R12-028: round 11's coverage gaps are harness groups, each followed by a catch-up finder pass (approved shape: R12-HARN-D15-INPUTS, -D2-M5, -D6-M2, -D14-GH, R12-D6-UNIT-ROWS, every R12-CATCHUP group)

- Context: round 11's REPORT.json files left steps unreached for want of a harness:
  - D15.M8's cold restart, and D15.M1's single bundle.
  - D2.M5, where 10 of 29 cells were unreached.
  - D6.M2, where 9,742 of 20,782 units were examined.
  - D14.M3 and M4, which lacked 7 GitHub input rows.

  The owner ruled on 2026-12-20 (relayed) that each gap is a round-12 group with
  `gates_finders: false`, and that the finders use it within round 12.
- Decision:
  - One group per gap, plus the D6.md row carry.
  - Each harness group, and R12-EVAL-REGRET-INSTALLS for D15.M9, is followed by a catch-up
    finder pass.
  - Each pass is a roster group with an `after` edge from the harness group and is priced at
    round 11's seat estimate for its step (`owner_price_minutes`, with the ruling as the
    citation).
  - Each pass is dispatched at the merge SHA, restricted to the round-12 cut, and its
    findings enter the register through `audit-find.js`'s catch-up batch.
  - The passes hold neither `<BASE>` nor the other finders, and each finishes before the
    register closes.
- Alternatives:
  - (a) Gate the finders on the harnesses. Ruled out (`gates_finders: false`).
  - (b) Let the next round's finders reach the cells. Ruled out: the ruling is "within
    round 12", and ruling 0 rules out later-round destinations.
  - (c) Re-run the whole dimension at the merge. Refused: only the affected step's cells
    changed.
- Consequences:
  - The cap-3 wall rises to 228.75 h (PLAN.md Revision 4).
  - replan.py counts each pass as a merge, so its CI figures over-count by up to six gate
    runs.
  - D14's seat still reads no GitHub itself; the arm hands it a file.
  - The D15 bundle stays on the owner's host.
- Scenarios: S-D2-a, S-D6-a, S-D14-a, S-D1-b.

## ADR-R12-029: every round-12 open issue closes at one group's merge; class issues close on their enumerator (approved shape: R12-CLASS-CLOSE-PRODUCT, R12-CLASS-CLOSE-GOV, R12-CLASS-R11-RESIDUE, R12-TRIAGE-FRICTION)

- Context:
  - The owner ruled on 2026-12-20 (relayed) that the plan close every open issue not round
    11's.
  - At revision 4, `recount.py` found 80 of round 12's 445 open issues in no group.
    - The 44 class roll-ups. Revision 4 said each closes "when its last member's group
      merges", but no group's merge closed one.
    - 28 round-11 class issues and 8 friction issues that R11-POSTCLOSE-HANDOFF hands to
      round 12 (`COMPLETENESS.txt`).
- Decision:
  - Each open issue that is round 12's sits in exactly one group's `issues`.
  - A roll-up whose members are all in one group joins that group.
  - A roll-up whose members span groups goes to a closure group that runs after every
    member group: R12-CLASS-CLOSE-PRODUCT, or R12-CLASS-CLOSE-GOV for the I-classes and the
    structure, path, comment and detector classes.
  - A handed round-11 class issue goes with its round-12 counterpart. One with no counterpart
    goes to R12-CLASS-R11-RESIDUE, which runs its enumerator and fixes instances to 0.
  - The friction issues go to R12-TRIAGE-FRICTION at the round-end triage. It closes each
    with its figure or builds the countermeasure; routing out of round 12 is not an outcome.
  - A class issue closes when one of these holds:
    - the class enumerator (`tools/audit/classes/ratchet.py`, from round 11's #4518) reads 0
      at the merge SHA with its controls holding;
    - its count is held in `class_ratchet.json` with a cited reason;
    - the class has no enumerator, and the member fixes and a sweep are cited in the body.
- Alternatives:
  - (a) One closure group after every group. Refused: it holds the 23 single-group roll-ups
    to the round's end for no reason.
  - (b) One closure group per class. Refused: 21 more S groups and 21 more gate runs, for the
    same `after` edges.
  - (c) Close a roll-up by hand when its last member merges. Refused: no merge closes it, so
    nothing checks it, and the owner's ruling asks for a plan that closes it.
- Consequences:
  - 5 more groups. The binding chain becomes R12-TEXT-comments-tooling ->
    R12-CLASS-CLOSE-GOV. R12-TRIAGE-FRICTION has no `after` edge; a dispatch rule in its note
    runs it at the round-end triage.
  - A finding the finder phase adds to a class is placed by R12-P3-REPLAN. If it lands in a
    new member group, the roll-up moves to a closure group.
  - The closures depend on #4518 (round 11, open). The fallback is the third closing
    condition above.
  - `recount.py` re-derives the placement at any time; it exits 1 on a gap.
- Scenarios: S-D14-a, S-D11-b, S-D3-b.

## ADR-R12-030: a planned P3 re-plan after the judge, and a fix reserve measured from round 11 (approved shape: R12-P3-REPLAN, R12-RESERVE-01..36)

- Context:
  - The same ruling covers "the new ones that will be found in the finder phase".
  - The draft holds only the intake. The finder delta and the six catch-up passes add
    findings whose count is unknown before the judge folds them.
- Decision:
  - R12-P3-REPLAN runs after round 12's verify and judge.
    - It places every accepted new finding in a round-12 group: its owning seam, a reserve
      group, or R12-CLASS-CLOSE-*.
    - It re-runs replan.py at cap 3 and the objective check, and goes to plan review before
      the fix phase.
  - The fix reserve is 36 groups (XL 3, L 14, M 16, S 3), each after R12-P3-REPLAN.
    - It is round 11's 25 fix groups scaled from the 152 findings they held to round 11's
      215 accepted findings (`dev/audit/rounds/round11/JUDGE.json`, 170 verified + 45
      weakened), keeping round 11's size mix.
    - At round 11's 736.6 open-to-merge minutes per finding, it is 158378 group-minutes.
- Alternatives:
  - (a) No reserve; re-plan only. Refused: the projection would show a closure the finder
    phase cannot meet, and the ruling asks the plan to close those findings.
  - (b) Size the reserve from the r12pre intake rate. Refused: the coordinator's brief asks
    for round 11's actual count and fix minutes.
  - (c) Scale the reserve down for the delta trim. Refused: no measured ratio exists before
    the judge, and the plan does not guess one.
- Consequences:
  - The cap-3 wall rises from 228.75 h to 241.6 h (PLAN.md Revision 5).
  - The re-plan removes unused reserve groups, with the count in its body.
  - The projection starts the re-plan when the catch-ups and the D5 seat finish, because
    replan.py has no judge milestone (risk 14).
- Scenarios: S-D14-a, S-D13-a.

## ADR-R12-031: round 12's register closes only when every new finding's group has merged

- Context: the ruling asks that the finder phase's findings close within round 12. Ruling 0
  (2026-12-20) rules out round 13 as a destination.
- Decision:
  - Round 12's register closes only when every accepted round-12 finding (intake, finder
    phase and catch-up passes) sits in a merged round-12 group.
  - It also requires every issue `recount.py` counts as round 12's to be closed.
  - The rule is `PLAN.json` `finder_phase.register_closure_rule`.
- Alternatives:
  - (a) Close the register at the judge's fold. Refused: findings would outlive the round.
  - (b) Close it at the last planned group. Refused: findings placed by the re-plan would be
    outside it.
- Consequences:
  - Round 12's closeout waits on the last finding group.
  - A late catch-up finding extends the round instead of leaving it.
- Scenarios: S-D14-a, S-D13-a.
