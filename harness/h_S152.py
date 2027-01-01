import harness, signal
from datetime import datetime
from zoneinfo import ZoneInfo
from heatpump_optimizer.dhw_schedule import hours_until_next_window
def stop(*a): raise TimeoutError
signal.signal(signal.SIGALRM, stop); signal.alarm(10)
try: print(hours_until_next_window(datetime(2026,3,29,0,30,tzinfo=ZoneInfo("Europe/Stockholm")),[(4.0,6.0)]))
except TimeoutError: print("still looping after 10 s")
