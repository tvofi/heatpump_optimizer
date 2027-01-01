"""Largest difference of one-zone step fields (run in each arm; compare rounded at 1e-10)."""
import runpy,sys
sys.argv=["x","9"]
runpy.run_path(__file__.replace("h_S583.py","h_zonefuzz.py"))
