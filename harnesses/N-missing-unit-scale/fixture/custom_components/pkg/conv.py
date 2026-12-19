PRICE_MINOR_UNITS = frozenset({"cent"})
ENERGY_UNIT_TO_KWH = {"kWh": 1.0, "Wh": 0.001}
def to_kwh(value, unit):
    factor = ENERGY_UNIT_TO_KWH.get(unit)
    return None if factor is None else value * factor
def price(value, money):
    if money in PRICE_MINOR_UNITS:
        return value / 100.0
    return value
