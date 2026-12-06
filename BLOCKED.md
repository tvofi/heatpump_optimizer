Question: on the BLAS kernel CI's runners load (SkylakeX), shoulder/tariff+pv grows 2.099x in solver evaluations and 2.103x in simulate steps on an unchanged plan. The ruled raise (mandate 6893738184, "to the measured values only") says to refuse any allowance factor at or above DETECTION_TARGET 2.0. Which do you want: (1) an allowance row for that one scenario at 2.10 evals / 2.11 simulate, above DETECTION_TARGET, with the reasoning below; (2) a narrower seed set, giving up objective (variants A, C and D are measured in the body); or (3) another direction?

Seat: fixer-r11-reintake-dhw-seeds, group R11-REINTAKE-dhw-seeds. Code head: de9a1b96af (refs/heads/handoff/r11-reintake-dhw-seeds) = b108652129 (fix B) + merge of origin/main f119b8260f + the evaluation-channel allowance mechanism. No allowance rows yet, no CPU re-record yet.

Refusing rule: the ruling's step 1, "Refuse any factor at or above DETECTION_TARGET 2.0". The table check in this head enforces it (`budget_table_problems`).

Which kernel CI uses: the two latest green main-push stress runs print `blas SkylakeX`, on `INTEL(R) XEON(R) PLATINUM 8573C` (run 47667462020, job 146140583249) and on `AMD EPYC 9V74` (run 47653635082, job 146095479395). This box is an AVX-512 Xeon (numpy found AVX512_SPR), so `OPENBLAS_CORETYPE=SkylakeX` here stands in for those runners.

Measurement: `stress.capture_work_rows` (the driver stress.py's own baseline uses) on origin/main f119b8260f and on the head, under each kernel `cloud-setup.sh` lists. It counts integers, so box load does not move it. Rows are scenarios over 1.80x on an unchanged plan (same objective, within 1e-6):

| kernel | scenario | evals main->head | x | simulate x |
|---|---|---|---|---|
| SkylakeX (CI) | shoulder/tariff+pv | 1268->2662 | **2.099** | **2.103** |
| SkylakeX (CI) | flat/2z/dhw | 968->1760 | 1.818 | 1.826 |
| SkylakeX (CI) | summer/2z/dhw, summer/2z/dhw/pin-off, summer_negative/2z/dhw | 28->52 | 1.857 | 1.72-1.73 (under) |
| Haswell | shoulder/tariff+pv | 1468->2808 | 1.913 | 1.889 |
| Haswell | shoulder/tariff+pv+cycle | 1992->3610 | 1.812 | 1.826 |
| Haswell | winter/tariff, winter/tariff+pv | 1016->1922 | 1.892 | 1.923 |
| Sandybridge | flat/2z/dhw 1.886/1.905, shoulder/tariff 1.880/1.882, shoulder/tariff+pv 1.808/1.811 | | | |
| Nehalem | shoulder/tariff 1.857/1.880, shoulder/tariff+pv 1.883/1.885, shoulder/tariff+pv+cycle 1.878/1.897 | | | |

The three summer rows read 28->52 on every kernel.

Reproduced: shoulder/tariff+pv alone on SkylakeX, both trees again, gives 1268 and 2662 evaluations, 5826120 and 12252456 steps, objective 13.031796647591033 on both sides.

Why it is a question, not a repair: an allowance at 2.10 is outside the ruling's cap. Leaving the row out turns the merge push's stress run red on CI. Fix B's added descents cost what they cost on that scenario, and no payment that keeps the objective was found (payments 1-5 in the ruling).

For option (1): the allowance expires itself. It applies only while the live baseline reads the pre-change count, so on CI it is live for this PR's own runs and the merge push. After that it is inert, and the scenario is judged at 1.80x again. For that window, a 2x regression confined to shoulder/tariff+pv would pass that scenario's work check. The sweep CPU budget still sees a uniform 2x.

Not yet done, pending the answer: the allowance rows (step 1), the CPU table re-record and SOLVE/SWEEP re-derivation (steps 2-3), and the `## Raise justification` (step 4). The CPU steps take about 3 quiet sweeps of about 13 min each on this box. They are held so a narrowing ruling does not waste them.
