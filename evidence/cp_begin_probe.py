import sys
sys.path[:0]=["tests/hastub","custom_components","tests"]
import plants as P
sid=P._cp_sid
H=sid.HousePlant
a=P._cp_begin(H(ua=1e-6, capacity=4.0, gains=0.3))[:2]
b=P._cp_begin(H(ua=0.12, capacity=1e-6, gains=0.3))[:2]
F=H(ua=0.02, capacity=0.3, gains=0.3, slab_mass=0.05, slab_transfer=0.24)
c=P._cp_begin(F, cop=0.05, kind="probe")[2]
print("fit1",a,"fit2",b,"probe",c, "check1", a==(True,1.5) and b==(True,1.5), "check2", c==sid.PHASE_ABORTED)
