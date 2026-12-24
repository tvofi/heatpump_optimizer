Fix review: merge a1fdb7079a810a81877428e714ab34aaaf2d9582

bus-nonce: 711dc0d538e105af21db1430acda91ae

pending-ci: gate

This replaces my withdrawn verdict on 2396ff814826cb22fe12169d346436bae00ce485. I had not run the self-test of `tools/pr/app_push.sh` there, and it failed.

## The delta

One commit, two lines in one file. The self-test of `app_push.sh` stands in for git; the guard's two new reads now get an empty answer there, which means the commits add no file name to judge. The tool itself is unchanged. The rule for file names is tested where it lives, in `content_guard.py --self-test`, against real repositories, with a null beside each case.

I searched the other tools that call the guard and found none whose self-test stands in for git this way.

## Run

`tools/pr/app_push.sh --self-test` at this head: exit 0, 238 of 238.

At 2396ff81, whose guard files are the same: `content_guard.py --self-test`, `origin_scan.py --self-test` and `ref_privacy.py --check`, exit 0 each.

Not run here: `tests/entities.py`, `tests/class_ratchet.py`, the closures, the mutants and the full gate.

## Notes

- Note: no production file, budget, golden or policy file is touched. Carry: dismissed: nothing owed
