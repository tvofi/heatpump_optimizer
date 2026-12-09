# BLOCKED: body_push REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-outside-hybrid-source-p2-red, PR #4202. Code tip: 72879f2866d6810f37cff51a62ed6a700b7c28e9, pushed to handoff/r11-outside-hybrid-source-p2-red. The refused body is kept at handoff-wip/r11-outside-hybrid-source-p2-red-body. The carries land on the round's roster, which this seat may not write; the relay folds them and re-runs body_push.sh.

Refusing command: `bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p2-red BODY.md`

```
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item 9c9c21e3: not in its brief or carries: '- From verdict a53e831ab7, finding 1: the terminal cap (`_source_capped`) books the end-of-horizon d'
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item 2b6ab7c0: not in its brief or carries: "- From verdict a53e831ab7, finding 2: design 558aa60aa6 section 5's map-on fixture (a terminal cap t"
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item 17e604f4: not in its brief or carries: "- From verdict a53e831ab7, finding 3: the design's section-4 D12 rows not in the part-2 matrix: comp"
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item cd1dfe98: not in its brief or carries: '- Part 3 (the freeze rows in `learning_freeze._ADDITIVE` and the `hybrid_manual` switch semantics) i'
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item eb3c7eae: not in its brief or carries: "- Roster Carry 4 (from r11-owner-flow-meter-heat-p2, item c51596e3: the approved flow-meter note's D"
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P2 body item ee78bfbf: not in its brief or carries: "- Roster Carry 5 (from r11-outside-thermal-price, item 2c593fbb: the hybrid source's own cost per kW"
CARRY-LANDED: 6 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p2-red-body fac39314690feae75effe9a1784f970c84807164
exit=4
```

Done before the refusal: red tests / fast (3.14, 2/4) repaired (701894a194); 31 added mutation sites driven, 30 killed, survivor valve_store.py:353 killed (f2e2ba1a87); verdict a53e831ab7 Block M10 and M12 killed (72879f2866). Scoped prepr rc=0 at 72879f2866; vacuous_probe PASS; features_plan 174/174 PASS; cloud-setup --kernels red on none.
