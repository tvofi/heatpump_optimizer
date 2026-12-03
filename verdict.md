Fix review: blocked 2a3466cdd251105f17ac21d7ca8a667345b0f4bb head-moved: measured 2a3466cdd251105f17ac21d7ca8a667345b0f4bb, head is 73ce3c7d220f89676809ddf7b108ca605c3d7204

bus-nonce: c641192f74d3081344c6e00e5e81ac68

## Block

- The measured head is RED on code. `merge_train.py classify 2a3466cd... --pr 4052` printed `RED 2a3466cdd251105f17ac21d7ca8a667345b0f4bb pending: none red: gate` (ev/poll.log). Under `gate`, `tests / typing` (job 144334928918) failed with `FAIL errors did not grow [recorded 0, measured 15 (+15)]` and `FAIL by_code[arg-type] did not grow [recorded 0, measured 15 (+15)]` (ev/typing_and_delta.txt). The cause is the PR's own production change: `identity_update` returns `dict[str, str]`, and its three callers spread that into the typed keywords of `async_update_entry`.
- The head has moved since. The PR now sits at 73ce3c7d220f89676809ddf7b108ca605c3d7204, which adds be04087eab (`ci: pin killed mutants`), a2fd9beb46 (`typing: type identity_update's spread keyword per key`, 30 lines of config_flow.py) and a main merge. `review_carry.py 2a3466cd 73ce3c7d` prints `FRESH-REVIEW`: the new commit changes `custom_components/` and was not reviewed here. Re-dispatch a reviewer at the new head.

## Red checks

- `tests / typing` (in the owed-reds set). The PR body's `## Red checks` does not answer it. Note: root-cause-detectable: `tests / typing`. The typing ruler (mypy against the homeassistant stubs) would have shown the +15 arg-type errors before the push. The body ran only config_flow_steps.py and entities.py locally.
- `tests / mutation` (owed). The body answers it as "`mutation` at 185454bb9f5a: red by construction on the 2 site(s)", but review_packet refused with `red-unanswered: concluded red check tests / mutation is not named in ## Red checks`. Note: paperwork: name the check as `tests / mutation`. mutation-autofix has since pinned both sites (be04087eab).
- `tests / nightly-status` is outside the owed set, so it is neither answered nor a block.

## Evidence

- RESULT mergeability: `git merge-tree --write-tree origin/main 2a3466cd` exits rc=0, a clean merge.
- RESULT mutation proof at the measured head, each in a scratch copy (ev/mut_summary.txt, ev/m5_summary.txt):
  - M1 (the held-id guard disabled): entities.py 1 of 2858 FAILED, "an identity edit whose id another entry holds leaves the id alone; a free id is still written (#1799 B1)".
  - M2 (an unchanged identity returns `{"unique_id": ...}`): config_flow_steps.py 1 of 763 FAILED.
  - M3 (`_save` guard forced on): 1 of 763 FAILED.
  - M4 (RETURN_DEL of the final return): TypeError, `argument after ** must be a mapping, not NoneType`.
  - M5 (my own mutant: the services.py caller drops the spread): config_flow_steps passes it, but entities.py FAILS "assign_entity on an identity slot re-derives the entry's unique id (D10-s1-01)" `[unique_id None -> None]`.
  - Every mutant is killed. The `a3:`/`a4:`/`hb:` FAIL lines in the logs are fixture output, present in passing runs too.
- RESULT owner ruling 2026-12-03, floor lane derived from hacs.json (ev/drift_summary.txt, ev/D*.log):
  - The unmutated head passes: entities.py ALL 2858 PASSED.
  - D1, nightly.yml matrix planted back to `["2025.2.0", "stable"]`: FAIL "both nightly-ha matrices run exactly the floor and the latest stable, and the floor arm's tag is the one hacs.json declares, read by the action".
  - D2, tests.yml matrix planted to the literal `["2025.6.0", "stable"]` (equal to the floor): FAIL on the same check.
  - D3, the action pulling `${{ inputs.image }}` instead of the resolved tag: FAIL on the same check.
  - Both lanes (tests.yml:1491, nightly.yml:580) read `["floor", "stable"]`. The composite action resolves `floor` from `hacs.json["homeassistant"]` (2025.6.0), and `inputs.image` appears only in the resolve step and the `== 'floor'` condition.
  - D4–D6 (a literal in the resolve step, an extra arm, the deprecation matcher off) had not finished when the head moved. Their logs are in ev/ if present.
- RESULT check-name rename: a scout swept the tree. Nothing depends on the arm name: nightly_status.py reduces `nightly-ha (<arm>)` to `nightly-ha`, and the only required context in the main-protect-checks ruleset is `gate`.
- RESULT structure: `structure.py` at the head reads class_excess_loc=17045 and module_excess_loc=21795, both down; STRUCTURE RATCHET PASSED. I did not re-measure the base figures 17046/21798.
- RESULT VERSION, manifest version, notes heading and the claim files are untouched in the three-dot diff.
- RESULT config_flow_steps.py at the head: ALL 763 PASSED.
- Round: 1. Finder's harness: none named in the packet.
