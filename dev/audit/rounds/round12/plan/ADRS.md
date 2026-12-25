# Round 12 plan: architecture decision records (pre-finder draft, revision 7)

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
  One exception: the disinfection write stops being awaited after 10 s, and a slower
  switch can still land after the unload.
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

## ADR-R12-011: entity metadata states the entity; a handler logs or raises, never both (approved shape: R12-SEAM-entity-metadata, -services-repairs, -blueprints, -plan-breach-surface)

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

## ADR-R12-032: Stage A indexed zone-group schema and Stage B per-room ID and actuation-slot stability (approved shape: R12-NZONE-SCHEMA, R12-NZONE-CONFIG-FLOW)

- Context:
  - Owner ruling (2026-12-21): Round 12 ships Stage A (`Zone groups`, `K=1..N` thermal zone
    groups over rooms in `CONF_ROOM_TEMPERATURE_ENTITIES`, bounded by `ROOMS_MAX = 32`), and
    every Stage A contract must be Stage-B-ready so Round 13 (`One zone per room`, active
    per-room `climate` / valve / TRV control) extends Stage A without schema migration or
    data loss.
  - `entry_config.py` currently scatters inline two-zone checks and upper/lower option
    keys across multiple readers.
- Decision:
  - Add a new pure zone-group schema module under `custom_components/heatpump_optimizer/`
    (under 600 LOC, free of Home Assistant runtime state) defining `ZoneGroupSpec`:
    - `group_id: str` (stable slug across reloads, options edits, and Round 13 splits);
    - `rooms: tuple[str, ...]` referencing room entity ids from
      `CONF_ROOM_TEMPERATURE_ENTITIES`, where **1 room = 1 group (`len(rooms) == 1`) requires
      zero schema migration** in Round 13 Stage B;
    - `thermal_mass_kwh_per_k`, `ua_share`, `emitter_share`, `emitter_kind` (`"direct"` |
      `"slab"`), `slab_mass_kwh_per_k`, `slab_transfer_kw_per_k`, `solar_share`, `area_share`,
      `sensor_entity: str | None`, and per-group comfort day/night bounds;
    - `actuation_slot: ZoneActuationSlot | None = None`, a schema-reserved Stage B binding
      record (`climate_entities`, `valve_entities`, `control_mode`, `min_flow_share`) kept
      `None` / inactive in Stage A and omitted from Stage A wizard and options forms (owner
      ruling 2026-12-21), admitted and preserved losslessly by `EntryConfig` and `store.DOMAINS`.
  - Provide lossless `K=1` (single-zone) and legacy ungrouped `K=2` (`upper` / `lower`)
    adapters so unmigrated entries run identically without touching stored keys, and retire
    inline two-zone checks in `entry_config.py`.
  - `R12-NZONE-CONFIG-FLOW` adds the options-flow and wizard zone-group editor in
    `config_flow.py` (keeping the 1-zone / 2-zone quick toggle seamless), extends
    `hpo-suggest/1` in `assistant.py` and `assistant_flow.py`, updates `strings.json` and
    all six `translations/*.json` locales, and re-records `tests/golden/config_flow.json`.
- Alternatives:
  - (a) Encode Stage A as fixed `zone_1..zone_4` option keys. Refused: capped below
    `ROOMS_MAX = 32` and forces a breaking migration in Round 13 when `1 room = 1 group`.
  - (b) Defer the Stage B actuation binding contract altogether until Round 13. Refused:
    `store.DOMAINS` and `EntryConfig` versioning would need a second migration across
    Round 12 installs.
- Consequences:
  - `R12-NZONE-SCHEMA` waits on `R12-SEAM-entry-config` and `R12-SEAM-store`; neither
    `R12-NZONE-SCHEMA` nor `R12-NZONE-CONFIG-FLOW` touches `coordinator.py`.
  - `dup_pairs` moves down or holds as inline two-zone checks leave `entry_config.py`.
- Scenarios: S-D7-c, S-D12-a, S-D4-b, S-D10-b.

## ADR-R12-033: unconditionally monotone K-state physics integrator and Stage-B-ready `[B, K, n]` solver boundary (R12-NZONE-PHYSICS umbrella Wave 1 design; R12-NZONE-SOLVER)

- Context:
  - `#4333` (`R11-OWNER-TWO-TANK-COUPLING-COP`) and `#4359` (`R11-OWNER-SETUP-PROCESS-VIEW`)
    are merged on `origin/main` (`7cb371d3e1`).
  - `_simulate_step_two_zone` in `thermal_model.py` uses explicit sub-stepping tailored to two
    floor masses. At `K=4..32` (`ROOMS_MAX` in Round 13 Stage B), small single-room air/emitter
    masses coupled through open doorways make explicit Euler stiff at 15-minute plan steps,
    forcing small sub-steps that breach Raspberry-Pi-class solve budgets (`D9.md`).
  - Black-box finite-difference L-BFGS-B over `K * n` per-room decision variables scales as
    `O(K^2 * n)` forward rollouts per iteration, which cannot scale to Round 13 per-room
    actuation on Raspberry-Pi-class hardware.
- Decision:
  - `R12-NZONE-PHYSICS` dispatches an **umbrella `designer.md` in Wave 1** fixing the shared
    Stage A / Stage B multi-zone physics and solver interfaces before any `R12-NZONE-*`
    L-group fixer runs.
  - Add a pure zone-physics module (`<1,200 LOC`) implementing a generalized `[B, K, n+1]`
    air and slab state-transition integrator using an **exact matrix-exponential or
    unconditionally monotone implicit `2K x 2K` (or `K x K` air + slab Schur-complement)
    linear transition step** over symmetric `[K, K]` inter-zone conductance coupling
    (`inter_zone_transfer`), pre-factored per step size so batch rollouts stay vectorized
    and unconditionally stable for `K=1..32`.
  - Separate total compressor electrical power `P_elec[B, n]` cleanly from per-group heat
    allocation `Q_group[B, K, n]`: in Stage A `Q_group` is determined by plant circuit shares
    across generalized K-circuit `valve_store.py`, `topology.py`, `process_plant.py`, and
    `presets.py`; in Round 13 Stage B `Q_group` becomes per-room valve/setpoint allocation
    without changing compressor COP or electrical-draw laws.
  - A house that stores no zone groups, with one zone or two floors, keeps the explicit step to the
    last bit (null control: the existing value-bearing golden fixtures are unchanged). A house that
    stores groups, one group included, takes the implicit step and is not bit for bit the ungrouped
    house: with the same figures the two are first-order approximations of the same equations, they
    part by less than 0.05 C in the room over a day on the shipped house, by a few tenths on a light
    one, and a tenth of the step brings them ten times closer. A test holds this for one zone and
    for two floors, with and without a valve, and for one light house.
  - `R12-NZONE-SOLVER` adds a pure zone-solver helper module extracting vectorized `[B, K, n]`
    `_comfort_terms_batch`, `_terminal_cost`, `_stored_thermal_energy`, `_thermostat_demand`,
    `_settlement_schedule`, and generalized K-group `OptimizationResult.zone_trajectories`,
    unblocking `rooms.py` comfort-floor lift (`CONF_ROOM_LIFT_ENABLED`) on multi-zone houses
    and preserving `ledger.py` `REFERENCE_BASIS` stability for legacy `K=1` / `K=2`.
  - The `[B, K, n]` state/transition boundary exposes linear transition operators `(A_step,
    B_step)` so Round 13 Stage B computes **analytic adjoint gradients** in `O(K * n)` or solves
    a **convex QP/LP per-room heat-allocation subproblem** given total plant output, never
    black-box `K * n` finite-difference L-BFGS-B.
- Alternatives:
  - (a) Adaptive explicit-Euler sub-stepping for `K` zones. Refused: stiff small-room modes in
    Stage B force dozens of sub-steps per 15-minute slot and blow the `D9` RPi CPU budget.
  - (b) Merge N-Zone physics and solver changes into `R12-SEAM-plant-laws` and
    `R12-SEAM-solver-objective`. Refused: mixes defect fixes on intake findings with a new
    `K`-zone generalization, obscures per-finding null controls, and creates XL PRs.
- Consequences:
  - `R12-NZONE-PHYSICS` waits on `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, and
    `R12-SEAM-plant-laws`; `R12-NZONE-SOLVER` waits on `R12-NZONE-PHYSICS`,
    `R12-SEAM-solver-objective`, `R12-SEAM-money-settlement`, and `R12-SEAM-modes`. The last two
    are prerequisites, not file order: this group lifts `_settlement_schedule` and the comfort
    floors to `[B, K, n]`, so the settlement rule (ADR-R12-006) and each mode's floor
    (ADR-R12-007) must be the corrected ones before they are vectorized, or both are ported twice.
  - Neither `R12-NZONE-PHYSICS` nor `R12-NZONE-SOLVER` touches `coordinator.py`.
- Scenarios: S-D0-a, S-D2-a, S-D9-a, S-D12-a.

## ADR-R12-034: topology-derived inter-zone coupling and live per-group identifiability evidence for Round 13 Stage B (R12-NZONE-LEARNER)

- Context:
  - Online fitting of `K(K-1)/2` inter-zone conductances alongside `K` envelope UA shares and
    `K` solar apertures from passive indoor temperature trajectories is structurally
    unidentifiable when zones track correlated comfort schedules.
  - Round 13 Stage B (`One zone per room`) needs real-install evidence from Round 12 houses
    showing which room groups are thermally separable and exciting independently.
  - `_async_learn_lower_floor_loss` currently sits inside `coordinator.py`.
- Decision:
  - Add a pure zone-learning module (`<700 LOC`) fitting per-group UA ratios and thermal/solar
    response from `room_history.py` ring history, gated on `identifiability_report` (pairwise
    regressor collinearity `|r| < 0.9` and excitation `t >= 3.0`) and `learning_freeze`.
  - Keep `inter_zone_transfer` strictly **topology-derived** from declared floor/doorway
    adjacency and area shares — never fitted online in Stage A or Stage B.
  - Generalize `fabric_learning.py` re-anchoring and `sysid.py` multi-zone refusal and arming
    predicates to `K` groups.
  - Retire `_async_learn_lower_floor_loss` out of `coordinator.py`, reducing `coordinator.py`
    LOC and `coord_footprint`.
  - Emit per-group identifiability, pairwise collinearity summary, excitation `t`-statistics,
    and room call-share diagnostics through `diagnostics.py` (wired in
    `R12-NZONE-CYCLE-SURFACE`) so Round 12 diagnostics bundles supply the empirical entry
    evidence for Round 13 Stage B.
- Alternatives:
  - (a) Jointly fit `[K, K]` `inter_zone_transfer` online with ridge regularization. Refused:
    collinear zone schedules bias cross-conductance against envelope UA (`N-confounded-learner`).
  - (b) Keep `_async_learn_lower_floor_loss` in `coordinator.py` and add a `K`-zone branch
    beside it. Refused: grows `coordinator.py` and creates two owners of zone UA learning.
- Consequences:
  - `R12-NZONE-LEARNER` waits on `R12-NZONE-SCHEMA`, `R12-SEAM-learners-sysid`, and
    `R12-SEAM-learners-admission`.
  - `R12-NZONE-LEARNER` is one of **only 2** `R12-NZONE-*` groups touching `coordinator.py`,
    and is planned as an architectural move on `coord_footprint`.
- Scenarios: S-D2-a, S-D7-a, S-D12-a.

## ADR-R12-035: typed K-zone payload surface, single static HA device, and multi-climate-ready actuation seam (R12-NZONE-CYCLE-SURFACE)

- Context:
  - `coordinator.py`, `payload.py`, `early_cutoff.py`, `room_source.py`, `services.py`,
    `diagnostics.py`, and `sensor.py` assume at most two named zones (`upper` / `lower`).
  - `services.py` sits near the 50-symbol `.const` import threshold (`const_modules_over_50`
    in `tests/structure_budgets.json`).
  - Existing two-zone installs rely on `UpperFloorTempSensor` and `LowerFloorTempSensor`
    `unique_id` stability and the single static service device contract (`README.md`,
    "One service device, statically", lines 330-333 on `origin/main` `7cb371d3e1`).
  - Round 13 Stage B will actuate multiple `climate` / valve entities with read-back, hold,
    and unload-restore guarantees (`ADR-R12-008`), whereas Stage A writes only to the heat pump.
- Decision:
  - Wire `coordinator.py` via pure zone helpers so `coord_footprint` delta is `<= 0`.
  - Declare typed `ZoneView` / `zones` slices in `payload.py` (`untyped_payload_keys`
    non-worsening).
  - Generalize `early_cutoff.py` (cut off / hold semantics evaluated across all active groups,
    holding when any group is cold), `room_source.py` (K-group weights generalizing
    `ROOM_SOURCE_ZONES`), `services.py` (routing validation through the zone-group module so
    `services.py` adds zero `.const` imports past 50), and `diagnostics.py` (redacting
    free-text group labels via `TO_REDACT` and emitting the per-group identifiability and
    call-share report from `ADR-R12-034`).
  - Preserve `UpperFloorTempSensor` and `LowerFloorTempSensor` `unique_id`s in `sensor.py` as
    Zone 0 and Zone 1 aliases; register optional conditional per-group temperature sensors on
    entry reload (`entity_registry_enabled_default=True` for Stage A up to 4 groups,
    `False` when `K > 4` / Stage B; owner ruling 2026-12-21); attach every entity to the entry's **single static Home Assistant service
    device** (never creating per-zone or per-room HA devices).
  - Stage A writes to the heat pump alone, and a test holds that: a house whose groups store
    climates and valves (`ZoneActuationSlot`) sends no call to any of them through a cycle, an
    early cut-off, an unload and the end of the unload's grace. `off_restore.py` restores by
    consumer key; whoever adds a second target in Round 13 adds its parameter with its caller.
    (Amended 2026-12-24: the decision asked for target descriptors parameterized by actuation
    target id. With one value and one caller that is a dead parameter, as was ruled the
    same day for the solver hooks of ADR-R12-033. Design: `design/r12-nzone-cycle-surface` at `75477dff66`, approved.)
- Alternatives:
  - (a) Create one Home Assistant device per zone group. Refused: violates the integration's
    single static service device contract (`README.md`) and breaks dynamic reload semantics.
  - (b) Import zone-group option constants directly into `services.py`. Refused: pushes
    `services.py` past 50 `.const` imports and trips `const_modules_over_50`.
- Consequences:
  - `R12-NZONE-CYCLE-SURFACE` is the second of **only 2** `R12-NZONE-*` groups touching
    `coordinator.py`, and is sequenced `after: ["R12-NZONE-LEARNER", ...]` so the two groups
    never contend for a coordinator slot under `--coordinator-cap 3`.
- Scenarios: S-D1-b, S-D8-b, S-D10-a, S-D16-b.

## ADR-R12-036: zero-budget-raise pure-module Stage A architecture, coordinator-cap discipline, and Round 13 `R13-PER-ROOM-*` blueprint (approved shape: R12-NZONE-CARD-DOCS; Stage A cross-cutting fitness)

- Context:
  - Several `tests/structure_budgets.json` ratchets sit at zero headroom (`CLAUDE.md` rule 2),
    `www/heatpump-optimizer-card.js` is bounded by `card_clone_copies` and `card_rule_copies`,
    and `--coordinator-cap 3` governs round wall time whenever `coordinator.py` contention grows.
  - Product text, reader docs, production comments, and product bug-class closures must run
    once after Stage A behaviour settles (`ADR-R12-018`, `ADR-R12-029`).
- Decision:
  - All new Stage A domain logic lives in four focused pure modules (`<600 LOC` schema,
    `<700 LOC` learner, `<1,200 LOC` physics, and pure solver helpers, `<2,000 LOC` net new
    across pure helpers after retiring inline two-zone branches) so all 21
    `tests/structure_budgets.json` metrics, `coord_footprint`, `const_modules_over_50`
    (`services.py` `.const <= 50`), `card_clone_copies`, and `card_rule_copies` hold with
    **zero budget raises**.
  - **Only 2** of the 7 `R12-NZONE-*` groups (`R12-NZONE-LEARNER` and
    `R12-NZONE-CYCLE-SURFACE`) touch `coordinator.py`, ordered sequentially by `after:` so peak
    Stage A coordinator concurrency is 1 under `--coordinator-cap 3`.
  - `R12-NZONE-CARD-DOCS` renders dynamic K-zone chart series, setup-tab process-topology
    boxes/pipes, and per-group learner health rows in `www/heatpump-optimizer-card.js` across
    all 6 languages, updates `ROADMAP.md`, `README.md`,
    `docs/{architecture,configuration,dashboard-card,how-it-works,setup}.md`, and re-renders
    `docs/img/card/`.
  - `R12-TEXT-product-strings`, `R12-TEXT-docs-setup`, `R12-TEXT-docs-mechanics`,
    `R12-TEXT-comments-production`, and `R12-CLASS-CLOSE-PRODUCT` wait on Stage A via `after:`.
  - **Round 13 Stage B (`One zone per room`) 3-group extension blueprint** building directly on
    Stage A without rewriting any Stage A module:
    1. `R13-PER-ROOM-SOLVER-ALLOC`: activates per-room `Q_group[B, K, n]` decision allocation
       using `ADR-R12-033`'s `(A_step, B_step)` analytic adjoint / convex QP-LP subproblem,
       gated by `ADR-R12-034`'s live Round 12 identifiability evidence.
    2. `R13-PER-ROOM-ACTUATION-CLIMATE`: activates `ADR-R12-032`'s `ZoneActuationSlot` and
       `ADR-R12-035`'s restore by consumer key, with the target parameter added here, to drive per-room
       `climate` / valve setpoints with verified read-back and unload restore (`ADR-R12-008`).
    3. `R13-PER-ROOM-FLOW-CARD`: exposes `ZoneActuationSlot` binding pickers in
       `config_flow.py` and per-room valve/setpoint state on `ZoneView` in the dashboard card.
- Alternatives:
  - (a) Request `tests/structure_budgets.json` raises for `thermal_model.py`, `optimizer.py`,
    and `coordinator.py` to fit K-zone code inline. Refused: pure domain modules pay down
    monolith complexity and require zero budget raises (`CLAUDE.md` rule 2).
  - (b) Let `R12-TEXT-*` run in parallel with `R12-NZONE-CARD-DOCS` and `R12-NZONE-CONFIG-FLOW`.
    Refused: causes merge churn and stale claims in `strings.json`, `README.md`, and `docs/*`
    (`ADR-R12-018`).
- Consequences:
  - The critical chain moves through Stage A (`R12-SEAM-kernel-time -> R12-SEAM-store ->
    R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE ->
    R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV`, 306.98 h critical
    path, 308.97 h cap-3 wall).
- Scenarios: S-D4-a, S-D5-a, S-D7-a, S-D9-a.

## ADR-R12-037: Process Flow schematic overhaul — BETA label, mockup fidelity, clean P&ID pipework, closed-circuit invariants, and full telemetry density (R12-OWNER-PROCESS-FLOW-OVERHAUL)

- Context:
  - Owner review (2026-12-21) of the shipped Setup / Process Flow schematic view identified four
    defects: (1) visual divergence from the chosen mockup, (2) chunky dashed rectangular loops and
    unreadable crossings/collisions, (3) hydraulically invalid layout with dead-end stubs,
    disconnected branches, and pipes extending past the canvas bounds, and (4) missing operational
    telemetry density compared with the owner HA process flow tab.
- Decision:
  - Mark the shipped Process Flow schematic immediately as **BETA** in the card UI and docs
    (`docs/dashboard-card.md`, `README.md`).
  - Add design-first group `R12-OWNER-PROCESS-FLOW-OVERHAUL` (`size: L`, `lane: CORE`,
    `after: [R12-SEAM-card-visual, R12-SEAM-card-data]`), and sequence `R12-NZONE-CARD-DOCS` after
    it so Stage A K-zone card updates build on the overhauled schematic.
  - Require smooth rounded P&ID SVG pipework with hop-over bridges and stroke/flow hierarchy,
    strict closed-circuit routing within the SVG viewBox (enforced by automated hydraulic-graph and
    bounds assertions in `tests/card_browser.mjs` across all supported topologies), and full
    generalized telemetry density.
  - Remove the `BETA` badge only after all four owner criteria and visual + invariant tests pass.
- Alternatives:
  - (a) Incremental CSS tweaks on the existing dashed-loop router. Refused: cannot fix invalid
    hydraulic topology, dead-end stubs, or missing telemetry contracts.
- Consequences:
  - `R12-OWNER-PROCESS-FLOW-OVERHAUL` does not touch `coordinator.py` and runs design-first with
    zero `structure_budgets.json` raises.
- Scenarios: S-D4-a, S-D12-a.

## ADR-R12-038: one tracked task registry and an ordered unload in the cycle (R12-SEAM-cycle-lifecycle)

- Context: the round-12 register's one critical finding (D1-s1-71) and 15 more at the cycle seam share one root: entry-scoped work is spawned on `hass` directly or through per-call helpers, so unload cannot cancel or await it; stores flush before shutdown (D1-s1-06); loads bypass the store's in-flight barrier (D14-s3-03, D14-s1-02); unload clears process-global keys of other entries (D1-s1-73, D9-s2-02, D9-s2-03). Classes: N-untracked-task, N-restore-race, N-order-coupling, N-registry-leak, N-reap-lock, N-unbudgeted-background.
- Decision: the coordinator owns one task registry per entry; every entry-scoped spawn goes through it; unload runs cancel, await, then flush, then release of this entry's keys only. The designer (designer.md) cuts the module boundary; this ADR fixes the ordering contract.
- Alternatives: per-call-site fixes (refused: the class re-enters at the next spawn, as N-untracked-task did after round 11); moving lifecycle into `__init__.py` (refused: the coordinator already owns `_background_tasks`, a second owner is a two-owner seam).
- Consequences: `coordinator.py` is touched first in the A6 order; this group claims no separate dS. The `shared_inplace_writes` 1 to 0 (+5.44) prediction is attributed to `D7-s2-07` in `R12-SEAM-cycle` (consistent with `PLAN.json["moves"]`).
- Scenarios: robustness (unload under a slow load; reload while a solve runs), maintainability (a new background job cannot be spawned untracked: the N-untracked-task enumerator of ADR-R12-045 refuses it, and this group waits on the group that lands it).

## ADR-R12-039: barrier before ratchet for the four owed classes (R12-INSTR-CLASS-BARRIERS)

- Context: N-order-coupling (4), N-restore-race (4), N-record-before-send (3) and N-unbudgeted-background (1) recur with no barrier; the enumerators that would hold them read 0 and exit 0 on a failed import (D14-s2-01) and drift onto stale helper names (D14-s2-03).
- Decision: first make every class enumerator fail closed with a known-bad control; then land one enumerator per owed class, its count recorded in `class_ratchet.json` at the baseline, so each member group's merge ratchets it down. The barrier is the countermeasure `defect-root-cause.md` takes for these classes; no separate RCA is owed.
- Alternatives: an RCA per class (refused by the mandate: no barrier, no RCA); fixing members first (refused: nothing would stop the next instance).
- Consequences: R12-SEAM-cycle-lifecycle, R12-SEAM-actuation-step, R12-SEAM-store (`D1-s2-74`, `N-restore-race`), R12-SEAM-solver-objective (`D7-s2-06`, `N-order-coupling`), and R12-SEAM-cycle (`D7-s2-07`, `N-order-coupling`) all wait on this group, and each carries its owed class in `PLAN.json["objective"]["groups"][g]["classes"]`.
- Consequences for the class this group does not carry: N-untracked-task is registered by R12-INSTR-UNTRACKED-TASK (ADR-R12-045), after this group, so the open pull request #4839 does not grow.
- Scenarios: governance (a class with a barrier cannot grow silently), test-suite (an enumerator that cannot run fails the gate).

## ADR-R12-040: PureInputBoundary with typed unit and finite codecs (R12-MOVE-M1-INPUT-BOUNDARY, backbone M1)

- Context: P1 carries 16 round-12 instances across the input boundary, the store and the plant; each guard is local, so each new reader re-implements bool rejection, finiteness and overflow handling.
- Decision: one boundary module decodes every raw value through a codec returning a finite typed value or a refusal; readers take decoded values only. Designer cuts the codec set; the fixer migrates the carried sites.
- Alternatives: one more guard per site (the status quo that produced 16 instances); a validation decorator (refused: hides the refusal path from the coverage the mutation gate reads).
- Consequences: waits on the open inputs-guards and kernel-time pull requests. Predicted dS **0**. The seven private crossings the scorer counts are `price_model._raw_value` (read by coordinator) and `manual_plan._pin_is_free`, `thermal_model._mean_humidity` and `thermal_model._step_humidity` (each read by dhw_planner and optimizer); the eight functions over ten parameters are in comfort_band, coordinator, optimizer, thermal_model (three), topology and valve_store. None is in this group's files, so Revision 12's 7 to 4 and 8 to 6 (+1.04) are withdrawn. The move is kept for its P1 and P7 findings. `untyped_payload_keys` already reads 0 at fork `3b7bae2f98`.
- Scenarios: robustness (a corrupt stored string never becomes True or NaN), generality (a new unit enters through one codec).

## ADR-R12-041: SolvePipeline and HubWriteBuffer out of coordinator.py (R12-MOVE-M2-SOLVE-PIPELINE, backbone M2)

- Context: post-solve awaits cross a step boundary without re-cutting the action (D16-s2-01); the fuse guard in the record path has no test (D3-s1-02); the data dict duplicates the horizon across four keys (D9-s2-01). `coord_footprint` reads 2515 and `coordinator_multiassigned_attrs` 99 at the fork.
- Decision: one SolvePipeline object owns cut, solve, record and publish for a step; one HubWriteBuffer is the only writer of hub state after a solve. XL, designer owed.
- Alternatives: splitting coordinator.py by line count (refused: moving a count is metric-gamed by architect-planner.md step 6).
- Consequences: the last `coordinator.py` holder on R12-NZONE-CYCLE-SURFACE's own path; R12-NZONE-LEARNER, R12-SEAM-actuation-lifecycle and R12-MOVE-M3-DUPLICATION may hold the file between them (PLAN.md revision 13, hot-file order). It must keep the approved actuation-release and inputs-freshness contracts. It aims to lower `coord_footprint` (2515 at the fork), `coordinator_multiassigned_attrs` (99) and the one function over ten parameters in its file (`coordinator._replay_step`). No dS is counted: there is no prototype, and the design's prototype sets the figure. Revision 12's +1.12 is withdrawn. `hub_solve_writes` and `coordinator_private_reach` already read 0 at fork `3b7bae2f98`.
- Scenarios: actuation correctness (a write never uses a stale step), maintainability (a new published field is written once).

## ADR-R12-042: one owner per measured copy, and one table per fact across modules (R12-MOVE-M3-DUPLICATION, backbone M3)

- Context: two different things were counted as one through Revision 12. (1) `duplication_copies` reads 9 at the fork, in 7 groups: one in `coordinator.py`, one in `inputs.py`, two in `optimizer.py`, two in `tariff.py`, three in `thermal_model.py`. The pre-round D7 record at 288181b434 (`subseats/a6/coverage.md`) prototyped seven moves, P1 to P7, over five of those groups and two literal classes. (2) services.py duplicates config_flow option ranges, 30 of 43 pairs disagreeing (D7-s3-03), and thermal_model and the coordinator compute divergent combi predicates (D7-s3-02); neither is in any counted group.
- Decision: land all seven prototypes, P2 included, and the two owner tables of (2) in the same group, with the dS credited to the prototypes only. Measured on main 7aaeca63f4 with `plan/prototypes/measure.py`: P1, P2, P3 and P5 remove one copy each and P4 two (9 to 3, +11.80); P6 removes 12 and P7 3 repeated literals (107 to 92, +0.22). Together **+12.02**, no rise in any scored metric or tripwire.
- P2: Revisions 11 and 12 called it inadmissible on finding D7-s1-07. The pushed record and the re-measurement both read it admissible, so it is planned. The fixer re-reads each patch at its own base; one that reads inadmissible there is dropped with its reading, and its share of the dS with it.
- Alternatives: aligning the copies' values (refused: the copies drift again); merging the two optimizer solve paths and the two trajectory preambles, the groups that remain (an XL design each, no prototype: the record found no local edit that removes a rule rather than a count).
- Consequences: P4 and P5 add helper calls inside hot loops and were never run under the stress lane; the fixer runs it alone before claiming them. The files are services, config_flow, thermal_model, coordinator, inputs, optimizer, tariff, valve_store and wood_fuel. This move supplies most of the round's counted dS, so the spread condition stays unmet (owner ruling, option (c)).
- Scenarios: maintainability (one edit per rule), correctness (services and flows refuse the same values).

## ADR-R12-043: declarative options_schema (R12-MOVE-M4-OPTIONS-SCHEMA, stretch M4)

- Context: four monetary options omit the currency scale (D4-s2-01); 15 clearable optional fields cannot be cleared (D17-s1-05); the flow groups related fields apart (D4-s2-05).
- Decision: each option declares unit, clearability and section once; the flow renders from the declaration. It waits on R12-NZONE-CONFIG-FLOW and R12-NZONE-SCHEMA (rank 2) so the zone options enter the schema once; this ADR backs those rank-1-after-rank-2 edges.
- Alternatives: per-field fixes (the fallback if the stretch is cut: the three findings move to R12-SEAM-config-validation, never deferred).
- Consequences: config_flow.py is touched after R12-SEAM-config-validation and M3.
- Scenarios: UI/UX (money fields render in the configured currency), generality (a new option is one declaration).

## ADR-R12-044: one owner per repeated card block and rule (R12-MOVE-M5-CARD-SPLIT, backbone M5)

- Context: the card reads 100 repeated code blocks (`card_clone_copies`) and 67 repeated rules (`card_rule_copies`) at the fork; each repeat is a place a fix lands once and is missed elsewhere, the pattern the round-12 card findings show.
- Decision: each repeated block and rule gets one owner the card imports; the module layout is the designer's. Owner ruling 2026-12-22 pulls it into round 12 because the projection finishes it about ten days sooner with the round closure unchanged.
- Alternatives: keep it in round 13 (later by about ten days, same work); a line-count split (refused: moves no repeat, metric-gamed by step 6).
- Consequences: card.js order is R12-OWNER-PROCESS-FLOW-OVERHAUL > R12-SEAM-card-visual-F > R12-MOVE-M5-CARD-SPLIT > R12-NZONE-CARD-DOCS; this ADR backs the rank-1 R12-NZONE-CARD-DOCS waiting on this rank-2 group. It waits on both card groups because its clone census is only stable once they have merged. No dS is counted: Revision 12's `card_clone_copies` 100 to 60 (+0.73) had no prototype, and the design's prototype sets the figure.
- Scenarios: maintainability (a card fix lands once), UI/UX (theme and token rules hold in every view).

## ADR-R12-045: register N-untracked-task and ratchet it before its members are fixed (approved shape: R12-INSTR-UNTRACKED-TASK)

- Context: the round's one critical finding (D1-s1-71) and D1-s1-05 are of a class `bugclasses.json` does not hold, and no enumerator lists its instances. ADR-R12-038 rested on one. The nearest class, N-unbudgeted-background, asks whether background work is admitted, not whether unload can end it.
- Decision: one small group registers the class, lands `tools/audit/classes/n_untracked_task.py` (fail-closed, with a null and a planted control) and holds its count in `class_ratchet.json`. The merge of R12-SEAM-cycle-lifecycle waits on it and has to bring the count down.
- Alternatives: adding it to #4839 (refused: that pull request is on the critical path and under review); landing it inside R12-SEAM-cycle-lifecycle (refused: the fix would write the measure it is judged by); no enumerator (refused: the class came back after round 11).
- Consequences: the group waits on R12-INSTR-CLASS-BARRIERS, whose fail-closed contract and ratchet rows it extends. Only the merge of R12-SEAM-cycle-lifecycle waits for the enumerator, because the fix must not write the count it is judged by. Its fixer is dispatched when #4839 has merged and its design is approved. The roster has no merge-only edge, so this stands as an `after` edge and the projection reads late: it starts the fix at 12-25 03:51Z, against 12-24 00:34Z without the edge, with the same closure. The start of the design depends on the finding texts: 12 of the group's 16 round-12 ids, the critical D1-s1-71 among them, are not readable on origin. That is the binding delay, not this edge. The enumerator's fixer is dispatched the moment #4839 merges. It is a rank-2 group that rank-1 groups wait on; this ADR backs those edges.
- Scenarios: robustness (unload under a slow load), governance (a class with a barrier cannot grow silently).

## ADR-R12-046: late findings enter through one placement step, and text follows them (approved shape: R12-FINDERS-LATE, R12-P3-REPLAN)

- Context: 20 finder seats (D5, D6, D11, D13) were left out at the finder cutoff. The owner ordered on 2026-12-23 that they finish and that their findings be fixed in round 12, while the fix phase is already running.
- Decision: the seats are one group. After verify and judge, R12-P3-REPLAN places every accepted finding in the live group owning its seam, or in a new round-12 group when that group is handed off. Each R12-TEXT-* and R12-CLASS-CLOSE-* group waits on R12-P3-REPLAN and on every group it adds. The round closes only after those fixes merge.
- Alternatives: holding the fix phase for the late seats (refused: no fix depends on them); adding late findings to diffs under review (refused: a reviewed diff would grow); round 13 (refused: nothing is deferred).
- Consequences: the text groups gain an edge that costs nothing today, since they already wait for the zone chain. Rank-1 text and closure groups wait on rank-2 finder and harness groups; this ADR backs those edges. The projected effect on the closure is in PLAN.md revision 13.
- Scenarios: test-suite and governance (a finding of any seat is fixed in its own round), documentation (text is verified after the behaviour it describes).

## ADR-R12-047: the stale-step enumerator follows calls, not names (approved shape: R12-INSTR-STALE-STEP-PRECISION)

- Context: the N-stale-step-actuation enumerator joins functions by bare name. A learner that calls `note` on its own log therefore reads as an actuator write, and pull request #4843's `record_setpoint_override`, which writes no actuator, reads as a new seam of the class.
- Decision: a call resolves to its class, bases and overrides, to the class its attribute is built from, or to its definition or import; one the tree does not decide keeps the bare-name join. It lands after R12-INSTR-CLASS-BARRIERS and before R12-SEAM-learners-admission.
- Alternatives: recording the false seam in R12-SEAM-learners-admission (refused: the ratchet would hold a count known to be wrong); an exception by function name (refused: it hides the next real one); joining it to #4839 (refused: that pull request is under review and does not grow).
- Consequences: the recorded count goes from 30 to 26 at main, by the handoff's own reading, and is read again after R12-INSTR-CLASS-BARRIERS merges. A rank-2 group goes ahead of rank-1 R12-SEAM-learners-admission; this ADR backs that edge and those of the groups behind it.
- Scenarios: governance (a ratchet row names real sites), actuation correctness (a late write is not lost among false ones).

## ADR-R12-048: a late finding whose owner is closed gets its own small group (approved shape: R12-GOV-inherited-red, R12-GOV-merge-classes)

- Context: two late findings belong to seams whose group takes no new work. D13-s2-01 is on the red-check classifier, and R12-DESIGN-REVIEW-READINESS is done (#4822, #4824). D13-s1-04 is a missing sentence in fix-review.md, and R12-GOV-policy-dedup is under review as #4889.
- Decision: one S group each. The classifier reads main's own result for the same check and step before it calls a red introduced. fix-review.md names the merge classes that need no fix-review verdict, and the owner rules which.
- Alternatives: adding them to #4887 and #4889, which hold the files (refused: a reviewed diff does not grow, ADR-R12-046); one group for both (refused: one is an instrument, the other is policy that waits on the owner's review); R12-GOV-metrics (refused: it owns what is measured, not what a merge is refused for).
- Consequences: two more pull requests. Each shares a file with an open one and merges after it, which is a file order and not an edge. The text and closure groups wait on both, by ADR-R12-046.
- Scenarios: governance (a finding of any seat is fixed in its own round).

## ADR-R12-049: a text is written by the group that changes what it describes, and the rest wait in an order (approved shape: R12-TEXT-*, R12-GOV-ledger-tools, R12-SEAM-modes-F)

- Context: 139 late D5 and D6 findings stand, most of them false sentences. Many describe behaviour that open or planned groups change. The owner ordered on 2026-12-23 that text fixes are planned with that in mind.
- Decision: (1) A group that has not handed off writes the text of what it changes, by a carry in its brief; the finding stays with one text group, which corrects the rest. (2) Text whose files a group still changes waits for that group by an `after` edge. (3) Text of files that nobody changes goes in one early group, R12-TEXT-tools-stable. (4) Eleven false statements that could make a user act wrongly go first in R12-TEXT-act-wrong-first, which waits for nothing. (5) R12-TEXT-verify-final re-checks every text finding after all user-facing groups and before the last stamp. (6) Each file has one text group: R12-TEXT-card, R12-TEXT-comments-tests and R12-TEXT-tests-readme are split off for that.
- Alternatives: all text at the end in the existing six groups (refused: the false statements that matter would stand for a week and the last groups would carry every finding); all text now (refused: most of it would be written twice); the class-closure groups after the final verification (refused: it would add a whole group to the critical chain, and they change no text a user reads).
- Consequences: the final verification replaces R12-CLASS-CLOSE-GOV at the end of the critical chain and is priced longer. It is a deliberate exception to ADR-R12-046, by which closure groups wait on every group a placement adds. Rank-1 text and closure groups wait on rank-2 groups; this ADR backs those edges. R12-SEAM-modes-F and R12-GOV-ledger-tools exist because the groups that own their seams have merged or are under review (ADR-R12-046).
- Scenarios: documentation (text is verified after the behaviour it describes), governance (a finding of any seat is fixed in its own round).

## ADR-R12-050: the end of the text chain runs side by side (approved shape: R12-TEXT-verify-docs, -strings, -card, -comments, -dev)

- Context: after the last feature group, R12-NZONE-CARD-DOCS, the plan ran one text group and then one final verification: 72 h of the 295.67 h critical path. Both waited for more than they read.
- Decision: (1) R12-TEXT-product-strings and R12-TEXT-comments-production wait for R12-NZONE-CYCLE-SURFACE and no longer for R12-NZONE-CARD-DOCS, with which they share no file. #4432 and #4455 move to R12-TEXT-docs-setup so that this holds. (2) R12-TEXT-verify-final becomes five groups by surface: README and docs, UI strings, card, package comments, and tests, tools and development texts. Each waits for every open user-facing group and for the text groups of its own surface, and re-runs every finding of those groups. (3) The last stamp waits for all five. This replaces point 5 of ADR-R12-049; its other points stand.
- Alternatives: R12-TEXT-comments-production in three groups (not taken: no gain on the earlier states, 2.5 h on the real ones, for two more pull requests and reviews); README apart from docs/ (refused: both docs groups edit README.md and docs/configuration.md, so the two parts would wait for the same merges); R12-NZONE-CARD-DOCS beside the docs groups (refused: they edit the same pages).
- Consequences: four more pull requests, each with its own review. A later merge that touches a verified surface sends that part back, also after it has merged. A false sentence that spans two surfaces is caught by the part that reads the later one: docs waits for strings and card, card waits for strings.
- Scenarios: documentation (text is verified after the behaviour it describes), delivery time (0018).

## ADR-R12-051: the D15 instruments are corrected before the D15 catch-up passes (approved shape: R12-HARN-D15-REPLAY)

- Context: three facts that D15's seats rely on are wrong. D15.md dates a cycle by the newest tag, and origin holds archive tags between releases. The synthetic bundle has no version per row and no lifecycle log. The replay seeds every window from the stores of the bundle's end. The group that owned these files, R12-HARN-D15-INPUTS, has merged.
- Decision: one M group corrects all three, and R12-CATCHUP-D15-M1, -M8 and -M9 wait for its merge. The D15.md part merges on the owner's approving review.
- Alternatives: a carry on the catch-up groups (refused: they are finder seats and open no pull request); a text group (refused: they run after the passes that need the correction); running the passes first and discounting their readings (refused: a finding that rests on a wrong version or a future seed would be judged twice).
- Consequences: the D15 passes end about 22 h later in the model, and R12-P3-REPLAN with them. The closure does not move. Rank-1 text and closure groups wait on this rank-2 group through R12-P3-REPLAN, and R12-TEXT-verify-docs waits on R12-RATCHET-LOCAL-ROWS through R12-TEXT-dev-docs; this ADR backs those edges.
- Scenarios: test-suite and governance (a finder's reading rests on an instrument that was shown to read right).

## ADR-R12-052: stored heat is priced at the COP met on the way, and no release carries #4871 without the hot-water repair (R12-SEAM-solver-tank-credit)

- Context: the live roster added this group on 2026-12-24 and named this record, which was on no plan ref. The terminal cost and the deferred energy cost price a tank's whole gap at the COP of its cap temperature, the worst of the span. A combi store ships a plan with an avoidable hot-water breach, and #4871 made that worse in four of eight combi cells and better in two (the roster's carry).
- Decision, as the roster states it: one pure function prices heat between two tank temperatures at the COP met on the way, and both costs call it. R12-SEAM-solver-dhw-legs merges first, #4871 right before this group, and no stamp falls between the two.
- Consequences: R12-NZONE-SOLVER waits for this group, so it is on the way to the critical chain.
- Scenarios: price optimality, comfort.

## ADR-R12-053: the two solve paths share one frame (approved for design: R12-MOVE-M6-SOLVE-FRAME)

- Context: `_optimize_space_only` and `_optimize_with_dhw` spell the same steps in the same order: unpack the horizon, weigh the anticipation, build the objectives, compute the baseline, settle the horizon, price the fuel, compute the saving, build the result. ADR-R12-042 left this pair out because no prototype existed. The savings reference and the settle-up are where this round's solver findings sit (#4871 and R12-SEAM-solver-tank-credit both edit them), and each such change is made twice.
- Decision: one frame owns the steps before and after the solve; each path supplies only its solve. Design first (`designer.md`), reviewed before a fixer starts. The design prototypes the frame and measures the solve before anything is built.
- Alternatives: leave it for round 13 (refused: nothing is deferred); merge the two solves themselves (refused: the hot-water planner's iteration is a different algorithm, not a copy).
- Consequences: no `coordinator.py` slot. It edits `optimizer.py` after R12-SEAM-solver-tank-credit, R12-NZONE-SOLVER and R12-MOVE-M3-DUPLICATION. The pair's removal is worth +5.22 at two copies left; that is the counter's own formula, not a prototype. It is off the critical chain with about 31 h to spare.
- Stop, any one: the design finds that the frame needs a flag per path; the plans differ in one bit on the golden cells; the stress lane is slower than its noise. The case then goes to tvofi. The dates and the way to round 13 are void by the order of 2026-12-25 (ADR-R12-055), and the five `after` edges stay.
- The design answers two real differences: the baseline cost includes hot water on one path only, and the end state is replayed on one path and read from the published walk on the other.
- Fitness functions: the baseline, the settlement, the fuel cost and the saving each have one call site; bit-equal plans on the golden cells, the stress lane, the mutation kill rate of `optimizer.py`, the structure budgets, the tripwires.
- Benefit: less knowledge written twice is what the arm counts. Fewer defects was tested by the study and not shown. Cheaper change is a judgement from the two groups above.
- Scenarios: price optimality (a saving is computed one way), maintainability.

## ADR-R12-054: the special cases leave in groups by owner, off the closing chain (approved shape: R12-SIMPLIFY-P01 to P17)

- Context: tvofi ordered on 2026-12-25 that a special case added in round 12 stays only if it improves something markedly and has a sound reason against the objective function. The judge (audit/r12-special-cases-judge b752a0e03207) ruled 165 rows out, 620 merged into a rule that exists and 127 for round 13, in 17 groups by owning module.
- Decision: (1) One roster group per removal group, with the judge's files, order and proof. (2) Every removal merges before R12-TEXT-comments-production and R12-CLASS-CLOSE-PRODUCT, because both read the code the removals change. (3) A seat whose batch is built but not merged starts on that batch's published head and not on its merge: P02 and P05 on D1, P08 and P11 on D2, P09 and P09-SHORTFALL on P08. The branch holds the batch's commits, so it cannot merge first. P02 and P05 carry no `after` edge on the batch; P08 and P11 carry D2's three groups since Revision 19. The replay prices the merge behind the batch. (4) P09 and P11 have stop dates, since the judge finds the wait free or worth under 0.1 % an item. The shortfall reading is a group of its own, because it cannot wait. P17 has the yardstick below as its stop. (5) P02 merges before R12-NZONE-CONFIG-FLOW, or a stored zone list may hold a key that P02 removes.
- Alternatives: every seat waits for the merges (refused: the round closes 30.6 h later, through P08 and the two groups behind it); one group for all removals (refused: one review over about 1,500 lines in eleven seams); R12-MOVE-M4-OPTIONS-SCHEMA after P14 (refused: M4 is on the critical chain); all removals in round 13 (refused: P01 mends a fault, P02 precedes a stored format, P03 to P06 sit in code that has not shipped).
- Consequences: 15 of the 17 groups in round 12, in 16 rows. P13 goes to round 13 at once, by its own rule, and P14 because M4 keeps its place. The closure moves by 5.5 h, to 2027-01-01T14:20Z, through P17. When a batch head moves, the seats on it rebase; that work is not priced. Rank-1 text and closure groups wait on these rank-2 groups; this ADR backs those edges. No score gain is planned: the judge took no architecture score.
- Stop: none. The stop dates and the yardstick of Revision 17 are void by tvofi's order of 2026-12-25 (ADR-R12-055), and so are the round-13 placements of P13 and P14 named above.
- Fitness functions: the proof named in each group's brief; plans equal, or inside the judge's figures; no new threshold, gate, flag or per-house rule; lines, branches and the architecture score read before and after.
- Scenarios: price optimality and comfort (a removal that makes a supported setup worse stays out), maintainability (one question has one owner), documentation (text is verified after the behaviour it describes).

## ADR-R12-055: nothing of round 12 is deferred; what came back is built on handoffs, in this order (approved shape for the rows with no design of their own)

- Context: tvofi ordered on 2026-12-25 that no work goes to round 13, even when the closure moves, and that the plan is optimized first. Returned: one engine for every house (127 rows), P13, P14, pump control part 2, emitter parts 2 to 4, Version B's two moves and the plan choice for a combi store with one small direct group, which tvofi's group of the same day, a layered combi store, answers.
- Decision: (1) No group has a stop date; a late group moves the closure. (2) A row starts at the handoff of the row it stands on and merges behind it, with one review round that reads what moved. That holds for the texts, the final checks and the closing groups too; none of them merges before every behaviour row has. (3) R12-MOVE-M8-LEARNER-STATE goes before emitter part 3 and the engine, so new learner code is written into its final owner. (4) The emitters land on the one- and two-zone model before the engine, as the owner ordered on 24 December. (5) The engine and the learners' 22 rows are one pull request. Its CPU condition is a row of its own that starts now. (6) Rows that need the coordinator and share files are joined: P13 into P04, emitter part 4 into part 3. (7) No release holds the setup flow without R12-OWNER-COMBI-LAYERED. (8) That group absorbs R12-NZONE-COMBI-PLAN and owns the judge's combi list. It merges behind D2 and P08, and the engine behind it, from the design on: both change the store path in `thermal_model.py`, `valve_store.py` and `zone_physics.py`. (9) Its part 0, the repair of cold rooms in v11.2.0, is a row of its own on main, released ahead of the rest; it goes behind D2 only if it touches the same functions. (10) The round playbook and the clearing of stale documents (R12-OWNER-STATELESS-DOCS, whose part 1 goes ahead on the tools batch) start at the handoff of R12-CLASS-CLOSE-GOV, and the cleanup is the last group: it starts when every other group has merged, because it deletes the branches they stand on.
- Alternatives: each row on the merge of the one before (refused: the round closes 18 h later, and 134 h later with none of the changes); the engine before the emitters (refused: the owner's order); a first pass of the texts now and a late check (refused: 32 h later, and ADR-R12-049 has text wait for the group that changes its files); a small combi row on D2's head now (refused: it would be built and then deleted); the layered group before P08 and P09, or behind both (refused: 3.3 h and 9.5 h later at cap 2, by the plan review's arms); a setup-flow edge on the combi row (refused: the rule for the stamp does the same without holding M4).
- Consequences: closure 2027-01-04T01:53Z at coordinator cap 3, against 2027-01-09T16:02Z unoptimized and the target 2027-01-04T05:19Z; at half speed 2027-01-13T05:48Z. At cap 2 it is 2027-01-06T04:40Z, past the target. The playbook, the stale documents and the cleanup are 54 h of it. A base that changes in review costs its stacked rows a rebase. Rank-1 text and closing groups wait on rank-2 rows; this ADR backs those edges. No score gain is counted: Version B was predicted at no more than +1.65 and has no prototype.
- Fitness functions: the proof in each row's brief; no supported setup worse beyond the paired null; M7 and M8 to the bit; coordinator footprint not up; the engine's solve time within one percent of today's.
- Scenarios: price optimality and comfort, generality (one rule for every house), maintainability (one owner per question), documentation (text is checked after the behaviour it describes).

## ADR-R12-056: the last corrections of the plan: learned settings, part 0 of the layered store, and two owner groups (approved shape for the rows with no design of their own)

- Context: the plan review of revision 20 (3d34479e18) found the learned-setting faults #4926 to #4928 not counted and part 0 of the layered store written as another change than its design. tvofi ordered two more groups on 2026-12-25 and ruled that nothing is deferred.
- Decision: (1) R12-OWNER-LEARNED-EDITS is one rule at one place for every setting a learner owns, in the owner that M8 makes, behind emitter part 1 and M8. (2) Part 0 of R12-OWNER-COMBI-LAYERED plans a combi store as two ordinary tanks, as its approved design will have it, and takes a coordinator slot; so does the rest of the group. This replaces point 9 of ADR-R12-055. (3) R12-NZONE-CONFIG-FLOW merges behind part 0, so a stamp can carry the repair without the flow. (4) The picture of the store is drawn in R12-SIMPLIFY-P17, the one owner of the process view. (5) R12-ONE-ENGINE-CPU starts at P08's handoff. (6) R12-OWNER-NIGHT-MINIMUM stands on D2. R12-OWNER-ASSISTANT-GUIDE stands on M4, part 1 alone and first. (7) R12-OWNER-ARCHSCORE-RECALIBRATION, pull request #4921, merges before the cleanup.
- Alternatives: the learned settings as carries of the closing group (refused: the texts would be read before the code they describe); the arbiter fallback as part 0 (refused by the design: rooms stay colder at a higher cost); the picture as a row of its own (refused: two owners of one view); the setup flow ahead of part 0 (refused: no release could carry the repair until the whole store model is in; the edge costs nothing at cap 3).
- Consequences: closure 2027-01-04T20:54Z at coordinator cap 3, 16 h past the target; 2027-01-07T03:29Z at cap 2; 2027-01-14T19:49Z at half speed. The order of the queue alone moves the date by up to 11 h. A coordinator slot for the learned settings adds 14 h, one for the assistant guide 36 h. No score gain is counted.
- Fitness functions: the 'Done when' lists of the three issues; section 7 of the layered design; the night setting at 0.5 gives today's plans to the bit; the assistant's checks are silent or right on every recorded install; no supported setup worse beyond the paired null.
- Scenarios: price optimality and comfort, robustness (an edit counts), generality (one rule for every learned setting), user experience (the page says what an edit does).
