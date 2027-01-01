set -u; cd @SCRATCH@; H=@OWNER@
python3 $H/sync.py
ssh @FIRSTHOST@ 'cd @TREES@/w0; tail -12 @ROOT@/work/rows.jsonl | cut -c1-330; export PYTHONPATH=tests/hastub; PY=@ROOT@/venv-ci/bin/python3
 $PY @ROOT@/bin/left.py @ROOT@/work/left.tsv; echo; $PY @ROOT@/bin/pass2.py report; wc -l @ROOT@/work/left.tsv; head -3 @ROOT@/work/left.tsv; ls -la @ROOT@/work/jobs/*cmp-*.jsonl'
mkdir -p final; rsync -a --delete @FIRSTHOST@:@ROOT@/bin/ final/bin/ --exclude __pycache__ --exclude new
rsync -a --delete --include='*/' --include='/order.json' --include='/left.tsv' --include='/sites.json' --include='/base.jsonl' --include='/rows.jsonl' --include='/null.jsonl' --include='/seatmap.json' --include='/early.json' --include='/reprove*.jsonl' --include='/verify.jsonl' --include='/check.jsonl' --include='/ctrace/*.json' --include='/trace/*.json' --include='/jobs/*cmp-*' --include='/whole-record/whole.jsonl' --exclude='*' --prune-empty-dirs @FIRSTHOST@:@ROOT@/work/ final/work/
scp -q @SECONDHOST@:@SECOND@/work/compare.jsonl final/work/compare-second.jsonl
cp final/work/compare-second.jsonl rel/compare.jsonl; scp -q @FIRSTHOST@:@ROOT@/work/rows.jsonl rel/rows.jsonl; python3 cmp2show.py
du -sh final; find final/work -type f | wc -l; ssh @SECONDHOST@ 'ls @SECOND@ @SECOND@/work; tail -2 @SECOND@/work/rows.jsonl | cut -c1-200'
