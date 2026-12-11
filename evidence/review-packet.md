# Review packet #4211
head: 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3
base: a5dbe3d3a034ea81adbedcbfd967bed407465dd1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
CodeQL id=149478868770 success
arch-score / arch-score id=149596802080 success
budget-raise-gate / budget-raise-gate id=149596754682 success
cancel-superseded id=149596813388 success
codeql id=149596754567 skipped
codeql / Analyze (actions) id=149596739656 success
codeql / Analyze (javascript-typescript) id=149596739463 success
codeql / Analyze (python) id=149596740652 success
gate id=149596752639 queued
governance id=149596754463 skipped
governance / env-matrix id=149596740800 success
governance / instrument-self-tests id=149596739631 success
governance / policy-docs id=149596803185 success
governance / record id=149596739955 skipped
governance / wave-script id=149596739635 success
hassfest id=149596754608 skipped
hassfest / hassfest id=149596739994 success
kernel-points id=149596754299 skipped
pr-contract id=149596755662 skipped
prelude id=149596753680 success
tests id=149596754922 skipped
tests / arch-instrument id=149596740984 success
tests / briefs id=149596739451 success
tests / browser id=149596740822 success
tests / claims-autofix id=149596742876 skipped
tests / closure-scope id=149596739568 success
tests / closures id=149596738093 queued
tests / coverage id=149596741532 success
tests / coverage-ratchet id=149596741424 success
tests / fast (3.14, 1/4) id=149596741094 success
tests / fast (3.14, 2/4) id=149596743046 success
tests / fast (3.14, 3/4) id=149596741162 success
tests / fast (3.14, 4/4) id=149596740861 success
tests / graders-head-copy id=149596741355 success
tests / lane-proofs id=149596742747 success
tests / mutation id=149596739734 success
tests / mutation-autofix id=149596741873 skipped
tests / mutation-pins id=149596743464 skipped
tests / nightly-ha id=149596741353 skipped
tests / nightly-status id=149596737116 queued
tests / replay id=149596741021 skipped
tests / typing id=149596741165 success
validate id=149596840749 skipped
validate / validate-hacs id=149596828242 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4211's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE stale tree: 975a8ee04d5b1af875da5977324c4a514c3180da lacks origin/main faedc1c7cf8d660f5900faee71f22c4015e18f80; roster read at origin/main
NOTE body item 5250f531: dismissed:built in this pull request.
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 513331e0b9
             `tests/closure.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  ok         tools/audit/seat/verify_eight.py
             `tools/audit/seat/verify_eight.py` is in the tree at this head

FIGURES: 8 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/topology.py b/custom_components/heatpump_optimizer/topology.py
index 6dddb32cfa..58c243ad28 100644
--- a/custom_components/heatpump_optimizer/topology.py
+++ b/custom_components/heatpump_optimizer/topology.py
@@ -583,14 +583,16 @@ def _positional(layout: Layout) -> Layout:
 
 
 def _slot_labels(p: ThermalParameters, zone_emitters: Mapping[str, str | None]) -> dict[str, str]:
-    """The slots titled by what their probe measures on this install.
-
-    The floor-loop return probe is drawn in the lower-zone box and sits on
-    that zone's emitter loop, so a radiator answer names it as such. A buffer
-    the model does not run as a store is the system's water, and its probe is
-    titled by that role, as the card titles the box (R11 D12 G6).
+    """Every slot's title on this install, by what its probe measures.
+
+    The one table each published row naming a slot reads: the setup
+    diagram's slots and the sensor advisor's candidates. The floor-loop
+    return probe is drawn in the lower-zone box and sits on that zone's
+    emitter loop, so a radiator answer names it as such. A buffer the model
+    does not run as a store is the system's water, and its probe is titled
+    by that role, as the card titles the box (R11 D12 G6).
     """
-    labels = {}
+    labels = {key: label for key, _place, label, _domains, _class in _SLOTS}
     if zone_emitters["lower_zone"] == "radiators":
         labels[CONF_FLOOR_RETURN_TEMP_ENTITY] = "Radiator loop return"
     if not p.buffer_is_store:
@@ -1310,10 +1312,8 @@ def rank_sensor_advisor(
             *buffer_cooling_rate_bounds(params.buffer_tank_volume),
         ),
     }
-    labels = {
-        key: _tr(label, language)
-        for key, _place, label, _domains, _class in _SLOTS
-    }
+    titles = _slot_labels(params, _zone_emitters(config, two_zone=params.two_zone_enabled))
+    labels = {key: _tr(title, language) for key, title in titles.items()}
     rows: list[SensorAdvisorRow] = []
     for key in candidates:
         lane = lanes.get(key)
diff --git a/dev/programme/delivery/4211.md b/dev/programme/delivery/4211.md
new file mode 100644
index 0000000000..235d21e909
--- /dev/null
+++ b/dev/programme/delivery/4211.md
@@ -0,0 +1 @@
+- [#4211](https://github.com/tvofi/heatpump_optimizer/pull/4211) — **open**, R11-D12-BUFFER-LABEL-P2: name a non-store buffer by what it is (R11-D12-BUFFER-LABEL-P2)
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 6297e58e24..03050f4ab9 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -3637,5 +3637,67 @@ R.check(
     f"{_pt_buf_bad[:4]} stores={sorted(_pt_stores)}",
 )
 
+# Every published row naming a slot names it as the setup diagram does: the
+# sensor advisor's candidates and the gap ranking's rows carry a label the
+# card shows (R11-D12-BUFFER-LABEL-P2). The census drives each publisher over
+# buffer size x valve x zones x lower emitter answer x language. A slot the
+# diagram does not draw (one zone's floor-loop return) keeps its _SLOTS title.
+# Preconditions: every row reached both role-named probes in both answers, so
+# a publisher that stops offering one refuses here. The functions reading a
+# title out of _SLOTS are the ones this census drives (rank_sensor_advisor
+# through _slot_labels), so a new reader refuses here too.
+import ast as _pt_ast  # noqa: E402
+_pt_title_readers = sorted(
+    _f.name for _f in _pt_ast.walk(_pt_ast.parse(open(_pt_topo.__file__, encoding="utf-8").read()))
+    if isinstance(_f, _pt_ast.FunctionDef) and any(
+        isinstance(_c, _pt_ast.comprehension) and getattr(_c.iter, "id", None) == "_SLOTS"
+        and isinstance(_c.target, _pt_ast.Tuple) and not _c.target.elts[2].id.startswith("_")
+        for _c in _pt_ast.walk(_f)))
+R.check("slot names: the functions reading a slot title from _SLOTS are the census's",
+        _pt_title_readers == ["_slot_labels", "describe_setup", "rank_sensor_gaps"],
+        str(_pt_title_readers))
+_pt_role_keys = (_pt_const.CONF_BUFFER_TANK_TEMP_ENTITY, _pt_const.CONF_FLOOR_RETURN_TEMP_ENTITY)
+_pt_loop_want = {
+    "en": ("Floor loop return", "Radiator loop return"),
+    "sv": ("Golvslingans retur", "Radiatorkretsens retur"),
+    "de": ("Fußbodenkreis-Rücklauf", "Heizkörperkreis-Rücklauf"),
+}
+_pt_pub_bad, _pt_pub_n, _pt_pub_seen = [], 0, set()
+for _pt_vol in (20.0, 750.0):
+    for _pt_valve in ("none", "manual"):
+        for _pt_two in ("off", "on"):
+            for _pt_lo in (None, "floor", "radiators"):
+                for _pt_lang, _pt_w in _pt_buf_want.items():
+                    _pt_cfg = {"buffer_tank_volume": _pt_vol, "mixing_valve_mode": _pt_valve,
+                               _pt_const.CONF_TWO_ZONE_MODE: _pt_two}
+                    if _pt_lo is not None:
+                        _pt_cfg[_pt_const.CONF_LOWER_EMITTER] = _pt_lo
+                    _pt_d = _pt_topo.describe_setup(_pt_cfg, _pt_lang)
+                    _pt_store = _pt_d["buffer"]["is_store"]
+                    _pt_radiator = _pt_two == "on" and _pt_lo == "radiators"
+                    _pt_want = {k: _pt_topo._tr(lab, _pt_lang) for k, _p, lab, _dm, _c in _pt_topo._SLOTS}
+                    _pt_want.update({s["key"]: s["label"] for s in _pt_d["slots"]})
+                    _pt_rows = [("advisor", r) for r in
+                                _pt_topo.rank_sensor_advisor(_pt_cfg, language=_pt_lang)["candidates"]]
+                    _pt_rows += [("gaps", r) for r in _pt_d["sensor_gaps"]]
+                    _pt_pub_n += 1
+                    for _pt_src, _pt_r in _pt_rows:
+                        if _pt_r["label"] != _pt_want.get(_pt_r["key"], _pt_r["key"]):
+                            _pt_pub_bad.append((_pt_src, _pt_r["key"], _pt_r["label"], _pt_vol,
+                                                _pt_valve, _pt_two, _pt_lo, _pt_lang))
+                        if _pt_r["key"] == _pt_role_keys[0]:
+                            _pt_pub_seen.add(("buffer", _pt_store, _pt_r["label"]
+                                              == _pt_w[0 if not _pt_store else 1]))
+                        if _pt_r["key"] == _pt_role_keys[1]:
+                            _pt_pub_seen.add(("loop", _pt_radiator, _pt_r["label"]
+                                              == _pt_loop_want[_pt_lang][_pt_radiator]))
+R.check(
+    f"slot names: the advisor and gap rows name each slot as the diagram does ({_pt_pub_n} rows)",
+    _pt_pub_n == 72 and not _pt_pub_bad
+    and _pt_pub_seen == {("buffer", False, True), ("buffer", True, True),
+                         ("loop", False, True), ("loop", True, True)},
+    f"{_pt_pub_bad[:4]} seen={sorted(_pt_pub_seen)}",
+)
+
 
 sys.exit(R.close("FEATURE CHECKS (surface)"))
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index f82c340f53..4104551ddc 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,17 @@
 # v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+# R11-D12-BUFFER-LABEL-P2: the sensor advisor names the buffer probe's
+# candidate "System water temperature", not "Buffer tank temperature", for a
+# buffer the model does not run as a store (each of these five installs'
+# default buffer) -- the sensor_advisor candidates[*].label leaf, text only;
+# no plan value moves.
+#
+coord_all_features  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
+coord_dhw  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
+coord_grid_fee  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
+coord_minimal  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
+coord_two_zone  # sensor_advisor candidates[*].label for the buffer probe, Buffer tank temperature -> System water temperature (R11-D12-BUFFER-LABEL-P2)
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
