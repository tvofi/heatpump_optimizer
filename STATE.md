# State, review-design-r13-speed-2
Done: both trees built, patch applies cleanly on the kernel's newest head 31f409aaca, paper review.
Found so far: the continuation's runs side by side are not held to one BLAS thread (harness/blas.py); a full solve's pace misjudges a shortened one that runs its starts in turn (harness/pace.py).
Queued, waiting for the server to calm: harness/fuzz.py over 600 random houses, harness/blas.py with the threads held, whole solves in turn against side by side.
