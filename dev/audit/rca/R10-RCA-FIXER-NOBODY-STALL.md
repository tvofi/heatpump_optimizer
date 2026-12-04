# R10-RCA-FIXER-NOBODY-STALL: cloud fixers that stop between code and body

**What this file is.** A summary RCA of a recorded result, not a re-derivation. The root-cause
seat returned its result to the orchestrator's triage queue for round 10 (line 295,
2026-11-11T12:06:50Z; its addendum, line 296, 2026-11-11T12:07:14Z). That queue is out of tree,
and a cloud seat cannot read it. The seat's full analysis file, which line 295 names, no longer
exists: its directory went in the 2026-11-15 cleanup of the orchestrator's state. So every figure
below is quoted from line 295 or from the triage rulings that read the result in the tree:
`dev/programme/triage/s6-batch189.md` P611, `dev/programme/triage/s6-batch194.md` P616 and P617,
and `dev/programme/triage/s6-batch209.md`. None is re-measured here, and each names its source.
Host paths and session ids are dropped. Landed by R11-CARRY-RELAY-P12 (carry 0), the first of the
two groups naming this file to merge (its design, `cbadbd983a`, section 7).

## 1. The recorded result

Line 295, verbatim:

> 2026-11-11T12:06:50Z RCA RESULT (root-cause seat, R10-RCA-FIXER-NOBODY-STALL; analysis s14/seat/rca-nobody/RCA.md): about 96 real fixer stalls a week, each silent a median 125-196 min. C1 (state d, 3-12 of 33 sampled): cloud_dispatch.py:363 and :236 tell a cloud seat to report a refusal 'in your result', a channel nothing reads, so it leaves no BLOCKED.md; countermeasure: the cloud render routes every stop to BLOCKED.md on handoff-wip (demo: render self-test red at main's two sites, green after). C2 (state c, 8 of 33): the relay regex-parses free-form BLOCKED.md for CARRY-LANDED (56 topics owed carry-fold, 40 'names no refusal line', 6 FOLDED); countermeasure: body_push keep_refused writes REFUSAL.txt (output + exit code) into the kept-body commit and the fold arm reads that; this SUPERSEDES P611 arm (a)'s regex widening. C3: ENV refusals repeat R10-RCA-CLOUD-ENTITIES-ENV shape B (re-open). Rule: fold C1 and C2 into R10-RELAY-NOBODY-STALL's brief as carries (and drop arm (a) if C2 replaces it), re-size the group, and land dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md with it; also rule the P-line already queued on the PREPR_SKIP_CLOSURES ruling missing from the fixer prompt together with C1.

The line's `analysis` path and its `cloud_dispatch.py` and `cloud_relay.sh`-side pins are at the
result's time (origin/main `ee64358be7`, the commit P611 and P617 pin), not at this file's.

Line 296, the addendum, paraphrased with its session id dropped: it reads one fire's orchestrator
log. In that fire the frugal PreToolUse guard refused an inline Bash call and a `sleep 60` wait,
and the seat then ended its turn while waiting on a background scout. That is candidate **C4**
for the SILENT stalls: a turn ended on a background job that never reports. The same fire had
pushed BLOCKED.md with a Question 3 min after it started, yet the sample classed it as silent, so
the addendum asks for that class to be re-checked. It also asks for a ruling, after 3 more silent
sessions are measured, on telling cloud fixers "never end a turn on a background job; a wait is a
Monitor until-loop".

## 2. The class

A cloud fixer is dispatched by a commit on `dispatch/fixer-<topic>` and returns on
`handoff/<topic>` (code), then `handoff-body/<topic>` (the body, the return signal). A fire that
pushes code and never a body leaves the relay nothing to apply: the handoff arm holds it as
`HELD-NOBODY`, and nothing owed the fire.

P611's census, 2026-11-04 to 11-11 (its harness out of tree; a fire is one dispatch commit, commits
under 10 min apart counting as one; its window runs to the next fire on the topic or to now):

- 628 fires over 212 topics. 460 returned a body. 124 (19.7%) returned code with no body; 113 of
  those were re-fired and 11 were still open. 50 of the 124 had no body at any earlier fire.
  20 pushed a body before code; 24 returned nothing.
- From a code-without-body fire to its re-fire: median 174 min where a body existed earlier,
  196 min where none did.
- For the 460 fires with a body, last code commit to body: median 10 min, p75 28, p90 48.
- P611's null control: were the claim false, `code-no-body` would be near zero and the four named
  stops would class as `body`. All four class as `code-no-body`.

## 3. Causes and process states

- **C1, a refusal with no record. State (d)** (line 295): the brief's refusal rule predates the
  cloud seat, whose only return is a pushed ref. P617 checked it at `ee64358be7`:
  `cloud_dispatch.py:363` rendered "Never work around a hook or a refusal; report it in your result
  instead", `:236` rendered "on REFUSE stop: report its line as your result and start no work", and
  the fixer text routed only a question and a CARRY-LANDED exit to BLOCKED.md. P611: three of the
  four named stops (r10-relay-arm-order, r10-gh-read-residue-p2, r10-hotfix-combi-census-main-red)
  have a wip tip and no BLOCKED.md. Share: 3-12 of 33 sampled (line 295).
- **C2, a free-form stop parsed by shape. State (c)** (line 295): the fold arm ran every pass and
  read one shape. P611: `carry_fold_arm` read `body_push: REFUSED <KIND>` anchored at column 0;
  3 of the 8 CARRY-LANDED BLOCKED.md files had the line indented and printed "names no refusal line
  ... nothing folded" every pass, and the 5 at column 0 were the ones folded (its null control).
  P617 re-measured `tick-loop.log`: owed carry-fold lines for 65 topics against FOLDED lines for 6
  (4,200 "names no refusal line", 3,164 "no kept body"), against the result's 56 and 6. Share: 8 of
  33 sampled (line 295).
- **C3, ENV refusals**, a repeat of `dev/audit/rca/R10-RCA-CLOUD-ENTITIES-ENV.md` shape B, which
  line 295 asks to re-open. P616: ENV stops are 3 of 33 real stalls in the sample (about 9 a week).
- **C4, candidate** (line 296, above): a turn ended on a background job. Not ruled.
- **Detection, the gap that kept each silent** (P611 arm (b)): the relay's `noreturn_arm` counted
  any moved code ref as a return, and the ledger's `no body ref` escalation (`ledger.py`) waits
  `AGING_DEFAULT`, 4 h.

## 4. Cost test

From P617, per week: about 96 real stalls (116 x 33/40, from the result's sample). C2 covers about
23 and C1 9 to 35, so 32 to 58 a week, 33-60% of the class, each worth at least 60 min of
critical-path latency (silent 125-196 min median against a healthy 10). P617's null control: the
healthy 10-min last-code-to-body median is the baseline, and the saving counts only time past it.
Standing cost (P617): C1 is rendered text plus one push per stop; C2 adds nothing per run, since
body_push already writes the kept-body commit. The result's own control (P617: wakes against
dispatch commits, 27% against 27% within 60 s) rules out "the seats are woken by dispatches".
`s6-batch209.md` re-read the bar for a further carry on the same group: 4 of 82 fixer launches,
about 4.9%, accepted as a severity-exempt root-cause repair, not on the 20% bar.

## 5. Countermeasures and where each stands

- **Detection, RELAY-NOBODY-OWED** (P611 arm (b), at P611's measured 60 min, above the healthy p90
  of 48 min): built by R11-CARRY-RELAY-P12 carry 0. `cloud_relay.sh` `nobody_owed`, read by
  `noreturn_arm`, owes `seat-no-return ... NO BODY <topic> code <tip12> <age>min continuation`
  (or `pending fold` for a CARRY-LANDED-alone stop) once a fire's newest code is older than
  `HPO_RELAY_NOBODY_SECS` (default 3600) with no body since the fire, inside the no-return window.
  `ledger.py`'s 4 h line stays.
- **C1, STOP-TO-BLOCKED** (with P616's `PREPR_SKIP_CLOSURES` sentence) and **C2, REFUSAL-RECORD**:
  accepted in P617 on R10-RELAY-NOBODY-STALL. P611 arm (a), the indent regex, is superseded by C2
  and not built. R11-CARRY-RELAY-P12 carry 0 moved the detection arm alone; this file does not
  record where C1 and C2 are built.
- **Rejected:** `body_push.sh` writing the roster from a cloud fixer (P611 arm (c)).
- **Deferred:** C4, the turn-end and frugal-guard candidate (P618), until three more silent
  sessions are read.

## 6. Correction to the record

P617: the SILENT class may be one smaller. The addendum reads that r10-prepr-residue's 00:26Z fire
pushed a BLOCKED.md at 00:29:22Z, but that ref was since rebuilt and holds no BLOCKED.md in its
history (the deleted-record loss the result's section 9 names). C1's share is a range, so this
moves nothing.
