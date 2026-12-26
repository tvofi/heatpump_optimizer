"""Every temperature slot has a role or a reason in `setup_check`. The slots are taken from the setup forms and from `const`, not from a list here."""
from heatpump_optimizer import config_flow as F, const as C, setup_check as sc
listed = set(sc.ROLES) | set(sc.NOT_JUDGED)
forms = set()
for f in (*F._SETUP_FIELDS, *F._OPTION_FIELDS):
    if "'temperature'" in str(getattr(f.widget, "config", "")): forms.add(f.key)
print("form slots of a temperature:", len(forms), "| in the range table:", len(C.INPUT_PLAUSIBLE_RANGE_C))
print("without a rule or a reason:", sorted((forms | set(C.INPUT_PLAUSIBLE_RANGE_C)) - listed) or "none", "| in both tables:", sorted(set(sc.ROLES) & set(sc.NOT_JUDGED)) or "none")
