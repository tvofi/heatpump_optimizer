# surface_section.sh <tree> [<folder with jinja2>]: the R13-BLUEPRINTS section of tests/features_surface.py alone, with its own header.
# PY is the interpreter of tests/requirements-ci.txt (no jinja2), as in the pull-request lane. Mutants: python mut.py <tree> <name>.
cd "$1" || exit 1; a=$(grep -n 'R.section("R13-BLUEPRINTS' tests/features_surface.py | cut -d: -f1)
{ sed -n '1,33p' tests/features_surface.py; sed -n "${a},\$p" tests/features_surface.py; } > tests/_mini_surface.py
PYTHONPATH="tests/hastub:$2" PYTHONDONTWRITEBYTECODE=1 "${PY:-python3}" tests/_mini_surface.py; r=$?; rm tests/_mini_surface.py; exit $r
