# R11-FRICTION-FIXER-MD: the friction key `tools/audit/briefs/fixer.md` (#3706)

This is the round-11 round-end friction analysis (card L8), written by the root-cause seat and
measured at `origin/main` `82fd691f54` on 2026-12-19. Method, windows, cycles and the
kill-criterion read are in `R11-FRICTION-RED-AT-REVIEW.md` section 0. The evidence is in
`dev/audit/rca/r11-friction-families/`. The instruments are frozen and policy changes only with
the owner's approval, so both countermeasures below are proposals.

The family is the friction rule id `tools/audit/briefs/fixer.md` (#3706), together with the
sibling ids that name the fixer contract and are not folded into it: `fixer`, `fixer-step-N`,
`fixer-identity`, `fixer-pin-killed` and others. As `R10-RCA-FIXER-MD-KEY.md` section 1.1
established, `frictionKey` canonicalises `dev/governance/roles/fixer.md` to the old path, so the
key covers every step of the most-cited contract.

## 1. The count

The key reads `37 / 65` in window A and `9 / 22` in window B, which is 46 PRs and 87 entries
over the round (`stats-A.txt`, `stats-B.txt`). Measured more widely, every `## Friction` entry
whose id contains `fixer` comes to 71 PRs and 121 entries (`fixer-friction-A.txt`,
`fixer-friction-B.txt`, from `friction_dump.mjs`).

`themes.py` assigns each entry its first matching theme:

| theme | PRs | entries |
|---|---|---|
| a local `mutation_table.py --pin-killed` run, stopped or skipped | 15 | 19 |
| brief or dispatch text unclear or contradictory (topics, resume, step refs) | 15 | 17 |
| seat identity: the brief's standing terms name `tvofi`, the fire pins `hpo-fixer` | 13 | 13 |
| scoped prepr under `PREPR_SKIP_CLOSURES` (an owner ruling) | 12 | 12 |
| `mutant_run.py --probe` / LINE_REVERT reads (copy-tree `VACUOUS` rule B, `HAND-OWED`) | 12 | 12 |
| environment (python, GraphQL refused in a cloud seat) | 5 | 6 |
| the harness's inline-read guard | 4 | 4 |
| host time caps | 3 | 3 |
| no theme (single causes) | | 35 |

## 2. Cause

The key keeps recurring because it is a bucket, which is what `R10-RCA-FIXER-MD-KEY.md` found.
Two of its themes, however, are single mechanisms that recur.

**Pin-killed: two policy texts disagree.**

- `fixer.md` step 2 (`47a6a69320`, 2026-11-11) says: "The diff's survivors are yours before
  the handoff; `--pin-killed` is `ci-autofix.md`'s."
- `ci-autofix.md` line 79 (`8690937111`, 2026-12-05, commit subject "the handoff owes its
  pins") says: "The handoff runs `--pin-killed` on its own head and the body says `pinned`,
  never `unmeasured`".
- The briefs follow the later text. The seats then start the run and stop it:
  `--pin-killed` baselines every driver in the closure first (`tests/features.py` 1210-1655 s
  and `tests/entities.py` 1225-1319 s, quoted in #4339, #4353 and #4301), and 32 to 35
  drivers precede the first mutant.
- 13 of the 15 PRs merged after 2026-12-05 (`perpr-A.tsv`/`perpr-B.tsv` merge dates).
  The run lengths the bodies state range from 4 min (a 230 s bound) to 2 h (a session limit).
  Most fall between 37 and 72 min, so about 1 h is used below as an estimate, not a measured
  median.
- Most of these bodies leave the pins to `mutation-autofix`
  (`.github/workflows/tests.yml:1395`), the lane `fixer.md` step 2 names. #4301 instead pinned
  by hand over six rounds on the 15 fast drivers, about 11 h of wall clock. `tests / mutation` already refuses a merge with an added
  site that is neither pinned nor triaged (`ci-autofix.md`, same line).

**Identity: two out-of-tree texts disagree.** The orchestrator's brief templates name
`git user.name tvofi` in their standing terms. Each seat's fire pins `hpo-fixer`, with the same
noreply e-mail. In all 13 entries the seat kept `hpo-fixer` and wrote a `contradiction` line.
`git grep "user.name tvofi"` over `tools/`, `.claude/` and `dev/governance/` prints nothing, so
the contradiction lives entirely outside the tree.

**The rest.** The scoped-prepr theme is the recorded cost of an owner ruling (triage
s6-batch194 P616) and is dismissed in each body for that reason. The probe theme splits into
two parts. The first is a copy-tree probe whose killing check runs `git` and so reads
`VACUOUS rule B` (#4319, #4339; `--in-place` measured at about 3x). The second is
`HAND-OWED` on `tests/` and `dev/` lines, which `fixer.md` step 2 already covers. The
inline-read guard is a harness setting outside the repository.

## 3. Process state

- **Pin-killed: (c).** Both rules exist, and the seats followed the later one: each started
  the run. The run does not produce its result, a pin at the handoff, on a seat host within a
  session's limits. The clause also duplicates a CI lane that does produce it. The fix is not
  firmer wording but a choice between the two texts.
- **Identity: (c), outside the tree.** The templates are followed and contradict the fire. No
  tracked process is involved.
- **The bucket: no process defect.** The same finding as `R10-RCA-FIXER-MD-KEY.md` section 2
  holds: with the two themes above removed, the key still exceeds 3 in both windows, spread
  over causes that do not recur.

## 4. How far the class reaches

- **The same clause under other keys.** `.claude/rules/ci-autofix.md` reads 6 / 7 in A and
  4 / 6 in B. In #4339, #4301 and others it is the same stopped run, filed under the other
  file's name. `fixer-pin-killed`, `pin-killed`, `fixer-brief-pin-killed`,
  `mergemain-pin-killed` and similar are the same cause under per-seat ids (`stats-A.txt`,
  friction rows).
- **The local remedy text says the same.** `tests/closure.py`'s `_AUTOFIX_REMEDY` for
  `mutation-autofix` says to pin the sites yourself with the same command. That is the remedy
  for a red lane, not a handoff duty, and it is consistent with step 2.

## 5. Cost test

**Pin-killed.**

- Defect: 15 PRs over 54 cycles is 0.28 per cycle. At an estimated 1 h of a stopped run
  each, that is about 17 min per release cycle. All 15 recurred while the clause stood.
- Countermeasure, delete rung: drop the handoff clause from `ci-autofix.md` line 79 and keep
  `fixer.md` step 2's assignment.
  - Standing cost: negative. It removes runs.
  - Induced work: one policy line and its `.claude`/`.cursor` mirrors from
    `rules_sync.mjs`. The `tests/entities.py` arm that `8690937111` added checks the
    `max_unpinned_sites` cap, not the sentence. `git grep` over `tests/` and `tools/` finds no
    check that reads the handoff sentence.
  - The invariant the clause aimed at holds without it: `tests / mutation` refuses an
    unpinned, untriaged added site at merge.
- Verdict: passes.

**Identity.**

- Defect: 13 contradiction lines, about 1 min each to write. That is 13 min over the round,
  or 0.2 min per cycle.
- Countermeasure: the template's standing terms name `hpo-fixer`, as each fire does. This is a
  zero-cost edit outside the tree.
- Verdict: passes trivially, but it is not a repository change. It is recorded for the
  orchestrator's templates.

**Refused: splitting the key.** `R10-RCA-FIXER-MD-KEY.md`'s refusal holds. By theme, eight
groups clear 3 PRs, so a per-step key would still fire.

**Refused: the copy-tree probe falling back to `--in-place`** when a killing check runs
`git`. There are two PRs, and no cost side was measured beyond the stated 3x. Recorded as LOG.

## 6. Countermeasure

- **P-R11-FRICTION-PIN-KILLED-CLAUSE**, a policy proposal for the owner. It addresses state
  (c) by deleting the `ci-autofix.md` handoff clause that contradicts `fixer.md` step 2. It
  is drafted here and not landed: policy changes only on the owner's approving review.
- **For the orchestrator's brief templates (outside the tree):**
  - pin `hpo-fixer` in the standing terms;
  - drop "run `--pin-killed` before the handoff" from the merge-main and batch terms once the
    proposal lands.
- **Refusals recorded:** the key split, and the probe fallback.

## 7. Not established

- The seat time of the 35 entries with no theme. They were read, and none recurs.
- Whether a governance check outside `tests/` and `tools/` (for example the policy-docs
  sentence caps) reads line 79. The builder runs `policy_lint.mjs` on the edited rule.
