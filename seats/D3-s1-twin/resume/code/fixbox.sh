# fixbox.sh: folder for the fixers on the rented machine. No token, no key, nothing installed in the system.
set -u; F=@BOX@/fix; mkdir -p $F/bin $F/tmp $F/home; cd $F
[ -d repo ] || git clone -q --no-hardlinks @BOX@/repo repo
cd repo; git remote set-url origin https://github.com/tvofi/heatpump_optimizer.git
git config remote.origin.tagopt --no-tags; git config gc.auto 0
git config merge.claimnotes.name "union claim-file notes"; git config merge.claimnotes.driver "python3 tests/env_drift.py --merge-claim-file %O %A %B %L %P"
git config merge.ledgermerge.name "merge measured JSON ledgers key by key"; git config merge.ledgermerge.driver "python3 tools/merge/ledger_merge.py --merge %O %A %B %L %P"
GIT_TERMINAL_PROMPT=0 git fetch -q origin main && git checkout -q --detach origin/main; git log -1 --format='main %H %cI'
cd $F; ls -ld @BOX@/venv-ci; readlink -f @BOX@/venv-ci
if [ ! -x bin/strace ]; then mkdir -p deb && cd deb && apt-get download strace 2>&1 | tail -2; dpkg -x strace_*.deb x && cp x/usr/bin/strace ../bin/; cd ..; fi
bin/strace -V | head -1; bin/strace -f -e trace=openat -o tmp/st.txt true; echo "strace rc=$?"; wc -l < tmp/st.txt
ls -la $F; node -v; grep -rn "strace" repo/tests/derive_closures.sh repo/tests/closure.py | head -5; ls repo/package.json repo/node_modules 2>&1 | head -3; df -h /srv | tail -1
git config --global --list 2>/dev/null | head; ls @BOX@/wt
