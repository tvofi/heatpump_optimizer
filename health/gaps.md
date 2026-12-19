# Sub-seat health — gaps

- **Trap premises (b):** all 48 traps were read and their citations/flags resolved mechanically; a script probes the premise of the 7 that name an
  instrument defect or an owed/unrouted fix. The other 41 are process lessons, history, or external-platform behaviour (cloud `list_runs`, GitHub
  `updated_at`, zsh) with no premise the tree can answer; they were read, not probed. Trap 1466 (VERDICT_RE "invented class") is ambiguous: the parser
  now accepts any `[a-z][a-z0-9-]*` class word, but whether routing still collapses an untaught class was not traced; not claimed.
- **Decisions (a):** status lines and present-tense mechanism bullets were checked; long decision bodies' historical narrative was resolved for paths only.
  Whether every clause of 0013/0017/0018 is implemented as written (e.g. 0018's round-12 "process change kept only on a measured before/after") was not
  traced to an enforcing instrument — that is mechanism inventory (M1, sibling).
- **CI confirmation of the stamp-window abort:** the v10.4.10 stamp push's `CI code` run (49401723395) was cancelled, so no Governance `record` log
  for that window exists to quote; the abort is reproduced offline/online with the committed harness instead.
- **Recurrence RCA matching** is literal-substring: a record about a class under a different spelling would be missed (none suspected for the four).
- No security/privacy matter found (DX0 count 0).

## Leads (not findings; outside my cells)
- `.github/CODEOWNERS:50` and `:83` own `/tools/audit/harnesses/README.md` and `/dev/audit/harnesses/README.md`, neither of which exists.
- `dev/governance/rules/delivery-status-tracking.md:14` (policy corpus) points seats at `.claude/workflows/wave-*-groups.json` `resume` fields; the live rosters are
  `dev/programme/rosters/wave-r1*-groups.json` and the glob now matches only `wave-3l-groups.json`. policy_lint's `citations` passed it (glob not resolved).
- `tools/policy/agreement.mjs:453` asserts resolvePrFromCommit agrees with `stamp.py:pr_from_subject`, so stamp.py's own rule-4 enumerator likely reads stamp
  62a4f29 as #4291 too (not measured).
- The default `node tools/policy/policy_lint.mjs` run prints `fatal: Not a valid object name audit-round2-evidence` on stderr and continues.
- HANDOVER trap at 1482 (sectioned config-flow label) is duplicated by its graduated one-liner at 1536.

## Exposure (GitHub reads, REST GET only)
- repos/tvofi/heatpump_optimizer/pulls/{N}, /issues/{N}/comments, /pulls/{N}/reviews for the 116 window PRs (via policy_lint --stats and recurrence_rca.py)
- /commits/{sha}/pulls for 152 first-parent commits (policy_lint --stats); /pulls/4291; /commits/62a4f29…/pulls
- /actions/runs?head_sha=62a4f29…; /pulls/3575 and /pulls/3575/reviews; /commits/12743bf7…; /branches/audit%2Fsession-evidence-2026-09-08 (404)
- /search/issues q='repo:tvofi/heatpump_optimizer is:issue "recurring friction" in:title' (pages 1-2, and sort=created); /rate_limit
