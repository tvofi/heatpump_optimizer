From a checkout of the join, once per tree (`--tree` a checkout of that tree):

    python3 dev/audit/harnesses/disinfection_guarded.py --tree <tree> --jobs 1 --lives "8 on 48 301;28 on 60 413;8 on 48 53;8 on 48 165;8 on 48 853"

The harness gained `left` and `even` in this round; everything it measured before is unchanged.

Short lives: `--lives "8 on 10 853;4 on 12 413;8 on 16 301"`. Noise: `--seed 1`. Disinfection off: `--lives "8 off 48 853"`.
