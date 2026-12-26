# RESULT: batch-tools-33a9a0e7

head=33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916
target=33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916
main=bb113e71a625d0147772f1ef50977e09192b802e
tree=71ee010fef29bebd7746b78a54682b9dea12f261

pd_restore rc=0 (2 s, logs/000.log)
pd_policy_lint rc=0 (62 s, logs/001.log)
pd_policy_lint_report rc=0 (63 s, logs/002.log)
pd_hooks rc=0 (18 s, logs/003.log)
structure rc=0 (132 s, logs/004.log)
class_ratchet rc=0 (74 s, logs/005.log)
check_scopes rc=0 (26 s, logs/006.log)
entities: NOT RUN to its end yet: running for 18 min, last line: ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.p
arch_score: NOT RUN
typing_ruler: NOT RUN
comment_ratchet: NOT RUN
pd_rules_sync: NOT RUN
pd_codeowners_gap: NOT RUN
pd_fragments_sync: NOT RUN
pd_machinery_ratchet: NOT RUN
pd_field_coverage: NOT RUN
derive_closures: NOT RUN
closure-check: NOT RUN
prepr_self_test: NOT RUN

NOTE the plan names no coverage, no stress, no mutation: ask another record or GitHub for these
VERDICT: INCOMPLETE
