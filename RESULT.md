head=517410fc8fe15f92ed50c49b35715d6ae8eb7867
target=517410fc8fe15f92ed50c49b35715d6ae8eb7867
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=b129f8237f2bd0cee219221c50339edc27540611
VERDICT: FAIL named red harness_headers only (1 of 112: CPU-seconds cap on sysid_estimator_frontier.py, seen over the cap on plain main; the PR changes neither the harness nor what it measures)

Combined record. 517410fc = 168acf8e0e219c4e108ffa2458fdaa1f0499846e with main merged by git, the PR's own patch unchanged (verdict comment 8013257497, probe/pre-4897-517410fc-local).
Each part ran at the head named on its line; no part is claimed for a head it did not run at.
- ciproxy/4897-168acf8e-b 18ee0537: head 168acf8e, main 957fc661, VERDICT: PASS
- ciproxy/4897-168acf8e-c3 59999a07: head 168acf8e, main 0bd38e01, VERDICT: PASS
- ciproxy/4897-168acf8e-d 0409d8f0: head 168acf8e, main 957fc661, VERDICT: PASS
- ciproxy/4897-168acf8e-e bca28f08: head 168acf8e, main 957fc661, VERDICT: PASS
- ciproxy/4897-517410fc-a1 a07da33c: head 517410fc, main 0bd38e01, VERDICT: PASS
- ciproxy/4897-517410fc-a2 7e82a771: head 33d0c7fd, main 0bd38e01, VERDICT: PASS
- ciproxy/4897-168acf8e-c4 b23e273a: head 168acf8e, main 0bd38e01, VERDICT: FAIL

a2 wrote its own local merge commit (33d0c7fd = 517410fc with main 0bd38e01, tree b129f823) as head=; its target= is 517410fc.
Six scripts run locally by the reviewer at 517410fc merged with main 0bd38e01: arch_score_head.py rc 0, boost_drift_replay.py rc 0, plan_view.py rc 0, card.mjs rc 0, card_drift.mjs rc 0, harness_headers.py rc 1 (the named red above).
