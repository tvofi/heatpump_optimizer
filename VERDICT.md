Fix review: merge fa053d712aaa50638deca0eb2cd11b84ce549d5c

bus-nonce: af96662c3e72611160a4d67bc8f3b937

Round: first review of this head (full review).

## Evidence

- Head reviewed: fa053d712aaa50638deca0eb2cd11b84ce549d5c (ev/HEAD.txt); merge base 173db73555bcffc771bffa235a073468fe63deec; roles diff merge-base...origin/main is empty (contract current).
- Merges with origin/main: `git merge-tree --write-tree origin/main fa053d712aaa50638deca0eb2cd11b84ce549d5c` rc 0, tree fa2ce9e05ba5a0c87708f6a67c40e15121aff2cf (ev/checks.txt).
- Diff touches only tools/audit/seat/closeout.py, tools/audit/seat/prune_refs.py and dev/programme/delivery/4326.md: no custom_components/, www/, VERSION, manifest, RELEASE_NOTES or claim file, so D12 matrix and env_drift owe nothing.
- Self-tests at head: `closeout self-test: 53 checks, 0 failed`; `SELF-TEST PASS (108 checks)` (both match the body).
- Mutation proof re-run by hand at the head (ev/mutants.txt), 11 mutants: killed are MERGED arm deleted, state=all->state=open, page ceiling fixed at 100, raise->return [], issues pull_request filter deleted, open_issues None->[], open_prs None->[], Ctx.gh_run not prune_refs._gh_run. Every killing arm fails for the stated reason (named arm in ev/mutants.txt). Survivors are listed under Findings.
- vacuous_probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- Closure: `MODE: SCOPED -- 0 script(s) run, 42 scoped out.` (instrument-only diff).
- Figure re-derived with the body's own enumerator at review time: `3228 Counter({'MERGED': 3048, 'CLOSED': 172, 'OPEN': 8})` vs the body's 3225 at 07:33Z; the delta is PRs opened since, consistent. The live REST read works from this cloud seat, which is the PR's claim.
- Dry-plan counts (4229 deletes etc.) not re-run: it needs the round roster branch and scratch roots; not verified by this seat.
- CI: `merge_train.py classify fa053d712aaa50638deca0eb2cd11b84ce549d5c --pr 4326` -> `RED fa053d712aaa50638deca0eb2cd11b84ce549d5c pending: none red: gate` rc 1 (ev/classify.txt). gate is the fan-in of `governance / policy-docs` (machinery target nonproduction_merges), which the brief states blocks the merge order, not this verdict, and which the body's ## Red checks answers. Cloud CI ref ciproxy/4326-fa053d71 RESULT.md: `VERDICT: PASS` at this head (ev/ciproxy-RESULT.md).
- `pr-contract / pr-contract`: failed at 08:22Z and 09:09Z (body did not name code-scanning alerts 78/80); the body was edited 09:55Z and the latest run 154212032947 (09:58Z) concluded success. Answered.
- `tests / nightly-status` red is outside the owed-reds set: neither answered nor a block.

## Findings

- Surviving mutant: prune_refs.live_prs `max_pages=-(-limit // PER_PAGE)` -> `limit // PER_PAGE` (ceil->floor) survives; the self-test only uses limits that are multiples of 100. It differs only for a non-multiple --prs-limit, where floor refuses earlier (fails closed, never truncates); the default 10000 is unaffected. Carry: dismissed: fails closed, only reachable with a hand-set non-multiple-of-100 limit
- Surviving mutant: `r["state"] == "open"` -> `r["state"] != "closed"` survives; equivalent, the REST pulls state domain is {open, closed}. Carry: dismissed: equivalent mutant
- Surviving mutant: prune_refs._gh_run returning stdout instead of stderr on failure survives; affects only the RuntimeError message text, not control flow. Carry: dismissed: diagnostic text only, no behaviour change
