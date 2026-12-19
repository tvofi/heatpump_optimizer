import logging, sys, runpy, os
os.chdir("/home/user/wt-v-k3-1")
class H(logging.Handler):
    def emit(self, r):
        m = r.getMessage()
        if any(s in m.lower() for s in ("house heat loss","heat counter span","residual")):
            print("LOG", m[:200])
h = H(); logging.getLogger("custom_components.heatpump_optimizer").addHandler(h)
for n in ("heatpump_optimizer", "custom_components.heatpump_optimizer"):
    logging.getLogger(n).setLevel(logging.DEBUG); logging.getLogger(n).addHandler(h)
sys.argv = ["x"]
runpy.run_path("dev/audit/rounds/round12/D12/k3_C_unseen_charge.py", run_name="__main__")
