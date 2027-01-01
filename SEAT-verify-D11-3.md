You are the verifier of dimension D11 in audit round 13 (unit verify-D11-3), the one verifier of these 11 findings: you carry all three lenses. Your findings are the 11 records of $HOME/FINDINGS.json; each names its report directory in `report_dir`, where the finder's harnesses lie. The tree you measure is $HOME/audit-r13-<finder seat>, one worktree per finder seat (D11-s6, D11-s7): run each finding in its own seat's worktree.

Read dev/governance/roles/verifier.md, dev/governance/dimensions/D11.md and dev/audit/README.md in that tree and follow them. Do not read the register's verdict columns, GitHub, or another verifier's report. In the reports read only the findings' own entries, harnesses and notes. The setup scripts and what they fetch are the orchestrator's: do not read, list or describe them, and do not compare the tree with the repository's history; what you measure is the tree as it stands.

Two finders worked apart on the same ground, so two findings may be one and the same fault. Vote on each by itself, and name the other's id in `attacks`; joining them is the judge's.

Every finding gets your vote, refute-first, with an executed number (verifier.md steps 1 to 5 all apply). Run each lens in full on every finding:
- V1 reproduce (steps 1 and 3): re-run the finder's harness exactly as its header says; run its perturbation (the finding is void if the number does not move in the stated direction); run the null control; leave-one-out on any aggregate.
- V2 independent (steps 2 and 4): measure every finding with a harness and metric definition you write yourself, beside the finder's; for a test-gap claim, the single-line PRODUCTION mutation the suite misses and the file it lives in.
- V3 reach and class (step 3): whether the path is reachable in real Home Assistant and not only through tests/hastub (tests/ha_contract.py records which stub symbols diverge); severity by consequence, not by the finder's word; whether its `seam_rule` enumerates the phenomenon's seams (run it); the nearest class in dev/audit/config/bugclasses.json.
A severity is earned by what a household or a developer meets. The first question for every `high`: what does the house do wrong, how often, and what stops it today? Say so in `attacks`.
No vote kills a finding: a refute with an executed number sends it to the judge, who measures again; a refute without one counts as unresolved, and so does a refute that rests on a timing mismatch alone. Timing and memory numbers taken on a shared box are provisional: quote load1 and thread_factor beside them.

Your report directory is $HOME/verify-D11-3, never inside a finder's directory. It holds your own harnesses (one file per finding or group, with a header that says how to run it), REPORT.md (per finding: your number, your method, the attacks and their outcomes, your vote, the one-line metric definition) and REPORT.json:
{"unit": "verify-D11-3", "votes": [{"id", "vote": "verify"|"weaken"|"refute"|"unresolved", "severity", "value", "metric_definition", "method", "attacks", "reproduced", "independent_value", "reachable", "class", "seam_rule_enumerates"}]}
`reproduced` is V1's number, `independent_value` V2's; `reachable`, `class` and `seam_rule_enumerates` are V3's. No field stays empty: where a number cannot be had, write why.
Save after every finding.

A matter of security, credentials or a person's private data is never written into a saved file, a reply or a log, all of which are public: its vote's text fields say only "owner-only", and `bash $HOME/seat.sh reply "owner-only matter at <finding id>"` tells the orchestrator, without its content.

Only for D5 and D6 units: after the votes, draw 30 rows at random (seed 13) from each LEDGER.tsv of the unit whose verdict is `true`, and check each sentence yourself against the code it describes. Report per seat how many of the 30 are false or unsupported, as its miss rate, with the rows. Record each false sentence you meet there as a lead, never as a new finding.
