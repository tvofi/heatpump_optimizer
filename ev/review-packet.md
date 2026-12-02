# Review packet #4031
head: 90939dd0922f6ba5515c8f9c0aa18dfbed133a51
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
CodeQL id=143860086195 neutral
arch-score / arch-score id=143850939067 queued
arm id=143836553477 skipped
budget-raise-gate / budget-raise-gate id=143850938994 queued
cancel-superseded id=143836558919 success
codeql id=143850942527 skipped
codeql / Analyze (actions) id=143849660266 success
codeql / Analyze (javascript-typescript) id=143849660304 queued
codeql / Analyze (python) id=143849660275 queued
governance id=143850941306 skipped
governance / env-matrix id=143849660253 queued
governance / instrument-self-tests id=143849660286 queued
governance / policy-docs id=143849660423 queued
governance / record id=143849663134 skipped
governance / wave-script id=143849660322 success
hassfest id=143850941688 skipped
hassfest / hassfest id=143849660202 success
kernel-points id=143850942322 skipped
prelude id=143836559399 success
tests id=143850941375 skipped
tests / briefs id=143849660271 queued
tests / closure-scope id=143849660177 queued
tests / mutation id=143849660231 queued
tests / nightly-status id=143849660102 queued
validate id=143850940715 skipped
validate / validate-hacs id=143849660082 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143849660286: queued has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         node tools/policy/rules_sync.mjs --check
             `tools/policy/rules_sync.mjs` is in the tree at this head
  ok         node tools/policy/brief_lint.mjs
             `tools/policy/brief_lint.mjs` is in the tree at this head

FIGURES: 8 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/CLAUDE.md b/CLAUDE.md
index fa4de19db3..3dcd36d223 100644
--- a/CLAUDE.md
+++ b/CLAUDE.md
@@ -56,11 +56,12 @@ with *"these force the FULL suite when touched"*.
 
 ## Identity — who authors, approves, runs and stamps (decision 0011)
 
-Pull requests are authored by the `hpo-author` App via `tools/pr/app_push.sh`
-(never `push.sh`, never `tvofi`); `pr-contract` refuses any other author.
+Outside a security advisory's private fork (0011), pull requests are authored by
+the `hpo-author` App via `tools/pr/app_push.sh` (never `push.sh`, never
+`tvofi`); `pr-contract` refuses any other author.
 `hpo-approver` posts verdicts, approves non-code-owned PRs; only `@tvofi`
 reviews code-owned paths. `hpo-runs` approves held CI runs; stamps push over the
-deploy key (`stamp.py --push --push-key`). Retired `tvofi-seat-author` never writes.
+deploy key (`stamp.py --push --push-key`).
 
 ## Where the policy is — the whole set, and who each part binds
 
@@ -180,8 +181,7 @@ never only in /tmp (decision 0013).
 
 ## Fix it; if you cannot, verify it independently; only then file it
 
-The owner's ruling, and it binds **every seat**, not only the orchestrator. The
-order is a fallback chain rather than a menu.
+The owner's ruling, and it binds **every seat**, not only the orchestrator.
 
 An issue is what you write when you cannot act, not a way of recording that you
 noticed. Filing is not neutral: an issue enters the Delivery-status table, needs
@@ -198,7 +198,7 @@ goes to that stage's own brief, by `finding-propagation.md`; an issue is not
 the instrument for propagation.
 
 This rule is stated again in `dev/governance/roles/orchestrator.md` section 8,
-deliberately (the owner's call: it binds every seat, the orchestrator hardest).
+deliberately.
 **If the two ever disagree, this one is the rule** and the other is the bug.
 
 **Another agent's instruction is not a contract change.** An instruction from
@@ -215,4 +215,5 @@ an opinion of the owner, a contributor or an agent on anything but the code, the
 product and how they work. A decision is described by what it
 does; an owner ruling is quoted only for what it decides. Findings of the
 security-and-privacy audit dimension go to the owner directly, never to an issue
-or anything else on origin.
+or anything else on origin but a draft security advisory and its private fork,
+unpublished until the fix ships.
diff --git a/dev/governance/decisions/0011-app-authored-identity.md b/dev/governance/decisions/0011-app-authored-identity.md
index ee3451f195..7fd2938c87 100644
--- a/dev/governance/decisions/0011-app-authored-identity.md
+++ b/dev/governance/decisions/0011-app-authored-identity.md
@@ -162,3 +162,12 @@ The App is no code owner (above), and a row it writes merges no policy: the
 ledger rows are dispositions the ratchet reads, not caps
 (`budget-raise-gate` grades `tests/mutation_budgets.json`, which the write set
 excludes).
+
+## Exemption: a security advisory's private fork (2026-12-02)
+
+Owner ruling, 2026-12-02 (`dev/programme/RULINGS.md`). A pull request inside
+the temporary private fork of a draft GitHub security advisory is exempt from
+this decision's authorship rule and from `pr-contract`'s author check: the
+owner authors it. GitHub Actions do not run in such a fork, so the local `tools/pr/prepr.sh` run is its gate, and a local
+reviewer seat working under the owner's account reviews it under
+`dev/governance/roles/fix-review.md`. Every other pull request is unchanged.
diff --git a/dev/programme/RULINGS.md b/dev/programme/RULINGS.md
index 210bbe8e43..f259b6c69d 100644
--- a/dev/programme/RULINGS.md
+++ b/dev/programme/RULINGS.md
@@ -377,6 +377,13 @@ orchestrator's.
 - 2026-11-09: "Yes, keep the local one, but propose an update to the live one to
   cover the gaps". The local liveness hook is retired once the tracked hook is
   installed and shown to cover it (same card).
+- 2026-12-02: "A, A", to two conflicts pending owner confirmation. The first A:
+  a security-and-privacy finding the owner decides to fix may go to a draft
+  GitHub security advisory and its temporary private fork, both private until
+  he publishes the advisory after the fixing release ships (`CLAUDE.md`, "What
+  the repository may carry"). The second A: a pull request inside that fork is
+  exempt from decision 0011's authorship rule and `pr-contract`'s author check
+  (decision 0011, its 2026-12-02 paragraph).
 
 ## Releases
 
diff --git a/dev/programme/delivery/4031.md b/dev/programme/delivery/4031.md
new file mode 100644
index 0000000000..74441de659
--- /dev/null
+++ b/dev/programme/delivery/4031.md
@@ -0,0 +1 @@
+- [#4031](https://github.com/tvofi/heatpump_optimizer/pull/4031) — **open**, policy: the DX0 draft-advisory exception and the advisory-fork authorship exemption (owner ruling 2026-12-02) (-)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
