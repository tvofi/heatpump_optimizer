Design review: revise bbd54dbc63a3a5e73cfd73091604e0239f040eea class-open: two wall-clock gates with the same step-back fault are in no list, and the move to `finite_float` admits numeric text at three sites without saying so

- **Reviewed:** revision 1, `design.md`, `proto/probe.py` and `proto/shape.patch`, against `origin/main` `8627b00d1a`. Main moved to `9737753e8f` during the review; no file under `custom_components/` changed.
- **Finding texts:** `f6b271e88e`, and the newer tip `270ae5a772` of the same ref.
- **Token count:** not reported by the harness.

The shape is sound and all four findings are fixed by it. Both revise points are about what the note leaves unsaid. The first may add a line of code per site, the second needs a sentence or a guard. Paths without a directory are under `custom_components/heatpump_optimizer/`.

## Revise points

1. **`class-open`, "Sibling sites".** The note says the fade shape is the only site and adds `open_meteo._should_refresh` as "the same step-back fault in the same file". That fault is an elapsed time on a wall clock that is not bounded at zero. The grep `1(\.0)? - .*elapsed` cannot find it in another form. Two more sites have it, measured at main:

   | site | clock set back | today |
   |---|---|---|
   | `early_cutoff.py:209` `allow_on`, `now - held.cut_at >= MIN_OFF` | 60 min, and one day | a plain plan step stays refused; it is refused until the clock passes the cut plus 10 min, so a step back of an hour holds the pump off for about 70 min |
   | `sysid.py:1388` `_probe_waits`, `(now_s - since) / 86400.0 >= wait` | one day | refused, and the reason shown reads "ran -1.0 days ago" |

   Null control: `allow_on` refuses at 0 min and allows at 10 min; `_probe_waits` refuses at 1 day and allows at 7.
   A search also lists candidates that this review did not run: `duty_ledger.py:124`, `sysid.py:1444`, `supply_hold.py:310`, `pump_arbiter.py:1538` and `notifier.py:242`.
   Fix wanted: a command that finds the class (elapsed time on a wall clock compared with a window), then for each site it finds either cover it, or say why it is out of scope and name the group that carries it. No text of this group names these sites, so a carry to R12-CLASS-CLOSE-PRODUCT is acceptable. Silence is not.
   Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-step-back-siblings)

2. **`product-tradeoff-regression`, "Shape", D7-s3-05.** The finding asks for one change: refuse booleans. `finite_float` also accepts numeric text and numpy scalars, which `_fold_away`, `dhw_inlet_reference` and the step in `_on_grid` refuse today. Measured with the value `"20"`:

   | site | main | spike |
   |---|---|---|
   | `_fold_away`, `min_temperature` | not folded | folded to the away target |
   | `dhw_inlet_reference` | 10.0, the mean | 20.0 |
   | `_on_grid`, step | value unsnapped | snapped to 20.0 |

   `np.float32(20)` and `np.int64(20)` change the same way. The note's invariants mention numeric text only for the weather parser, and the null-control line for `features_inputs.py` says only "real numbers unchanged". No writer in the tree was found that delivers text or such a scalar: `min_temperature` is parsed by `entry_config.py:258`, and the inlet is a float or None. So this is a contract change and not a fault seen today.
   Fix wanted: name the change and why it moves with the finding, state its reachability as is done for D1-s2-79, and pin the chosen answer for `"20"` at the three sites. Or keep text refused there.
   Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-numeric-text)

## Decisions, not revise points

- `decision: orchestrator`, the roster row's `files`. The designer's request is right. D7-s3-05 names `coordinator.py`, `thermal_model.py` and `config_flow.py` as its seams and cannot be built without them. The row should gain these, `tests/features.py`, the four test files and `dev/audit/config/class_ratchet.json`. `payload.py`, `replay_doc.py`, `assistant.py` and `tests/finite_boundary.py` are needed only for the unbuilt findings. If point 1 is covered in place, `early_cutoff.py` and `sysid.py` join.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-roster-files)
- `decision: orchestrator`, the four unbuilt findings. D1-s3-05, D1-s3-08, D1-s3-77 and D1-s3-83 have no section at `f6b271e88e` and none at `270ae5a772`, so leaving them unbuilt follows the roster brief. Rule whether the group goes ahead with four of eight or waits for the texts.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-unbuilt-four)

## Checked and held

- **The findings.** `proto/probe.py` gives the note's figures at main, on main with the patch, and at `ff96729efb` with and without it:

  | finding | before | after | null |
  |---|---|---|---|
  | D1-s2-10, confidence after -60 min | 1.6667 | 1.0 | 1.0 at 0 min, 0.6667 at 30 min |
  | D1-s2-79, summed error | 120 min | 0 | 60 min in January |
  | D1-s3-84, booleans kept | 2 | 0 | `["1.5", "2"]` keeps 2 |
  | D7-s3-05, checks that accept a boolean | 4 | 0 | `("5", 5)`, `(5, 5.0)`, `(True, True)` stay true |

- **Class counts.** `p1_nonfinite_input.py` flags 38, then 34, at main; 75, then 71, on the stack.
- **Owner.** `const.finite_float` and `drift.utc_instant` own the two rules and no second owner appears. `last_active` is read and written only in `external_heat.py` and is not stored, so the restart adds no foreign write path.
- **Setup matrix.** The null control holds: `golden.py` on the patched tree against main finds no drift in 57 scenarios. The live inlet is a float or None, so its two rows hold, apart from the text case in point 2.
- **Suites on the patched tree.** `open_meteo.py`, `config_flow_steps.py`, `features_inputs.py`, `finite_boundary.py` and `dst_checks.py` pass, as they do at main. `structure.py` exits 2 only for `class_excess_loc` 16306 to 16305, so no budget is raised.
- **Not finished here.** `features.py` and `entities.py` hit this review's limit of 15 min per script. Until then `features.py` showed one failure, the `R9-F2.2 D9-s1-71` counter the note names, with `isfinite` at 0. Of `entities.py` this review has no result.
- **Stack.** The patch applies to `ff96729efb`, `b7adcdb326`, `ca6960e5ec` and to the present heads in the notes below.
- **Sibling designs.** No other `design/*` note proposes to change one of the changed functions. The inputs-freshness design changes `_dhw_inlet_c`, which calls `age_of` and not these.
- **Cost.** Six production files with small hunks fit size L.

## Notes for the fixer

- `_same_setting` has two more users than the five calls traced. `config_flow.py:4035` hands it to the assistant flow, which uses it in `_revalidate_items` and `_kept_review_changes`. With a stored `1` and a posted `True`, the review drops the answer today and keeps it on the spike; `(5, "5")` is dropped on both. That is the effect the note describes for the other calls. Add it to the trace and pin one pair.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-assistant-tail)
- The matrix has no row for the options and assistant forms, which `_same_setting` and `_on_grid` reach. Add one with the unchanged pairs as its null control.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-forms-row)
- The stack has moved: `handoff/r12-merge3-4809` is at `b78926586b`, and `handoff/r12-fix-4855-m1` and `handoff/r12-fix-4854-rebuild3` are both at `b1ba6677b1`. Read the class counts again there.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-stack-heads)
- `_on_grid` with a NaN step raises ValueError at main and returns the value unsnapped on the spike. Pin it beside the boolean.
  Carry: R12-MOVE-M1-INPUT-BOUNDARY (item m1-grid-nan)
