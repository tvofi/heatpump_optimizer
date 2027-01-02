# mini_plan.sh <tree> : the R13-BLUEPRINTS section of tests/features_plan.py alone, with its own header
cd "$1"; a=$(grep -n 'R.section("R13-BLUEPRINTS' tests/features_plan.py | cut -d: -f1); h=$(grep -n '^R = Results(' tests/features_plan.py | head -1 | cut -d: -f1)
{ sed -n "1,${h}p" tests/features_plan.py; grep -E '^from datetime import .*timezone' tests/features_plan.py | head -1; sed -n "${a},\$p" tests/features_plan.py; } > tests/_mini_plan.py
PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 nice -n 5 python3 tests/_mini_plan.py 2>&1 | grep -v -E '^ *(ok|PASS)' | tail -${2:-6} | cut -c1-230; rm tests/_mini_plan.py
