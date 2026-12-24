VERDICT: INCOMPLETE

head=ab09cd6f91327353b115a45dff02aad7b3408752
target=ab09cd6f91327353b115a45dff02aad7b3408752
merged=164849c0817801023188f5e7ad6b0cc33c9881e7
main=7e94959af0a127d22db05755fe12af788637afbf
tree=2354cdd55c00060812de285b75224462613f5078
mode=n/a

Planned commands (rc, or NOT RUN):
- (1) | python3 tests/features_surface.py whole | rc=0
- (2) | python3 tests/validate.py | rc=0
- (3) | python3 tests/features_plan.py | rc=0
- (3) | python3 tests/features_cycle.py | rc=0

FAIL lines (sanitized, first 25 per command):
- python3 tests/features_surface.py whole:
- Traceback (most recent call last):
-     raise OSError("disk full")
- OSError: disk full
- python3 tests/features_plan.py:
- Error commanding compressor frequency: number.set_value failed
- Traceback (most recent call last):
-     raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
- ValueError: cannot reshape array of size 0 into shape (0,newaxis)
- Error fetching heatpump_optimizer data: Error updating data; technical detail: r12sc: stop before solve
- Error fetching heatpump_optimizer data: Error updating data; technical detail: r12sc: stop before solve

VERDICT: INCOMPLETE
