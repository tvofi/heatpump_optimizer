import subprocess, sys, os, pathlib
H="f276fe5af57a3b802e1c0808fd1bd6635d8e1c7c"
F="custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
M={
 "M1_openMenu_ignores_members": ("const index = members ? members[0] : SlotModel.indexAt(runs, at);","const index = SlotModel.indexAt(runs, at);"),
 "M2_group_delete_removes": ("if (wantsRemove && !(members && members.length > 1)) {","if (wantsRemove) {"),
 "M3_no_merge": ("    if (worst < 0) {\n      return items.map","    if (true) {\n      return items.map"),
 "M4_drag_first_member": ("let index = members ? members.reduce((a, m) => (off(m) < off(a) ? m : a)) : -1;","let index = members ? members[0] : -1;"),
 "M5_gap_flip": ("const q = gapL <= gapR ? worst - 1 : worst;","const q = gapL > gapR ? worst - 1 : worst;"),
 "M6_restoreFocus_index_only": ("targetMembers(d).includes(Number(index))","Number(d.index) === Number(index)"),
 "M7_row_pick_ignored": ("const which = picked.index === undefined ? index : Number(picked.index);","const which = index;"),
 "M8_drag_farthest": ("(off(m) < off(a) ? m : a)","(off(m) > off(a) ? m : a)"),
 "M5b_larger_gap": ("const q = gapL <= gapR ? worst - 1 : worst;","const q = gapL === Infinity || (gapR !== Infinity && gapL < gapR) ? worst : worst - 1;"),
 "M10_shared_label_singleton": ("const label = members.length > 1\n","const label = false\n"),
 "M11_editable_exists_guard": ("const editable = index >= 0 && !!runs[index] && runs[index].end > lo;","const editable = index >= 0 && runs[index].end > lo;"),
 "M12_rows_exists_guard": ("members.filter((m) => runs[m] && runs[m].end > lo)","members.filter((m) => runs[m].end > lo)"),
 "M9_rows_unfiltered_lo": ("members.filter((m) => runs[m] && runs[m].end > lo)","members.filter((m) => runs[m])"),
}
name=sys.argv[1]; d=pathlib.Path(os.environ["HOME"])/"mut"/name
d.mkdir(parents=True, exist_ok=True)
subprocess.run(f"git -C /home/user/heatpump_optimizer archive {H} | tar -x -C {d}", shell=True, check=True)
p=d/F; s=p.read_text(); a,b=M[name]
assert s.count(a)==1, (name, s.count(a))
p.write_text(s.replace(a,b))
r=subprocess.run(["node","tests/card.mjs"],cwd=d,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"})
out=r.stdout+r.stderr
fails=[l for l in out.splitlines() if "FAIL" in l][:4]
(pathlib.Path(os.environ["HOME"])/"mut"/(name+".log")).write_text(out)
print(f"RESULT {name}: {'KILLED' if r.returncode else 'SURVIVED'} rc={r.returncode} :: "+" | ".join(fails))
