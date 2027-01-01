# The harnesses that call git run in a scratch clone at the findings' baseline; the report directory is copied in.
set -x
cd $HOME/work
url=$(git -C <repo> remote get-url origin)
git init -q hist && cd hist && git remote add origin "$url"
git fetch -q --depth 1 origin 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
git fetch -q --depth 1 origin 39b77a4679 2>/dev/null || git fetch -q origin 'refs/tags/v7.0.0:refs/tags/v7.0.0'
git fetch -q --depth 1 origin 'refs/tags/v7.0.0:refs/tags/v7.0.0' 'refs/tags/v12.0.0:refs/tags/v12.0.0'
git checkout -q --detach 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
mkdir -p dev/audit/rounds/round13/D9 && cp -r $HOME/audit-r13-baseline/dev/audit/rounds/round13/D9/. dev/audit/rounds/round13/D9/
git cat-file -t 39b77a4679
