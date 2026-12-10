Records the round-11 fold-in triage (P796 to P800) at dev/programme/triage/r11-fold-in.md, the file the two fold-in group briefs and the P798 carries cite. No production change; one added file, already classified by the `dev/programme/` prefix on `tests/closure.py`'s `INERT` list, so `tests/closure.py` is not edited.

## Head

`262a3d3e7b820dcf59fbd301b08d8be9b510f390` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4213.md`. The authored code head is `7c25580a45575cc7086a72c2bc9d9b7011b948a1`.

7c25580a45575cc7086a72c2bc9d9b7011b948a1, on origin/main 44bcd608243a2333aecde2f6be61460c67f2bc58.

## Mutation proof

n/a: a prose record under `dev/programme/`, no executable line; `tests/closure.py select` reads `MODE: SCOPED -- 0 script(s) run, 40 scoped out.`

## Null control

The file is the brief's text verbatim: `git show 08a4e0eaceaff527032cbcc945c91e55196ab1d1:PROMPT.md | awk '/^<<<END r11-fold-in.md>>>$/{f=0} f{print} /^<<<BEGIN r11-fold-in.md>>>$/{f=1}' | diff - dev/programme/triage/r11-fold-in.md && echo IDENTICAL` prints `IDENTICAL`; the same diff against origin/main's tree, where the file is absent, refuses. `git diff --stat $(git merge-base origin/main HEAD)...HEAD` lists that one file and nothing else.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

