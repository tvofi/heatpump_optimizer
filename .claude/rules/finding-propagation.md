---
description: A finding that changes how a later stage must work goes into that stage's own brief by the producing PR's merge
paths:
  - "dev/governance/**"
  - ".claude/workflows/*.json"
  - "dev/programme/rosters/*.json"
  - "dev/programme/carries/*.json"
---
# Forward-carrying a finding

**A finding that changes how a later stage must work is written into that
stage's own brief by the time the PR that produced it merges.**

## When it applies

The finding must be **established by measurement with its null control** — the
perturbation that would have made it fail — not by argument. An unverified
observation is not carried; it is measured first or dropped.

Given that, it applies when the finding does any of three things to a stage
not yet started:

- **narrows what that stage may do** — a technique it was expected to use is
  refused, or is now legitimate only under a precondition;
- **invalidates an assumption it rests on** — a figure, a partition, an
  environment, a tool version it was scored against turns out not to hold;
- **removes an option it was expected to have** — a dependency will not install,
  a budget it was to spend has been spent, an interface is not available.

## A comment is not propagation

**A PR comment, an issue comment, and the record are not propagation.** The
test is **where the seat who needs this will be looking**: its own brief, the
role contract under `dev/governance/roles/`, `CLAUDE.md`.

## What to write

- **Carry the control, not only the claim.** A conclusion without its control
  cannot be checked, or re-established after a rebase.
- **State the precondition, not the opportunity.** "This lever gained N points"
  invites the next seat to reach for it. "This lever is legitimate only when X,
  demonstrated per case" is what keeps the next stage honest. Where a technique
  was refused, name the refusal and what it turned on.
- **Give the numbers a re-measurement instruction.** Carried figures are
  snapshots; the stage is judged against its own merge-base.
- **Ask nothing a gate refuses** (a failing test kept red): such a carry is an
  instruction against the contract (`CLAUDE.md`); the gate binds, the body
  reports the ask.

## Where it goes

- **Constrains one stage** → that stage's brief. **A stage's brief lives in two
  places, and both must receive it**: a live group's `brief` string in its
  roster, the round's under `dev/programme/rosters/` or a web-fix-wave
  `groupsFile` under `.claude/workflows/`, which the next session reads; and
  any out-of-tree brief file a running session hands its seats.
- **Constrains every seat** → the **role contract** it belongs to under
  `dev/governance/roles/` (`fixer.md`, `fix-review.md`, `judge.md`), **once**:
  every seat of that role reads it. Copied into each brief it goes stale
  unevenly, and a reader who finds two versions trusts neither.
- **The stage has no live roster group** → its own `dev/programme/carries/carry-<N>.json`,
  N the destination issue, and **creating it is part of the finding**. A group
  not `carry_receivable` is none, and nor is a group whose pull request is open or
  merged: its fixer is frozen at handoff. The carry goes to the seam's live owner
  that has not handed off; failing one, to a new group cut for it
  (`roster_edit.py append-group`), or to the stage's carry file. A `carries-open`
  group's pending carries are routed the same way, never built by a further part
  of that group (tvofi 2026-11-10, amended).
  `brief_lint.mjs` states the fields and refuses a carry at an issue a live
  group covers, so no stage has two destinations.
- **Needs what only a handed-off, unmerged predecessor holds** → that
  predecessor's roster group, never its frozen head; the dependent stage takes
  it as `after:` and starts from main once the predecessor merges.
- **A sibling seam in the same stage** — an open seam the enumeration rule returns
  (`fixer.md` step 8) — goes to **a new issue filed by the same pull request**, or a
  carry file under the branch above. This rule's other destinations are stages
  not yet started, so a running stage's seam has none (#1345's fifth seam).

**While two copies disagree, the newer one is right and the other is the bug.**
Say which is which in the carry.

## Enforcement

The carry is **in the tree** by the producing PR's merge (card C5); a carry to
the round's roster, once on its branch `handoff/audit-r<N>-roster` (tvofi,
2026-10-18), which lands on main at each stamp and before branch cleanup
and stays while `git diff origin/main...<branch> -- dev/programme/rosters/`
prints anything. The body names the file, the stage and (a roster carry) the
branch SHA: the reviewer opens that, not the claim.

**Every finding a body or a `Fix review:` verdict records names its
destination**: each `## Friction` and `## Forward-carry` line, non-blocking note
or residual ends `Carry: <GROUP>|#<issue>|O<n>|dismissed: <reason>`. So does
a finding in the orchestrator's out-of-tree ledger.
`tools/audit/carry_audit.py` refuses a missing marker and a destination gone or
unreceivable (`pr-contract`; the train's pre-flight).

**Verify the write landed.** A scripted edit matching nothing reports success; read the destination back: `brief_lint.mjs` lints the roster and
carry files present; nothing checks that an edit landed.
