# D14-s2-04 by hand: ledger_commands.py in a checkout of the baseline commit that has history and tags
set -e
url=$(git -C /home/user/heatpump_optimizer remote get-url origin)
rm -rf $HOME/work/hist14
git clone -q --filter=blob:none "$url" $HOME/work/hist14
cd $HOME/work/hist14
git checkout -q 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
mkdir -p dev && cp -a $HOME/audit-r13-D14-s2/dev/. dev/
find . -name '._*' -type f -not -path './.git/*' -delete
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ledger_commands.py
