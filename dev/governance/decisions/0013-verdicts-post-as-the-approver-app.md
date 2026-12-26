# 0013 — Fix-review verdicts post as the `hpo-approver` App; policy and budget files are the owner's, and graders run from the base

Status: recorded 2026-09-24 from the repository owner's ruling of that date,
given by `tvofi` to the orchestrator and relayed in this record's dispatch.
Amends 0011's three-identity model in one role; 0011 stands otherwise.
Amended the same day (last section): the budget files leave CODEOWNERS, and a
required check refuses a budget raise the owner has not approved.

## Context

0011 made verdicts, merges and closes `tvofi`'s: the reviewer seat hands its
verdict text to the orchestrator, who posts it as `tvofi`, and
`tools/audit/app_approve.sh` approves only on a `Fix review: merge <sha>` from
that login. So the owner's account carried two voices — its own approving
review on a code-owned path, and every seat's verdict on every other one —
and a reader could not tell from the login which it was.

## Decision

The owner's ruling of 2026-09-24, in two parts:

1. **Review verdicts and approvals come from the approver identity, the
   `hpo-approver` App, not from `tvofi`.** The orchestrator still holds the
   credential — seats stay LOCAL-ONLY (0011) — and posts the reviewer seat's
   verdict with `tools/audit/app_comment.sh`, which reads it back
   byte-identical through `.claude/workflows/gh_comment.py verify` and
   refuses a post that lands as anyone but `hpo-approver[bot]`.
   `app_approve.sh`'s allowlist becomes that App alone.
2. **Only policy and budget files belong to the code owner `tvofi`.** The
   ratchet caps (`*_budgets.json`, named one by one) join the policy set in
   `.github/CODEOWNERS`.

What stays from 0011:

- **The author-App verdict prohibition (`0011`, #1233).** `app_comment.sh`
  reads only the approver's key files; both scripts' self-tests refuse the
  author App.
- **Merges and closes stay `tvofi`'s.** The ruling names verdicts and
  approvals only, and nothing in the record moves the merge: the
  orchestrator merges with `--match-head-commit` as `tvofi` (orchestrator.md
  section 11), and the approver App is not on the ruleset's bypass list.
- The owner's approving review is still the only one that satisfies
  `require_code_owner_review`; an App cannot be a code owner.

Measured, 2026-09-24: the App's login is `hpo-approver[bot]`, type `Bot`,
id `330097732` (`GET /users/hpo-approver%5Bbot%5D`); its ten reviews on
#1489-#1557 all carry `author_association` `NONE`. So the old allowlist's
association guard (OWNER, MEMBER or COLLABORATOR) would refuse every App
verdict; `app_approve.sh` pins the login, the `Bot` type and the numeric id
instead, which no user account can hold.

## The enforcement surface: pinned where a pin holds, owned where it cannot

Part 2 read literally drops `@tvofi` from the required-check enforcement
surface (#1402, #1515, #1558). The owner's further words that day, relayed to
this record's seat: "I want CI changes to be able to be done without human
approval", beside the earlier "Don't reopen the 1558 CI trust holes." Owning
the surface was #1558's barrier against a pull request grading itself, so a
file leaves it only where a mechanical barrier replaces it:

- **Pinned, so the owner can go** (in a second pull request; see below): the
  governance instruments — `.claude/workflows/*.mjs`, `gh_comment.py`,
  `vendor/`, `tools/audit/*.sh`, `tools/audit/record-predicate/` and
  `codeowners_gap.py`. Every job a pull request reaches that grades with them
  (`pr-contract`, `policy-docs`, `env-matrix`, `wave-script`, `briefs`)
  restores the base commit's copies as its first step after checkout, and
  runs no unowned program of the pull request's before its graders — a step
  running the pull request's code can write `$GITHUB_ENV` (`BASH_ENV`,
  `NODE_OPTIONS`) and so reach every later step of its job. The self-tests
  that used to precede the restore moved to `instrument-self-tests`, a job
  that grades nothing. `codeowners_gap.py --check` now counts a surface file
  covered when it is owned or pinned in every such job, `.py` under
  `python3 -I`.
- **Kept owned, and why:**
  - `.github/workflows/`. A `pull_request` run uses the pull request's own
    workflow file, so an edit changes its own grading. `pull_request_target`
    runs the base's file, but the test jobs execute the pull request's code,
    which there shares the base's cache scope (the documented pwn-request
    shape); and a pull request can add a workflow that reports a
    required context's name, whose effect on the ruleset's verdict this
    record's seat could not measure without a live write. A barrier that
    could hold is a base-pinned guard whose context the ruleset requires
    from one App's `integration_id` — a ruleset change and a secret, both
    the owner's.
  - The test harness (`tests/run.sh`, `harness.py`, `closure.py` and the rest
    of the `tests/` block): the suite must run the pull request's code, so a
    base checkout cannot apply (#1515's root cause).
  - `web-fix-wave.js`, `audit-find.js`, `audit-verify.js`: graded artifacts
    that a grader evaluates in its own process.
  - `.claude/hooks/` and `.claude/settings.json`: no job grades them.

**Bootstrapping.** `policy-docs` runs the base's `codeowners_gap.py --check`,
which on this record's base still demands an owner for every surface file, so
the owner lines leave in a second pull request once this one is on `main`.
Measured over the 55 first-parent merges since 2026-09-20 whose base carried
the surface block, 17 were owner-reviewed only because of it; under the
second pull request's CODEOWNERS, 6 of those 17 would touch no owned path.

## Consequences

- A pinned grader that pins the shape of the artifact it grades makes any
  change to that shape **two pull requests** — the grader first, the artifact
  second, so the second's base already runs the first's grader (#1633, #1635,
  #1636, #1639). Noted 2026-09-29 after friction issue #1640 counted four
  seats each re-deriving that sequencing: the cost is deliberate — the
  alternative is a branch grading its own changed grader — and a pinned
  instrument's new `--self-test` cases likewise first run in CI after the
  merge, because the grading jobs restore the base's copy (#1637).
- The reviewer seat hands verdict text to the orchestrator, who posts it
  with `tools/audit/app_comment.sh` (`fix-review.md`); `orchestrator.md`
  section 5's identity line names the App for verdicts.
- `app_approve.sh` refuses a `tvofi` verdict. A pull request whose only
  verdict is `tvofi`'s is re-verdicted by re-posting the same text through
  `app_comment.sh`; nothing else changes about it.
- A path not in the web session's reach: `.claude/workflows/web-fix-wave.js`
  has the reviewer post its own verdict through the MCP identity, which is
  not the App, so such a verdict is re-posted the same way before approval.
- Owning the budget files puts the owner's review on every pull request that
  re-records one — including `tests/mutation_budgets.json`'s line pins after
  a line shift. Measured over the 105 first-parent merges since 2026-09-20,
  13 touched a budget file and no owned path.
- An instrument's own self-test now fails a non-required job; `pr-contract`
  still makes the body answer that red, so it is not silent, but it no
  longer blocks a merge by itself. *(Amended 2026-11-07: see
  `dev/governance/rules/defect-root-cause.md`, "Enforcement", and
  `dev/governance/roles/fix-review.md` step 11 for owed reds and blocking
  selected `instrument-self-tests` steps.)*
- `docs/decisions/` is `@tvofi`'s; this record needs the owner's approving
  review before it merges.

## Amendment, 2026-09-24: a raise is the owner's, a budget file is not

The owner's direction later that day, relayed in this amendment's dispatch:
only policy changes and budget **raises** belong to the code owner `tvofi`;
routine changes, CI included, run without human approval, and #1558's trust
holes stay closed. Part 2 owned the six budget files by path, and a path
cannot tell a raise from a ledger row re-pinned after a line shift. Measured
over the 123 first-parent merges from 2026-09-20T00:00Z to `26f15eb0`: 22
touched a budget file, and the check below calls 9 of them raises; 13 were
routine.

- **`.github/CODEOWNERS` owns no `*_budgets.json`.**
- **The required context `budget-raise-gate`** (`.github/workflows/budget-raise-gate.yml`,
  program `.claude/workflows/budget_raise_gate.py`) compares every tracked
  budget file at the head with the merge base, each cap in its file's own
  direction. A key it cannot classify, and a budget file it has no schema for,
  count as a raise. With no raise it passes. With one, it passes only when
  `tvofi`'s latest decisive review, read from the API at run time, is APPROVED
  on the head SHA, or carries to it (amendment of 2026-12-24); it re-runs on
  `pull_request_review`.
- **Its stale red re-runs itself.** *(Retired 2026-10-23:
  `.github/workflows/budget-raise-gate-rerun.yml` was deleted at commit `5416c02241`
  and `budget_raise_gate.py --rerun-stale` retired into `tools/ci/gate.py`
  `--sweep`; `tools/policy/budget_raise_gate.py` documents the live path.)*
  Originally it ran on `workflow_run` from the default branch with
  `actions: write` and `contents: read`, checking out the default branch's
  commit to re-grade from nothing.
- **Pinned, not owned**, on the pattern above: its one job restores
  `.claude/workflows/*.py` from the base before anything else runs, and runs
  the program under `python3 -I`. Its workflow file stays owned with the rest
  of `.github/workflows/`.
- **Out of its reach:** a ledger disposition (`survivor_triage`, `killed_by`)
  is a per-site record, not a cap; and a grader that stops reading its cap
  file is the enforcement surface's concern, not this check's.
- `CLAUDE.md` rule 2's order stands: a raise is still asked for before the
  push. The check makes the owner's approval the condition of the merge.
- Adding the context to `main-protect-checks` is a ruleset change, and the
  owner's.

## Amendment, 2026-09-24: the test-side graders are pinned too

The owner's direction of 2026-09-24, answering whether the check scripts
should stay code-owned: "I want fully autonomous". The bullet above that kept
"the rest of the `tests/` block" owned is narrowed to the files where a pin
cannot hold. The rule is unchanged: a file leaves the owner only where a base
restore replaces the owner as the barrier.

**When a pin holds.** Only in a job that runs none of the pull request's code
before the grader. After one such program the job belongs to the pull
request: it can overwrite the restored file, set `BASH_ENV`, `LD_PRELOAD` or
`PATH` for every later step through `$GITHUB_ENV`, or use the runner's
passwordless sudo, so no later restore can be trusted. An install is such a
program: it runs build code the pull request's lock chooses. Round 1 of
#1589's review found `coverage` running the suite between the restore and the
ratchet; the ratchet now grades in a job of its own.

**What keeps it true, and what does not.** Whether a job runs the pull
request's code before its grader is a property of the workflow files, and
`.github/workflows/` stays `@tvofi`'s: no pull request changes what a job runs
without the owner's review. That review is the barrier. `codeowners_gap.py
--check` is a lint over those owned files. It admits only a short list of
steps before a pinned grader, and fails when an unowned surface file is not
pinned under it. It is not a shell parser and it does not prove a job safe:
rounds 2 to 4 of the review each found forms an earlier version admitted
(18, then 8), every one an edit to an owned workflow. `--self-test` keeps the
forms found so far refused.

- **Pinned, so the owner goes:**
  - `tests/coverage_ratchet.py` runs in `coverage-ratchet`, a job of its own
    that grades the JSON `coverage` measured.
  - `tests/nightly_status.py` runs in `nightly-status`.
  - `tests/delivery_status.py` runs in `delivery-status`.

  Each imports only the standard library. The step that runs it first
  restores it from the base, then checks it byte-identical to the base's
  object, then runs it under `-I -S`, so no `.pth` file and no sibling module
  loads. The pull request's own copy runs in `graders-head-copy`, which is
  not required and runs only when the diff touches that grader. Its red
  blocks nothing by itself: `pr-contract` makes the body answer it, and the
  fix review blocks an unanswered one.
- **No pull-request job runs them:** `tests/nightly_ha.py` and
  `tests/replay.py` run on the schedule only, so they grade no pull request
  and carry no owner. `codeowners_gap.py` tags them `NO-PR-JOB`.
- **Kept owned, and why, file by file:**
  - `tests/mutation_table.py` and `tests/typing_ruler.py`. Their jobs install
    the pull request's requirement locks before the grader runs, and
    `mutation_table.py` runs the pull request's tests itself.
  - The suite: `tests/run.sh`, `env_drift.py`, `golden.py`, `harness.py`,
    `profiles.py`, `stress.py`, `plan_view.py` and `card_browser.mjs`. `fast`
    and `browser` must run the pull request's code, and a test that changes
    with the behaviour it pins would be refused by the base's copy.
  - `tests/closure.py` and `tests/derive_closures.sh`. Their INERT,
    NOT_A_TEST and lane rosters are edited by the same pull request that adds
    a test script or makes a test read a new file. The base's copy refuses
    that pull request (`closure.py check`: "selectable script(s) with NO
    recording").
- **What a pin does not reach:**
  - None of the three graders' jobs is a required context: not
    `coverage-ratchet`, not `nightly-status`, not `delivery-status`. So a red
    from the base's grader blocks nothing by itself either. It is enforced
    only by answering it in the body, which `pr-contract` requires, and by
    the fix review's refusal of an unanswered red.
  - A pinned grader reads what the pull request's code produced: the
    coverage JSON, and the tree it reports on. A suite that misreports is
    left to review.
  - The base is `pull_request.base.sha`, the base branch's tip when the
    event fired. A stricter grader that lands on `main` afterwards reaches
    an open pull request only when that request is re-run against the newer
    base.
  - A change that must move a pinned grader and its caller together lands in
    two pull requests, the grader's tolerant form first.

## Amendment, 2026-10-02: an agent approves a raise openly, under a recorded mandate

The owner's direction of 2026-10-02, given in the project thread that
dispatched this amendment: a temporary mandate lets an agent approve as
`tvofi`. Until then `budget-raise-gate` dropped every review under the
owner's account whose body declared an agent (D11-s1-04, card C17), so the
only ways through were the owner's own click or an agent hiding its
authorship. The hiding must never be the fix, so the mandate is a record the
gate reads, and the agent stays declared.

- **The record.** A comment by `tvofi` (login, id 70032254 and type `User`,
  pinned as for reviews) on the tracking issue #201 whose first line is
  `MANDATE: agents may approve as tvofi, scope <code-owned|budget-raise|all>,
  from <ISO> until <ISO|programme-end>`. The gate reads it from the API at
  run time and trusts no copy in the tree. A mandate comment that was ever
  edited grants nothing: anyone with write access can edit it while its
  author stays `tvofi`, so `tvofi` posts a fresh one instead.
- **The revocation is matched loosely, on purpose.** Any later comment by the
  same account on #201 that names the mandate's id beside any form of
  "revoke", on any line and in any case, voids it. The grant is strict and
  the kill switch is lenient, because over-revoking fails safe and a near
  miss would fail open. Residual: an account with write access can edit or
  delete a revocation, which the comments API does not show; the mandate's
  `until` is the bound that no such edit can remove.
- **The review.** An agent's review under the owner's account counts as
  decisive only when it is APPROVED, cites exactly one mandate id ("mandate
  <id>" or its `issuecomment-<id>` URL), and that mandate covers budget raises
  (`budget-raise` or `all`) and was in force at the review's `submitted_at`.
  The approval must still be on the head or carry to it, like the owner's own
  (amendment of 2026-12-24). The verdict line names the mandate it used.
- **Still refused:** a mandate expired at the review, revoked, not written by
  `tvofi`, posted on another issue or repository, scoped `code-owned`, or not the grammar; a
  review on a commit that does not carry to the head. Also refused, as stricter than asked: a `from`
  set before the comment was posted counts from the posting time, and a
  review citing two mandates decides nothing.
- **Authorship stays visible.** The word that cites a mandate is itself an
  `AGENT_DECLARED` match, so a mandated review is an agent's on its face. An
  agent's CHANGES_REQUESTED or DISMISSED review still decides nothing.
- **A mandate does not overrule the owner.** While `tvofi`'s own latest
  decisive review is CHANGES_REQUESTED, earlier or later than the mandated
  approval, the gate refuses; only `tvofi`'s own approval or a dismissal
  clears it.
- The workflow gains `issues: read` for the #201 read.
- The gate is pinned to the base, so this amendment grades pull requests only
  once it is on `main`. After that merge the approval seat cites the mandate
  comment id in each approval body, and `tvofi` posts the first MANDATE
  comment on #201.

## Amendment, 2026-10-14: a mandated raise only when no payment improves the code

The owner's ruling of 2026-10-14, given in session to the round-10
orchestrator: "Budget raises are within your mandate, but only if it is truly
not possible to pay in a way that improves the code." Further: "moving,
deleting and sharing should only pay for it if it results in a sounder
architecture. Arch_score is the metric for that but good judgement is also
needed. Refactoring is also an option." And: "Make this shape permanent, but
exclusively permittible and possible during a valid mandate."

- **When an agent may raise.** Only while a mandate in force covers budget
  raises (scope `budget-raise` or `all`, read as the amendment above reads it),
  and only after showing that no payment improving the architecture exists.
- **What a payment is.** Moving, deleting or sharing code, or refactoring it.
  It counts only when `tools/audit/archscore/score.py --diff`, run before and
  after it, does not worsen and judgement agrees the architecture is sounder.
  A payment that games the score, or worsens it, does not count; nor does
  deleting working functionality (`CLAUDE.md` rule 2). For a prose cap the
  payments are also `ratchet-budgets.md` step 1's cuts.
- **What the pull request records.** `## Raise justification` as required by
  `CLAUDE.md` rule 2; `tools/policy/budget_raise_gate.py` (`justification`)
  owns the exact headings and lines.
- **What the gate checks.** `budget_raise_gate.py` (`justification`) refuses a
  mandated approval when that section, its `Payments tried:` line or a score
  line is missing, or the body cannot be read. It checks the shape; the fix
  review judges whether the payments were real. The owner's own approving
  review owes no section and is unchanged, and outside a mandate an agent's
  approval still decides nothing.
- The gate is pinned to the base, so this amendment grades pull requests only
  once it is on `main`.

## Amendment, 2026-12-24: an approval carries while the pull request's own diff is unchanged

`tvofi`'s decision of 2026-12-24, relayed by the round-12 orchestrator (#4546):
an owner approval given on an earlier commit stays good at a new head when the
pull request's own diff is unchanged.

- **The rule** is `approval_carries` in `tools/policy/budget_raise_gate.py`. All
  of these must hold: the head descends from the approved commit; the head's
  tree is git's automatic merge of that commit onto the `main` it now sits on;
  the pull request's patch is the same at both, line numbers and blob ids apart.
  Anything that cannot be read does not carry.
- **Who asks it.** The `budget-raise-gate` check, `merge_train.py`'s policy gate,
  its policy post, its queue admission and its budget-raise hold, and
  `orchestrator_tick.py`'s stale-review line. `outside.py`'s class-O approval
  keeps decision 0017's own rule.
- **No path is exempt.** A reviewer's verdict carries by `app_approve.sh --carry`,
  which lets a bot's commit write a budget file. An owner approval does not
  carry over such a commit.
- **What stays.** A mandate is read again at the merge, and a later
  `CHANGES_REQUESTED` still refuses.
