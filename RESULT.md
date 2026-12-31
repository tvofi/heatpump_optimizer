INCOMPLETE: the last timed run is still going; everything below is measured

# m4-rehearse

**Branch:** `handoff-wip/r12-m4-ready` at `f6a6397768`: the batch's final head `e8abc421c1`, the records `78159ae753`, the finder texts `40656e6acd` and four small repairs. It differs from the batch in 36 files, none of them code, test or tool.

**Can the records merge within minutes of the big batch?** The local work: yes. The wait after it is GitHub's own run and the owner's approval (section 5).

## 1. What needs someone

1. **The owner must approve the records pull request.** The finder texts changed that: `.claude/workflows/audit-find.js`, five files under `dev/governance/` and `OBJECTIVE.json` are code-owned. Its body has to say that it changes policy. The ruling of 31 December they rest on is not in `RULINGS.md`; I found it only in the commit message and did not write it in.
2. **Take three README lines into the batch** (`readme-for-the-batch.patch`). They are the only reason why the records count as product: with them the pull request runs 7 scripts and all product jobs, and the push to main is a full run. Without them it runs 2 scripts and the push is light. They also correct the batch itself: it enables the debug button, and its README still counts that button as disabled.
3. **Open the records pull request as a draft now**, so that its number is known. The stamp asks for a delivery row of the records merge itself; `finish.sh` writes it beforehand.
4. **Roster seat, before `finish.sh`:** the seven confirmed causes (tried on a copy: 27 s, lint 0 errors, ledger 0), section C of `TAG-LIST.md`, and the stages of the groups that the two merges finish. `finish.sh` copies the roster as it stands.
