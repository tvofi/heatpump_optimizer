M=/tmp/tmp.aM2HQTWDg1/mut_mt.sh
bash $M /tmp/tmp.aM2HQTWDg1 reds-or-intro 'if reds or intro:' 'if True:' &
bash $M /tmp/tmp.aM2HQTWDg1 all-introduced '{} if why else {n: hr.class_red(n, concl[n], main, PR_ONLY) for n in red}' '{} if why else {n: hr.INTRODUCED for n in red}' &
bash $M /tmp/tmp.aM2HQTWDg1 selftests-intro-dropped 'required_reds[SELFTESTS] = hr.INTRODUCED' 'pass' &
bash $M /tmp/tmp.aM2HQTWDg1 mergestate-ignored 'merge_state=str(row.get("mergeStateStatus") or "")' 'merge_state=""' &
bash $M /tmp/tmp.aM2HQTWDg1 live-is-asked 'facts = hr.Facts(asked=sha, live=live,' 'facts = hr.Facts(asked=sha, live=sha,' &
bash $M /tmp/tmp.aM2HQTWDg1 intro-pending-dropped '+ ((SELFTESTS,) if intro is None else ())' '+ ()' &
bash $M /tmp/tmp.aM2HQTWDg1 approval-word-dropped '("APPROVAL-OWED", 4) if ans.cause == "approval"' '("APPROVAL-OWED", 4) if False' &
bash $M /tmp/tmp.aM2HQTWDg1 main-incomplete 'if c.get("status") == "completed"])' 'if True])' &
wait
