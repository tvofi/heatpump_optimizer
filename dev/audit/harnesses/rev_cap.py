"""m5_level.py with a pump that its own controller limits (night limit, cold, a utility cap) for minutes 0 to CAP_MIN of the row."""
import os, sys
import m5_level as m5
m4 = m5.solve.m4
LIMIT_MIN, SHARE = int(os.environ.get("CAP_MIN", 180)), float(os.environ.get("CAP_SHARE", 0.3))
plain = m4.Pump._sub
def _sub(self, dt):
    plain(self, dt)
    if self.run and len(self.log) <= LIMIT_MIN:
        self.s = min(self.s, m4.F_KW + SHARE * (m4.P_KW - m4.F_KW))
m4.Pump._sub = _sub
if __name__ == "__main__":
    sys.exit(m5.main())
