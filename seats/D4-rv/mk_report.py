import json, os
M="c6e70c0b9ca71d907797db0bc0810bc0f5a48e22"; B="92d38ecb640bd462f2e19c0814d0f0b7df1ee692"
ENV="PW=/opt/node-tools/node_modules/playwright PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers (playwright 1.63.0, Chromium rev 1243; finder used 1.65.0 / rev 1254) HPO_PLANDATA=<that tree's plan_view.py payload> PYTHONPATH=tests/hastub"
r1={"id":"D4-s1-02","status_at_main":"fixed-at-main",
 "V1_reproduce":{"command":ENV+" node dev/audit/rounds/round11/D4/s1/m1_tooltip.mjs","tree":"main "+M,
  "got":"tip_spill_renders=0 (of 72), tip_spill_max_px=0, null tip_spill_renders_null=0; at 375/fine the tooltip carries neither .tt-reason nor .tt-shared (h 132.7 px in a 189.3 px chart), at 375/coarse both kept (h 198.4-211.6 px in 229.3 px)",
  "load1":1.59,"thread_factor":1.0,
  "outcome":"finder's 12 not reproduced at main: 0. Commit 123db89390 (2026-11-19, after the baseline, ancestor of main) made fitWhy drop .tt-reason then .tt-shared while the box is too tall.",
  "perturbation":{"change":"PERTURB=1 (fitWhy's `const why = tt.querySelector(\".tt-why\")` -> `... || tt.querySelector(\".tt-reason\")`)","got":"0 at main (already 0; cannot move)","moved_as_stated":False},
  "baseline_rerun":{"command":"same, from $HOME/rv-base with dev/audit/rounds/round11/D4/s1/*.mjs,*.py copied in from main (the baseline tree lacks the harness dir)","tree":"baseline "+B,
   "got":"tip_spill_renders=4 (of 72), max 8.6 px, all de x 375/fine x {light,dark} x {reduce,no-preference}; en/sv 177.9 px fit the 189.3 px chart; null tip_spill_renders_null=0",
   "load1":3.42,"thread_factor":1.0,"outcome":"reproduced in direction and mechanism (shared+reason, no .tt-why, box taller than chart), smaller than the finder's 12 / 20.6 px: different Chromium build and fonts (tooltip 189.9 px here vs 201.9 px)",
   "perturbation":{"change":"PERTURB=1 as above","got":"0 (from 4)","moved_as_stated":True}}},
 "V2_independent":{"command":ENV+" node $HOME/rv-D4/seat/v2_geom.mjs [PERTURB=tip]  (run at main and baseline)",
  "metric":"real page.mouse.move over EVERY shared step (4) in the expanded chart, en, light, 375/768/1280 x fine/coarse; count hovers whose visible .tooltip passes its .chartwrap by >0.5 px",
  "got":"main 0 of 24 hovers (375/fine: height - fitWhy cap = -10.3 px); baseline 0 of 24 (en; height - cap = -5.4 px); main with the fix reverted in memory (fitWhy's .tt-reason/.tt-shared loop emptied) 4 of 24, max 3.9 px, all 375/fine",
  "load1":6.38,"difference":"my grid is en only and every shared step; the finder's covers de/en/sv x themes x motion on the first shared step. My baseline 0 agrees with V1's baseline (only de spilled there). Reverting the fix at main brings back the spill, so main's 0 is the fix's doing.",
  "comparable":True},
 "V3_reach_class":{"attacks":[
   "contention: geometry counts, load1 1.59-6.76, contention-immune; not a factor",
   "gate mode: no golden or env_drift check involved; n/a",
   "grid artefact: baseline's 4 spilling renders are one tooltip (de, 375/fine) repeated over theme x motion; the distinct defect is 1 language at 1 width. Finder's 12 likewise = 3 langs x 4. Count overstates distinctness; the phenomenon is still real at baseline.",
   "null control: tooltip_hover (has .tt-why) 0 of 72 at main and baseline; present and passing",
   "real HA reach: the card runs in HA's Lovelace in a real browser; pointer-move -> fitWhy(tt, rect.height - 16) is the production path, no FakeHass involvement; a 375 px phone with de reached it at the baseline",
   "severity: a tooltip covering up to 8.6-20.6 px of what sits under the chart, transient on hover; low is earned, no higher; now fixed"],
  "null_control":{"command":"m1_tooltip.mjs RESULT tip_spill_renders_null, main and baseline","got":"0 and 0"},
  "test_gap_mutation":"n/a (no test-gap claim). Note: reverting the fix at main (heatpump-optimizer-card.js fitWhy `for (const sel of [\".tt-reason\", \".tt-shared\"])` -> `for (const sel of [])`) is killed by tests/card.mjs: 2 FAIL lines 'UX-1 a box too tall with no explanation drops its reason line...' and '...drops the shared-step sentence only when the rows alone fit'",
  "severity":"low","seam_rule":"tests/card_browser.mjs pop-up rule (R9-UX-1: tooltip within its chart's height) plus tests/card.mjs UX-1 checks added by 123db89390 enumerate it at main","class":"P9 (pop-up outside its chart)"},
 "vote":"verify","vote_severity":"low",
 "metric_definition":"shared_steps_hover renders whose visible .tooltip box extends >0.5 px past its .chartwrap (getBoundingClientRect), per the finder's m1_tooltip.mjs; V2: same spill over every shared step hovered with a real mouse move"}
r2={"id":"D4-s1-04","status_at_main":"not-reproduced",
 "V1_reproduce":{"command":ENV+" THEMES=light MOTION=reduce node dev/audit/rounds/round11/D4/s1/m1_slots.mjs","tree":"main "+M,
  "got":"slot_under_floor=45 (of 1476 slot-hit rects, not 2700), slot_wcag_fail=0, slot_min_px=41; per vp/pointer {375/fine:3, 375/coarse:42}; every one a dhw target 41.0-41.2 x 44.5 px under the 44 px coarse floor (the 375/fine 3 are the coarse_pointer state); none under 24 px; 768/1280: 0",
  "load1":6.23,"thread_factor":1.0,
  "outcome":"finder's 147 / 99 WCAG / min 17.7 px not reproduced: 45 / 0 / 41 px. A residual of the same mechanism exists (perturbation takes it to 0) but no target is under 24 px and none fails WCAG 2.5.8's spacing test.",
  "perturbation":{"change":"PERTURB=1 (slotHitExtents `if (t[p].r <= t[p + 1].l) continue;` -> `continue;`)","got":"0 (from 45)","moved_as_stated":True},
  "baseline_rerun":{"command":"same, from $HOME/rv-base with the harness dir copied in from main","tree":"baseline "+B,
   "got":"slot_under_floor=45, slot_wcag_fail=0, slot_min_px=41, slot_targets=1476; per vp/pointer {375/fine:3, 375/coarse:42}","load1":5.53,"thread_factor":1.0,
   "outcome":"identical to main (slotHitExtents has no diff baseline..main). The finder's number does not reproduce at the baseline either: never reproduced in this environment. The finder's recorded run (m1_slots_result.txt) has 2700 slot-hit rects over the same 810 renders, 3.3 per render vs 1.8 here: the plan payload the finder rendered had more slot runs than plan_view.py writes here (payload kernel-invariant here: SkylakeX/Haswell/Sandybridge/Nehalem all md5 83cfa42e at main; space runs 2, dhw runs 9).",
   "perturbation":{"change":"PERTURB=1 as above","got":"0 (from 45)","moved_as_stated":True}}},
 "V2_independent":{"command":ENV+" node $HOME/rv-D4/seat/v2_geom.mjs [PERTURB=slot]  (main and baseline)",
  "metric":"every rendered .slot-hit rect, plan and shared-step states with what_if, en, light, 375/768/1280 x fine/coarse; count rects under 24 px (44 coarse) on either axis; WCAG 2.5.8 fail = a 24 px circle on an undersized target's centre that reaches another target, or another undersized target's circle",
  "got":"main: 2 of 66 under floor, both 375/coarse dhw at 41.0/41.2 px; WCAG fail 0; 768/1280: 0. Baseline identical. PERTURB=slot: 0 at both.",
  "load1":6.38,"difference":"two states instead of 45 and en only; the same one boxed-in dhw target per state appears. Agrees with V1 here (min 41 px, 0 WCAG); disagrees with the finder's 17.7 px / 99.","comparable":True},
 "V3_reach_class":{"attacks":[
   "contention: geometry counts, load1 4.6-6.8; not a factor",
   "gate mode: no golden check involved; n/a",
   "grid artefact: the 45 are one boxed-in dhw target replicated: 14 states x 3 languages at 375/coarse + coarse_pointer x 3 langs at 375/fine. Distinct shortfalls: 1 target, 3 px under the coarse floor. The finder's 147 likewise multiplies a few targets across 45 states x 3 langs.",
   "null control: 768 and 1280 px count 0 at main and baseline (present, passing); perturbation 45 -> 0",
   "real HA reach: the lane renderer and slotHitExtents run in the real card in a browser; a touch device at 375 px reaches the 41 px target; no stub involvement",
   "severity: medium not earned on this measure: no target under the 24 px WCAG 2.5.8 floor, 0 spacing-exception failures, the residual is 41 px vs a 44 px platform/HIG touch extra; tests/card_browser.mjs:1338-1341 accepts the boxed-in case by rule, so F1-without-exception vs the committed rule is a design question, low at most"],
  "null_control":{"command":"m1_slots.mjs per vp/pointer line, 768 and 1280 cells, main and baseline","got":"0 and 0"},
  "test_gap_mutation":"n/a (no test-gap claim)",
  "severity":"low","seam_rule":"m1_slots.mjs enumerates slot-hit targets only; tests/card_browser.mjs's P9 small-target rule enumerates them but exempts a target abutted on both sides (boxed-in), so it would not report this class by design",
  "class":"P9 (target size, boxed-in slot)"},
 "vote":"weaken","vote_severity":"low",
 "metric_definition":"rendered .slot-hit rects under 24 px (44 px under a coarse pointer) on either axis, and of those the ones whose 24 px centre circle reaches another slot-hit, per the finder's m1_slots.mjs"}
rep={"round":11,"intake":"schema re-intake 2026-12-06","kit":"55ace1b088ee1c36741d6c99a19d9d6553722902","main_sha":M,"baseline_sha":B,"rows":[r1,r2]}
import sys
n=int(sys.argv[1]) if len(sys.argv)>1 else 2
rep["rows"]=rep["rows"][:n]
json.dump(rep,open(os.path.expanduser("~/rv-D4/seat/REPORT.json"),"w"),indent=1)
