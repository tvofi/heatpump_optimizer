R=$PWD; D=custom_components/heatpump_optimizer
p(){ echo "## $1"; python3 $R/probe.py 2>&1 | tail -5; }
cd $R/t/1cae42546b; p "base (main tree)"
rm -rf $R/m; mkdir -p $R/m/tests; cp -R $R/t/cfd6c77fc5/custom_components $R/m/; cp -R $R/t/cfd6c77fc5/tests/hastub $R/m/tests/
cd $R/m; p "head"
cp $D/notifier.py $R/n.bak; cp $D/debugger.py $R/d.bak
cat > $R/ed.py <<'P'
import sys
p, a, b = sys.argv[1:]
s = open(p).read()
assert s.count(a) == 1, s.count(a)
open(p, 'w').write(s.replace(a, b))
P
python3 $R/ed.py $D/notifier.py 'if utc_elapsed_seconds(now, since) <' 'if (now - since).total_seconds() <'; p "mutant: notifier wall clock"; cp $R/n.bak $D/notifier.py
python3 $R/ed.py $D/debugger.py 'utc_instant(minute) <= utc_instant(at)' 'minute <= at'; p "mutant: debugger wall-clock order"; cp $R/d.bak $D/debugger.py
python3 $R/ed.py $D/debugger.py 'utc_elapsed_seconds, utc_instant, utc_shift' 'utc_elapsed_seconds'; p "mutant: debugger import conflict resolved to the other side"; cp $R/d.bak $D/debugger.py
echo '# null' >> $D/debugger.py; p "null control: a comment"; cp $R/d.bak $D/debugger.py
