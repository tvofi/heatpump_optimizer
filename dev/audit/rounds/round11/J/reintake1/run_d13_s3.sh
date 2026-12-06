cd $HOME/j-main
export D13S3_CACHE=$HOME/judge/d13/tmp/s3c TMPDIR=$HOME/judge/d13/tmp
O=$HOME/judge/d13/out
r(){ n=$1; shift; PYTHONPATH=tests/hastub "$@" > $O/$n.out 2>&1; echo "exit=$?" >> $O/$n.out; echo "ARM $n done"; }
r s3.dora.main python3 dev/audit/rounds/round11/D13/s3/dora_by_job.py
r s3.ci.main python3 dev/audit/rounds/round11/D13/s3/ci_seconds.py
r s3.dora.main.excl-record python3 dev/audit/rounds/round11/D13/s3/dora_by_job.py --exclude record
r s3.dora.main.excl-govrecord python3 dev/audit/rounds/round11/D13/s3/dora_by_job.py --exclude 'governance / record'
r s3.dora.main.excl-ist python3 dev/audit/rounds/round11/D13/s3/dora_by_job.py --exclude 'governance / instrument-self-tests'
export D13S3_HEAD_ONLY=1; r s3.ci.main.headonly python3 dev/audit/rounds/round11/D13/s3/ci_seconds.py; unset D13S3_HEAD_ONLY
r s3.ci.main.govdrop python3 dev/audit/rounds/round11/D13/s3/ci_seconds.py --gov-drop pr-contract
echo S3DONE
