def _gate(inp):
    return min(30.0, inp.state.tank)


def desired(inp, duty, mode, dhw, space):
    if duty == "space" and mode != "heat":
        return PumpCommand(mode, _bounded(inp, "dhw_setpoint", _gate(inp)), space)
    if duty == "dhw" and mode != "dhw":
        return PumpCommand(mode, dhw, None)
    return PumpCommand(mode, dhw, space)
