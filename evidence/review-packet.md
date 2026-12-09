# Review packet #4204
head: f84cb1d65d6a089906b3d56087160bc33290fb5c
base: 584a1f9aabf59a3c1dfdf6ef713a68c46e4186c9

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148540220871 success
arch-score id=148578669546 skipped
arch-score / arch-score id=148578751831 success
budget-raise-gate / budget-raise-gate id=148578669592 success
cancel-superseded id=148578769284 success
codeql id=148578780527 skipped
codeql / Analyze (actions) id=148539515258 success
codeql / Analyze (javascript-typescript) id=148539515179 success
codeql / Analyze (python) id=148539515409 success
gate id=148578668668 success
governance id=148578777455 skipped
governance / env-matrix id=148539515366 success
governance / instrument-self-tests id=148539515345 success
governance / policy-docs id=148539515185 success
governance / record id=148539518047 skipped
governance / wave-script id=148539515559 success
hassfest id=148578765720 skipped
hassfest / hassfest id=148539515221 success
kernel-points id=148578780678 skipped
pr-contract id=148578671176 skipped
pr-contract / pr-contract id=148569075965 success
prelude id=148578667642 success
sweep-self id=148582834049 skipped
tests id=148578761328 skipped
tests / arch-instrument id=148545641150 success
tests / briefs id=148539515495 success
tests / browser id=148545641076 success
tests / ci-ratchet id=148560711971 skipped
tests / claims-autofix id=148558662724 skipped
tests / closure-scope id=148539515549 success
tests / closures id=148545641067 success
tests / closures-autofix id=148560710877 skipped
tests / coverage id=148545643011 skipped
tests / coverage-ratchet id=148545645056 skipped
tests / fast (3.14, 1/2) id=148545641031 success
tests / fast (3.14, 2/2) id=148545641170 success
tests / graders-head-copy id=148545642185 success
tests / lane-proofs id=148558658956 success
tests / mutation id=148539515348 success
tests / mutation-autofix id=148545274630 skipped
tests / mutation-pins id=148545273395 skipped
tests / nightly-ha id=148545645504 skipped
tests / nightly-status id=148539515395 failure
tests / replay id=148545644723 skipped
tests / typing id=148545641179 success
validate id=148578760570 skipped
validate / validate-hacs id=148539515524 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4204's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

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
diff --git a/dev/programme/delivery/4136.md b/dev/programme/delivery/4136.md
index 754d526a21..64cc220363 100644
--- a/dev/programme/delivery/4136.md
+++ b/dev/programme/delivery/4136.md
@@ -1 +1 @@
-- [#4136](https://github.com/tvofi/heatpump_optimizer/pull/4136) — **open**, R11 D12 no-indoor learners (R11-D12-no-indoor-learners)
+- [#4136](https://github.com/tvofi/heatpump_optimizer/pull/4136) — **merged `02e8a1e`**, R11 D12 no-indoor learners.
diff --git a/dev/programme/delivery/4161.md b/dev/programme/delivery/4161.md
index b05643936c..fcc6d3f258 100644
--- a/dev/programme/delivery/4161.md
+++ b/dev/programme/delivery/4161.md
@@ -1 +1 @@
-- [#4161](https://github.com/tvofi/heatpump_optimizer/pull/4161) — **open**, R11-MUTPIN-narrative: pin the narrative mutation survivors (R11-MUTPIN-narrative)
+- [#4161](https://github.com/tvofi/heatpump_optimizer/pull/4161) — **merged `8b023e8`**, R11-MUTPIN-narrative: pin the narrative mutation survivors.
diff --git a/dev/programme/delivery/4162.md b/dev/programme/delivery/4162.md
index 6776719c9d..c6493a7cd6 100644
--- a/dev/programme/delivery/4162.md
+++ b/dev/programme/delivery/4162.md
@@ -1 +1 @@
-- [#4162](https://github.com/tvofi/heatpump_optimizer/pull/4162) — **open**, R11-MUTPIN-manual-plan: pin the manual_plan mutation survivors (R11-MUTPIN-manual-plan)
+- [#4162](https://github.com/tvofi/heatpump_optimizer/pull/4162) — **merged `1f49ccb`**, R11-MUTPIN-manual-plan: pin the manual_plan mutation survivors.
diff --git a/dev/programme/delivery/4169.md b/dev/programme/delivery/4169.md
index f3add046af..102773f8b2 100644
--- a/dev/programme/delivery/4169.md
+++ b/dev/programme/delivery/4169.md
@@ -1 +1 @@
-- [#4169](https://github.com/tvofi/heatpump_optimizer/pull/4169) — **open**, Floor the card's charge slots on the re-intake seeds (R11-REINTAKE-card-slot-floor)
+- [#4169](https://github.com/tvofi/heatpump_optimizer/pull/4169) — **merged `14c9247`**, Floor the card's charge slots on the re-intake seeds.
diff --git a/dev/programme/delivery/4170.md b/dev/programme/delivery/4170.md
index 7050d51615..0cb1aefae1 100644
--- a/dev/programme/delivery/4170.md
+++ b/dev/programme/delivery/4170.md
@@ -1 +1 @@
-- [#4170](https://github.com/tvofi/heatpump_optimizer/pull/4170) — **open**, Move the store's cell loaders into their own seam (R11-SEAM-store-cells-loaders)
+- [#4170](https://github.com/tvofi/heatpump_optimizer/pull/4170) — **merged `f2a3169`**, Move the store's cell loaders into their own seam.
diff --git a/dev/programme/delivery/4174.md b/dev/programme/delivery/4174.md
index e7ce49a451..d8bf4baf87 100644
--- a/dev/programme/delivery/4174.md
+++ b/dev/programme/delivery/4174.md
@@ -1 +1 @@
-- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **open**, Anchor DHW-path space solve seeds on thermostat demand (R11-REINTAKE-dhw-seeds)
+- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **merged `b1c63d0`**, Anchor DHW-path space solve seeds on thermostat demand.
diff --git a/dev/programme/delivery/4180.md b/dev/programme/delivery/4180.md
index f562e6965e..1c7d1bd10b 100644
--- a/dev/programme/delivery/4180.md
+++ b/dev/programme/delivery/4180.md
@@ -1 +1 @@
-- [#4180](https://github.com/tvofi/heatpump_optimizer/pull/4180) — **open**, R11-OUTSIDE-RUNS-RESIDUE: a cheaper runs commit stage, and the carries it leaves (R11-OUTSIDE-RUNS-RESIDUE)
+- [#4180](https://github.com/tvofi/heatpump_optimizer/pull/4180) — **merged `436c55a`**, R11-OUTSIDE-RUNS-RESIDUE: a cheaper runs commit stage, and the carries it leaves.
diff --git a/dev/programme/delivery/4187.md b/dev/programme/delivery/4187.md
index 38cc64da33..fe9328fa1a 100644
--- a/dev/programme/delivery/4187.md
+++ b/dev/programme/delivery/4187.md
@@ -1 +1 @@
-- [#4187](https://github.com/tvofi/heatpump_optimizer/pull/4187) — **open**, R11-PROMPT-CACHE: r11 prompt cache (R11-PROMPT-CACHE)
+- [#4187](https://github.com/tvofi/heatpump_optimizer/pull/4187) — **merged `da79d96`**, R11-PROMPT-CACHE: r11 prompt cache.
diff --git a/dev/programme/delivery/4188.md b/dev/programme/delivery/4188.md
index 5055f1d1cf..78ffdab1c2 100644
--- a/dev/programme/delivery/4188.md
+++ b/dev/programme/delivery/4188.md
@@ -1 +1 @@
-- [#4188](https://github.com/tvofi/heatpump_optimizer/pull/4188) — **open**, R11-HOTFIX-CI-RATCHET-D09: r11 hotfix ci ratchet d09 (R11-HOTFIX-CI-RATCHET-D09)
+- [#4188](https://github.com/tvofi/heatpump_optimizer/pull/4188) — **merged `8ce7dae`**, R11-HOTFIX-CI-RATCHET-D09: r11 hotfix ci ratchet d09.
diff --git a/dev/programme/delivery/4189.md b/dev/programme/delivery/4189.md
index 841b85768d..134cd8c294 100644
--- a/dev/programme/delivery/4189.md
+++ b/dev/programme/delivery/4189.md
@@ -1 +1 @@
-- [#4189](https://github.com/tvofi/heatpump_optimizer/pull/4189) — **open**, R11-MUTPIN-optimizer: r11 mutpin optimizer (R11-MUTPIN-optimizer)
+- [#4189](https://github.com/tvofi/heatpump_optimizer/pull/4189) — **merged `d6da72a`**, R11-MUTPIN-optimizer: r11 mutpin optimizer.
diff --git a/dev/programme/delivery/4190.md b/dev/programme/delivery/4190.md
index e626092ae5..90b0976094 100644
--- a/dev/programme/delivery/4190.md
+++ b/dev/programme/delivery/4190.md
@@ -1 +1 @@
-- [#4190](https://github.com/tvofi/heatpump_optimizer/pull/4190) — **open**, R11-TOOLCHAIN-FRESHNESS (part 2): r11 toolchain freshness p2 (R11-TOOLCHAIN-FRESHNESS)
+- [#4190](https://github.com/tvofi/heatpump_optimizer/pull/4190) — **merged `584a1f9`**, R11-TOOLCHAIN-FRESHNESS (part 2): r11 toolchain freshness p2.
diff --git a/dev/programme/delivery/4191.md b/dev/programme/delivery/4191.md
index 8ca3407a12..139ac8c8cb 100644
--- a/dev/programme/delivery/4191.md
+++ b/dev/programme/delivery/4191.md
@@ -1 +1 @@
-- [#4191](https://github.com/tvofi/heatpump_optimizer/pull/4191) — **open**, R11-CI-RATE-BUDGET-P2: r11 ci rate budget p2 (R11-CI-RATE-BUDGET-P2)
+- [#4191](https://github.com/tvofi/heatpump_optimizer/pull/4191) — **merged `e9204b7`**, R11-CI-RATE-BUDGET-P2: r11 ci rate budget p2.
diff --git a/dev/programme/delivery/4204.md b/dev/programme/delivery/4204.md
new file mode 100644
index 0000000000..ddc38ee2a7
--- /dev/null
+++ b/dev/programme/delivery/4204.md
@@ -0,0 +1 @@
+- [#4204](https://github.com/tvofi/heatpump_optimizer/pull/4204) — **open**, record: delivery rows (autofix)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
