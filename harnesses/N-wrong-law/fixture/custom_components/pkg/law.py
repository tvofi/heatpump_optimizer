LOSS = 1.5
def derate(duty):
    """``1 - duty x LOSS``, bounded to [0.55, 1]."""
    return min(1.0, max(0.55, 1.0 - float(duty) * LOSS))
def mix(v, t, t_in, t_mix):
    """``V * (T - T_in) / (T_mix - T_in)`` in words the code does not use."""
    return v * (t - t_in) / (t_mix - t_in)
