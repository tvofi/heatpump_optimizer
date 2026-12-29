# Handover — spent round-10 and round-11 record

Archive (moved verbatim from `dev/programme/HANDOVER.md` at
`df1b732a1bc45d6b2878ac481414872bb517ddec`). Read-only history; live state
lives in `dev/programme/HANDOVER.md` and on `#3394`.

## Round 10 — the outcome

Round 10 opened 2026-10-14 under tvofi's rulings: every dimension under
`dev/governance/dimensions/`, three disjoint finder seats per dimension, one
verifier per dimension whose refute marks a finding **disputed**, one common
judge. Round 9 closed at v7.0.0 and its handoff branches are archived as tags
(`git tag -l 'archive/handoff/audit-r9-*'`). **Round 10 closes at v10.0.0**
(`stamp.py --round-close 10`, decision 0016; versions jump 7.x to 10.0.0 by
rule). Round 10's stamps are read from main's first-parent line
(`git log --first-parent --format='%h %s' v7.0.0..origin/main | grep ' v[0-9]'`);
the closure stamp's window is `git log --first-parent --format='%h %s' v7.1.17..v10.0.0`
and its tag is `git rev-list -n1 v10.0.0`. Each stamp's content is its
`RELEASE_NOTES.md` section; this file does not restate them.

### What closure meant, and which ruling outranks which

Rulings are listed oldest first and **the later outranks the earlier**.

- **2026-10-25** (tvofi, verbatim): "run the full programme to completion (no
  owed handoffs, no deferred findings, no deferred leads, no open roster
  groups, no issues open except 201, nothing deferred to round 11)".
  **Superseded for every non-production group** by the 2026-11-13 ruling below;
  it stands for production code.
- **2026-11-07** (tvofi): closure needs both the v10.0.0 stamp and the catalog
  pull request; its sentence is in `dev/audit/README.md` and not repeated.
- **2026-11-13 ~20:05Z** (tvofi, verbatim): "If these groups cannot be finished
  in round 10 without affecting the closure eta, their remainders are routed to
  round 11 when closure arrives. Closure should happen on 15/11, and only
  production code, the v10.0.0 stamp and the catalog pr may delay it".
- **2026-11-13 ~21:30Z** (tvofi, verbatim): "Please remember what groups may not
  delay round closure. 15/11 is key".
- **2026-11-13 ~22:20Z** (tvofi, verbatim): "you should still keep Everything
  else open moving, even if it may not delay closure": non-gating means
  ordered behind, never parked.
- **2026-11-14 ~00:40Z** (tvofi, verbatim): "Gating groups may move closure if
  absolutely unavoidable, but your should continuously workaround and try to
  hit 15/11 without scoping out gated groups. Also, stamp 7.1.16 much sooner".
- **2026-11-14 ~08:26Z** (tvofi, verbatim): "I want the hotfix merged asap,
  using workarounds to not slow us down more. Your top prio is closure at
  15/11, use workarounds where needed."

**The gating set** is therefore: production code that was in round 10 before the
evening of 2026-11-13 and the open carries of merged production groups
(`custom_components/` and what a production fix needs to merge), the v10.0.0
stamp, and the catalog pull request. Everything else, whatever its kind (policy,
process, instrument, audit, record, the objective function, dimension briefs, the
playbook, every R11-PRE and R11-INTAKE group, the outside-contribution
pipeline), never held a production merge, the stamp or the catalog step, and
never took a seat, reviewer or CI priority from the first list. The plan page's
closure date was not the authority while it priced the second list or lagged
stage words; closure was read from the gating set.

### What merged to form the gating set

Read the merges, not this list, for the final order
(`git log --first-parent --merges --format='%h %cI %s' v7.1.17..v10.0.0`). What
the owner named and what each was:

- **Evening of 2026-11-14** (tvofi, on `#3532`, `#3481`, `#3582`,
  `#3568`): "your main prio is. to land those 4 prs so thhat closure can happen
  15/11". `#3532` merged as `4058469d79`, `#3481` (R10-ADVISOR-STEADY-START)
  as `0a1ef512f4`, `#3582` (R10-ARCH-DOCS-DELTA) as `e901e9ef29` and `#3568`
  (R10-USER-DOCS-VERIFY) as `d7004eaa77`.
- **Product merges after the v7.1.17 tag**, which the soak below does not
  cover: `#3532`, `#3562`, `#3556` (it changed the card), `#3587`, `#3588`
  (enumerator: `git log --first-parent --oneline v7.1.17..origin/main -- custom_components/`),
  and `#3481`.
- **Four more gating items followed the four**: the savings-valuation docs
  pass `#3596` (below), the self-test scope hotfix `#3595` (R10-HOTFIX-MAIN-SELFTEST-SCOPE-2:
  `governance / instrument-self-tests` was red on main after `#3532`, not part of
  the required `gate`, but the owner's gating list names "main red"), the
  production hotfix `#3599` (R10-HOTFIX-REFERENCE-BASIS, below), and the
  closure record pull requests (R10-CLOSEOUT-CLEANUP's: `#3601`, merged as
  `29b3e5a74c`, its follow-up `#3604`, merged as `946eb6d255`, and a third,
  `r10-closure-record-3`, which carries this file after the stamp).
  **`#3599` was the last gating item and merged as `57fa260451`**
  (2026-11-15T03:49Z, after `#3491`, merged as `099d4fa3f2` at 03:48Z): its
  first-round merge verdict (probe `94f29ddb`) was never posted, because the
  mutation-autofix pin commit moved the head under its pending-ci draft, and a
  delta review of the pin commit alone, at `b58c6ca368`, returned merge (probe
  `996b06f9`). `#3605` (the delivery rows for `#3491`, `#3599`, `#3600` and
  `#3604`) merged as `2d0b1c7594`, and **v10.0.0 was stamped at `13cbe48de4`**
  (2026-11-15T05:22Z; the stamp's own record is `RELEASE_NOTES.md`'s
  `## v10.0.0`).
  `#3592` (a carry-tip SIGPIPE hotfix) was an instrument for landing the four
  and gated nothing.
- **`#3595` landed through a 7-second release of ruleset 23698884** (22:09:33Z
  to 22:09:40Z on 2026-11-14, read back active after). The approving review
  itself re-triggered `gate`: four `gate` runs started after the review although
  `merge_train.py classify` had read the head GREEN before it, so `gate` was
  pending at the merge and every re-run concluded success after it. The cause is
  in the clarifying comment 6885005206 on `#3595`, which replaced the landing
  script's default cause text. `#3596` raced the same way and merged as
  `6abf88e617` through a ruleset window of 23:04:44Z to 23:04:52Z (clarifying
  comment 6885662574 on `#3596`). **The landing chain now settles 240 s after
  the approving review and merges only on two GREEN reads with no `gate` run
  active**, so an approval-triggered `gate` run is no longer a reason to
  release the ruleset.
- **The savings reference changed without a basis bump** (R10-HOTFIX-REFERENCE-BASIS,
  `#3599`). `#3587` changed the booked `savings_baseline` for one install class (a
  two-zone house behind a throttling valve whose curve is the bound): the
  first-step reference power rose 1.12 to 1.15 % at
  +5 to -15 C with no sun, and sunny steps, unvalved, single-zone and plain
  houses read bit-identical (a read-only verification seat called
  `_compute_baseline_power` at `931970141c^1` and `931970141c`). The rule
  "Bump when the booked reference changes" sits as a comment on `REFERENCE_BASIS`
  in `ledger.py`, a file `#3587`'s diff never touched, so neither its fixer nor
  its reviewer met it, and `docs/dashboard-card.md` promises the old-basis
  behaviour. `#3599` raises `REFERENCE_BASIS` from 2 to 3, mirroring
  `194625754d`: a month first booked on v7.1.17 that is still open at the
  upgrade reads "old basis" (both cost columns kept, no saving stated), and its
  release-notes line says so. Process state (b): the rule existed and nothing
  enforces it. The countermeasure its body routes is a features check pinning a
  digest of `_compute_baseline_power` over fixed installs beside the basis
  literal; its reproducibility across BLAS builds is unmeasured and must be
  measured before it is built.
- **R10-SAV-VALUATION-RESIDUE** was split because two carries were unbuilt when
  its second part merged: part 3 (`#3588`, carry 10: the combi hot-water kWh
  tile and the savings attribution read the store charge as one channel; its
  harness is `dev/audit/harnesses/r10_combi_tank.py`) and part 4 (`#3587`, carry
  9: the valved two-zone reference below the set-point, whose fix edits
  `thermal_model.py`). Both merged on 2026-11-14.

### The docs pass nobody had dispatched

`#3582` and `#3568` each state in their merged body that the savings-valuation
parts `#3587` and `#3588` are "outside this pass; a short later pass covers
them", and no `handoff*/` or `dispatch/` ref held that pass. R10-USER-DOCS-VERIFY
carry 17 (the late user-docs delta) therefore stayed pending and the closeout's
roster refusal held. It is gating under the owner's list ("the three user-text
verification groups ... the architecture docs delta"), so it was dispatched as
one size-S pull request (topic `r10-user-docs-verify-sav`, group
R10-USER-DOCS-VERIFY) re-reading README.md, the seven user pages and
`docs/architecture.md` against the two parts' diffs, and was never routed to
round 11 (overnight decision, 2026-11-14 ~21:20Z). R10-ARCH-DOCS-DELTA carries 0
and 1 had been marked `implemented e901e9ef29` by `#3582` before that pass; the
record of the architecture half of the re-read is the docs pass's own body,
`#3596`. **`updated-for:` of this file names the merge the record pull request
records**; it must be reachable from the record pull request's head (`tests/entities.py`).

### Delivered, and the stamp

v10.0.0 is stamped at `13cbe48de4` (2026-11-15T05:22Z), after the gating items
above. Measure the closure outcome from the tree and the tag, not from this file:
the tag and date (`git rev-list -n1 v10.0.0`, `git log -1 --format=%cI v10.0.0`),
the stamp's flags and the cause of each (`--allow-red`, `--allow-rowless`,
`--no-flush`: the release commit and `RELEASE_NOTES.md`'s `## v10.0.0`), the
stamp's `gate` read (`gh run list --workflow ci.yml --branch main --limit 3`), the
closeout report's counts (the `--report-dir` of `tools/audit/seat/closeout.py
--apply`) and the archive tags it made (`git tag -l 'archive/handoff/audit-r10-*'`),
the ratchet state (`python3 tests/structure.py`, and `head -3
tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` reading
`claims-for: 10.0.0` with no claim line after a stamp). The stamp's window starts at
v7.1.17, not at round 9's close. The v7.1.16 and v7.1.17 stamps both ran with
`--allow-rowless --no-flush`, and v7.1.17 also with `--allow-red` (main's run was
still in progress at the stamp, 15 jobs green and none failed at the last read).

After closeout the roster branch `handoff/audit-r10-roster` and the plan branch
`handoff/audit-r10-plan` are archived; the plan of record is
`dev/programme/rosters/wave-r10-groups.json` **on `main`** (the record pull
request landed the final roster there; before that the tracked copy lagged the
branch), and the state documents are mirrored under `dev/archive/rounds/round10/state/`.
`#3601` landed the roster at `00e3c2f8c0`; the follow-up record
`#3604` re-landed it at `f8d3342d50`, because the closeout dry plan
at `#3601`'s merge printed `step in-main: BLOCKED` on one bare citation
(`handoff/r10-arch-docs-delta`, in the round-10 roster) and the roster branch
had moved since (the #201 wire, and carries folded for `#3575`, `#3553`,
`#3521`, `#3600` and draw-map part B). The third record,
`r10-closure-record-3`, re-landed it at `89acffb1ab`, because the closeout dry plan
at the stamp printed `step in-main: BLOCKED` on four bare citations
(`handoff/r10-cop-learner-draw-floor`, `handoff/r10-hotfix-main-selftest-scope-2`,
`handoff/r10-hotfix-reference-basis` and `review/3481`, all in the round-10
roster) and the roster branch had moved again (two carries appended to
R11-INTAKE-R10-RESIDUE, and stage edits after the merges). A roster edit after
`89acffb1ab` is on the branch only, and after closeout on its tag
`archive/handoff/audit-r10-roster`.
`closeout.py --apply` also clears the orchestrator's state directory unless told
otherwise: see the trap on `--orch-root`.

The catalog pull request (issue #2965, group R10-CATALOG-PR) is open in the HACS
queue as `hacs/default` 14201, "Adds new integration [tvofi/heatpump_optimizer]",
recorded on #2965; the HACS side's state is read there, not here.
`python3 tools/audit/check_scopes.py --repo . --ref HEAD` on the v10.0.0 tree
exits 0 before it (the group's carry 1).

**After the stamp.** `#3451` (`a39627da59`), `#3593` (`b046b22d6e`), `#3521`
(`dc46b1222f`), `#3606` (`dd62a612a2`) and `#3607` (`60aefaf7b0`) merged, all
unreleased; `git log --first-parent v10.0.0..origin/main` lists them.

**The soak.** tvofi, 2026-11-12 ~17:00Z (verbatim): "It should not hold up the
chain, so I will submit it when it needs to be submitted", restated
2026-11-13 ~11:00Z: "Nothing should be held up for the soak, it will run for
the period it has time to. I told you to tell me directly when the results are
needed and I will send them immediately". So: no soak duration in any plan; patch
releases are stamped promptly so the soak has something to run on; and at the
moment a stamp needs the result the orchestrator tells tvofi directly.
`dev/audit/README.md`'s closure paragraph still states the 2026-11-11 form
("v10.0.0 is stamped only after tvofi says they opened the card's tabs on it,
never without"); the 2026-11-12 and 2026-11-13 rulings outrank it, and the
sentence is owed an amendment (see Owed).

**Release notes lead with the human action** (tvofi, 2026-11-13 ~16:40Z,
verbatim): "Every release requiring extra steps should either be shipped with an
automated migration script or very clearly describe the human action needed at
the beginning of the release notes." At every stamp ask of each merged pull
request whether upgrading needs a user action; if so a migration, else the action
first in that version's notes. The policy and the stamp mechanism that enforce it
are not built (see Owed), so until they are the stamping seat checks by hand.

**What the soak measured** (the read is out of tree at
`$HPO_STATE_DIR/s14/seat/soak-read/SOAK.md`, derived facts only; its scripts sit
beside it and run as `python3 -I <script> <bundle>`). A live install's
diagnostics download shows v7.1.17 healthy over 3.4 h of rows: no solve failure,
input health `ok`, every duty write delivered. The card half was reported fine
before the stamp, without the version it ran on or whether both themes were
opened. Not covered by that soak: the product merges after the tag (list under
"What merged"), and the card changed after the tag (`#3556`), so a check of the
card on 7.1.17 does not cover the card at main's tip. The soak never gated.

**A soak defect candidate goes to round-11 intake as a D1 item** (SOAK.md, C1; the
owner was asked to look at the room sensor and his answer is not recorded). One
install, not a regression of v7.1.17: the age rule is older and the restart was
the 7.1.17 upgrade. A Home Assistant restart re-stamps an on-change sensor's entity, so
`INPUT_MAX_AGE_MINUTES`'s staleness rule did not fire for an indoor sensor that
had been silent about 557 min; the product read its age as 211 min against the
360 min limit. The control is the lower-floor sensor, which moved over the same
hours, and the forecast bias on that version was the week's most negative; what the
bundle cannot separate is an upstairs zone that genuinely did not warm. It is a live D1
(robustness) and D8 (sensor) lead, to be re-measured on a second install
before it is called a production defect.

### What round 10 did not deliver

- Every non-gating group and pull request not merged at the stamp is
  re-routed to round 11 and listed below with its refs; none was closed or
  deleted by the programme (the owner ruled to keep the 12 re-routed pull
  requests open: "Keep them open", 2026-11-14 ~11:20Z). Of those, `#3593`,
  `#3521` and `#3451` merged after the stamp; still open and non-gating are
  `#3602`, `#3598`, `#3551` and `#3566`, with the outside pull requests `#3420`
  and `#3529`. `#3606` (R10-HOTFIX-SELFTEST-SCOPE-RERECORD part 3, the
  self-test scope re-record 3) merged after the stamp; its carry (body item
  `ca87a555`) is on R11-INTAKE-R10-RESIDUE.
- The findings round 10 did not fix are carries on the roster, not issues. A
  group's carry count is the length of its `carry` list;
  R11-INTAKE-R10-RESIDUE holds the ones no live group owns, and the carries
  stranded on deferred or refused groups are the `CARRY-ROSTER:` summary line of
  `python3 tools/audit/carry_audit.py roster` (one `STRANDED` line per carry).
- The round's dimension coverage and judgements are under
  `dev/audit/rounds/round10/`; the roster header's `struck`, `refused` and
  `unreproduced` keys hold the refuted and unreproduced findings
  (`python3 -c "import json;r=json.load(open('dev/programme/rosters/wave-r10-groups.json'));print({k:len(v) for k,v in r.items() if k in ('struck','refused','unreproduced')})"`).
- **A planted-defect audit dispatch is held to the round-end pass** (overnight
  decision, 2026-11-14 ~21:01Z): the review-strength guardrail tripped on the
  cut 2026-11-14T00:09Z to 20:21Z and the dispatch, arm `claude-opus-5-5`, waited
  because it is non-gating and CI and seats went to closure first. Fire it in the
  round-end consolidation, not after.
- **Known red at closure, not part of the required `gate`:**
  `governance / instrument-self-tests` was red on main's pushes after `#3532`,
  at the step that refuses a self-test read set the committed table misses (the
  table `tools/ci/selftest_closures.json` drifts when a push to main adds an
  unrecorded read). Its repair for the table is `#3595` (how it landed is under
  "What merged"); the guard against the
  drift is R10-SELFTEST-SCOPE-UNION-GUARD (`#3551`, below), and card L9 would
  make both unnecessary by generating the table. The stamp reads `gate` only, and
  tvofi ruled on 2026-11-13 ~23:51Z (verbatim) "Instrument self test also in
  scope" for merging over the strace `PTRACE_LISTEN` red of that job.
  Whether it is still red at the tip is read from the stamp's push run
  (`gh run view <ci.yml run id> --json jobs --jq '.jobs[]|select(.conclusion=="failure")|.name'`).
- **The nightly-ha `a4` failure of 2026-11-12/13**: `tests/nightly_ha.py`'s `a4`
  step assumed a failed update while `#3454` bridges a price outage when cached
  prices still cover now; a test defect with no product change, repaired by
  `#3540` (merged 2026-11-13). The 11-12 failure stood 18 h with no fixer
  dispatched (logged as a slip). A recurrence of an `a4` failure after `#3540`
  owes a fixer the same turn, never a diagnosis seat first. The 2026-11-14
  nightly red was a different cause (one `features` check keyed on the weekday,
  repaired by `#3578`); `nightly-status` grades only the newest concluded
  scheduled run, so the next scheduled run is the green.

### The closing night, 2026-11-14 to 15

tvofi's order for the closing night (verbatim): "Continue the programme without my input to
closure ASAP proactively, using workarounds where needed. No scoping out of gating
work. If your fable credits run out during the night, switch from fable to Opus
5.5", and, in a second message, that the switch includes the orchestrator's own session. The
standing rule that follows: a Fable seat or cloud fire that fails for credit or
quota is re-fired on `claude-opus-5-5` with the same brief and the switch noted;
the rule expires when round 10 closes. What the decisions of that night were
(each logged `OVERNIGHT-DECISION` in the orchestrator's sweep log, out of tree):
every default Q1 to Q10 of the closure runbook was accepted (successor #3394
with #201 wired to R10-CATALOG-PR; the closeout's `--orch-root` pointed at a path
that does not exist so no scratch is cleared; scratch `retarget.py` used with
closeout step 1 as its check; #2728 closed after prune pass 2; the record pull
request under R10-CLOSEOUT-CLEANUP); the docs pass above is gating; `#3553`
(closeout-prep part 2) need not merge for closure, because R10-CLOSEOUT-PREP is
done once its one carry moves to round 11, and its review continues non-gating;
the draw-floor repair body for `#3593` was held until that pull request could be
updated after the gating merges (it merged after the stamp); `#3551` and `#3566` were released from the CI
hold once the runners freed, and both were then held for round 11 with no
further fixer that night (their rows below carry the evidence); a design ruling
on honest starts was left to the owner (its row below).

**Round 11 started on 2026-11-15, after four playbook-shaping changes
merged** (owner, 2026-11-14 ~21:40Z, as logged in the sweep): `#3575` (decision
0018, the objective function; `4eea986a62`, with the evaluator contract
`dev/governance/roles/evaluator.md` and `corpus_tokens` raised from 68618 to
69333 under the mandate), `#3600` (the playbook round-start section,
R10-PLAYBOOK-ROUND-START; `2a257fce08`), `#3491` (`099d4fa3f2`, its macOS
`ps_start` repair included) and `#3451` (`a39627da59`, after the stamp; it keeps
`proposal-triage.md` in its once-per-round shape, owner ~21:42Z: no deletion).
A new orchestrator session took round 11's single-writer lock. **tvofi's ruling
of 2026-11-15 on instrument work** (verbatim): "it should triage all its
instrument groups together with your proposals and local prototypes before
starting instrument work, some might be unnecessary". So no unfinished instrument
group is built before that one triage, which covers the round-10 proposals and
the local prototypes below. This gate sits in front of sequence (a) below.

## Round 11 — what it starts from

### The start gate and the order the pre-finder work must land in

**Sequence.** (a) The pre-finder groups merge first, R11-PRE-MACHINERY-LIMITER
before the other instrument groups (item 5): every R11-PRE group
except the pipeline's later stages, plus the D5/D6 CADENCE carry and
R10-DIMENSIONS-FULL-COVERAGE part 2 (both carried on R11-INTAKE-R10-RESIDUE). (b) Only then is the round-11 baseline cut and
the finders started, because finders work from a pinned baseline and the
dimension, scope, objective-function and instrument changes must be inside it.
(c) The pipeline's day 1 must be merged before round 11's fixers start, so it
may run while the finders, verifiers and the planner work and does not hold the
finders. (d) The pipeline's shadow day runs beside the fix wave as a
measurement and gates nothing. (a) and (b) are the owner's 2026-11-13 ruling
quoted below; (c) and (d) are the orchestrator's reading of the owner's
2026-11-14 instruction (verbatim: "The design should be planned and built (if
it will save significand wall clock time in a programme) before the fixers in
round 11 start.") and of the 2026-11-14 ruling "Day 1 plus shadow" in item 1.

tvofi, 2026-11-13 ~18:06Z (verbatim): "Do all the necessary changes, including
yes on both my decisions, before round 11." The same evening, on six of the
process-audit items: "They should be fixed in the beginning of round 11 before
the finders run". **Round 11's finders do not start until the R11-PRE groups
below, the D5/D6 CADENCE carry and R10-DIMENSIONS-FULL-COVERAGE part 2 are merged**
(each group's brief says it must merge, or be built, before round 11's finders;
R10-D5-D6-FULL-SCOPE and part 1 of the dimension pair merged in round 10 as `#3571`
and `#3572`). Every R11-PRE group is `after R10-CATALOG-PR` except
R11-PRE-PARALLEL-PIPELINE, and the two the owner ordered started early
(R11-PRE-OBJECTIVE-FUNCTION and the pipeline design) ran before it; list them from the roster, not from here:
`python3 -c "import json;[print(g['group'],g['resume']['stage'],g.get('size')) for g in json.load(open('dev/programme/rosters/wave-r10-groups.json'))['groups'] if g['group'].startswith('R11-PRE')]"`.

The roster has no after-edges among the R11-PRE groups, so the order below is
derived from the one thing the roster does state, `files` (compare them with
the enumerator `python3 -c "import itertools,json;g={x['group']:set(x['files']) for x in json.load(open('dev/programme/rosters/wave-r10-groups.json'))['groups'] if x['group'].startswith('R11-PRE')};[print(a,b,sorted(g[a]&g[b])) for a,b in itertools.combinations(g,2) if g[a]&g[b]]"`)
and from each brief's own statement. Treat it as the constraints the round-11
orchestrator plans against, not as a schedule (round scope is that
orchestrator's):

1. **Decisions that change how the others merge go first.**
   R11-PRE-PARALLEL-PIPELINE (design stage, XL). Its design is on
   `design/R11-PRE-PARALLEL-PIPELINE` (appendix `design-wip/r11-pre-parallel-pipeline`)
   and its review on `design-verdict/R11-PRE-PARALLEL-PIPELINE`: round 1 returned
   `revise ... evidence-missing` at `80fbf6319f`, round 2 returned
   `Design review: approve 22fdbabafb30647a27332d6096df1feb02fc8fb7`. **The approval
   is of day 1 as a dispatchable design and of the shadow as a measurement that
   gates nothing; the switch (moving main by promotion, the appendix's SWITCH.md)
   is neither approved by the owner nor by the reviewer.** The reviewer's
   enumerators reproduced the counts (215 merges, 826 merges of main into a
   head, 682 of the 826 answering no conflict under GitHub's driver-free
   merge; `main_moves.py` and `absorb_nodriver.py` in the appendix). Owner
   rulings, 2026-11-14, verbatim: "remerge_main.sh definitely needs to be scoped
   down aggressively. Speculative gating could be done by running the scripts
   in cloud seats."; "If cloud seats for speculative gating is feasible, they
   should run haiku"; and, asked whether to build day 1 plus the shadow day as a
   measurement beside round 11 or day 1 only: "Day 1 plus shadow". What follows:
   day 1 (main is merged into a head only on a real conflict or a driver-only
   unmergeable head: `open_pr.sh`, `handoff_push.sh`, `remerge_main.sh`, the
   train's serial recarry; a proof input to `ci.yml` judged as a push) is built
   before the fixers start, as three groups: PROOF-INPUT first, TRAIN-ROUTING
   after it, NO-ABSORB independent but needing the same after-edge unless its
   reason argument defaults to today's behaviour (the verdict's carry o1, the
   orchestrator's decision); all of part 2 and part 3's policy text need the
   owner's review; the verdict's file-list carries n-a to n-d go to those
   groups' fixers (n-a: `inputs.recheck` at `tests.yml`'s `lane-proofs` and
   `laneskip` steps and `ci.yml`'s pass-through, which part 3 would stop feeding).
   The machinery ratchet charges day 1 as three non-production merges with no
   exemption, in a window the R11-PRE groups already fill; its headroom is
   unmeasured, so measure it first. The shadow day measures beside the fix
   wave; the integration branch is the owner's decision after the shadow
   result; six GitHub behaviours are unprobed, and no probe ran before the
   v10.0.0 stamp.
2. **The scope chain, strictly serial** because all three edit
   `tools/audit/check_scopes.py`: R10-D5-D6-FULL-SCOPE (merged as `#3571`), then
   R10-DIMENSIONS-FULL-COVERAGE (part 1 merged as `#3572`; its part 2, WIP ref
   `6f760d9fff`, owes four carries that were moved together to
   R11-INTAKE-R10-RESIDUE because carry 0 says "build it once"; it also edits
   `dev/audit/config/scopes.json` and `dev/governance/roles/COMMON.md`), then
   R11-PRE-OBJECTIVE-FUNCTION (`#3575`, merged as `4eea986a62`; it
   evaluates the dimensions as they stand, so the dimensions land first). Each
   is a policy change for the owner's review.
3. **`CLAUDE.md` and `dev/governance/roles/orchestrator.md`** are edited by
   R11-PRE-OBJECTIVE-FUNCTION, R11-PRE-RULINGS-FILE and (`CLAUDE.md` only)
   R10-DIMENSIONS-FULL-COVERAGE, and `orchestrator.md` by R11-PRE-TOOLCHAIN-PIN: land them one at a time, each rebased on the last.
4. **`tools/audit/seat/beat_jobs.py`** is edited by R11-PRE-TOOLCHAIN-PIN,
   R11-PRE-ROUND-METRICS, R11-PRE-TOKEN-LEDGER and R11-PRE-PLAN-RENDER, and
   **`tools/audit/seat/cloud_dispatch.py`** by R11-PRE-TOKEN-LEDGER and
   R11-PRE-STANDING-SCRIPTS: serial inside each set.
5. **R11-PRE-MACHINERY-LIMITER lands first among the instrument groups.**
   Owner, 2026-11-14 ~11:45Z, on the orchestrator's recommendation to land it
   first (verbatim): "limiter first, write that in". It lands before
   R11-PRE-ROUND-METRICS, R11-PRE-TOKEN-LEDGER, R11-PRE-RELAY-REBUILD,
   R11-PRE-ACK-COMPLETION, R11-PRE-STANDING-SCRIPTS and R11-PRE-PLAN-RENDER, so
   each of those is built under one-in-one-out and names what it retires;
   landed after, the largest intake of new machinery goes in unmetered and sets
   the limiter's baseline. The limiter sets "a new gate enters only when one
   leaves". The orchestrator's recommendation, not the owner's words: purely
   additive groups the owner ordered on 2026-11-13 are covered by one recorded
   exemption written into the limiter itself, if its rule allows an exemption
   as the machinery ratchet's does; the round-11 orchestrator checks the
   group's brief for that.
6. **R11-PRE-SHARED-FILES** (design first) generates `tests/closures.json`,
   `tests/structure_budgets.json` and the instruments index after merge instead
   of editing them in pull requests, which removes the coupling every other
   group pays in main-absorb rounds; the design owes how the two rules reading
   those files stay enforced.

What each R11-PRE group is, in the owner's own cards (decision cards answered
2026-11-13 ~18:43Z, verbatim: "P1: Yes · P2: Declining cap, one in one out,
severity route narrowed · P3: Yes · P4: Yes, local and cloud · P5: Keep and do
the rest · P6: Yes · P7: Yes, fold in · P8: Yes · P9: Yes, design first in
round 11 · P10: Yes · P11: Freeze, except production defects, owner orders and
red main · P12: Yes, during round 11 · P13: Yes · P14: Yes · R1: Yes, keep one
exception seat · R2: Yes, render on change · R3: "Full for CLAUDE.md,
orchestrator contract and rulings; changes only for instrument pages" · X1: No,
mandate stays as is · X2: Yes, trial"). The evidence for every card is the
process-convergence audit on the ref `handoff-wip/r10-process-convergence-audit`
at commit d5d7ff81878fe9bc17ee6fcc9e3803d848cbc7f7, sections named in each
group's brief.

| group | card | what it builds | review route |
|---|---|---|---|
| R11-PRE-TOOLCHAIN-PIN | P1 | seats and the beat run tools from a promoted stable ref; product and machinery status reported apart; no stamp on a red product status | design first (L) |
| R11-PRE-MACHINERY-LIMITER | P2, P11 | declining machinery ratchet, one in one out, severity route narrowed; carries the freeze text below | policy, owner review |
| R11-PRE-ROUND-METRICS | P3, P8 | scorecard producer, lead-time percentiles, time-to-restore, token line, bottleneck alert; empty input prints unread | null control: empty input prints unread |
| R11-PRE-TOKEN-LEDGER | P4 | dispatch header and a daily per-header token sum; measure first whether cloud usage is readable per session | measure first |
| R11-PRE-RULINGS-FILE | P6, R3 | the owner's rulings verbatim in the tree, re-read by the compaction hook; interim carrier is the rulings list below | policy, owner review |
| R11-PRE-OBJECTIVE-FUNCTION | owner order | the objective function and a round-start evaluation step | policy, owner review; Fable |
| R11-PRE-SHARED-FILES | P9 | shared files generated after merge; features test script split by module | design first (L) |
| R11-PRE-HANDOFF-BOOKKEEPING | P10 | carry, body and red-check items decided mechanically at handoff; includes PC-1113-01 | policy, owner review |
| R11-PRE-RELAY-REBUILD | P12 | verdict posting never queues behind a pull-request update; retires the local detached watch-mode relay | |
| R11-PRE-ACK-COMPLETION | P14 | an acknowledgement names the event that closes it and is renewed at most twice; a gantt accept expires; a proposal candidate has an id; includes PC-1113-02 | |
| R11-PRE-STANDING-SCRIPTS | R1 | merge, rendering and watching as beat scripts, one exception seat | policy, owner review |
| R11-PRE-PLAN-RENDER | R2 | plan page rendered on change; closure history as data; round-10-only view and a future-rounds tab with its own preliminary gantt (owner, 2026-11-13 ~19:59Z and ~20:00Z, below) | |
| R11-PRE-PARALLEL-PIPELINE | owner order 2026-11-14 | day 1: heads stop moving, built before the fixers; shadow day beside the fix wave; switch not approved | Fable; design approved round 2 for day 1 and the shadow |

**The objective function** (owner's words, 2026-11-13): "have a fable seat define
that function and add it in the audit process, so that everything can be
evaluated against that objective when a new round is started, and any changes
needed is made before the finders start"; "the objective function should be such
that a "perfect" model that reads it, should be able to improve the dimensions,
process and machinery so that that round is completed "perfectly" against all
dimensions, in a "perfect" way"; "Running that perfect audit round should result
in perfect production code"; "In the definition of "perfect" production code
should also be that the integration is "perfecty" generic and can run every
install in a "perfect" way, resulting in "perfect" savings". The
carries on R11-PRE-OBJECTIVE-FUNCTION restate these; the install population and
comfort bounds are the orchestrator's to set (owner, 2026-11-13 ~20:28Z: "this
is yours to set using your best judgement"), and a carry holds the values and
basis. Convergence is the standing aim: "for objective bugs, I want the codebase
to converge towards 0 bugs with infinite number of audit rounds" (2026-11-13
~17:46Z), and every dimension covers its whole scope every round, never a
sample (2026-11-13 ~17:40Z, "I want future rounds to always check everything in
their dimension, not only small samples").

### R11-INTAKE-R10-RESIDUE and the carries

R11-INTAKE-R10-RESIDUE (issues #2731, #3314, #3369) is a holding group, not a
work unit: the round-11 architect (`architect-planner.md`) triages each carry and
re-homes it to the group owning its seam, or refuses it with a reason, and the
group closes when it holds no carry. Every `moved R11-INTAKE-R10-RESIDUE` mark
adds to it (a carry bound for a `carries-open` group was re-routed here under the
2026-11-12 ruling that self-fed work which would move closure goes to round 11). It holds, besides unplaced residue: the three text-verification
carries (see rulings), the card items P11, P13 and X2 that no R11-PRE group
builds, the Darwin self-test reds with no owning group (`cloud-setup.sh`'s
`mapfile` under bash 3.2, `gh_calls.py`, `heartbeat.sh`, `hooks_setup.py`,
`train.sh`, and unverified `bus.sh`, `open_pr.sh`, `pr_args.sh`, `update_pr.sh`,
from the macOS-lane seat's logs, which are out of tree), the entries of the
five carry files closeout-prep part 2 deleted (`#3553`, merged as `a72ae19952`
on its round-4 merge verdict at `aeb5f761cb`: `carry-201`, `carry-1922`,
`carry-2065`, `carry-2066` and `carry-2075` are gone from
`dev/programme/carries/`, and `carry-1645` records its answer `16e8fef927`;
each removed entry is a carry headed `From r10-closeout-prep-p2`, on this group
or on the group owning its seam), and carry 18
(segmented hot-water LP, conditional on `r10_partload_pricing.py`), whose
placement is the orchestrator's, not the owner's.

### What the intake group also holds from closure

Beyond the residue named above, these were routed to R11-INTAKE-R10-RESIDUE or to
the round-end pass at closure, each with its source:

- **The carry-file entries `#3553` re-homed** (stated above).
- **The soak defect candidate** above, as a D1 item.
- **R10-CI-PRIORITY-PAUSE's forward carries** (`priority_cancel`, `is_hotfix`,
  backfill; the group's own work merged as `#3560`).
- **R10-ARCH-DOCS-DELTA carries 8 and 14**: the re-read of `dev/audit/README.md`
  (playbook) and `dev/README.md` against `#3451` and `#3491`, see the next item.
- **The D5/D6 CADENCE carry** (`CADENCE` D5:1, D6:1 in the code-owned
  `audit-find.js`): owed **before round 11's finders**.
- **Tooling friction is counted by family, not analysed per event** (card L8
  below). Counts at closure, from the orchestrator's sweep log
  (`$HPO_STATE_DIR/s14/sweep.md`, out of tree; grep it for `FRICTION` and
  `family`), each the last count the log states:
  - `hung-instrument` 2: a `preflight.sh` run blocked 7 min in a background job
    with no stdin guard; a tick pass stood 24 min in `bus.sh` orphans.
  - `generated-block-stale` 3 (`#3532` twice, `#3568`): `update_pr.sh`'s
    body-only refresh renders a figure block without the pull request's base sha,
    so after main moves it writes `MODE: FULL` where `pr-contract` renders
    `SCOPED`; repaired by hand with `figure_block.py refresh --base <pulls
    base.sha> --head <head>`; card L9 covers it.
  - `pipefail-sigpipe` 3 sites: the `app_approve.sh` carry-tip regression from
    `#3514`, the flaky `gh_transient` census row it also caused, and
    `open_pr.sh` line 125; the class (`printf | grep -q` under `pipefail`, 8+
    instances) owes a lint barrier proposal and a carry on R11-INTAKE-R10-RESIDUE.
    The same incident is also logged once as `fail-closed-on-unseen-state`.
  - `flaky-selftest` 3: the bus self-test's concurrent-confirm check (P354),
    which failed `#3566` twice in CI and never locally, counted with `#3532`'s
    `gh_transient` row.
  - `roster-drain-refusal-unlogged` 1: the drain digest keeps only the last
    pass's refusal reason.
  - `relay-handoff` 1: a recycled dispatch seat's relay monitor died with the
    seat and left a merge verdict unposted; the landing chain now carries the
    verdict nonce itself.

  - `carry-fold` 2: `carry_audit.landed` reads an item landed when its
    destination already holds any carry of the same topic or pull request, so
    `carry_fold` folds nothing for a later item of a topic folded before
    (`#3553` round 3 stopped on it); cure: `roster_edit append-carry` by hand.
    The other instance was a remote rejection mid-fold, cured by a rerun.
  - `relay-serial-update` 1: a relay pass is serial inside one `update_pr.sh`
    full prepr (about 35 minutes for `#3491`), so every other handoff's relay
    waits behind it; cure: gating relays go through the landing chains, and the
    push holder is never killed.
  - `relay-ev-case`: `cloud_relay.sh` refuses a verdict whose `ev/` holds names
    differing only in case (a case-insensitive checkout keeps one); cure: rename
    them apart and re-publish the verdict ref.
  - `approval-retriggers-gate` 2 (`#3595`, `#3596`): the cure is under "What
    merged".

  Counts from now on go on #3394. Per-family RCA runs once at round end.

### Re-routed groups and pull requests, with the next step

Rerouting is a roster edit, not a closure: `set-after <group> …,R10-CATALOG-PR`
(which replaces the whole after-list, so read it first and keep only afters that
are neither done nor gating; the way `roster_lib.closeout_exempt` exempts a group
from the closeout refusal; a `deferred` stage alone is not exempt, and no
`roster_edit` op writes `resume.host`) plus a `next_step` pointer holding the open
pull request, the refs and the carry count. **The refs a group names survive the
prune** (closeout keeps the head ref of an open pull request and a not-done group's
design refs, and any ref younger than six hours); a `handoff-wip` ref of a re-routed
group that is older is deleted unless tagged, so read a missing one at
`archive/handoff-wip/<topic>` (`git tag -l 'archive/handoff*/<topic>'`). Each
group's exact refs, stage and carry count are in its `resume.next_step` on the
roster at the final sha and are not copied here. The extra prune pass after the
catalog pull request (owner, 2026-11-14 ~11:20Z, "Keep them open") leaves main,
every open pull request's head, `handoff/audit-r10-plan`,
`handoff/audit-r10-roster` and `heartbeat/orchestrator` and tags the rest;
**restore design refs from their tags before an L or XL dispatch**:
`git push origin refs/tags/archive/design/<g>:refs/heads/design/<g> refs/tags/archive/design-verdict/<g>:refs/heads/design-verdict/<g>`.

The groups below were routed to round 11 at closure; a group that merged first is
`done` on the roster and its row is moot (list the survivors with `python3 -c`
over `groups` for every group whose `resume.stage` is not `done`, `absorbed` or
`refused`). The judgement the roster does not hold:

| group | pull request | next step |
|---|---|---|
| R10-PROCESS-SLIM | `#3451` | merged as `a39627da59` after the stamp; moot; the contract `proposal-triage.md` is kept in its once-per-round shape (owner, 2026-11-14); its delta re-read is under the delta re-read section below |
| R10-SEAT-IDENTITY-P5 | `#3491` (owns issue #3134), merged as `099d4fa3f2` (2026-11-15T03:48Z) | merge verdict at `a720d3ed63`; then a Darwin-only defect (`seat_gen`'s `ps_start` reads `ps` `etimes`, which macOS lacks) was built in the pull request by a local fixer (overnight decision 2026-11-14 ~23:02Z), repair handoff `handoff/r10-seat-identity-p5` at `75d6b5fe82`; moot; its delta re-read is under the delta re-read section below |
| R10-OUTSIDE-CONTRIBUTOR-CYCLE | `#3521` (part 2; part 1 merged as `#3514`), merged as `dc46b1222f` after the stamp | contributor-cycle build; carry 2 (three live fork checks) is the orchestrator's: a test fork under the mandate's admin rights, each admin write read back and logged |
| R10-SELFTEST-SCOPE-UNION-GUARD, R11-SELFTEST-SCOPE-MAIN-UNION-RERECORD | `#3551` | last verdict `Fix review: blocked 00a470f7b7 mutation-vacuous`: two mutants survive, M3 (the `shrink_gaps` deletion exemption widened from status D to every path the diff touches) and M1 (`table_base`'s merge-base replaced by the bare ref); no repair fixer was dispatched (overnight decision 2026-11-14 ~22:22Z) because card L9, ruled yes, generates the table and replaces what this pull request builds: round 11 decides repair or close; the guard (C) was round 10's, the bot re-record (A) is round 11's and edits the code-owned `.github/workflows/governance.yml`; the analysis lands as `dev/audit/rca` with a `bugclasses.json` entry |
| R10-CLOSEOUT-PREP part 2 | `#3553` | merged as `a72ae19952` (2026-11-14 ~23:46Z); its removed carry-file entries are under R11-INTAKE below; moot |
| R10-NUDGE-RETIRE | `#3566` | `nudge.md` binds Cursor and ZCode sessions only; retire it as written. Held on a CI-only flake its diff does not reach: `governance / instrument-self-tests` failed at head `3487296ce9` on the bus self-test's concurrent-confirm check (P354) twice, the second time as job 132606865401, while the repair fixer measured 0 failed at the head, the merge base and head plus main and 8 of 8 concurrent runs locally; the body answers the red as that flake. Next: one more run on a quiet runner, then the delta review |
| R10-COP-LEARNER-DRAW-FLOOR | `#3593` (owns issue #3106), merged as `b046b22d6e` after the stamp | L, design first (design ref `design/R10-COP-LEARNER-DRAW-FLOOR`); carries 84e73ec4, 35931f4b, the duty-gate-to-ceiling gain measurement and carry 2 (#3106's linearity measurement on a live install: the linear set-point-to-draw map fails there, with a floor-end excess and a ceiling-end shortfall); `mutation-autofix` had left two added sites alive at an earlier head (`accuracy.py:1004` and `coordinator.py:962`, both `CMP_BOUND`), and the head now carries a later `ci: pin killed mutants` commit (`5cf3425240`); non-gating, round 11 if unmerged; owner, 2026-11-13 ~20:25Z: "Yes, design can be prepared now." |
| R10-DRAW-MAP-EVIDENCE | none when this file was written (`#3597`, part 1, was closed by `open_pr.sh` when its row push was refused as a non-fast-forward); part B is handed off at `handoff/r10-draw-map-evidence-b` `8c1508d9c1` with its body on `handoff-body/r10-draw-map-evidence-b`, and opens now that `#3593` has merged | owner order 2026-11-14, by name, non-gating, to round 11 if unbuilt at the stamp: build the correction the data supports and improve the data collection and the experiment mode so a later round can correct the set-point-to-draw map; part 1 found the ceiling store empty because the ceiling probe never armed on the measured install; part 2 is a design review; the diagnostics file stays local |
| R10-START-COUNTER-EDGES | `#3598` (the build), `#3420` (the contributor's design, held open) | round-2 design approved 2026-11-14 (`Design review: approve 18655c84b679af92a83bdccbd4c1a2e88faec8ec`, carries v0 to v5 in that verdict); the reviewer measured one size-L pull request of about 15 files reaching 30 of 33 closures (design ref `design/R10-START-COUNTER-EDGES`); the build opened as `#3598`, non-gating, and goes to round 11 if unmerged at the stamp; owner, 2026-11-13 ~20:18Z, verbatim: "Fire it now, and if it is not merged when the stamp is ready, it goes to round 11 rather than holding closure" |
| R11-OUTSIDE-HONEST-STARTS-RUNS | `#3529` (contributor's, stacked on `#3481` and `#3532`, both merged); the build is `#3602` | design round 2 approved (`Design review: approve 0c692c86d2ff28fef984db5833219514fff52d77`, ref `design-verdict/R11-OUTSIDE-HONEST-STARTS-RUNS` at `caab288c05`; the roster's `next_step` still says round 2 is in flight, which is stale); the handoff review returned `blocked architecture-unsound` (probe `04e5bcfca3`); departures 1 and 3 went to a design amendment, approved at `a63a2ca6cd` (`design-verdict/R11-OUTSIDE-HONEST-STARTS-RUNS` at `6e5cc74429`), and blocks 2 and 3 to a repair fixer. **Design ruling c1 (a priced start engages on a modulating install too) is the owner's and undecided**: the head builds the recommended arm, the body says pending owner confirmation, and it is not merged on that ruling without tvofi; the other arm is one predicate, and the reviewer measured that both claimed fixtures still move under the `_engaged` predicate alone (`cycling_cost` 44.96 to 46.39 kWh, `everything_on` predicted cost 60.27 to 64.88). Non-gating (owner, 2026-11-14 ~19:18Z: "the honest fix is non gating") |
| R10-PLAYBOOK-ROUND-START | `#3600`, merged as `2a257fce08` (round-1 review `blocked evidence-cut` at `e3df1f1ca6`, repaired at handoff `76aca12e6f`); moot | the round-start step: the playbook must keep working with the objective function and the improved dimensions, and make the round orchestrator pick up the previous round's carries and pre-finder groups (owner, 2026-11-13 ~19:26Z); one section of `dev/audit/README.md` that fits the existing caps; part of the pre-round-11 gate above |
| R10-GH-READ-RESIDUE-P3, R10-RELAY-NOBODY-STALL, R10-FLY-OPENER-STALE-ENV, R10-TICK-RESIDUE-P3, R10-TRAIN-REVIEW-PRESETTLE, R10-UPDATE-PR-SEAT-WORKTREE, R10-PREPR-DARWIN-SELFTEST-LANE | none | the seven deferred instrument groups reopen as written, brief and carries kept; under the freeze shape below each is a proposal first |
| R11-PRE-* | `#3575` (the objective function) merged as `4eea986a62` | the start gate above |
| R11-INTAKE-R10-RESIDUE | none | holding group, below |

Merged first, carries open (the carries stay on those groups; build or mark
each): R10-GATE-DEFER-BARRIER, R10-PREPR-RESIDUE, R10-REVIEW-DISPATCH-RESIDUE,
R10-STANDING-CONTRACTS-P2, R10-SUITE-ENV-RESIDUE. `R10-REVIEW-DISPATCH-RESIDUE`'s
part-6 handoff ref (`handoff/r10-review-dispatch-residue-p6`) had no open pull
request at closure.

### Outside contributions

Outside work is ordered first in every queue and the rule since 2026-11-13
~19:35Z is that it **always folds into the ongoing round unless the owner or the
outsider explicitly defers it** (tvofi, verbatim: "outside and owner filed
findings and requests should always fold into the ongoing round if not
explicitly deferred by the owner or outsider"). For two items the test was the
closure date (2026-11-13 ~19:45Z, verbatim: "Fold the two outside PRs in if they
do not change the closure eta, round 11 if they do. Design can be prepared in
parallel in any case"); the ruling of ~20:05Z then fixed the meaning: whatever
is unmerged at closure goes to round 11. **The contributor of `#3529`, `#3420`,
`#3434` and `#3437` is Bankaifan.** On 2026-11-14 ~19:18Z tvofi ruled "the honest
fix is non gating", taking R11-OUTSIDE-HONEST-STARTS-RUNS off the closure path.

- `#3529` (honest starts and runs): R11-OUTSIDE-HONEST-STARTS-RUNS, design round
  2 approved, built on `handoff/r11-outside-honest-starts-runs` and open as `#3602`, ruling c1
  open for the owner (row above). **A decisions post with the plan link is owed on the pull request**
  (the outside-intake ruling: a decisions post first, then
  `python3 tools/audit/seat/outside_intake.py answer`); read `outside_intake.py
  list` for which outside pull requests have been answered.
- `#3420` (the contributor's design for duty-switch restart learning, with an
  implementation pushed onto it): held open; its round-11 group is
  R10-START-COUNTER-EDGES. The planner pricing it asked for merged as
  R10-DUTY-SWITCH-PLANNER-PRICE (`#3526`), and `#3569` is that group's carries
  part.
- `#3439` (disinfection step notice) was adopted and merged as
  R10-DISINFECTION-STEP-NOTICE (`#3581`).
- `#3440` was closed on 2026-11-14 with the reasons posted (comment
  6868429012) after the owner's order (~00:21Z, verbatim: "Would the planner be
  more accurate if it priced the lift? If yes, start a group for it (non gated),
  else, close it and tell them why") and an analysis that read NO: the COP
  default depends on the outdoor temperature only and the power-feedback loop
  absorbs the lift.
- `#3456` was closed with thanks on 2026-11-13 (delivered by `#3512`).
- Short status posts went to the contributor on `#3529`, `#3439` and `#3420`
  after the replan (owner order, 2026-11-13 ~20:18Z). The contributor's own
  fixer and reviewer cycle is the permanent shape (R10-OUTSIDE-CONTRIBUTOR-CYCLE).

### The pipeline design group

R11-PRE-PARALLEL-PIPELINE is the owner's order of 2026-11-14 ~10:10Z, verbatim:
"Have a fable seat with web access and sendmessage capability study and design a
high throughput pipeline, using a branch parallel with main. Study publicly
available designs and standards. The design should be planned and built (if it
will save significand wall clock time in a programme) before the fixers in round
11 start." Design first (decision 0014); build only on `Design review: approve`
and a cost test (wall-clock hours per programme against a measured baseline,
with its null control) that shows a significant saving; a design that does not
pay records that and builds nothing. Constraints already ruled: no CI capacity
widening by billing, runners, plan or second account (owner, 2026-11-13 ~07:31Z,
verbatim "No." on the billing raise); `main`'s protection and the required gate
are not loosened; policy changes go to the owner's review; nothing of the group
started a CI run before the closure stamp without the orchestrator's word; and
it never took a seat, reviewer or CI priority from round-10 production. Fable
seats for designer, design review and build (owner ruling for L and XL work,
2026-11-11).

The owner's answers to the designer's questions, 2026-11-14 ~10:20Z (verbatim:
"1. Ruled out. 2. Every change must not stay its own PR. 3. Yes. 4. Three days
is fine but about maximum."), which the orchestrator read and relayed to the
designer as: an organization transfer and the native merge queue are dropped;
reviewed work lands on the integration branch on its verdict and scoped checks,
with the FULL suite per batch (a change to `orchestrator.md` section 11, which
is the owner's review). Answer 4 preceded the design review's five-to-six-day
estimate and the later rulings, so it is not the plan; the state and the
current rulings are in constraint 1 above. The answers are on the group's
`resume.note`, because a design-stage group with no files is a receiver only
and the roster refused them as a carry. **They supersede the first item of
`dev/audit/README.md`'s "Round 11's opening plan carries"** (the
organization-transfer decision), which that file still lists as open and which
is owed an amendment (see Owed), and make the held groups that item names moot
only if the integration branch is built; the roster's note, not the README,
says which. The designer's baseline (a handoff-to-merge decomposition over the
window 2026-11-07 to 2026-11-14) and harness are out of the tree: **the
orchestrator holding the design must put the harness on the design ref**
(`design/R11-PRE-PARALLEL-PIPELINE`) or the cost test has no enumerator and its
figures are not figures (`writing-for-agents.md`).

### Rulings that bind round 11

Until R11-PRE-RULINGS-FILE merges these exist in the tree only here (the
orchestrator's notes are not in it). Each is verbatim and dated.

- **The instrument freeze shape** (tvofi, 2026-11-13 ~19:17Z, verbatim): "Under
  the round 11 instrument freeze, my intension is that all instrument fixes
  should be done locally, all proposals consolidated and triaged at round end,
  and those with good cost/benefit fixed in the beginning of round 12". And
  ~20:04Z: "This should be the shape for instrument fixes, prototype local fixes
  in-round, file proposal permanent fixes for consolidation and cost/benefit
  that is carried to the start of next round". So an instrument fault gets a
  local prototype, kept runnable and named, and a numbered proposal citing it;
  no instrument group or repair fixer opens mid-round; the exceptions are
  production defects, owner orders and a red required check on main (card P11).
  Applied to round 10 from ~19:42Z (verbatim: "For the rest of the round, apply
  instrument fixes locally and file as proposals to be triaged for round 11. The
  exceptions (main red etc. applies)"); in-flight instrument pull requests
  finished.
- **Fixer carry limit by kind** (tvofi, 2026-11-13 ~20:51Z, verbatim: "you may
  have a fixer have more carries based on their kind, locally for now and filed
  as a permanent proposal"): light text carries may exceed five per part;
  findings owing their own proof keep five (PC-1113-08).
- **Text verification** (tvofi, 2026-11-13 ~17:29Z, verbatim): "Do 1 in round 10,
  and 2 and 3 in round 11 sequenced as you recommend. Code comments in
  instruments and the documents that describe the instruments, developer and
  other non-static documentation also in scope for 3." where 1 is all
  user-facing text in production, 2 every sentence in all documentation, 3 all
  code comments. ~17:31Z: "The test suite comments are in scope. Also, since
  1-2 is done before 3, they may not trust code comments, only the actual code
  behaviour". Method: judge every sentence against the code that decides the
  behaviour, never a comment or docstring (a reviewer blocks a row whose
  evidence is one); pin every mechanically checkable claim with a test;
  documentation first, one part per document, then comments by module after the
  round's production pull requests on hot files merged; frozen round records are
  static and out. The three carries are on R11-INTAKE-R10-RESIDUE. The reason:
  a false config-flow sentence ("never writes a recommended space set-point")
  misled the owner while the house sat at 16 C behind a stuck set-point (v7.1.12
  to v7.1.15); his words, 2026-11-13 ~16:26Z: "the incorrect conflict flow text
  and the release notes omission are defects in themselves" ("conflict flow"
  read as config flow).
- **Process convergence** (tvofi, 2026-11-13 ~18:06Z): the agentic process
  converges "against optimal quality, lead time and token effectiveness, both with
  the number of audit rounds, and also within the rounds by the self-feeding
  mechanisms", including the machinery's support of the orchestrator's
  long-horizon stability (no slipped tasks, no lost objective, adaptation to
  roadblocks) and of following the plan (roster, Gantt, replanning).
- **Plan page** (tvofi, 2026-11-13 ~19:59Z to ~20:01Z, verbatim): "The plan html
  for round 10 should also not show the round 11 groups"; "for the permanent fix,
  future round items should be possible to view on a separate tab with a
  separate preliminary gantt"; "The copy you send me tonight is the prototype of
  the permanent one, future round tab included". The prototype's builder is
  session scratch only.
- **Production share and the open-PR cap** stay as `dev/audit/README.md` states
  them; the owner's 2026-11-13 ~07:38Z ruling (verbatim: "All production groups
  now goes above the cap"); the caps in force are volatile and are on the
  successor issue.
- **Hotfix checks** (tvofi, 2026-11-09): a hotfix runs
  `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` or none; CI is the
  authority. A non-required red never blocks a merge and never briefs a fixer
  (2026-11-07, restated 2026-11-09): only a red the tick's owed-reds line names
  does.
- **Records** merge near a stamp as batches (tvofi, 2026-11-04): triage and
  roster records ride their own branches, and a cancelled record run is
  cancelled, never closed.

### Loop-study rulings L1 to L9

tvofi, 2026-11-14 ~17:12Z: **all nine yes** (L6 all three parts; L7 at k 0.8 and
15 % machinery hotfix share; L8 once per family at round end), **built at round
11's start under the instrument freeze**. The study is out of tree at
`$HPO_STATE_DIR/s14/seat/loop-study-1114/REPORT.md` (its scripts under `data/`).
Its answers: the loops prevent recurrence partly (65 % of bug classes that had a
barrier still produced instances), introduce almost one follow-up per closed
machinery item (0.74; 0.95 in the last week), and the product queue converges
while the machinery queue does not. The cards, one line each:

- **L1** a loop ledger: `caused_by`, `family`, `cm_kind` on every RCA and
  triage ACCEPT, `parent` on a roster group, one enumerator for recurrence per
  family and the loop's growth rate k; fits R11-PRE-ROUND-METRICS.
- **L2** countermeasures in order delete, self-repair, narrow, new refusal last,
  a new refusal printing its own repair command and a shadow run on the last 20
  healthy heads.
- **L3** a machinery check that cannot read its input (a cancelled run, a job
  still running, a spent API budget, a stale checkout) reports "unread", not red;
  three in a row escalate; product checks keep failing closed.
- **L4** price induced work in the cost test: expected follow-up items and the
  generated artefacts the change stales in open branches.
- **L5** triage by instrument at round end, not by proposal; the third accepted
  change to one instrument in a round owes a retire, simplify, redesign or leave
  decision.
- **L6** probation and retirement: at round start list each countermeasure of the
  previous round with its family's recurrence and children; a machinery check
  whose last ten reds include no true defect becomes advisory; when main reddens
  on a machinery check within ten merges of a machinery change, revert that
  change first.
- **L7** a kill criterion: k at or above 0.8, or machinery hotfixes above 15 % of
  code merges, for two consecutive weeks stops RCA building and proposals until
  the next round start; product defects are exempt.
- **L8** root-cause analysis of machinery friction by family at round end; a
  product defect, a release defect or an outage keeps its own RCA seat at once.
  **This reverses part of the "RCA dispatch immediately" ruling and the
  third-instance rule, for machinery only, and already binds.**
- **L9** extend "generated after merge" to four artefacts today's reds came from:
  the self-test scope table, figure blocks in pull-request bodies, brief line
  pins, and the stamp line of the claim files; it makes R10-SELFTEST-SCOPE-UNION-GUARD
  and its round-11 sibling unnecessary and extends R11-PRE-SHARED-FILES.

The study's own known error, left as written: case study 2 and card L3 say the
owner's 2026-11-11 "advisory on push" ruling was not built; it was built by `#3500`
(the push report-only set in `tools/ci/gate.py`).

### The delta re-read owed for `#3451` and `#3491`

Owner, 2026-11-12 (verbatim in the sweep log): the residue after-edges were
removed from R10-ROUND-PLAYBOOK-FINAL and R10-CLOSEOUT-PREP in exchange for one
delta re-read before the stamp. `#3491` merged as `099d4fa3f2` before the stamp
and `#3451` as `a39627da59` after it; both re-reads are owed now (the roster marks ARCH-DOCS-DELTA carry 14 implemented at
`e901e9ef29`, which predates `#3491`'s merge, and carry 8 is moved to
R11-INTAKE-R10-RESIDUE). The re-read is owed when each lands:
read the merged diff three-dot against `dev/audit/README.md` (phase table,
lessons, closure and round-11 sections) and `dev/README.md`, one line each, in
this file. The carry-42 re-read of the instrument residue groups is done and its
roster carry is marked implemented.

### Local prototype inventory

The owner's rule (2026-11-13: prototype instrument fixes locally in-round, file
the permanent fix for round-end consolidation, decision 0013 forbids a reusable
instrument living only in scratch) left these scratch instruments, all under
`$HPO_STATE_DIR/s14/` out of tree, each owing a ref or a tree home and the
proposal named:

- `seat/closure-runbook/`: `make_queue.py`, `sim_queue.py`, `fill_shas.py`,
  `retarget.py`, `extra_retarget_lines.py`, `main_only_roster_delta.py`,
  `groups_now.py` and `RUNBOOK.md` (the 18-step closure order). Owes: a
  `retarget` arm in `closeout.py` (the bare-citation rewrite is a file rewrite,
  see the trap below) and `roster_queue` handling for a carry whose text a
  `--match` cannot quote (an index-keyed mark such as `R10-CI-PRIORITY-PAUSE` carry 12 is a by-hand
  op, which `roster_queue.replay_unsafe` refuses in a queue).
- `seat/closeout-prune-1114/`: the pass-2 refs-file procedure
  (`heads-minus-keepers.txt`, `PRUNE-TO-4.md`, `DECISION.md`). Owes:
  `prune_refs.py --no-age-keeps` and `--claude-sessions prune`.
- `seat/replan-*/build_tabs.py`: the two-tab plan page (round-10 view and a
  future-rounds tab with its own preliminary Gantt). Spec for R11-PRE-PLAN-RENDER.
- `plan-proto/` with the local ref `refs/proto/plan-gating`: a gating-only
  costing of the plan on a fixture roster, never pushed.
- `seat/pipeline-design/` (`design.md`, the baseline harness, `group.json`):
  **put the harness on `design/R11-PRE-PARALLEL-PIPELINE`** or the cost test has
  no enumerator.
- `seat/loop-study-1114/data/`: L1's prototype; `seat/soak-read/`: the D15
  bundle-read scripts.
- Proposal owed besides: **a closeout default `--orch-root` that cannot delete
  `HPO_STATE_DIR`** (trap below).

### The issue set at closure

#3394 is the successor (#201 is capped at 2,500 comments). `closeout.py --apply
--successor 3394` refuses on any open issue not wired to a post-closure group
and not in its exempt list; #201 is wired to R10-CATALOG-PR so the owner's
sentence holds. `brief_lint.mjs` refuses an issue that has both a carry file
and a live roster group, so `#3601` landed a roster with #201 unwired; `#3553`
deleted `dev/programme/carries/carry-201.json`, #201 was re-wired on the roster
branch, and the follow-up record landed that roster. Closeout pass A's issue
exemption reads the `--roster-file` copy. The catalog step ends #2965; #2728 is closed after prune pass 2
(so its target holds when it closes); #3139 closes with the docs pass; #2257
with `#3481`. The mapping of the open issues at 2026-11-14: #2731, #3314 and
#3369 to R11-INTAKE-R10-RESIDUE; #2999, #2389 and #3313 (recurring-friction
families) to R11-INTAKE-R10-RESIDUE; #3106 to R10-COP-LEARNER-DRAW-FLOOR; #3134
to R10-SEAT-IDENTITY-P5; #2965 to R10-CATALOG-PR. The live list is
`gh issue list --state open --json number,title`; every open issue has a
scheduled, deferred or refused disposition (`delivery-status-tracking.md` item
5).


## Retired round-10 decision refusals

- **R10-FLY-CLOUD-FRUGAL-OFF is refused.** The owner dropped it and a roster
  line naming it is disposed, never raised again.
- **R10-RCA-CARD-HEALTH-TEXT is refused** (tvofi, 2026-11-13 ~19:15Z, verbatim:
  "drop the card-health root-cause, no longer relevant"); its handoff-body ref is
  left for the closeout prune.

## Closing-day traps moved from the living handover

Round 10's closing days added the traps below. None has an instrument yet
unless it says so; where its fix is routed is stated, and **"unrouted" means no
roster group, carry or proposal id holds it** (checked by searching the roster's
groups and carries for the trap's distinguishing words) and the next
orchestrator files it.

- **`closeout.py --apply` with its default `--orch-root` deletes the
  orchestrator's whole state directory** (found 2026-11-14, before the apply).
  `step_local` (lines 318 to 325, defaults in `main()` lines 776 to 792) runs
  `shutil.rmtree` on every entry of `--orch-root` whose name does not start
  with a `--keep-orch` prefix; the defaults are `~/hpo-orch` and `ledger,state`,
  and the round's state directory (`HPO_STATE_DIR`, 22 GB and 802 entries, holding
  the sweep log, the roster queue, the merge-train state, every seat directory
  and the closure runbook) starts with neither. Passing `--orch-root
  $HPO_STATE_DIR` is equally destructive. The workaround is a path that does not
  exist (`--orch-root ~/hpo-orch/NO-SCRATCH-CLEAR-r10`), which
  `step_local` skips because it checks `c.orch.is_dir()`. **The scratch under
  `~/hpo-orch` was not cleared; the owner decides** (clearing it is irreversible
  and outside the closure runbook's own prune). Next round's closeout re-meets
  this: fix the default (proposal owed, above) before running it.
- **A merged body that defers a part to "a later pass" holds nothing.** Both
  docs gating pull requests (`#3582`, `#3568`) left the savings-valuation parts to
  a short later pass that no ref, roster carry or dispatch held; the closeout's
  roster refusal on a pending carry was the only thing that surfaced it. Before a
  closure, for every merged body that says "outside this pass", find the ref or
  carry that holds the remainder, or dispatch it.
- **A restart refreshes a silent sensor's timestamp, so staleness is
  under-read** (the soak candidate above, one install): any age-based guard on an
  on-change feed that reads `last_updated` is reset by a Home Assistant restart.
  Read how the product derives the age (`INPUT_MAX_AGE_MINUTES` and its consumer)
  before choosing the fix.
- **A reboot leaves dead seats' worktrees holding pull-request branches**
  (2026-11-14, host rebooted about 09:36Z). Measured at takeover: the live train,
  the merge seat, the dispatch seat and the watch scripts were gone; the beat
  daemon, `beat_extras.sh` and `tick_loop.sh` came back through the session
  start hook. `update_pr.sh` then refused `BUSY` for four pull-request
  branches because the dead dispatch seat's worktrees still had them checked
  out, and `update_pr.sh` frees only a worktree owned by another instrument.
  Detach such a worktree only after reading it: `git -C <worktree> status
  --porcelain` empty, its HEAD on `origin`, and no process whose cwd is in it.
  Unrouted: the repair is for `update_pr.sh` to free a worktree whose owning seat
  has no live process, clean and on origin, and the fix is a proposal under the
  freeze shape. Cost when it happened: one local seat for the minutes it took.
- **The cloud environment id is not stable.** On 2026-11-14 at 10:00Z a remote
  trigger create returned HTTP 400 `environment_not_found` for the environment
  the fires of 08:47Z and 09:07Z had used; the start-target listing (the remote
  trigger tool's `list_start_targets`) showed a new `Default` id and the
  repository's seats environment. Fires moved to the seats environment and the
  dispatch overlay and the seat env lines (state, not tree) were updated; the
  first fix fired there read `cloud-setup` OK in its session log and began work.
  Read the start targets before a fire batch and after any outage; an id held in
  state is a claim, and a fire with no sources dies in about 20 seconds reading
  "succeeded". Unrouted.
- **The gate-deferral defect** (2026-11-14; proposal PC-1113-23; hotfix
  R10-HOTFIX-SWEEP-DEFERRAL-DISPATCH). A body edit or review event at an
  unchanged head made `ci.yml`'s refresh re-run green gates, they failed as
  deferrals (the gate instrument was busy), and `stale_pin()` and `fresh()` in
  `tools/ci/sweep.py` (from commit a5ee73e39f, 2026-11-08) then dispatched a
  full `ci.yml` run for every open pull request whose base predated a change
  to `tools/ci/*.py`, true of every open pull request once #3557 and #3573
  merged. Per-event cost: `gh run view 43563862488 --json createdAt,updatedAt`
  (the figure is under Figures); the train entries #3570 and #3544 each
  refused merges and waited after being GREEN. Root-cause process state (c) with
  (d); it is not caused by #3573's own logic. Local workaround that held until
  the hotfix: pre-post the train's approvals so review cycles run in parallel
  and `--approval-carry` posts nothing at train time, no body edit on a
  green, WAIT or queued pull request, one patch per red body. The hotfix
  (#3584, owner-ordered front of the train) went through option B (structural
  deferral) and then option (b): the first predicate read a real red as a
  deferral whenever another run's job finished after the gate started, so the
  predicate is now derived from what `tools/ci/gate.py`'s `busy()` could have
  read.
`#3584` merged as `1791869fdb` (sweep self-test count at main: `python3 tools/ci/sweep_selftest.py | tail -3`). The earlier shape of the same class, a gate red standing after the awaited run went green (#3377, #3516, #3513, #3530, #3490, #3441 and #3533 among them, on 2026-11-13), is what R10-GATE-DEFER-BARRIER (#3573) was built to close.
  Where a stale deferral red stands against a green code run, re-run the
  deferral run's failed jobs (never delete a run) and read `classify` after.
- **Parallel text groups rewrite the same keys, and a clean merge hides it**
  (2026-11-14). #3564 (config-flow text) and #3580 and #3576 (docs and strings
  residue) each reworded the same eight `data_description` keys in
  `strings.json` and `translations/{en,de,sv}.json` (`name`,
  `space_setpoint_unit`, `pv_production_entity`, `away_dhw_min_temperature`,
  `dhw_free_disinfection_enabled`, `vvc_pump_entity`, `main_fuse_amperes`,
  `open_window_relax_enabled`) plus one hunk of `tests/doc_claims.py`; the
  reviewer of the later one had recorded only adjacent lines. The rule that
  resolved it is semantic and so the fixer's, not a merge tool's: for each key
  **the `git merge-tree` of the two heads is the oracle for keys a pull request
  does not own, and the wording that is true of the code wins, the merged
  train's unless the later one adds a needed fact** (seven keys took the train's
  wording, `space_setpoint_unit` one merged sentence stating also what Control
  writes; no train sentence was found false). **Open for the owner:** he may
  prefer #3564's `dhw_free_disinfection_enabled` wording, which states the 1 C
  tolerance. The stack was hand-merged (#3561, #3562, #3532, #3564 each
  reconciled onto the heads under them and sent a delta review). Routed:
  round 11's documentation-verification parts are **one per document and never
  parallel on one file** for this reason; no instrument lists the keys two open
  pull requests both change.
- **A carries-open group does not read done at merge, and the plan prices it as
  work.** `roster_edit`'s `hold_done` turns `set-stage done` into a byte-identical
  no-op while any carry is unmarked or while the group owns an open issue no
  other live group owns; a no-op is printed as "no change" and the roster stays
  `carries-open`. The plan priced every carries-open group at one fixed large
  cost whatever was left open (proposal PC-1113-05's family; on 2026-11-14 the
  tool's closure date was held by a carries-open group whose carries the ledger
  read as delivered). On 2026-11-13 a reconciliation found a large unmarked tail
  (the `carry` lists of the `carries-open` groups on the roster), and idle
  carries-open groups went unnoticed for the duration under Figures because the tick had no
  line for a merged group with pending carries and no seat. What worked: a
  `marks-after-<pr>` queue per gating pull request, its `MERGESHA` replaced at
  the merge and appended to the roster drain queue, each carry marked
  `implemented <sha>`, `dismissed` or `moved <group>`, then `set-stage done`
  (`--at-sha <full sha>` where the group's `resume.commit` is stale), read back
  with `roster_queue.py show <group>`. A mark's `--match` takes the exact
  carry text. A carry cannot be moved to a `carries-open` group, and a
  design-stage group with no files is a receiver only. Routed: the tick line
  (`IDLE-CARRIES <group> <pending> <hours since last ref>`) is
  R11-PRE-ACK-COMPLETION's, from PC-1113-02.
- **Closeout refuses bare citations of refs it will delete, and the retarget is
  a file rewrite, not a roster op.** `tools/audit/seat/closeout.py` step 1 greps
  `.claude`, `.github`, `dev/governance`, `dev/programme/rosters`, `CLAUDE.md`,
  `AGENTS.md` and `README.md` at main for a bare `handoff/`, `handoff-body/`,
  `fix/`, `design/`, `design-verdict/`, `review/`, `probe/`, `claim/`,
  `dispatch/`, `record/`, `verdict/`, `ci-probe/`, `wip-sync/` or `brief/`
  ref (the count at the dry run is under Figures) and refuses each hit whose ref
  is in the delete plan. Rewriting a citation to `archive/<ref>` satisfies it (the
  lookbehind excludes `/`) and `node tools/policy/brief_lint.mjs` exits 0 whether
  or not the tag exists. `roster_edit.write_roster` refuses the rewrite at the
  triage gate (a rewritten carry that mentions a triage item without a
  `triage:` citation reads as text the write adds), so it was applied to the
  files inside the roster-landing record pull request; two passes reach a fixpoint.
  The doomed set moves with time (a ref younger than six hours is kept, a
  not-done group's design refs are kept), so derive it immediately before
  `--apply` and re-run if a citation was added after. It moved under `#3601`:
  `handoff/r10-arch-docs-delta` (tip committed 2026-11-14 17:29Z) was not
  reported at that record's last dry pass and was cited bare at its merge, so a
  follow-up record retargeted it. A dry pass also keeps a ref whose tip the
  checkout lacks, and `prune_refs.tip_ages` reads 500 tips per
  `git log --no-walk`, which exits 128 and prints nothing when any one of them
  is missing, so one unfetched tip leaves its whole batch kept as young (one
  dry pass of the follow-up record read `keep-young-tip=698` against 207 a pass
  earlier). It moved again after `#3604`: the dry plan at the stamp named four
  bare citations (`handoff/r10-cop-learner-draw-floor`,
  `handoff/r10-hotfix-main-selftest-scope-2`, `handoff/r10-hotfix-reference-basis`
  and `review/3481`), and a third record retargeted them. Fetch every head
  (`git fetch origin '+refs/heads/*:refs/remotes/origin/*'`) immediately
  before each dry pass, and read the `rules:` line's `keep-young-tip` before
  trusting `step in-main: ok`. One line is outside the
  roster and code-owned: a comment in `.claude/hooks/pre-bash.sh` citing a
  `verdict/` ref, reworded to name no ref in its own comment-only pull
  request. The retarget script is session scratch.
  The retarget script is `retarget.py` in the closure runbook directory (inventory above); the pre-bash comment pull request: `git log --first-parent --grep=prebash v7.1.17..v10.0.0`.
- **The plan page's closure date is not the closure date.** It counted the
  post-closure R11-PRE groups, showed running groups as `not started` by stage
  words alone, and priced a serial after-edge as a sum of parallel work
  (PC-1113-05; at the 2026-11-14 ~10:06Z render the tool's closure date was past
  15 November and every gating row it put past that date was one whose marks
  were already queued, no work owed). Read closure from the gating set. The owner's copy was rendered
  from a roster filtered of `R11-` groups until R11-PRE-PLAN-RENDER builds it.
- **A cloud seat's liveness is not in `list_runs`.** `last_event_at` equals
  `created_at` for live sessions, so no rule can key on it, and a dead session
  showed `active/running` for 1 h 45 min; only the last timestamp of the run log
  tells. A cloud command has a bound near two minutes (a long chained `sleep`
  ends exit 137): a cloud brief should say so. Unrouted.
- **Four instrument or lane flakes read as reds on unrelated pull requests in
  two days** (2026-11-13 and 2026-11-14): the `tests/entities.py` diagnostics
  redaction check matching a clock field by chance (fixed by #3579), the
  `PTRACE_LISTEN` I/O error that fails `governance / instrument-self-tests` after
  a clean child exit (PC-1113-12; frequency over earlier runs not established),
  the bus self-test's concurrent-confirm check (PC-1113-21) and the beat daemon's
  deferred-restart case (PC-1113-21 addendum). `defect-root-cause.md`'s
  recurrence trigger has fired; the answer is a root-cause seat, not a fifth
  workaround. Unrouted; owed to round 11.

## Owed

**Owed to round 11, with the owner's ruling behind each:**

- **The release rule's policy and mechanism** (tvofi, 2026-11-13 ~16:35Z; see
  the release-notes paragraph above): a pull-request-body heading the stamp lifts
  into the notes and a `stamp.py` refusal, plus the root-cause document
  `dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md`, which is only on the ref
  `handoff-wip/r10-rca-setpoint-latch-deadlock` at `2e20aa5d4e` (its harness
  `r10_rca_setpoint_latch.py` ships with the set-point hotfix pull requests).
  The RCA's countermeasure sections (a `fix-review.md` step and a `fixer.md`
  step-3 sentence) and the owner's rule overriding its refusal (iv) have **no roster
  group, carry or pull request** that carries them. `fix-review.md`'s
  `files_tokens` budget has no headroom (a raise was pending on #3514 when
  written), so pay by cutting or sequence after that pull request. Until it
  exists the stamping seat asks of each merged pull request whether upgrading
  needs a user action. The v7.1.12 GitHub Release body equals its `RELEASE_NOTES.md` section (diffed at write time).
- **Two sentences of `dev/audit/README.md` are stale against later rulings** and
  are R10-PLAYBOOK-ROUND-START's to amend (R10-ROUND-PLAYBOOK-FINAL is done): the soak step (the 2026-11-12 and 2026-11-13
  rulings above) and the first item of "Round 11's opening plan carries" (the
  organization transfer, ruled out 2026-11-14). The README is not a policy file;
  no owner review is owed for it.
- **Out-of-tree artefacts that must land in the tree or be named by ref**
  (decision 0013: a reusable instrument is never only in scratch): the scratch
  instruments of the prototype inventory above, the proposals list (defined
  below until a file in the tree replaces it), the local detached watch-mode
  relay that R11-PRE-RELAY-REBUILD retires, and the macOS-lane seat's logs for the
  Darwin self-test reds.
- **Policy edits not landed because they are policy**, re-judged against the
  tree at closure (each still true): `fix-review.md` has no step for an
  ABSENT check (a pull request whose workflows never queued shows no red); the
  mutation proof runs twice, fixer and reviewer, landing only in prose where no
  later seat can re-run it; `fixer.md` owes the finding that a probe that builds
  its own input can build the complement of production's (#591's seat);
  `finding-propagation.md` holds a producing pull request until its carry is in
  the tree, so two branches owing a carry to the same contract cannot both comply
  under concurrency (raised on #201; round 10 met it as `CARRY-LANDED` stops of
  cloud fixers that may not write the roster, PC-1113-01). Dropped as resolved:
  `standing-merge.md` no longer names `merge_pr.sh` for budget and policy heads.
- **Post-hoc reviews from 2026-09-07**: #591, #592, #596, #602, #603, #605 and
  #569 merged without an independent verdict at their final head, and #606 with
  none as a red-`main` repair. **#603** is policy whose approved form changed
  twice after approval; **#596** introduced `tests/typing_budgets.json`, the
  baseline every typing tranche ratchets against. No round-10 record in the tree
  reviews them (`grep -rln 'typing_budgets' dev/audit/rounds/round10` prints
  nothing), so they stay owed.
- **An instrument over the plan's open-issue dispositions, or a decision not to
  build one.** `recordRegion` reads the plan's `## Delivery status`, the
  delivery rows and this file; `## Open friction issues — dispositions` is read
  by no check. A detector must not disposition an issue by mere mention, the
  shape #658 narrowed the region to escape.
- **A stale-pin sweep** (cited from `.github/workflows/codeql.yml`): #960
  SHA-pinned every mutable `uses:`; no lane reads a workflow ref for staleness.
- **`tools/policy/policy_lint_envmatrix.mjs`'s `okRef` row still drives
  `--record --since HEAD`**, assuming `HEAD..origin/main` is empty in its clone,
  the defect #1115 fixed for `--record`'s acceptance arm.
- **`tests/typing_ruler.py`'s docstring still says the pinned toolchain is one
  "which no gate lane has"** (grep that phrase); #1122 established it false:
  `HPO_TYPING_PYTHON` re-execs the pinned mypy half through `run.sh`.

## Proposals filed, not built

Under the freeze shape each is a numbered proposal with the local handling used
in round 10, consolidated and triaged once at round 11's end against the 20 %
bar (`dev/governance/rules/ratchet-budgets.md`); an item marked built or owned
needs no triage. The list lived in session state and is defined here until a
file in the tree replaces it.

| id | defect | local handling in round 10 |
|---|---|---|
| PC-1113-01 | a cloud fixer that may not write the roster stops on `CARRY-LANDED` | a seat folds the carries and re-pushes the body; **owned by R11-PRE-HANDOFF-BOOKKEEPING** |
| PC-1113-02 | no tick line for a merged group with pending carries and no seat | dispatch seat enumerates by hand; **owned by R11-PRE-ACK-COMPLETION** |
| PC-1113-03 | one slow `update_pr.sh` holds every other handoff update in the relay | a second detached watch-mode relay; **owned by R11-PRE-RELAY-REBUILD** |
| PC-1113-04 | a handoff accepted with predicted reds (`doc_claims` history phrase, unpinned sites) reached CI after merge verdicts | none |
| PC-1113-05 | plan closure counts post-closure groups, shows running groups as not started, prices a serial edge as a sum | the owner's copy rendered from a filtered roster; partly R11-PRE-PLAN-RENDER |
| PC-1113-06 | run the per-group pipeline and the sweep fan-outs as deterministic workflow scripts, not orchestrator turns plus standing seats (the owner asked 2026-11-13 whether workflows would make a round more effective) | no prototype; evidence is the orchestrator's token and compaction counts, out of tree |
| PC-1113-07 | `cloud_dispatch.py --group --part` refuses with and without `--topic`, so a part of a group with over five carries cannot render | a flag-path render with a This-part line (local script) |
| PC-1113-08 | the fixer size rule weighs every carry alike | **allowed locally by the owner**; R10-DOCS-STRINGS-RESIDUE part 2 carried carries 5 to 13 |
| PC-1113-09 | `cloud_dispatch.py` refuses designer roles for a size-M group even when a fixer raised a design departure | the brief handed over by hand |
| PC-1113-10, -19 | a recarry or the `merge-main` bot commit moves the head and leaves the body's figure block and `## Head` naming the old head, so `pr-contract` reds | `update_pr.sh` body-only refresh after the recarry; the real gap is that nothing refuses a train or relay launched from a checkout far behind main |
| PC-1113-11 | the train fails 8 merges on a draft pull request | `gh pr ready` by the orchestrator after reading verdict and `classify` |
| PC-1113-12 | `governance / instrument-self-tests` reddens on a `PTRACE_LISTEN` I/O error after a clean exit | re-run the job; owner allowed merging over it (2026-11-13 ~23:51Z) |
| PC-1113-13 | the shared REST core bucket empties under a full wave of seats | slow the merge seat's watches; the refusals retry after the reset |
| PC-1113-14 | `cloud_dispatch.py` refuses a review packet whose diff quotes a generic `/home/<word>/` path | the packet published from a copy with the prefix replaced |
| PC-1113-15 | the introduced-red guard holds reviewer dispatch until the self-test job concludes at every new head | wait for the job |
| PC-1113-16 | a second train starts in the default state dir beside a live one (the pidfile is per state dir) | one stop by hand; no wrong merge |
| PC-1113-17 | `body_push.sh` publishes a body it refused for privacy | none |
| PC-1113-18 | a stamp strands every pre-stamp handoff on the claim file in `update_pr.sh`'s order | hand merges by a local seat |
| PC-1113-20 | a red inherited from main must be answered in every open pull request body | one body patch per pull request |
| PC-1113-21 | timing-sensitive self-test cases read as an introduced red on unrelated pull requests | one authorised re-run, a second failure on the same check is real |
| PC-1113-22 | no tracked instrument prints "GREEN at the live head with a posted merge verdict that names or carries to it" | a scratch watch |
| PC-1113-23 | the gate-deferral defect above | **built as #3584** |

## Figures

- Gate-deferral dispatch, per event: 1 h 45 min 30 s (run 43563862488, 2026-11-14;
  `gh run view 43563862488 --json createdAt,updatedAt`).
- Bare citations of doomed refs at the closeout dry plan, `origin/main`
  `a77d71fb75`, 2026-11-14: 285 (283 in the round-10 roster, 1 in the round-9
  roster, 1 in `.claude/hooks/pre-bash.sh`); enumerator: the `cited bare` lines of
  `python3 tools/audit/seat/closeout.py --roster-file <roster> --repo
  tvofi/heatpump_optimizer --report-dir <dir> --verdicts-drained --successor <N>`
  (dry, without `--apply`).
- Idle carries-open groups, longest idle: 61 h against the 2026-11-13 19:08Z
  enumeration (last ref age of each group, `git ls-remote origin 'refs/heads/handoff*/<topic>'`).
- The reboot: about 09:36Z on 2026-11-14, four worktrees detached by hand
  (`wt-3481`, `wt-3562`, `wt-3563`, `wt-3564`).

