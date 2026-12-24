Design review: approve 0091184a11c19a2ac71cb6f8c57680e4aedeafdb (all parts: P1, P2, P3, P4, P5)

Group R12-MOVE-M2-SOLVE-PIPELINE, read as the difference from 32d7aaa00049, which this branch's previous commit approves. The conditions in the earlier commits stand, but for the one on the released pins, which the patch now meets. P1, P2 and P5 are unchanged.

**P3.** Read against the base:
- The fuse advisor's two fields and its rule move to `FuseWatch`. The order is the base's: load, blocked channel, fresh, admission, what-if. So are the retry after six days, the kept verdict and the extra-cold rule. With no fuse set the size is 0, so nothing is asked.
- The released pins are recorded before the commit, in an effect of their own, so an error there leaves the old plan standing, as on the base.
- The band is stamped by `as_dict` inside the commit instead of before it: the same value.

**P4.** `still` comes down from the tail through the two publish methods, and its default lets everything through. A publish from a mode change or the peak guard is therefore not asked, exactly as on the base. All five writers of the tail keep the check.

**Not repeated here:** the designer's figures (14 advisor cases, 32 step cells, payload hashes, dS +0.164, no budget over). No suite has run on the prototype. The readings of P1 alone, and of P1 with P3, are still running.

Conditions:
- P1's builder reads structure and score on P1 alone before the handoff; a budget over comes back to the design. Carry: dismissed: a condition on P1 itself (item 17)
- `proto/advisor_probe.py`'s 14 cases become a check in the suite, with the no-fuse case and the failed what-if that keeps its verdict among them. Carry: dismissed: a condition on P3 itself (item 18)
