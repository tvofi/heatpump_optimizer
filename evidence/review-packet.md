# Review packet #4236
head: 614a9e1a5a4a109c758e7807de8ff5dfa47c09e8
base: 187d6b2cd1452ae5ebdc946817aab4b64d195fdd

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=149590459968 success
prelude id=149590460279 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4236's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         node tools/policy/brief_lint.mjs
             `tools/policy/brief_lint.mjs` is in the tree at this head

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
diff --git a/dev/programme/rosters/wave-r11-groups.json b/dev/programme/rosters/wave-r11-groups.json
index dd06e7d4e9..a4fb208dbb 100644
--- a/dev/programme/rosters/wave-r11-groups.json
+++ b/dev/programme/rosters/wave-r11-groups.json
@@ -9719,6 +9719,57 @@
     "next_step": "held for the round-end instrument triage; not dispatched mid-round",
     "note": "instrument carry for the round-end instrument triage; pr-contract.yml needs the owner's review"
    }
+  },
+  {
+   "group": "R11-D4-WHATIF-REFUSED-TEXT",
+   "lane": "CORE",
+   "kind": "defect",
+   "class": "production",
+   "severity": "high",
+   "size": "S",
+   "wave": 1,
+   "issues": [
+    3798
+   ],
+   "fixes": [
+    3798
+   ],
+   "after": [],
+   "hot_files": [],
+   "fixture": false,
+   "owner_gate": null,
+   "rca": [],
+   "effort": "medium",
+   "fixerModel": "opus",
+   "reviewerModel": "opus",
+   "model": {
+    "fixer": "opus",
+    "reviewer": "opus",
+    "rca": null,
+    "runner": "haiku",
+    "record": "sonnet"
+   },
+   "findings": [],
+   "architect_note": "",
+   "brief": "Closes issue #3798's last open site. The card's what-if panel, on a refused simulation result (the result branch, not the catch branch), still splices the coordinator's English refusal text into errors.could_not_simulate, so a non-English user reads English. The refusal text comes from the what-if refusal the coordinator raises when a simulation is refused. Give each refusal a translation key carried in the result, translate it in the card, and pin it with a test that fails at the merge base. Also classify, at your merge base, every services.py site issue #3798 lists and fix any still open in the same PR. The card's service-failure fallback to the raw error message when Home Assistant sends no key is out of scope. D12: a combination matrix over the refusal kinds and the card languages, with a null control (an accepted simulation renders unchanged). The PR body says Closes #3798.",
+   "enumeration": "grep -n \"_replay_step\\|room_temperature\" custom_components/heatpump_optimizer/coordinator.py",
+   "resume": {
+    "stage": "not-started",
+    "branch": "fix/r11-d4-whatif-refused-text",
+    "commit": null,
+    "last_step": null,
+    "pr": null,
+    "next_step": "fixer (opus, cloud) now; issue #3798 closes at merge",
+    "note": "cut 2026-12-10 by standing-dispatch on the orchestrator order: #3798 remainder (one open site on main) after R11-SEAM-SERVICE-ERROR-KEYS closed at base by #4196; overlap admitted (R11-D12-clamped-floor, R11-OUTSIDE-HYBRID-SOURCE-P4, R11-D12-TWOZONE-NO-LOWER-LEARNER): overlap admitted: coordinator.py what-if refusal sites only; the clamped-floor and hybrid-P4 groups own other coordinator.py stages"
+   },
+   "carry": [],
+   "source": "audit",
+   "files": [
+    "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
+    "custom_components/heatpump_optimizer/coordinator.py",
+    "custom_components/heatpump_optimizer/whatif.py",
+    "custom_components/heatpump_optimizer/services.py"
+   ]
   }
  ]
 }
\ No newline at end of file

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
