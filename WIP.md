WIP r11-hotfix-nightly-1216 (heartbeat; removed before handoff)
- box interleave cycle-CPU (cpu_ratio x ref_ms) medians, 6 pairs: #4240 0.97 (cpu_ratio), #4293 0.98, null same-commit 1.05;
  7a8e1c659a->d27913bde5 1.12; 7a8e1c659a->f2d001c5ba 1.03; dc0facbae7^1->cd24b20638 1.11. Bisecting that window.
- CI: second shift ~1.10-1.12 between 12-12 and 12-14 in ref23/31/47; an earlier Nov->Dec shift on ref31/47 only.
