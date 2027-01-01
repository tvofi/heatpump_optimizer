import json,os
H=os.environ["HOME"]; F=json.load(open(H+"/FINDINGS.json"))
R="dev/audit/rounds/round13/D10/"
ren=f"bash {H}/rerun-D10-2/ren.sh"
def py(p,extra=""): return f"PYTHONPATH=tests/hastub python3 {R}{p}{extra}"
life=f"PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 {R}s2/repairs_lifecycle.py"
s3=f"PYTHONPATH=tests/hastub D10_MYPY_PY=/opt/hpo/venv-ha/bin/python $HOME/venv-ci/bin/python3 {R}s3/entry_attr_types.py"
J={
"D10-s2-01":{"run":life,"perturb":f"{ren} persistent_after_removal_perturbed persistent_after_removal '{life}'","metric":"persistent_after_removal"},
"D10-s2-02":{"run":life,"perturb":f"{ren} stale_after_feature_off_perturbed stale_after_feature_off '{life}'","null":f"{ren} control_freq_watchdog_left stale_after_feature_off '{life}'","metric":"stale_after_feature_off"},
"D10-s2-71":{"run":py("s2-twin/h_repair_issues.py"),"perturb":py("s2-twin/h_repair_issues.py"," --perturb=scope"),"metric":"bare_issue_id_sites"},
"D10-s2-72":{"run":py("s2-twin/h_repair_issues.py"),"perturb":py("s2-twin/h_repair_issues.py"," --perturb=keep-on-unload"),"metric":"unload_deleted_issues"},
"D10-s2-73":{"run":py("s2-twin/h_exception_translations.py"),"perturb":py("s2-twin/h_exception_translations.py"," --perturb=drop-msg"),"metric":"msg_and_tkey_calls"},
"D10-s2-74":{"run":py("s2-twin/h_entities_gold.py"),"perturb":py("s2-twin/h_entities_gold.py"," --perturb=fix-readme"),"metric":"sensor_header_delta"},
"D10-s2-75":{"run":py("s2-twin/h_docs_data_update.py"),"perturb":py("s2-twin/h_docs_data_update.py"," --perturb=document-cadence"),"metric":"undocumented_cadence_constants"},
"D10-s2-76":{"run":py("s2-twin/h_docs_examples.py"),"perturb":py("s2-twin/h_docs_examples.py"," --perturb=add-missing-links"),"metric":"missing_from_exchange"},
"D10-s3-01":{"run":s3,"metric":"untyped_entry_attributes"},
"D10-s3-71":{"run":py("s3-twin/platinum_strict_typing.py"),"perturb":py("s3-twin/platinum_strict_typing.py"," --perturb"),"metric":"manifest_reqs_missing_py_typed"},
}
for f in F: f["judge_batch"]={**J[f["id"]],"tolerance":"exact"}
json.dump(F,open(H+"/rerun-D10-2/INPUT.json","w"),indent=1)
