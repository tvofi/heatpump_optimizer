Measurement for the review of batch D2 (12432522c41a5ec14a6d9f09d9547fc68b52841b): why a synthetic house with a fully mixed combi store pays
more than under v11.2.0. Changes no branch. From a full checkout (`git fetch --unshallow --tags origin` first), with that commit
(on probe/d2-head) and v11.2.0 fetched:

`HOURS=36 ARMS=top HOUSES=2 NULLS="0 6 12 18" bash d12_layered/layered.sh "v112 e404079adf98ea003934175514dabc22ca56fb77;d2 12432522c41a5ec14a6d9f09d9547fc68b52841b;d2-lateoff 12432522c41a5ec14a6d9f09d9547fc68b52841b"`
then, after moving d12_layered/out-layered to d12_layered/out-first,
`HOURS=36 ARMS=top HOUSES=2 NULLS=none bash d12_layered/layered.sh "d2-scored 12432522c41a5ec14a6d9f09d9547fc68b52841b"`

(NULLS=none makes no life; a line "FAILED ... none" would be a fault, tell it.) 24 lives and 4. Publish both out directories whole, the
score files with them. Name the processor. Judge nothing, repair nothing.
