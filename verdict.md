Fix review: merge 11c74a8bf61cefcfff7315161719e217d0878372

pending-ci: gate

Reviewed: the group's own patch, isolated from what it carries (R12-NZONE-SCHEMA 2d9479b7, #4908 at 5d8cfe4d, main 29be5a78), against the approved design at 78359e6f and the items carried to this group.

## A house without zone groups is unchanged

`ev/ungrouped_parity.py`: 900 houses, from the drawn installs and random plants, over one zone and two floors, no valve, one tank, two tanks and a slab around the valve, with wood heat, a second source, a combi store's flux and metered steps. Each runs a batch of three schedules, one schedule alone and one single step. Base and head give the same bits in 900 of 900. The old two-floor step and valve law are moved, not changed.

## The new step, checked apart from the branch's own tests

`ev/grouped_step.py`:

| Check | Result |
|---|---|
| Two floors stated as two groups against the older step, 120 houses, worst difference after 3 h | 0.59 K at 15-minute steps, 0.030 K at 1.5-minute steps; every layout converges |
| Heat into air and slabs less the loss, 240 houses of 1 to 32 groups | closes within 5.3e-13 kWh |
| The tanks' own balance, with refused heat and the second source booked | closes within 5.1e-15 kWh |
| A schedule stepped one step at a time against its row in a batch | equal to the last bit, 240 of 240 |
| Any group colder than every store and the outdoor air | none |
| A numerical warning | none, warnings run as errors |
| A full 12 h solve with 1, 3 and 8 equal groups, without and with a valve | the same objective for every number of groups, 16.00 and 23.05 |

The 0.59 K is the two methods' own error at a 15-minute step on two tanks. It falls to 0.008 K there at the short step.

## Read against the design

The implicit step, its masked slab terms, the coldest-zone floor, the wood tank's share, the coupling in the sub-step rule (`g (1/C_buf + 1/C_wood)`), the division order of the older law, the area share on internal gains and the first-group reading in `diagnosis.py` are as approved. The pipe drawing keeps the non-zone edges. Structure budgets only go down. No golden, claim or version file is touched.

## Notes

- Note: item dr2-1 names three users of `zone_bypasses_valve`. `source_lifts` and `metered_step` use it. `flow_meter.house_meter_refusal` still asks `two_zone_enabled and slab_fed_direct`, so a grouped house with a circuit around the valve would be allowed a house meter that `metered_step` then ignores. No settings page can create such a house yet. It is one line, to be taken with the merge below. Carry: dismissed: taken at this group's next head, where I read it.
- Note: `presets.derive_zone_groups` is not built. Nothing would call it yet, and an uncalled function turns `tests/structure.py` red, the reason Amendment 1 gives for its three. The body must say so. Carry: dismissed: the configuration group builds it with its caller.
- Note: `tests/features_model.py` conflicts with 1a9285d3 (#4908). The schema's newer head dba91e16 merges clean. I read that merge as a delta. Carry: dismissed: owed at the next head.
- Note: not run by me: the group's suites, the golden drift check, stress, the class counts and the mutation sites. Its seat reports stress 136 of 136 and a clean pre-check at this head. Carry: dismissed: owed by the gate, see `pending-ci`.
