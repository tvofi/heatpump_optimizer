Fix review: blocked 1cd150a9b167dc00f9f3209c9f2031834d5a283d required-red: gate is red at this head with no run left to turn it green; the diff itself is clean

bus-nonce: 2bd15f75873a47ec808283dbb539d9f6

First round, full review.

## Block

`python3 tools/audit/seat/merge_train.py classify 1cd150a9b167dc00f9f3209c9f2031834d5a283d --pr 4863` exits 1 on three separate reads, the last after every check below: `RED ... pending: none red: gate` (ev/classify_final.txt). A red head takes no merge verdict (fix-review.md, C8).

Cause, read from the three failed `gate` job logs (ev/gate_reasons.txt): each refused only because another run at this head was still being judged.
- 158323279034 waited on runs 51237153016 and 51246926883.
- 158374387356 waited on run 51237153016.
- 158402614069 waited on run 51280328168.

Runs 51237153016 (attempt 2) and 51280328168 then ended `cancelled`, their `gate` jobs 158414850358 and 158440551174 included, so no run remains whose gate decides (ev/runs_final.txt).

Release: a re-run of the gate at this head while no other run at it is live. No code change is asked for: no defect in the diff was found.

## Findings

- `enumerate.py --briefs` does not read the brief's new `product_reads.py generality --ledger` citation: misspelling both the term and the flag leaves `--briefs` and `policy_lint.mjs` at rc 0 (ev/mut_generality.txt, ev/mut_generality_lint.txt), and so does `--pears` for `--pairs` (ev/mut_flag.txt). Carry: dismissed: the seat runs the cited command before reporting and argparse refuses an unknown term or flag at once, so a lint would only repeat that refusal
- The brief's bar for the ledger, `RESULT` with exit 0, is met by a ledger that examines nothing: one well-formed `install-report` row prints `examined=0` with rc 0 (ev/led_ok_tail.txt). Carry: dismissed: the bar is the wording the finder prompts already carry under the owner's ruling, and the evaluation grades the printed examined count, not the exit code

## Evidence

Steps that do not apply: no production, test or harness line changes, so there is no actuator write, UI or golden to check, and the packet names no finder's harness. The body names no class rule; the card names one object, `D12.md`, so this is a one-seam class.

Card `E12-D12` read at `15632f0f71`: its proposal (the row format; a pair counts only on a run whose generator is shown to have drawn it) is in step 1 of the brief, and matches the `LEDGER` text in `cut_prompts.py`. The described `--pairs-out` and `--ledger` behaviour matches `read_generality` and `joined`. I compared the tightened wording with the old text line by line and found no obligation dropped.

Mutation and controls:
- RESULT mutant `d12-cells --pairs` to `d12-bogus --pairs`: REFUSE, rc 2 (ev/mut_bogus.txt)
- RESULT `mutant_run.py --list` over the three-dot diff: 0 mutants, rc 0
- RESULT ledger with a pair row, a surface row, a row without `::`, comments only, or round 11's own ledger: rc 2 each, with the refusals the body quotes (ev/led_*.txt)
- RESULT null control, `--briefs`: merge base prints `ok D12 d12-cells`, head prints `ok D12 d12-cells --pairs`

Figures re-derived at this head:
- D12.md 72 lines, 3885 bytes, 971 tokens; at the merge base 74 lines, 997 tokens. The saving comes from shortened prose with the budgets file untouched, so it is earned.
- Universe: 236 levels, 27477 pairs, 6 surfaces. `NO-READ AXES: 0`.
- `product_reads.py --self-test`: 86 arms. `policy_lint`: 0 errors, 58 files. `rules_sync --check`, structure, layout and claims-only: rc 0. Architecture score: dS +0.0000 NULL. Closure select: SCOPED, 1 script, `tests/entities.py`.
- Corpus tokens read 72241 here and 72267 at the merge base, against the body's 72242 and 72268. The body measured at `29fbd4b007` and `a8912b4682`; the 26-token drop is the same.
- Not re-run: the body's `prepr.sh` timings, `closure.py selftest` and `ref_privacy.py`. `tests/entities.py` was not run here either; CI's three `tests / fast` shards at this head concluded success.

Merge: `git merge-tree --write-tree` against main `c696b9e58040d25d704f583691d8702669dd70e4` exits 0. On that merged tree `--briefs`, `policy_lint` and the reader's self-test (87 arms there) all pass (ev/merged_*.txt). VERSION, the manifest, RELEASE_NOTES.md, tests and custom_components are untouched.

CI: every required context but `gate` reads satisfied to `classify`. The packet's `red-unanswered` signal is `arch-score` job 158422880228, cancelled with run 51280328168; the same check succeeded three times at this head. The body's Red checks section answers two of the three gate failures and omits 158402614069, which has the same cause.

Packet: `review_packet.py render` exits 1 on head-ready, red-unanswered and required-red (ev/packet.txt). Its nested `classify` hit a GraphQL refusal from this seat's proxy; the direct `classify` above was readable. Its carry audit reads 1 item, 1 routed, 0 bad.

The diff is code-owned policy, so the owner's approving review is still owed after the gate is green.
