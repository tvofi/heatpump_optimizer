# review of design/r13-message-path at b40ec0032e, second round
Done: delta read; restarts and Off windows run (rv/boot.py, rv/windows_fuzz.py).
Running: rv/floors.py (floors the solve holds under the payload's), rv/absent.py (absences).
So far: an event fired before Home Assistant has started reaches no automation and is marked told: a cold house is never told (boot.py).
