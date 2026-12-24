"""D17-k1-D2: a selected DSO product rewrites its fields on every grid_fees save, discarding edits.

Run (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/D/dso_product_reapply.py [--fix]

Documented effect: "Selecting a product writes transfer-fee rules and peak-tariff
fields you can still edit" (strings.json options.step.grid_fees.data_description.dso_product);
"You can still edit the generated text" (docs/configuration.md, Transfer fees and contract).
Metric: over E user edits made through the options flow after a product was
selected -- each the way a user makes it, the grid_fees form re-submitted with
its shown defaults (the product still shown as selected) plus one changed field,
or a field changed on the Grid peak tariff page followed by a later grid_fees
save that changes only the contract price -- the count whose edited value is not
what the entry stores afterwards (`edits_lost`). Count key: the stored
`entry.options` value read after the save, compared with the edited value.
Null control: the same edits with the product set to "none" first; expected 0.
Instrumented: heatpump_optimizer.config_flow HeatPumpOptimizerOptionsFlow.async_step_grid_fees /
async_step_grid, heatpump_optimizer.grid_fee:apply_catalog via config_flow._apply_dso_catalog.
Perturbation (--fix): apply_catalog answers None when the submitted product equals
the product already stored (in memory: the catalog writes on selection only);
expected edits_lost=0 and the first selection still writes (selection_writes=2/2).
Expected at baseline 20d2f3a9: edits_lost=6/6, null 0/6, selection_writes=2/2 (exact counts).
Machine: the audit sandbox (Linux x86_64), Python 3.14.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
from heatpump_optimizer import grid_fee  # noqa: E402

FIX = "--fix" in sys.argv
_STORED = {"product": None}
if FIX:
    _orig = grid_fee.apply_catalog

    def _on_selection_only(product_id):
        if product_id is not None and product_id == _STORED["product"]:
            return None
        return _orig(product_id)
    grid_fee.apply_catalog = _on_selection_only

PRODUCTS = ["ellevio_villa_effekt_2026", "goteborg_energi_effekt_2026"]
# (page, field, edited value) -- every edit a documented field of the two pages
EDITS = [
    ("grid_fees", "grid_fee_rules", "= 0.07\nNov-Mar Mon-Fri 06:00-22:00 = 0.30"),
    ("grid", "peak_tariff_price_per_kw", 60.0),
    ("grid", "peak_tariff_hours", "07:00-19:00"),
]


def select(product):
    flow, entry, _ = C.options_flow(entry_id="dso")
    C.submit(flow, "grid_fees", None)
    C.submit(flow, "grid_fees", {"dso_product": product, "after_save": "menu"})
    return dict(entry.options)


def edit(opts, page, field, value):
    """The user edits ``field`` on ``page``; then (for the grid page) saves grid_fees changing only the contract price."""
    flow, entry, _ = C.options_flow(opts, entry_id="dso")
    _STORED["product"] = entry.options.get("dso_product")
    shown = C.form_defaults(C.submit(flow, page, None))
    answers = {k: v for k, v in shown.items() if v is not None}
    answers.update({field: value, "after_save": "menu"})
    res = C.submit(flow, page, answers)
    assert not res.get("errors"), res
    if page == "grid":
        flow, entry2, _ = C.options_flow(dict(entry.options), entry_id="dso")
        _STORED["product"] = entry2.options.get("dso_product")
        shown = C.form_defaults(C.submit(flow, "grid_fees", None))
        answers = {k: v for k, v in shown.items() if v is not None}
        answers.update({"contract_fixed_price": 1.25, "after_save": "menu"})
        res = C.submit(flow, "grid_fees", answers)
        assert not res.get("errors"), res
        entry = entry2
    return entry.options.get(field)


lost = null_lost = total = writes = 0
for product in PRODUCTS:
    _STORED["product"] = None
    opts = select(product)
    if opts.get("grid_fee_rules") == grid_fee.SWEDEN_CATALOG[product]["grid_fee_rules"] and opts.get("peak_tariff_enabled"):
        writes += 1
    none_opts = {**opts, "dso_product": "none"}
    for page, field, value in EDITS:
        total += 1
        got = edit(opts, page, field, value)
        got_null = edit(none_opts, page, field, value)
        lost += got != value
        null_lost += got_null != value
        print(f"  {product:28} {page:9} {field:26} edited={value!r:42} stored={got!r:42} null_stored={got_null!r}")

print(f"RESULT edits_lost={lost}/{total} count")
print(f"RESULT null_edits_lost={null_lost}/{total} count")
print(f"RESULT selection_writes={writes}/{len(PRODUCTS)} count")
print(f"RESULT perturbation={'fix' if FIX else 'none'}")
C.footer()
