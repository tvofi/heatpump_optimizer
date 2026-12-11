# Review packet #4235
head: 35a6f044384a7d880e6b287b8c6636fb0fc5df10
base: c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149799603347 success
arch-score / arch-score id=149799344408 success
budget-raise-gate / budget-raise-gate id=149799344473 success
cancel-superseded id=149798410019 success
codeql id=149798416408 skipped
codeql / Analyze (actions) id=149799344274 success
codeql / Analyze (javascript-typescript) id=149799344418 success
codeql / Analyze (python) id=149799344461 success
gate id=149799590847 failure
governance id=149798416709 skipped
governance / env-matrix id=149799344385 in_progress
governance / instrument-self-tests id=149799344405 in_progress
governance / policy-docs id=149799344445 success
governance / record id=149799347280 skipped
governance / wave-script id=149799344412 success
hassfest id=149798417497 skipped
hassfest / hassfest id=149799344388 success
kernel-points id=149799345711 skipped
pr-contract id=149799592777 skipped
prelude id=149798410472 success
sweep-self id=149800814155 skipped
tests id=149798416363 skipped
tests / arch-instrument id=149800830136 queued
tests / briefs id=149799344511 success
tests / browser id=149800830173 in_progress
tests / closure-scope id=149799344510 success
tests / closures id=149800830152 in_progress
tests / coverage id=149800832234 skipped
tests / coverage-ratchet id=149800832709 skipped
tests / fast (3.14, 1/2) id=149800830123 in_progress
tests / fast (3.14, 2/2) id=149800830146 queued
tests / graders-head-copy id=149800830623 queued
tests / mutation id=149799344410 success
tests / mutation-autofix id=149800204979 skipped
tests / mutation-pins id=149800204544 skipped
tests / nightly-ha id=149800831879 skipped
tests / nightly-status id=149799344503 failure
tests / replay id=149800832413 skipped
tests / typing id=149800830120 success
validate id=149798416460 skipped
validate / validate-hacs id=149799344280 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4235's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at 35a6f044384a7d880e6b287b8c6636fb0fc5df10 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4235's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 149799344405: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/delivery_status.py
             `tests/delivery_status.py` is in the tree at this head

FIGURES: 1 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4130.md b/dev/programme/delivery/4130.md
index 9c120b381a..49297f927c 100644
--- a/dev/programme/delivery/4130.md
+++ b/dev/programme/delivery/4130.md
@@ -1 +1 @@
-- [#4130](https://github.com/tvofi/heatpump_optimizer/pull/4130) — **open**, R11-MUTATION-SURVIVOR-ROUTING: route every mutation survivor to a classification (R11-MUTATION-SURVIVOR-ROUTING)
+- [#4130](https://github.com/tvofi/heatpump_optimizer/pull/4130) — **merged `a5dbe3d`**, R11-MUTATION-SURVIVOR-ROUTING: route every mutation survivor to a classification.
diff --git a/dev/programme/delivery/4139.md b/dev/programme/delivery/4139.md
new file mode 100644
index 0000000000..83061f3dba
--- /dev/null
+++ b/dev/programme/delivery/4139.md
@@ -0,0 +1 @@
+- [#4139](https://github.com/tvofi/heatpump_optimizer/pull/4139) — **merged `b45096d`**, build(deps): bump mermaid from 12.3.0 to 12.4.1 in /tools/site in the site group across 1 directory.
diff --git a/dev/programme/delivery/4141.md b/dev/programme/delivery/4141.md
new file mode 100644
index 0000000000..be3d8a25db
--- /dev/null
+++ b/dev/programme/delivery/4141.md
@@ -0,0 +1 @@
+- [#4141](https://github.com/tvofi/heatpump_optimizer/pull/4141) — **merged `65fda71`**, build(deps): bump playwright from 1.65.1 to 1.65.2 in /tests/pwlane in the pwlane group across 1 directory.
diff --git a/dev/programme/delivery/4164.md b/dev/programme/delivery/4164.md
index 53b2cf530f..49a0324bd6 100644
--- a/dev/programme/delivery/4164.md
+++ b/dev/programme/delivery/4164.md
@@ -1 +1 @@
-- [#4164](https://github.com/tvofi/heatpump_optimizer/pull/4164) — **open**, R11-SEAM-docs: the documentation brought to the code (R11-SEAM-docs)
+- [#4164](https://github.com/tvofi/heatpump_optimizer/pull/4164) — **merged `eb3ee67`**, R11-SEAM-docs: the documentation brought to the code (R11-SEAM-docs).
diff --git a/dev/programme/delivery/4192.md b/dev/programme/delivery/4192.md
index 6ab9b0562b..bb1089a3a1 100644
--- a/dev/programme/delivery/4192.md
+++ b/dev/programme/delivery/4192.md
@@ -1 +1 @@
-- [#4192](https://github.com/tvofi/heatpump_optimizer/pull/4192) — **open**, R11-OWNER-LANGUAGES: r11 owner languages (R11-OWNER-LANGUAGES)
+- [#4192](https://github.com/tvofi/heatpump_optimizer/pull/4192) — **merged `8200b9e`**, R11-OWNER-LANGUAGES: r11 owner languages (R11-OWNER-LANGUAGES).
diff --git a/dev/programme/delivery/4208.md b/dev/programme/delivery/4208.md
index 41a4372c69..8ff49d78c6 100644
--- a/dev/programme/delivery/4208.md
+++ b/dev/programme/delivery/4208.md
@@ -1 +1 @@
-- [#4208](https://github.com/tvofi/heatpump_optimizer/pull/4208) — **open**, R11-NIGHTLY-COLD-RANK P1: coil-wood checks pair the published build by identity (R11-NIGHTLY-COLD-RANK)
+- [#4208](https://github.com/tvofi/heatpump_optimizer/pull/4208) — **merged `00464f7`**, R11-NIGHTLY-COLD-RANK P1: coil-wood checks pair the published build by identity.
diff --git a/dev/programme/delivery/4211.md b/dev/programme/delivery/4211.md
index 235d21e909..fb9096af4f 100644
--- a/dev/programme/delivery/4211.md
+++ b/dev/programme/delivery/4211.md
@@ -1 +1 @@
-- [#4211](https://github.com/tvofi/heatpump_optimizer/pull/4211) — **open**, R11-D12-BUFFER-LABEL-P2: name a non-store buffer by what it is (R11-D12-BUFFER-LABEL-P2)
+- [#4211](https://github.com/tvofi/heatpump_optimizer/pull/4211) — **merged `b14d6c1`**, R11-D12-BUFFER-LABEL-P2: name a non-store buffer by what it is.
diff --git a/dev/programme/delivery/4212.md b/dev/programme/delivery/4212.md
index eae063d891..5c0ed09923 100644
--- a/dev/programme/delivery/4212.md
+++ b/dev/programme/delivery/4212.md
@@ -1 +1 @@
-- [#4212](https://github.com/tvofi/heatpump_optimizer/pull/4212) — **open**, R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS: instrument self-tests read their own caps, not the live ledger (R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS)
+- [#4212](https://github.com/tvofi/heatpump_optimizer/pull/4212) — **merged `513331e`**, R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS: instrument self-tests read their own caps, not the live ledger.
diff --git a/dev/programme/delivery/4216.md b/dev/programme/delivery/4216.md
index bcde6b683c..2aee47c231 100644
--- a/dev/programme/delivery/4216.md
+++ b/dev/programme/delivery/4216.md
@@ -1 +1 @@
-- [#4216](https://github.com/tvofi/heatpump_optimizer/pull/4216) — **open**, R11-D12-NO-INDOOR-LOWER-FLOOR: lower floor without an indoor sensor (R11-D12-NO-INDOOR-LOWER-FLOOR)
+- [#4216](https://github.com/tvofi/heatpump_optimizer/pull/4216) — **merged `3fe682e`**, R11-D12-NO-INDOOR-LOWER-FLOOR: lower floor without an indoor sensor.
diff --git a/dev/programme/delivery/4221.md b/dev/programme/delivery/4221.md
index a8bd0af535..7015c5bd00 100644
--- a/dev/programme/delivery/4221.md
+++ b/dev/programme/delivery/4221.md
@@ -1 +1 @@
-- [#4221](https://github.com/tvofi/heatpump_optimizer/pull/4221) — **open**, R11-SEAM-store-cells-loaders-P2: the remaining parts of the approved store-cells loaders design (R11-SEAM-store-cells-loaders-P2)
+- [#4221](https://github.com/tvofi/heatpump_optimizer/pull/4221) — **merged `faedc1c`**, R11-SEAM-store-cells-loaders-P2: the remaining parts of the approved store-cells loaders design.
diff --git a/dev/programme/delivery/4227.md b/dev/programme/delivery/4227.md
new file mode 100644
index 0000000000..05ae9cb700
--- /dev/null
+++ b/dev/programme/delivery/4227.md
@@ -0,0 +1 @@
+- [#4227](https://github.com/tvofi/heatpump_optimizer/pull/4227) — **merged `b355573`**, ci: absorb main's measured self-test reads.
diff --git a/dev/programme/delivery/4229.md b/dev/programme/delivery/4229.md
index 396762d8c8..96af38d4aa 100644
--- a/dev/programme/delivery/4229.md
+++ b/dev/programme/delivery/4229.md
@@ -1 +1 @@
-- [#4229](https://github.com/tvofi/heatpump_optimizer/pull/4229) — **open**, R11-RCA-CLOSURES-VERIFY-EIGHT: root cause of main's closures red on verify_eight.py (R11-RCA-CLOSURES-VERIFY-EIGHT)
+- [#4229](https://github.com/tvofi/heatpump_optimizer/pull/4229) — **merged `c2661b8`**, R11-RCA-CLOSURES-VERIFY-EIGHT: root cause of main's closures red on verify_eight.py.
diff --git a/dev/programme/delivery/4230.md b/dev/programme/delivery/4230.md
index 39c76bb6eb..08e6a86db7 100644
--- a/dev/programme/delivery/4230.md
+++ b/dev/programme/delivery/4230.md
@@ -1 +1 @@
-- [#4230](https://github.com/tvofi/heatpump_optimizer/pull/4230) — **open**, R11-HOTFIX-CLOSURES-VERIFY-EIGHT: verify_eight.py joins tests/entities.py's recorded closure (R11-HOTFIX-CLOSURES-VERIFY-EIGHT)
+- [#4230](https://github.com/tvofi/heatpump_optimizer/pull/4230) — **merged `41b8feb`**, R11-HOTFIX-CLOSURES-VERIFY-EIGHT: verify_eight.py joins tests/entities.py's recorded closure.
diff --git a/dev/programme/delivery/4232.md b/dev/programme/delivery/4232.md
index 2ee2d02c30..fe7160cf89 100644
--- a/dev/programme/delivery/4232.md
+++ b/dev/programme/delivery/4232.md
@@ -1 +1 @@
-- [#4232](https://github.com/tvofi/heatpump_optimizer/pull/4232) — **open**, R11-MUTPIN-silent-mode: mutation test debt for silent_mode.py (R11-MUTPIN-silent-mode)
+- [#4232](https://github.com/tvofi/heatpump_optimizer/pull/4232) — **merged `d1adf2a`**, R11-MUTPIN-silent-mode: mutation test debt for silent_mode.py.
diff --git a/dev/programme/delivery/4233.md b/dev/programme/delivery/4233.md
index 98e9d7b5e3..05fbccc91f 100644
--- a/dev/programme/delivery/4233.md
+++ b/dev/programme/delivery/4233.md
@@ -1 +1 @@
-- [#4233](https://github.com/tvofi/heatpump_optimizer/pull/4233) — **open**, R11-MUTPIN-config-flow: mutation test debt for config_flow.py (R11-MUTPIN-config-flow)
+- [#4233](https://github.com/tvofi/heatpump_optimizer/pull/4233) — **merged `187d6b2`**, R11-MUTPIN-config-flow: mutation test debt for config_flow.py.
diff --git a/dev/programme/delivery/4235.md b/dev/programme/delivery/4235.md
new file mode 100644
index 0000000000..01f203146a
--- /dev/null
+++ b/dev/programme/delivery/4235.md
@@ -0,0 +1 @@
+- [#4235](https://github.com/tvofi/heatpump_optimizer/pull/4235) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4236.md b/dev/programme/delivery/4236.md
new file mode 100644
index 0000000000..ac7beb2cae
--- /dev/null
+++ b/dev/programme/delivery/4236.md
@@ -0,0 +1 @@
+- [#4236](https://github.com/tvofi/heatpump_optimizer/pull/4236) — **merged `fdb191b`**, roster: land R11-D4-WHATIF-REFUSED-TEXT so its PR may close #3798.

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
