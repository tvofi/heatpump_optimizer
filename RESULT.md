Fix review: request_changes 5841b72fa83b9918f6a8022e119c73ecd5118146 duty-lost: two duties cut from judge.md and COMMON.md, and D4's carried level no longer says what it means

Round 1. Read at the head against base 4989674191b5; merges cleanly with main 33fe6194ce6. Docs: none owed (development policy only).

## Blocking, three small text repairs

1. `judge.md`, preamble. Gone: "Scripted re-runs of the headers' commands are your measurement; the verdicts are yours." It allows `judge_batch.py` rows to stand as the judge's measurement and forbids taking a verdict from them. `tools/audit/judge_batch.py`'s docstring cites `judge.md` for both halves, so that citation is now false; step 1 reads as if the judge re-runs every command by hand. Put it back, e.g. "Scripted re-runs are your measurement; the verdicts are yours."
2. `COMMON.md`, "What a non-finding is". Gone: a disproved lead that was a harness gap is listed "with the gap named". No other policy file, nor `finding.schema.json`, asks for it. "A harness-gap lead goes here" also loses "disproved", while "lead" in the same file now means only something seen outside one's cells. E.g. "A disproved lead that was a harness gap goes here, gap named."
3. `D4.md` step 1. RCA-R13-2: "a limit in a sentence, in a house where something raises it". Head: "a sentence's limit where raised". Beside the sentence on overflowing text it reads as a length limit, and the house is gone. E.g. "a limit named in a sentence, in a house that raises it". The same line turned "in your report directory" into "in your report" for screenshots: restore "directory".

The caps leave about 3, 1 and 2 tokens of room in COMMON, judge and D4 (1712/1715, 468/469, 676/678), so each repair is paid in its own file, with no raise.

## The five checks

1. Approved words: step 7 equals DEFINITION.md after whitespace folding (2398 characters each). D11, D13, verifier steps 3 and 5 and judge step 6 carry the listed edits. Role contracts, briefs, criteria, rules, skills, workflows and READMEs searched: no second definition is left but `audit-verify.js` line 83 ("severity by consequence"), a carried step. DX0's rating of a live credential is the security side and agrees.
2. Every other cut compared sentence by sentence; the duty still stands in the file, the README's harness contract or the schema: coverage-row fields, perturbation, null control, lead, exposure, provisional timings, D1's two paths, D12's void and null-control lines, D16's owed cells. The #961 example, the quoted rule and the reasons carried no duty.
3. RCA-R13-2: D1, D2, D12 and D16 step 4 are right and contradict nothing. D16 step 3, shortened, still means the same. D4 does not (item 3).
4. Nine judged round-13 findings rated by the new text alone, all nine at the re-rated level. I had seen the changed levels in RERATED.tsv first, so this is not blind; effect and reach were compared with the re-rating's table afterwards.
   D1-s2-71 harm/rare high; D17-s2-01 large/wide high; D12-s2-04 large/some medium; D2-s4-01 noticeable/wide medium (size not measured); D16-s1-03 noticeable/wide medium; D9-s1-03 noticeable/some low; D4-s1-02 none/wide low; D16-s3-77 noticeable/some low; D1-s3-86 noticeable/rare low. The last two are not in RERATED.tsv; they match the register.
5. TITLE and BODY: 0 errors by the contract check (red history not read, no token); body privacy clean. `policy_lint --budgets` and `rules_sync --check` pass. The fixer's probe: base 0/3/8, head 1/0/0. Whole `policy_lint` in a clone at the head: 0 errors in 58 policy files. I did not run prepr, structure.py or archscore again; those are the fixer's figures.

## Notes

Note: body: "the obligations stay" is untrue until items 1 and 2 are repaired. Carry: R13-SEVERITY-TEXT, this pull request's body.
Note: body: Forward-carry names this group itself for the schema and vote fields; the carry already stands, with its control, in R13-AUDIT-UNIVERSE's entry on `handoff/audit-r13-roster`. Carry: this pull request's body, name that group.
Note: decision 0012, "D14's stop rule", still states three conditions without the limit of 10 medium faults; D14 is the live text. Carry: R13-POLICY-standin, one pointer to D14.
Note: the "uncrossed" levels are printed by no step's enumerator, so a coverage row can close without them. Carry: R13-AUDIT-UNIVERSE.
