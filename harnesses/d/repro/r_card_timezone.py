"""The card decides 'is this step inside a hot-water window' on the browser's clock; the plan uses Home
Assistant's. Exit 1 on fault (browser in Europe/London, server Europe/Stockholm); --control: same zone.
Run from the repository root."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
zone = "Europe/Stockholm" if "--control" in sys.argv else "Europe/London"
js = ("const c=require(process.argv[1]+'/card_fns.js');"
      "console.log(c.clockInDemandWindow('2026-01-19T06:30:00+01:00', c.parseWindows('06:00-08:00')))")
card = subprocess.run(["node", "-e", js, HERE], env={**os.environ, "TZ": zone}, capture_output=True,
                      text=True, check=True).stdout.strip()
print(f"06:30 server time, window 06:00-08:00: server in window=True, card ({zone}) in window={card}")
sys.exit(int(card != "true"))
