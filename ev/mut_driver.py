import subprocess, sys, pathlib
P="custom_components/heatpump_optimizer/assistant_flow.py"
C="custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
M=[
 (P,"M1 preselection-equivalence deleted","    if answer and entity == sole_entity:\n        entity = \"\"\n",""),
 (P,"M2 no_source -> None (silent)","        return answer, entity, \"assistant_no_source\"","        return answer, entity, None"),
 (P,"M3 sole: len==1 -> any","return ids[0] if len(ids) == 1 else None","return ids[0] if ids else None"),
 (P,"M4 suggested_value dropped","description={\"suggested_value\": sole}","description={}"),
 (P,"M5 service guard deleted","    if not hass.services.has_service(AI_TASK_DOMAIN, AI_TASK_SERVICE_GENERATE_DATA):\n        return []\n",""),
 (P,"M6 old menu return restored","        if source_err:\n            return await self._render_assistant_export(ctx, errors={\"base\": source_err})","        if source_err == \"assistant_no_source\":\n            return await self._parent_menu(\"assistant\")\n        if source_err:\n            return await self._render_assistant_export(ctx, errors={\"base\": source_err})"),
 (P,"M7 capability filter dropped","        if int(state.attributes.get(\"supported_features\") or 0) & AI_TASK_FEATURE_GENERATE_DATA\n",""),
 (C,"J1 busy guard deleted","    if (host._asstBusy) return;\n",""),
 (C,"J2 scrollIntoView deleted","if (st && typeof st.scrollIntoView === \"function\") st.scrollIntoView({ block: \"start\", behavior: \"smooth\" });",""),
 (C,"J3 status back below table","      <div class=\"asst-status\" role=\"status\">${esc(host._asstStatus || \"\")}</div>\n      ${table}${refBlock}${unchBlock}","      ${table}${refBlock}${unchBlock}\n      <div class=\"asst-status\" role=\"status\">${esc(host._asstStatus || \"\")}</div>"),
 (C,"J4 none_usable deleted","  if (ref) return L(\"setup.assistant_none_usable\", { m: ref });\n",""),
 (C,"J5 unchanged/no_items swapped","return n(\"unchanged\") ? L(\"setup.assistant_empty\") : L(\"setup.assistant_no_items\");","return n(\"unchanged\") ? L(\"setup.assistant_no_items\") : L(\"setup.assistant_empty\");"),
 (C,"J6 busy||off -> off","${busy || off ? ' disabled=\"\"' : \"\"}","${off ? ' disabled=\"\"' : \"\"}"),
 (C,"J7 select not disabled while busy","<select class=\"asst-ai-entity\"${busy ? ' disabled=\"\"' : \"\"}>","<select class=\"asst-ai-entity\">"),
 (C,"J8 result_refused branch -> result","return ref ? L(\"setup.assistant_result_refused\", { n: acc, m: ref }) : L(\"setup.assistant_result\", { n: acc });","return L(\"setup.assistant_result\", { n: acc });"),
]
for f,name,a,b in M:
    p=pathlib.Path(f); s=p.read_text()
    if s.count(a)!=1: print(f"{name}: SITE-NOT-UNIQUE count={s.count(a)}"); continue
    p.write_text(s.replace(a,b))
    try:
        cmd=["python3","tests/assistant.py"] if f==P else ["node","tests/card.mjs"]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
        fails=[l.strip() for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l][:3]
        print(f"{name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | {fails}")
    except subprocess.TimeoutExpired: print(f"{name}: TIMEOUT (KILLED by hang)")
    finally: p.write_text(s)
