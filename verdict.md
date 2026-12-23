Fix review: merge 519e4a06fd007c92a10cb3c2b0c7d8459a03be6b

Round 1 of this review at the final head. Read at `519e4a06fd007c92a10cb3c2b0c7d8459a03be6b`, whose tree is identical to `711a6b59b8ce89b7348d5ad0addf336e883a4b08` (42aaa359). Merge base 6df3e8c1, main e24da1b7; `git merge-tree` is clean.

pending-ci: gate. It is red at this head (job 158631719376: `fast (3.14, 1/4): cancelled`). Beside the cancelled jobs, one shard really failed: see item 1. The verdict is on the diff; it does not say the gate would pass.

## Checked

- RESULT diff: `tests/entities.py:14955` is `_BpEnv(autoescape=True)` with its comment, one line replaced by one. The only other file is the record row `dev/programme/delivery/4875.md`. VERSION, notes, production and claim files are untouched. (ev/pr.diff)
- RESULT texts: with jinja2 3.1.6 the block makes 9 renders, and all 9 are byte-identical to the merge base's and to main's. Both checks inside the block pass at head, base and main. (ev/head-and-compare.txt)
- RESULT planted control: `a < b` renders `a &lt; b` at head and `a < b` at main and base. Planted into the event data of the real templates, it changes 9 of 9 texts. The comparison can therefore see escaping.
- RESULT comment: no string value given to the templates holds `&`, `<`, `>` or a quote. The apostrophe in the texts is the template's own. That Home Assistant does not escape is not measured here: there is no Home Assistant in this environment.
- RESULT CodeQL: NOT green at this head, and this head was not analysed. The log of job 158602428964 says `codeql scope for python: skip` and `stand-in is analysis 2472253949 at the base commit`; the CodeQL steps are skipped. The red's annotation covers columns 15-23 of line 14955, which is main's `_BpEnv()`; the call at this head covers columns 15-38. So the red is main's alert, copied. Whether alert 85 closes is unproven until main is analysed after the merge. (ev/codeql.txt)
- RESULT mutation, class rule, D12, visual: no production line moves, so there is no production mutant. Reverting the line is the base arm above; the block's own checks pass either way, so CodeQL is the only thing that guards this line. The block has one jinja2 environment, a one-seam class.

## Findings

1. Note: root-cause-unanswered: `tests / fast (3.14, 2/4)` failed at this head (job 158627987380) and the body does not name it. Only `class_ratchet.py` failed: N-swallowed-failure reads 56 above its recorded 54. It is inherited: main's own run at e24da1b7 fails on the same line (job 158601551859), and my runs at head and at main both read 56. This diff touches none of the files it counts. It keeps the gate red until main is repaired.
   Carry: none from this pull request; the repair belongs to main.
2. Note: figure: the body says "the block's 5 checks pass with jinja2". The jinja2 block holds 2 checks. Five check names in the file start with "The notifications blueprint", and 3 of those run without jinja2.
   Carry: none, a body figure.

## Instruments and limits

- ev/render_probe.py, ev/slice_probe.py and ev/compare.py are the reviewer's own, not a finder's. slice_probe runs the unedited block with only the 23 of 7058 top-level statements it reads.
- Whole-file runs of `tests/entities.py` with jinja2 were stopped before their end, so no whole-file result is claimed. Both block checks had passed in them at head, base and main.
- `env_drift.py` was not run: no production, golden or claim file moves.
- `carry_audit.py check` was not run: the script is not in the tree at this head.
- The gate and the mutation table were not re-run; CI's runs are cited.
