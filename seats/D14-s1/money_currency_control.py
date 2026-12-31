"""D14-s1: P8 currency half, with a perturbation that moves at this tree (the committed detector's own is a no-op here).
Metric: money_seams, as dev/audit/harnesses/r11_money_currency_precedence.py defines it (that harness is run unchanged).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/money_currency_control.py [--perturb] [--instance HUF]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: money_seams=0; --perturb: >0 (exact).
Hooked: currency:figure_currency as config_flow binds it. Perturbation (in memory): config_flow resolves the instance currency first.
Machine: box B7. Counts only.
"""
import hdr, sys, runpy
from heatpump_optimizer import config_flow as cf, currency as cur
if "--perturb" in sys.argv:
    sys.argv.remove("--perturb"); n = 0
    for k, v in list(vars(cf).items()):
        if v is cur.figure_currency: setattr(cf, k, lambda hass, *a, **kw: cur.resolve_currency(hass)); n += 1
    print("patched", n)
runpy.run_path("dev/audit/harnesses/r11_money_currency_precedence.py", run_name="__main__")
