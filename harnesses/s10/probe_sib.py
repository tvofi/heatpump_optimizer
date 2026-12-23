import sys, logging; from pathlib import Path
logging.disable(logging.CRITICAL)
H0=Path(__file__).resolve().parent.parent
sys.path[:0]=["tests/hastub","tests","custom_components",str(H0/"s8"),str(H0/"s9"),str(H0/"s11")]
import sv_check as V, check as D, h as H
for n in "c_max_temp c_off_mode_write c_observe_mode_write c_off_writes c_low_limit c_low_limit_only c_rated_cap c_dhw_30 c_backup c_disinfect_attr c_recovery c_factory c_solve_recent c_retry c_offstep c_currency c_lower_page c_fault".split():
    try: print("V",n,*getattr(V,n)())
    except Exception as e: print("V",n,"ERR",repr(e))
for n in "c_min15 c_wood c_wood_tank c_register c_dhw_windows c_min_lift c_tiles c_sweep_dhw c_fuse_sensor c_freq_watchdog c_readback c_retry_day c_fee_tenths c_cooling5 c_house_mass".split():
    try: print("D",n,*getattr(D,n)())
    except Exception as e: print("D",n,"ERR",repr(e))
for n in "economy_never_below_15 blocked_days fault_manual_off_within_minute mode_read_only_unless_control".split():
    try: print("H",n,*H.CHECKS[n]())
    except Exception as e: print("H",n,"ERR",repr(e))
for m in (19.0,14.0):
    print("window", m, H.bands(m,"auto",True), H.bands(m,"auto",False))
