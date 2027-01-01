cd @SCRATCH@
cp *.py *.sh @OWNER@/
scp -q ckpt.py d3memo.py memo_setup.sh whole.sh pass2.py @FIRSTHOST@:@ROOT@/bin/
