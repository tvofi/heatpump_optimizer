# Review packet #4787
head: 0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e
base: 488b1e37c3fed5c07f7e40ee70c843d9d2dd4406

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=156474671941 success
arch-score / arch-score id=156491077348 success
budget-raise-gate / budget-raise-gate id=156491144112 success
cancel-superseded id=156491123066 success
codeql id=156491078106 skipped
codeql / Analyze (actions) id=156474552449 success
codeql / Analyze (javascript-typescript) id=156474552386 success
codeql / Analyze (python) id=156474552452 success
gate id=156491076877 in_progress
governance id=156491078144 skipped
governance / env-matrix id=156474552499 success
governance / instrument-self-tests id=156474552633 success
governance / policy-docs id=156474552525 success
governance / record id=156474553920 skipped
governance / wave-script id=156474552603 success
hassfest id=156491115032 skipped
hassfest / hassfest id=156474552439 success
kernel-points id=156491078218 skipped
pr-contract id=156491078058 skipped
pr-contract / pr-contract id=156489617643 success
prelude id=156491140102 success
sweep-self id=156490898096 skipped
tests id=156491078155 skipped
tests / arch-instrument id=156475055738 success
tests / briefs id=156474552477 success
tests / browser id=156475055872 success
tests / ci-ratchet id=156489152463 skipped
tests / claims-autofix id=156483495514 skipped
tests / closure-scope id=156474552625 success
tests / closures id=156475055849 success
tests / closures-autofix id=156484107976 skipped
tests / coverage id=156475055792 success
tests / coverage-ratchet id=156489149619 success
tests / fast (3.14, 1/4) id=156475055870 success
tests / fast (3.14, 2/4) id=156475055869 success
tests / fast (3.14, 3/4) id=156475055898 success
tests / fast (3.14, 4/4) id=156475056084 success
tests / graders-head-copy id=156489149639 success
tests / lane-proofs id=156489149611 success
tests / mutation id=156474552547 success
tests / mutation-autofix id=156475103034 skipped
tests / mutation-pins id=156475101416 skipped
tests / nightly-ha (floor) id=156475055936 success
tests / nightly-ha (stable) id=156475055804 success
tests / nightly-status id=156474552613 failure
tests / replay id=156475057368 skipped
tests / typing id=156475055790 success
validate id=156491078239 skipped
validate / validate-hacs id=156474552368 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4787's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item fef1e6ae: dismissed:the seat's standing rule governs, and the proof is in the body either way
NOTE body item 3f31ee9b: dismissed:the CI arm is the canonical reproduction
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/typing_ruler.py --stable-ha 2026.12.3
             `tests/typing_ruler.py` is in the tree at this head
  ok         python3 tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 488b1e37c3
             `tests/closure.py` is in the tree at this head
  ok         tests/class_ratchet.py
             `tests/class_ratchet.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         tests/debug_collect.py
             `tests/debug_collect.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 93a8170c3d
             `tests/closure.py` is in the tree at this head

FIGURES: 13 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4787.md b/dev/programme/delivery/4787.md
new file mode 100644
index 0000000000..18458ff5d3
--- /dev/null
+++ b/dev/programme/delivery/4787.md
@@ -0,0 +1 @@
+- [#4787](https://github.com/tvofi/heatpump_optimizer/pull/4787) — **open**, nightly-ha: the options menu saves on floor and stable (R11-HOTFIX-NIGHTLY)
diff --git a/tests/nightly_ha.py b/tests/nightly_ha.py
index 49023fea99..85d3e9e0fc 100644
--- a/tests/nightly_ha.py
+++ b/tests/nightly_ha.py
@@ -2334,9 +2334,13 @@ async def _async_check_hb(checks: Checks, hass, entry) -> None:
         await _async_hb_settle(hass, eid)
 
     async def menu_saves():
-        flow = _flow_id(await flows.async_init(eid))
-        for value in values[1:]:
-            await flows.async_configure(flow, {"next_step_id": HB_PAGE})
+        # The first open walks HB_PAGE's menu chain from init; every later one
+        # picks HB_PAGE from the menu the save returned to, which real Home
+        # Assistant refuses unless that menu lists it.
+        flow = _flow_id(await _async_open_options_step(hass, entry, HB_PAGE))
+        for i, value in enumerate(values[1:]):
+            if i:
+                await flows.async_configure(flow, {"next_step_id": HB_PAGE})
             await flows.async_configure(flow, heartbeat_payload(
                 HB_PAGE, current(), HB_KEY, value, const.AFTER_SAVE_MENU))
         flows.async_abort(flow)
diff --git a/tests/requirements-typing.txt b/tests/requirements-typing.txt
index 1fce44c621..c81a1fdf7d 100644
--- a/tests/requirements-typing.txt
+++ b/tests/requirements-typing.txt
@@ -22,10 +22,15 @@
 # package that requires it, which is the set `pip check` lists on the
 # installed lock, each at its pin line's version: homeassistant
 # (homeassistant-stubs 2026.9.3 pins 2026.9.3); uv, astral, pyyaml, bcrypt,
-# cronsim, cryptography, httpx2, pyopenssl and truststore (homeassistant
-# 2026.12.2 pins each lower, the last six moved past it by Dependabot's pip
-# group); acme (hass-nabucasa pins 5.7.0 or lower) and python-dateutil
-# (botocore caps it below 3.0.0). Write an
+# cronsim, cryptography, httpx2, pyopenssl, truststore, python-slugify,
+# sqlalchemy and zeroconf (homeassistant 2026.12.3 pins each lower, the last
+# nine moved past it by Dependabot's pip group); acme (hass-nabucasa pins
+# 5.7.0 or lower); python-dateutil (botocore caps it below 3.0.0); numpy
+# (numpy-typing-compat 20261209.2.6 needs 2.6 or later); and
+# numpy-typing-compat (optype 0.19.0 caps it below 20260603), which
+# `pip check` does not list but the compile needs. Each of the seventeen was
+# measured needed on the homeassistant 2026.12.3 bump: the compile fails with
+# any one left out. Write an
 # override into <overrides> only, never into a comment here as `name==`:
 # Dependabot rewrites the version at every `name==` in this file, comments
 # included, and leaves the hash lines of a pin it matched twice at the old
@@ -1405,9 +1410,9 @@ hass-nabucasa==2.9.1 \
 home-assistant-bluetooth==2.0.0 \
     --hash=sha256:3febd16b194812b156024d9bc8ce8ec7622cdd8d159047cac504cc77ca034ea1 \
     --hash=sha256:8d7c2ac48c303adacad73cb6cdfe7710f2fccd2a367d4c3106acf301b0d22b91
-homeassistant==2026.12.2 \
-    --hash=sha256:9e313211eda7f6c51b82550d132a22556deb410db7cb9e5727a7362a28dfe517 \
-    --hash=sha256:ba1da4daddd82935861078a7dfd118e8e9565b0e0a38bc670c9aa559870ef6e6
+homeassistant==2026.12.3 \
+    --hash=sha256:4a2be11880af83af6b5aa4d05f11a5925c552f5f565e5c212b5cd8a1c502155d \
+    --hash=sha256:6c9b658bf847d2cc667052f1cb2009389d2e1892a47cacf60ff1653b06aec28a
 homeassistant-stubs==2026.9.3 \
     --hash=sha256:829563ada8b7f680a669b2cd9427c37af9d9d9acb9fada12741bb9edf9992576 \
     --hash=sha256:85e2446adbf15c102eb41bd5bbec9e1ca34f2febbd80be5f4fb3bcf82555fbdf

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
