# r11-codeql-cap: the 165-minute CodeQL Python cap was merged unmeasured

Root-cause seat, `root-cause.md`, 2026-11-30. Measured at `origin/main`
`91dff0fd91`. The scripts and their outputs are under
`dev/audit/rca/r11-codeql-cap/`. Job logs were read with
`gh api --allow-escape-sequences repos/<repo>/actions/jobs/<id>/logs` and are
not committed (about 0.7 MB each). Nothing was fixed or written to GitHub.

## 1. The defect

`codeql / Analyze (python)` is a required context. #3966 (merged
2026-11-30T06:27Z as `bf747c89da`) raised the python leg's cap from 120 to
165 minutes and gave the cause as "growth, not a hang". Every main push job
that ran under 165 was cancelled at it: `bf747c89da`, `fd489d1698` and
`908956ba3c` (jobs 141716591608, 141716422850 and 141720450998). Each spent
55-56 minutes extracting, 3197-3299 s of which went on `tests/features.py`,
then sat at query 6 of 52 for 107-108 minutes until the cap
(`phases.out`). The follow-up is #3981 (`handoff/r11-hotfix-codeql-python`
`9bbd0a14`), which removes `tests/features.py` from every run's extraction.
It is open at the time of writing.

The question the orchestrator asked is why the hotfix was not verified against
the measured stall. The proximate mechanism is that 165 was never run before
the merge. This record asks why no step made it run.

## 2. Reproduction

`census.py jobs.tsv` classifies every python job in main's ci.yml push runs
by the cap in force when its run was created. `capped` means cancelled within
one minute of the cap. `full` means a success of two minutes or more, which
is an uncensored analysis.

    cap 75: 2026-11-15T04:10:45Z .. 2026-11-21T10:57:04Z
      full 92 [46.6 .. 74.4]
      capped 56  unfinished share 56/148  cut 4  failed 0  standin 0  running 0
    cap 120: 2026-11-21T13:43:29Z .. 2026-11-30T06:26:53Z
      full 46 [63.1, 63.5, 65.5, 70.4, 71.0, 76.0, 77.9, 80.3, 81.7, 85.6, 88.7, 89.5, 90.8, 90.9, 91.1, 91.2, 91.4, 92.9, 93.4, 94.3, 94.7, 95.5, 96.7, 98.2, 99.2, 100.0, 100.1, 100.5, 100.7, 102.5, 102.5, 103.3, 104.0, 104.2, 104.5, 106.0, 109.1, 109.6, 110.4, 110.5, 110.6, 111.6, 111.9, 113.6, 117.3, 118.0]
      capped 35  unfinished share 35/81  cut 33  failed 9  standin 17  running 0
    cap 165: 2026-11-30T06:27:05Z .. 2026-11-30T12:48:49Z
      full 0 []
      capped 3  unfinished share 3/3  cut 0  failed 1  standin 0  running 2
    by day (created, UTC): full capped
      2026-11-15 24 4
      2026-11-16 28 9
      2026-11-17 16 14
      2026-11-18 13 11
      2026-11-19 7 13
      2026-11-20 3 3
      2026-11-21 15 2
      2026-11-22 19 0
      2026-11-23 3 0
      2026-11-24 1 1
      2026-11-25 4 6
      2026-11-26 1 3
      2026-11-27 3 9
      2026-11-28 1 4
      2026-11-29 0 8
      2026-11-30 0 7
    null control (cap 999 everywhere): capped 0

`phases.py` over 18 job logs, and `extract_vs_lines.out`, which adds
`tests/features.py`'s line count at each job's head (evaluation minutes are a lower bound on a cancelled job):

    job	head	features_py_lines	features_s	eval_min_after_q6	ended
    139978198098	46d0a521be	104116	1882	77.1	end
    140314220405	c15062b29e	104116	3258	63.7	canceled
    140326151755	0238a79886	104116	2196	72.0	end
    140341877008	b4ebe3dcf3	104116	2920	67.4	canceled
    140594767216	c5222db1e2	104571	2294	78.4	canceled
    140636018010	7b0ddc205f	104573	2434	60.4	end
    140915455526	cb2026c3b5	104695	3345	61.4	canceled
    141012481850	ac9045c223	104990	2889	70.3	canceled
    141046931793	a59a1b0d9a	104990	3091	65.6	canceled
    141087910754	b0a4ae22de	105273	2029	82.0	end
    141317323697	ab919e115c	105810	2380	62.0	canceled
    141324298875	b34a7a2386	105810	2500	75.1	canceled
    141380292213	456613c0cf	105810	2565	74.0	canceled
    141437434117	7095f4ac45	105814	3178	63.5	canceled
    141567834523	7a9d34db47	105814	2611	74.2	canceled
    141716422850	fd489d1698	105813	3251	107.4	canceled
    141716591608	bf747c89da	105813	3299	107.6	canceled
    141720450998	908956ba3c	105813	3197	108.4	canceled

Three readings follow from these tables:

- **The input did not grow; the time varied.** At 104,116 lines (four jobs on
  2026-11-26 and 11-27) the extraction of `tests/features.py` took 1882,
  2196, 2920 and 3258 s, a spread of 1.73x on a byte-identical file. Over the
  whole table the file grew 1.6% (104,116 to 105,814 lines) while extraction
  ranged 1882 to 3345 s.
- **The 120 cap had been failing for six days, not one.** In the 120 window
  35 of 81 analyses were capped, and from 2026-11-25 to 2026-11-29 30 of 39 were. The first was on 2026-11-24, and none
  finished on 2026-11-29. #3966 cited three successes (110.5, 103.3 and
  117.3 minutes) and one cancellation. It did not read the capped jobs between
  those successes, which the codeql.yml re-derivation rule lists ("a job
  cancelled within a minute of the cap counts as capped").
- **Every capped job stopped at the same point.** All 14 capped or cut logs
  read `6/52`. The first six (two diagnostics, two line counts,
  IncompleteUrlSubstringSanitization and CSRFProtectionDisabled) finish within
  seconds. The other 46 share one dataflow stage, which took 60-82 minutes
  when it finished (4 of 4 successes) and more than 61-78 minutes when it did
  not. Under 165 it took more than 107 minutes in 3 of 3 jobs.

## 3. Named cause

**C-A, the verification.** No run of the configuration #3966 changed took
place before the merge. Since #3467 (2026-11-11), a pull request's python
leg ignores `tests/**` and `dev/**`. #3966 extended that ignore to a
bot-head dispatch that carries `pr`. So the PR head's only CodeQL run,
job 141396874086, took 2.8 minutes on a different path set. The fix review
recorded it as `RESULT end-to-end: ... succeeded in 2.8 min, against 103-120
min on main's full-set runs`. Main's push configuration first ran on main,
at the merge. A dispatch of `ci.yml` on the head with `pr` empty runs main's
path set, and the tool was known: #3367 declined one ("no extra figure was
needed or dispatched"), and #3828 wrote "this PR's `pull_request` run cannot
show Part A; the first main push run after the merge ... does". #3981
repeats the shape: "The cap stays at 165 until jobs without the file are
measured".

**C-B, the derivation.** The cap rule in `codeql.yml` is "the censored bound
plus 45". It reads one number, the cap that was hit, so it returns 165 from
any window in which a job reached 120, whatever the capped share or the
input's growth. #3966 applied the rule as written. The rule's arithmetic
cannot see that 35 of 81 analyses in its window did not finish, or that the input was flat
while the time spread 1.73x. Either fact refutes "growth": a cap tracking
growth would show caps rising with line count, and here they do not.

Which side moved: `git log -- .github/workflows/codeql.yml` shows the
asymmetry introduced by `f4532701a9` (#3467) and kept by every cap change
since: 75 to 120 (`e227b49065`, #3828) and 120 to 165 (`71fb590347`, #3966).
Production, `tests/features.py` and the CodeQL CLI (2.27.6 on every log read)
did not change in a way that tracks the failures.

## 4. Process state: (d) for C-A, (c) for C-B

**C-A is (d).** `fixer.md` step 3 ("Re-execute the finding's harness on your
branch: before and after, with the head SHA measured") and `fix-review.md`
step 2 ("Measure with the **finder's** harness ... at the baseline SHA and
the PR head") were sound while a PR's CI ran main's configuration. For a CI
lane, the head measurement was the PR's own run of that lane, and the
hotfix ruling (2026-11-09, "CI is authority") made that run the authority.
#3467 changed the precondition. The PR's python leg stopped being main's
python leg, and neither contract step, nor the ruling, nor any instrument
noticed. Both seats followed the steps and read the run the PR produced. The
fixer gave the before measurement from main's logs. The reviewer re-derived
five durations and named the PR leg as end-to-end evidence. This is not (b),
because both steps were executed and what they read was the head's CI. A
firmer instruction would not have changed what that CI ran.

**C-B is (c).** The rule was followed exactly (`fix-review.md` step 14:
"165 = 120 + 45 follow from the rule the file already states ... earned by
the measured cancellation"), and it did not produce a cap that held. One
sub-finding is (b). The rule names a window of the 40 newest push runs. The
fixer cited 5 jobs and the reviewer re-derived the same 5 (step 8,
"Re-derive under the PR's stated rule"). The window would not have changed
the number, because the rule's arithmetic ignores the share. So the (b) is
recorded and has no countermeasure of its own.

## 5. Class reach

Search: every `github.event_name` predicate in `.github/workflows/*.yml` that
gives a job a different configuration on `push` than on `pull_request`
(`grep -n -E "event_name *[!=]= *.(push|pull_request)" .github/workflows/*.yml`).

- `codeql.yml` 245, the python `paths-ignore`. This is the instance.
- `governance.yml` 326 and 331: `instrument-self-tests` runs with a 120-minute
  cap and `SELFTEST_TRACE` on push, and with 45 and no trace on a PR. A change
  to its push behaviour has the same verification gap.
- `tests.yml` 426 and 510: jobs that run only on main's push or on schedule.
- `nightly.yml`: lanes that never run on a PR. This is the known nightly
  case. `defect-root-cause.md` already treats it as graded on main.

The same shape appears in earlier records. `RCA-1565-mutation-timeouts`
(R9, (c)+(d)) is a lane bound judged on a solo recording, and
`R10-RCA-OPEN-PREPR-SLOW` C-B is `HEAVY_SLOTS` against a prepr that doubled.
In both, a fixed time bound was set from a snapshot and nothing that read the
bound saw the input. The nearest bug class is `N-host-platform-unrun`
(barriered). The mechanism differs: there the host differs, and here the
event's configuration differs on the same host. These are process incidents
rather than judged findings, so they do not count toward an audit-class
trigger (`defect-root-cause.md`). The CodeQL cap itself moved four times in 41
days: 45 on 10-20, 75 on 11-09, 120 on 11-21 and 165 on 11-29. Both windows
measured here were failing for days before their raise: under 75, 56 of 148
analyses from 2026-11-15 were capped before 120 landed, and under 120, 35 of
81 (`census.out`).

## 6. Cost test

Unit: wall-clock hours of `main` red on a required check, and runner-minutes,
over the 19 days since the asymmetry landed (2026-11-11 to 2026-11-30).

**Frequency.** `p1_shadow.py` finds 4 of 416 main merges in that window that
touched `codeql.yml` (#3467, #3828, #3888 and #3966). Of the three that
changed the python leg's cap or path set, one failed on its first main run
(#3966). #3828's 120 held for three days before its first cap (2026-11-24),
and #3467 is the change that introduced the asymmetry. P(recurrence) is about
1 in 3 per such change, measured on 3, which is a small sample.

**Defect cost, this instance.**
- Detection delay. #3966's head was measured on origin/main at 2026-11-29T15:01Z.
  A run of main's configuration started then would have hit 165 at about
  17:46Z. The failure was instead first seen at 2026-11-30T11:25Z, on main,
  so it was seen about 17.6 h later. The second hotfix (#3981) opened at 12:38Z.
  Main's required check was red throughout, already red under 120. The
  delay is therefore about 17.6 h of red not shortened, rather than red added.
- Runner time. 3 x 165 = 495 runner-minutes on capped push jobs under 165, and
  two more push jobs were running at 12:54Z.
- Seat time. One more hotfix fixer, its review, and this record: about 3 h,
  estimated from #3966's own span (handoff to verdict, 15:01Z to 16:04Z, plus
  the fixer).

Per change of the class: 1/3 x (17.6 h detection + 3 h seats) = about 6.9 h,
plus 1/3 x 495 = 165 runner-minutes.

**Countermeasure cost (P1 below).** For each firing PR, the python leg runs
main's path set: 60-165 minutes instead of 3 (`census.out`, full 120-window
jobs). That is at most 162 runner-minutes. It runs in parallel with review, so
it adds wall-clock to the merge path only when review finishes first. #3966's
verdict-to-merge took 14.4 h (16:04Z to 06:27Z). Over 19 days that is 4 x 162 = 648 runner-minutes
and between 0 and 10.8 h of wall-clock.

**Verdict.** Wall-clock: 6.9 h saved per change against 0-2.7 h spent per
change. Runner-minutes: 165 saved against 162 spent, about even. P1 passes on
wall-clock and is neutral on runner time. P2 costs about one minute of API
reads per cap change (`census.py` over three pages takes a few minutes, and
`phases.py` takes seconds per log). It would have refuted "growth" on #3966
before the merge, so it passes on any P above 0.01.

## 7. Countermeasure

Rungs in order.

- **Delete (preferred, the owner's).** The class needs the PR leg and main's
  leg to analyze different sets. If they analyze the same set, the PR's own
  required check is the finder's harness again, and P1 is moot. This is the
  "structural cure" that `codeql.yml` and #3966 left to an owner ruling.
  #3981 takes one step toward it and is pending the owner's confirmation.
  This seat recommends making the ruling whole: name which set both legs
  analyze.
- **Self-repair, P1, proposed.** When a PR's diff touches
  `.github/workflows/codeql.yml`, its python leg uses main's `paths-ignore`
  list, not the PR list. The prelude already computes the diff for
  `codeql_scope`, so the guard gains one input. The PR's required check then
  runs the configuration the PR changes, at the head, before the merge. This
  addresses C-A's (d): the process notices its own precondition change.
  A detector must be shown to detect:
  - On the defect: under P1, #3966's PR leg would have analyzed main's set at
    its head. That configuration ran at `bf747c89da` (#3966's merge, same
    `codeql.yml`) and was capped at 165 (job 141716591608), so the PR
    would have gone red.
  - Once fixed: the passing run is #3981's configuration. It is unmeasured at
    this writing, so it is carried: the first main push job after #3981
    merges, or a dispatch at its head with `pr` empty.
  - Null control: `p1_null20.out`. P1 fires on 1 of 17 merges in
    `origin/main~20..origin/main`, and that one is #3966. It does not fire on
    the 16 healthy merges. It cannot go green by skipping: a fired leg runs
    the full analysis, and the cap decides the result.
- **Narrow, P2, proposed.** `codeql.yml`'s cap rule keeps "censored bound plus
  45" and adds two readings: the window's capped share (`census.py`) and the
  extraction time against `tests/features.py`'s line count at each head
  (`phases.py`, `extract_vs_lines.out`). A raise that reads a capped share
  above one half, or a spread over 1.5x at flat input, states that the cap is
  not tracking growth and names the structural cure, not a further raise.
  This addresses C-B's (c): the unit reads the distribution and the input,
  not the maximum alone.
- **New refusal: none.** P1 makes the existing required check fire at the PR,
  so no new refusal is needed.

P1 is a `.github/` change and P2 rewrites a workflow comment and its
`tests/entities.py` pin. Under the tooling freeze, both go to the round-end
instrument triage with `census.py`, `phases.py` and `p1_shadow.py` as their
prototypes. A contract change to `fixer.md` step 3 or `fix-review.md` step 2
(a lane whose PR configuration differs from main's is measured at the head by
a run of main's configuration) is policy. It is drafted here for the owner
and not landed. The text would be one sentence added to each step: "For a CI
lane whose pull-request configuration differs from main's (`codeql.yml`'s
python `paths-ignore`, `governance.yml`'s push-only self-test trace), the head
measurement is a run in main's configuration, a `ci.yml` dispatch with `pr`
empty; the PR's own run of that lane is not it."

## 8. Not done

- No comment on #3885 or #3981. The **Root cause** section for the defect's
  issue is in this PR's body, for the orchestrator to post with
  `gh_comment.py`.
- P1, P2 and the contract sentence are not built (tooling freeze; policy).
- #3981's own verification gap (165 kept "until jobs without the file are
  measured") is the same C-A. It is the first instance P1 would cover. Its
  passing measurement is carried in section 7.

## Figures

- The census block (section 2): `PAGES=3 bash dev/audit/rca/r11-codeql-cap/fetch_jobs.sh > jobs.tsv; python3 -I dev/audit/rca/r11-codeql-cap/census.py jobs.tsv` (`census.out`). The null control is the last line: with cap 999 everywhere, 0 jobs classify capped.
- The phases table: `python3 -I dev/audit/rca/r11-codeql-cap/phases.py <job logs>` (`phases.out`), then `bash dev/audit/rca/r11-codeql-cap/extract_vs_lines.sh` (`extract_vs_lines.out`).
- P1 shadow: `python3 -I dev/audit/rca/r11-codeql-cap/p1_shadow.py 6cc15e9b8f origin/main` (`p1_shadow.out`) and `... origin/main~20 origin/main` (`p1_null20.out`).
- Line counts: `git show <sha>:tests/features.py | wc -l`.
