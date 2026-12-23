"""Probe format. PROBES maps a name to a callable returning (ok, result): ok is whether production agrees."""
from custom_components.heatpump_optimizer import const


def price_vat_default():
    return const.DEFAULT_PRICE_VAT == 25.0, f"DEFAULT_PRICE_VAT={const.DEFAULT_PRICE_VAT}"


PROBES = {"price_vat_default": price_vat_default}
