INCOMPLETE

# review-r13-ci-time-1-2

Blocking, part 1 (stands): a failed fetch of an old file is read as "no such file" in `pr-contract`. An undeclared cap raise gives rc 1 in a full checkout and rc 0 with the host silent. The approved design made this change conditional on a check that turns the job red.
