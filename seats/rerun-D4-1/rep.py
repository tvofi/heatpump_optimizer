import json,os
rows={r["id"]:r for r in json.load(open("rows.json"))}
br=" Browser: installed Playwright 1.63.0 (chromium 1243) via NODE_PATH; the finder's 1.66.1 browser build is not on this box."
def R(i,rep,exp,got,tol,pert,pv,null,nv,loo,cmd,note,load=None):
    r=rows[i]
    return {"id":i,"reproduced":rep,"expected":exp,"got":got,"tolerance":tol,"perturbation":pert,"perturbed":pv,"null":null,"null_value":nv,"leave_one_out":loo,
    "load1":load or r["load1"],"thread_factor":r["thread_factor"],"how":"hand","command":cmd,"note":note}
S="node dev/audit/rounds/round13/D4/s1/";T="node dev/audit/rounds/round13/D4/s1-twin/"
out=[
R("D4-s1-01","yes",80,80,"0","moved",3,"holds","cut_en=0, cut_fi=0","drop da(20)=60, de(22)=58, sv(20)=60, nb(18)=62, en=80, fi=80; most favourable dropped 58",S+"slot_cuts.mjs [--perturb]","Rows 186; cut da 20, de 22, en 0, fi 0, nb 18, sv 20; name_cut_de 9."+br),
R("D4-s1-02","yes",1115,1115,"0","moved","tile: 500; clock: ampm_24 313 to 0","not run","HA frontend stayed on its loading screen; in-harness dot_decimals_en=0, ampm_12=313","five languages 223 each; dropping any one = 892",S+"copy.mjs [--perturb tile|clock]","Total summed by wrapper sum.py; ampm_24=313. Null stated by the finding is ha_frontend.mjs --locale, which timed out waiting for the card here."+br),
R("D4-s1-03","yes","setup-picker 0, picker_edit_seen 0","setup-picker 0, picker_edit_seen 0","0","moved","setup-picker 1, picker_edit_seen 1","holds","tooltip 2 and 2, layout-save 1","not an aggregate",S+"drift_reach.mjs [--unfold]","Node rig, no browser."),
R("D4-s1-04","yes",5,5,"0","moved",0,"not stated","not stated by the finding","5 words; dropping one = 4",S+"copy.mjs [--perturb covers]","de_lowered counts words of the German covers sentence."+br),
R("D4-s1-71","no",703,765.8,"±1.0 px","moved",0,"holds","null_control_first_row_overflow_px=0","a maximum, not a sum, mean or count; rows_overflowing=12",T+"advisor_unpriced_overflow.mjs [--perturb]","max_dlg_overflow_px=734.8 (header 672); non_admin_en_375=579.1; de 375x812 is the maximum cell."+br),
R("D4-s1-72","yes",4,4,"exact counts, ±0.5 px","moved",0,"holds",0,"4 controls; dropping one = 3",T+"html_target_floor_gaps.mjs [--perturb]","violations_coarse=4, min_height_px=21."+br),
R("D4-s1-73","yes",17,17,"exact counts, ±1.0 px","moved",0,"holds","receipt_375=0, 1280=0","count over cells; dropping one counted cell = 16",T+"savings_table_overflow.mjs [--perturb]","savings 11, asst 6; max_table_overflow_px=197 (header 187.9, outside ±1.0 px)."+br),
R("D4-s1-74","no",86,100.4,"±1.0 px","moved",0,"holds","null_control_1280=0","a maximum, not a sum, mean or count",T+"wi_field_overflow.mjs [--perturb]","langs_overflowing=6 (header 5; sv overflows 8.8 px here)."+br),
R("D4-s1-75","yes",8,8,"exact counts, ±0.05 ratio","moved",0,"holds",0,"8 paths; dropping one = 7",T+"chart_secondary_line_contrast.mjs [--perturb]","min_ratio=2.74."+br)]
json.dump({"unit":"rerun-D4-1","rows":out},open("REPORT.json","w"),indent=1,ensure_ascii=False)
