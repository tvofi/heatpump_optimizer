"""m5_level.py with the reviewer's variants of `final`: what the pump does in its first minutes teaches the offset nothing."""
import sys
import m5_level as m5
base_law = m5.LAWS["final"]
def variant(minutes, still):
    """No learning for ``minutes`` after a compressor start; ``still``: nor from the stop of a run that short."""
    def law(held, inp, now, base, on):
        pa, st = m5.arms.pa, held.__dict__
        power = pa.finite_float(inp.measured_power_kw)
        running = power is not None and power >= pa.ran_kw(inp)
        if running and not st.get("_ran"):
            st["_since"] = now
        young = "_since" in st and pa.utc_elapsed_seconds(now, st["_since"]) < minutes * 60
        st["_ran"] = running
        was = st.get("_offset", 0.0)
        out = base_law(held, inp, now, base, on)
        if young and (running or still):
            st["_offset"] = was
        return out
    return law
m5.LAWS.update(young5=variant(5, False), young5s=variant(5, True))
if __name__ == "__main__":
    sys.exit(m5.main())
