import importlib.util as u, subprocess, sys
s=u.spec_from_file_location("typing_ruler","tests/typing_ruler.py"); m=u.module_from_spec(s); s.loader.exec_module(m)
L="x==1 \\\n    --hash=sha256:00\nhomeassistant==2026.11.3 \\\n    --hash=sha256:11\n"
C={"2026.12.2":"behind","2026.11.4":"behind","2027.1.0":"behind","2026.11.3":"ok","2026.11.2":"ok","2025.12.9":"ok","":"unread","2026.12.0b1":"unread","stable":"unread","2026.12":"unread"}
G={v:m.stable_pin_status(L,v)[0] for v in C}
N=m.stable_pin_status("x==1\n","2026.12.2")[0]
CLI=[subprocess.run([sys.executable,"tests/typing_ruler.py","--stable-ha",v],capture_output=True).returncode for v in ("9999.1.0","",m.lock_pins(m.LOCK.read_text())["homeassistant"])]
ok=G==C and N=="behind" and CLI==[1,0,0]
print("ok" if ok else "FAIL", G if not ok else "", N, CLI); sys.exit(0 if ok else 1)
