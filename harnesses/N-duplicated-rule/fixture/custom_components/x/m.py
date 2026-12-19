def _capped(value, cap):
    return min(value, cap) if cap is not None else value


def soc(stored, usable):
    if usable <= 1e-9:
        return 0.0
    return min(1.0, stored / usable)


def plan(values, caps):
    return [_capped(v, caps.get(k)) for k, v in values.items()]
