"""ablate2 plus two arms. no_memo: every hot-water build is made anew (dhw_charges.known_build keeps none).
whole_walk: the greedy planner's tank walk takes the whole horizon at a time (WALK_STEPS), as before.
usage: python3 memo_rows.py --tree <tree> --rows <row> --arms ship,no_memo --jobs 1"""
import ablate2 as ab

ab.ARMS += ["no_memo", "whole_walk"]
_apply = ab.apply_arm


def apply_arm(arm, mean):
    if arm == "whole_walk":
        import heatpump_optimizer.dhw_charges as dc
        return ab.set_const(dc, "WALK_STEPS", 10 ** 6, dc, "walk_to_shortfall")
    if arm != "no_memo":
        return _apply(arm, mean)
    import heatpump_optimizer.dhw_charges as dc
    ab.patch_all(dc, "known_build", lambda build, planner, h, p_max, **extra: build(planner, h, p_max, **extra))


ab.apply_arm = apply_arm
if __name__ == "__main__":
    ab.main()
