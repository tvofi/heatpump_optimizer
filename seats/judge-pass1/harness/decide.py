# the judge's own table: class per finding (reuse before minting), then the joins; numbers come from logs and rows
C={}
def s(cls,ids):
    for i in ids.split(): C[i]=cls
s('P2','D2-s1-01 D2-s1-72 D2-s1-75 D2-s2-72 D2-s2-73 D2-s2-77 D2-s3-76 D2-s4-03 D2-s4-74 D2-s4-75 D2-s4-76 D2-s4-77 D2-s4-79')
s('N-wrong-law','D2-s1-71 D2-s2-01 D2-s2-74 D2-s2-75 D2-s3-72 D2-s3-74 D2-s3-77 D0-s3-71 D14-s3-75 D7-s3-06')
s('N-order-coupling','D2-s1-73 D1-s1-02 D14-s2-72 D7-s2-77')
s('N-event-misattribution','D2-s1-74 D12-s3-01 D17-s2-01 D17-s3-06 D17-s3-75 D13-s1-03 D6-s2-06')
s('I5','D2-s1-76 D4-s2-08 D4-s2-71 D10-s1-71 D10-s1-72 D10-s1-75 D10-s1-76 D10-s1-77 D10-s2-74 D10-s2-75 D10-s2-76 D10-s3-01 D10-s3-71 D14-s2-04 D14-s2-74 D7-s3-71 D11-s2-10 D11-s6-05 D11-s7-04')
s('P1','D2-s2-71 D2-s2-78 D2-s4-05 D2-s4-78 D16-s1-75 D8-s3-74 D12-s2-75 D1-s3-01 D1-s3-71 D1-s3-72 D1-s3-73 D1-s3-74 D1-s3-75 D1-s3-76 D1-s3-77 D1-s3-86 D1-s3-87 D4-s2-05 D4-s2-77 D10-s1-74')
s('N-confounded-learner','D2-s2-76 D2-s4-01 D2-s4-02 D2-s4-04 D2-s4-71 D2-s4-73 D12-s3-72 D7-s2-02 D7-s2-73 D7-s2-74 D7-s2-75')
s('N-missing-unit-scale','D2-s3-01 D2-s3-75 D2-s3-78 D17-s2-71 D14-s3-04')
s('N-partial-payload-parse','D2-s3-71 D12-s2-03 D12-s2-74')
s('N-silent-zero','D2-s3-73 D16-s1-05 D16-s3-05 D16-s2-03 D8-s1-73 D8-s3-73 D14-s3-73 D1-s1-74 D9-s3-03 D4-s1-03 D4-s3-10 D4-s2-73 D14-s3-01 D11-s5-05 D11-s6-06 D13-s1-02 D13-s3-02')
s('N-inverted-aggregate','D2-s4-72')
s('N-mode-coupled-write','D16-s1-01 D16-s1-74')
s('N-unreleased-hold','D16-s1-02 D16-s1-06 D16-s3-01 D16-s3-02 D16-s3-03 D16-s3-04 D16-s3-06 D16-s3-71 D16-s3-72 D16-s3-73 D16-s3-74 D16-s3-75 D16-s3-76')
s('P2','D16-s1-03 D16-s1-73 D16-s1-79 D16-s2-72 D0-s1-71 D0-s2-74 D0-s1-73 D0-s1-74 D0-s2-73 D0-s3-72')
s('N-structure-blind','D16-s1-04 D8-s2-72 D8-s3-02 D8-s3-78 D8-s3-79 D7-s1-01 D7-s1-02 D7-s1-03 D7-s1-04 D7-s1-71 D7-s1-72 D7-s1-73 D7-s1-74 D7-s1-75 D7-s3-07 D7-s3-11 D7-s3-73 D7-s3-74 D7-s3-75 D7-s3-76 D7-s3-81 D7-s4-04 D7-s4-75 D7-s4-71 D7-s4-72 D7-s4-74 D7-s4-76 D14-s2-01 D14-s3-05 D11-s4-04 D11-s5-03')
s('N-step-grid','D16-s1-72 D16-s1-76 D16-s2-71 D14-s2-03')
s('N-record-before-send','D16-s1-07 D16-s1-71 D16-s2-76 D16-s3-77 D16-s1-77 D16-s2-02 D16-s2-73 D16-s2-75 D1-s3-03')
s('N-instrument-locator','D16-s1-78 D11-s4-02')
s('N-stale-step-actuation','D16-s2-01 D16-s2-04 D16-s2-74')
s('N-restore-race','D16-s3-78 D1-s1-71 D1-s2-71 D1-s2-72')
s('P4','D0-s1-01 D0-s1-02 D0-s1-72 D0-s2-01 D0-s2-71 D0-s2-72 D0-s3-01')
s('P3','D0-s3-73 D12-s3-02')
s('N-no-expiry','D8-s1-01 D1-s2-03 D1-s2-73')
s('P2','D8-s1-02 D8-s1-04 D8-s1-71 D8-s3-71 D8-s1-72 D8-s1-74 D8-s1-75 D8-s3-01 D8-s3-72 D8-s3-75 D8-s3-76 D8-s3-77')
s('N-dead-input','D8-s1-03 D17-s1-01 D17-s1-72 D17-s3-01 D17-s3-04 D17-s3-07 D4-s2-02 D14-s3-74 D7-s3-08')
s('N-vocabulary-drift','D8-s2-01 D8-s2-73 D8-s2-74 D12-s1-72 D4-s2-06 D10-s1-02 D13-s2-02')
s('N-name-sort','D8-s2-71')
s('P2','D12-s1-01 D12-s1-02 D12-s1-71 D12-s2-71 D12-s2-72 D12-s2-73 D12-s2-78 D12-s3-71 D12-s3-73 D12-s3-74 D12-s3-75 D17-s2-72')
s('I2','D12-s1-73 D12-s2-05 D12-s2-76 D12-s3-76')
s('P11','D12-s1-74 D14-s3-02 D14-s3-03 D14-s3-78')
s('N-unmetered-reference','D12-s2-01');s('N-index-space-mix','D12-s2-04');s('N-table-value','D12-s2-77 D4-s2-03 D4-s2-04')
s('N-swallowed-failure','D12-s2-02 D17-s1-71 D17-s3-05 D4-s2-01 D1-s3-78 D1-s3-79 D1-s3-82 D1-s3-88 D11-s4-01 D11-s4-06 D11-s5-06')
s('P2','D17-s1-02 D17-s1-05 D17-s1-73 D17-s2-73 D17-s3-02 D17-s3-03 D17-s3-71 D17-s3-72 D17-s3-74 D17-s3-76 D1-s2-01 D1-s2-02 D1-s2-75')
s('P5','D17-s1-03 D7-s2-01 D7-s2-71');s('N-restart','D17-s1-04 D1-s1-03');s('I4','D17-s3-73 D11-s2-09 D13-s3-01 D13-s3-03')
s('N-dropped-refresh','D1-s1-01 D1-s1-73');s('N-shared-config','D1-s1-72 D1-s3-85 D10-s2-71 D11-s4-03')
s('N-registry-leak','D1-s1-75 D14-s2-71');s('N-untracked-task','D1-s1-76 D1-s1-77 D1-s1-78');s('N-reap-lock','D1-s1-79 D1-s3-80 D1-s3-84')
s('N-future-instant','D1-s2-74');s('N-log-flood','D1-s3-02 D10-s1-01');s('N-uncleared-issue','D1-s3-81 D10-s2-01 D10-s2-02 D10-s2-72');s('P6','D1-s3-83 D14-s2-05')
s('P10','D9-s1-01 D9-s1-73 D9-s1-74 D14-s1-72')
s('N-solve-recompute','D9-s1-02 D9-s1-71 D9-s1-03 D9-s1-72 D9-s1-75 D9-s1-76 D9-s1-77 D14-s3-06')
s('N-unbudgeted-background','D9-s1-04 D9-s2-72');s('N-unbounded-retention','D9-s2-71')
s('I1','D9-s3-01 D9-s3-02 D9-s3-71 D9-s3-72 D9-s3-73 D9-s3-74 D9-s3-76 D7-s3-10 D7-s3-72 D11-s1-01 D11-s1-03 D11-s1-04 D11-s4-05 D11-s5-01 D11-s5-02 D11-s5-04 D11-s5-07 D11-s6-01 D11-s6-02 D11-s6-03 D11-s6-04 D11-s7-02')
s('R9-ROW-STALE','D9-s3-04');s('N-move-stale-path','D9-s3-75 D14-s2-75 D11-s2-07')
s('P9','D4-s1-01 D4-s1-71 D4-s1-72 D4-s1-73 D4-s1-74 D4-s1-75 D4-s3-03 D4-s3-04 D4-s3-06 D4-s3-07 D4-s3-08 D4-s3-71 D4-s3-72 D4-s3-73 D6-s2-02 D6-s8-03')
s('P8','D4-s1-02 D4-s3-02 D14-s3-77')
s('N-copy-style','D4-s1-04 D4-s3-05 D4-s2-09 D4-s2-76 D4-s3-09 D4-s3-74 D4-s3-75 D14-s1-01 D14-s1-71')
s('N-untranslated-splice','D4-s2-07 D4-s2-72 D4-s2-75');s('P2','D4-s3-01 D13-s1-01 D13-s2-01 D14-s3-76 D7-s2-03 D7-s2-72 D7-s2-76')
s('N-duplicated-rule','D4-s2-74 D10-s2-73 D14-s1-02 D7-s3-01 D7-s3-02 D7-s3-03 D7-s3-04 D7-s3-05 D7-s3-09 D7-s3-77 D7-s3-78 D7-s3-79 D7-s3-80 D7-s4-01 D7-s4-73 D7-s4-02 D7-s4-77 D7-s4-03 D7-s4-05 D11-s2-03 D11-s2-06 D11-s7-05')
s('N-entry-data-placement','D10-s1-73');s('I3','D10-s1-78 D11-s1-02 D11-s2-01 D11-s2-02 D11-s7-01 D11-s7-03')
s('N-postreview-merge-red','D14-s1-03');s('N-approval-rebuy','D14-s1-04');s('N-period-rollover','D14-s1-73 D14-s1-75 D14-s3-71')
s('N-orphaned-handoff','D14-s1-74');s('N-livehead-operator-cancel','D14-s2-02 D14-s2-73');s('N-partial-window-extrapolation','D14-s3-72')
s('N-host-platform-unrun','D7-s4-78');s('N-policy-gap','D11-s2-04 D11-s2-05');s('N-staleness','D11-s2-08')
s('N-gate-yield','D13-s3-04');s('N-provisional-gate-red-read-final','D13-s3-05')
MINT={'N-index-space-mix':('P3','P3 is one bound present in one formula and absent in its sibling; here both formulas are right and two arrays indexed over different sets (heating circuits, zones) are combined by position, so their lengths or owners do not match','Arrays indexed over different sets are combined by position without the map between the sets.'),
'N-policy-gap':('I5','I5 is a text that went stale against what it describes; here no text exists, so a duty the seats need is nowhere stated','A duty the process relies on is written in no policy file, so no seat is bound by it and no check can read it.')}
# merged -> (canonical, log name in mt/, number before, number after)
J={'D0-s2-74':('D0-s1-71','contin','1.4109 sek_eq','0.0000'),'D12-s1-02':('D12-s2-78','dhwoffrepair','8 houses','0'),
'D12-s2-76':('D12-s1-73','objaxes','3 fields','0'),'D12-s2-74':('D12-s2-03','tibber','0 rows','192'),'D17-s2-72':('D12-s3-73','woodprobe','2 keys','0'),
'D16-s1-73':('D16-s1-03','boostceil','40 C','50'),'D16-s3-05':('D16-s1-05','readhook','0 events','2294'),'D16-s1-74':('D16-s1-01','idle','50 C','30'),
'D16-s1-07':('D16-s2-76','unavail2','4 writes','0'),'D16-s1-71':('D16-s2-76','unavail2','1 write','0'),'D16-s3-77':('D16-s2-76','unavail2','3','0'),
'D16-s3-72':('D16-s3-03','heldback','2 slots','0'),'D16-s3-73':('D16-s3-02','releaserow','1 silent slot left','0'),'D16-s2-73':('D16-s2-02','supplyhalf','66 ticks','0'),
'D1-s2-73':('D1-s2-03','valvetarget','22.5 C','0.0'),'D1-s1-79':('D1-s3-80','reap','1 unreaped','0'),'D4-s2-01':('D17-s3-05','quiet','0/12 delivered','12/12')}

J.update({'D4-s3-02':('D4-s1-02','locale','99 points and 16 AM/PM texts','93 and 0'),'D4-s3-05':('D4-s1-04','covers','4 nouns','0'),'D4-s3-74':('D4-s3-09','pct','6 mismatches','0'),
'D4-s2-72':('D4-s2-07','splice3','30 slots','29 (one of its strings, in one language)'),'D4-s2-71':('D4-s2-08','page','12 references','11 (the English text alone)'),'D4-s1-03':('D4-s3-10','unfold','0 picker elements','1'),
'D8-s1-71':('D8-s1-04','cop','0.87','0.00'),'D8-s3-71':('D8-s1-04','cop','3 mismatches','0'),'D8-s3-73':('D8-s1-73','gap45','26.25 a month','0.00'),
'D8-s2-74':('D8-s2-01','floorwords','9 cells','1'),'D8-s2-73':('D8-s2-01','floorwords','17 strings','1'),'D2-s4-03':('D2-s4-74','swapped','2.042','1.0'),
'D7-s3-06':('D2-s2-01','defrost','372 points','0'),'D7-s3-73':('D7-s1-03','deadreads','2 fields','0'),'D7-s3-74':('D7-s1-03','deadreads','1 attribute','0'),
'D7-s1-71':('D7-s1-01','reach','9 reads','6'),'D6-s2-06':('D17-s3-06','manualnote','2 messages','1'),'D5-s3-12':('D6-s5-01','converts','1 sentence','0'),
'D6-s8-03':('D6-s2-02','svg','30 black boxes','0'),'D5-s2-68':('D6-s10-02','archline','1 sentence','0')})
J.update({'D2-s1-75':('D12-s3-01','unplanned','3.0 kW to the slab','0.0'),'D7-s2-71':('D7-s2-01','toldwind','15.0 % bias','0.0'),'D8-s3-78':('D8-s3-02','cardids','3 sensors','0'),
'D9-s1-71':('D9-s1-02','substeps','711936 flow calls','135936 (small tank; 398 to 35 Pi s)'),'D9-s1-72':('D9-s1-03','stops','340.8 Pi s','70.2'),'D9-s1-73':('D9-s1-01','prefill','27000 name comparisons','0')})
J.update({'D7-s4-73':('D7-s4-01','patchA2','3 copies','0'),'D7-s4-75':('D7-s4-04','patchC','2 imports of _pin_is_free','0 (the name is gone; its harness stops on that)')})
J.update({'D14-s3-05':('D14-s2-01','ratchet','13 seams and the plant accepted','11 and the plant refused')})
J.update({'D7-s4-77':('D7-s4-02','patchB2','97 copies','28')})
