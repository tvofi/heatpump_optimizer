RIC (reintake coordinator, cloud) state 2026-12-06T19:00Z
- RV-D3 not returned; watching handoff/audit-r11-reverify-D3. Main unreachable by SendMessage (no peers).
- judge-b2 brief drafted: brief.tmpl (@D3SHA@ = RV-D3 return commit, @HEAD@ = c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, verifier's head).
- On return: fill, publish via tools/audit/seat/cloud_dispatch.py --role probe --topic reintake-r11-judge-b2 --publish; main fires the PAYLOAD.
