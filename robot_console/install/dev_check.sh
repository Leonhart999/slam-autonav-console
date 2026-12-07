#!/bin/bash
# Pre-commit safety net for robot_console. Checks exactly what is about to be committed:
# the staged tree is exported to a temp dir, so other sessions' uncommitted work cannot make it pass or fail.
#
# Stages (one PASS/FAIL/SKIP line each):
#   python  py_compile of every robot_console/*.py and tests/*.py      (always)
#   tests   pytest on tests/ in the console venv                       (when a .py or config file is staged)
#   web     vue-tsc -b + vite build of web/, reusing web/node_modules  (when a web/ file is staged)
#   i18n    tools/check_i18n.py: keys in both locales, backend error codes translated
#                                                                      (when web/ or robot_console/*.py is staged)
#
# Usage:
#   bash install/dev_check.sh             # check the staged tree, run only the stages the staged files need
#   bash install/dev_check.sh --all       # check the staged tree, run every stage
#   bash install/dev_check.sh --install   # install as .git/hooks/pre-commit (local, not versioned)
# Skip the hook only in an emergency: git commit --no-verify
set -uo pipefail

CONSOLE_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd) || exit 2
REPO=$(git -C "$CONSOLE_DIR" rev-parse --show-toplevel) || exit 2
# Empty in a standalone checkout; 'robot_console/' in the public monorepo.
prefix=$(git -C "$CONSOLE_DIR" rev-parse --show-prefix) || exit 2
cd "$REPO" || exit 2
if [ "${1:-}" = --install ]; then
    hook=$(git rev-parse --git-path hooks/pre-commit) || exit 2
    mkdir -p "$(dirname "$hook")" || exit 2
    printf '#!/bin/bash\n# Installed by install/dev_check.sh --install\nexec bash "$(git rev-parse --show-toplevel)"/%q\n' \
        "${prefix}install/dev_check.sh" > "$hook" && chmod +x "$hook" || exit 2
    echo "installed $hook"
    exit 0
fi
ALL=0; [ "${1:-}" = --all ] && ALL=1

SECONDS=0
tmp=$(mktemp -d /tmp/robot_console_check.XXXXXX) || exit 2
trap 'rm -rf "$tmp"' EXIT
# Include deletions and both sides of renames; only consider this package's paths.
git -C "$CONSOLE_DIR" diff --cached --relative --no-renames --name-only -z -- . > "$tmp/paths" || exit 2
need_tests=$ALL; need_web=$ALL; need_i18n_backend=$ALL; count=0
while IFS= read -r -d '' path; do
    ((count+=1))
    case "$path" in *.py|config/*|tests/*) need_tests=1;; esac
    case "$path" in web/*) need_web=1;; esac
    case "$path" in robot_console/*.py) need_i18n_backend=1;; esac
done < "$tmp/paths"

git checkout-index --all --prefix="$tmp/tree/" || { echo "dev_check: exporting the staged tree failed"; exit 2; }
package="$tmp/tree/$prefix"
WEB_NODE_MODULES="$CONSOLE_DIR/web/node_modules"
if [ ! -d "$WEB_NODE_MODULES" ] && [ -d "$HOME/ros2_ws/src/robot_console/web/node_modules" ]; then
    # Reuse the native Linux install from the standalone console workspace when
    # checking the public monorepo; npm ci on a clean checkout remains the fallback.
    WEB_NODE_MODULES="$HOME/ros2_ws/src/robot_console/web/node_modules"
fi
fail=0
result() {  # result NAME STATUS DETAIL
    local colour=32
    [ "$2" = FAIL ] && colour=31
    [ "$2" = SKIP ] && colour=33
    printf '  \033[%sm%-4s\033[0m %-7s %s\n' "$colour" "$2" "$1" "$3"
    [ "$2" = FAIL ] && fail=1
}

echo "robot_console pre-commit check ($count staged files)"

# --- python: syntax of every module and test
out=$(cd "$package" && python3 - <<'EOF' 2>&1
import glob, py_compile, sys
bad = 0
for pattern in ('robot_console/*.py', 'tests/*.py'):
    files = sorted(glob.glob(pattern))
    if not files:
        sys.exit(f'No staged files match {pattern}')
    for f in files:
        try:
            py_compile.compile(f, doraise=True)
        except py_compile.PyCompileError as e:
            print(e.msg); bad += 1
sys.exit(1 if bad else 0)
EOF
)
if [ $? -eq 0 ]; then result python PASS "py_compile"; else result python FAIL "py_compile"; echo "$out" | sed 's/^/         /'; fi

# --- tests: pytest in the console venv (fastapi, uvicorn). ament_index_python comes from ROS.
if [ "$need_tests" -eq 0 ]; then
    result tests SKIP "no .py/config staged"
elif [ ! -d "$package/tests" ]; then
    result tests FAIL "staged tree is missing tests/"
else
    py="$HOME/venvs/console/bin/python"
    [ -x "$py" ] || py=python3
    set +u; source /opt/ros/humble/setup.bash > /dev/null 2>&1; set -u
    # -p no:anyio: the anyio plugin in the venv needs a newer pytest than Ubuntu's 6.2.5
    if out=$(cd "$package" && "$py" -m pytest -p no:anyio -p no:cacheprovider -q tests 2>&1); then
        result tests PASS "$(tail -1 <<< "$out")"
    else
        result tests FAIL "$(tail -1 <<< "$out")"
        grep -E '^(FAILED|ERROR)|Error' <<< "$out" | head -20 | sed 's/^/         /'
    fi
fi

# --- web: type check and build with the existing node_modules
if [ "$need_web" -eq 0 ]; then
    result web SKIP "no web/ file staged"
elif [ ! -d "$WEB_NODE_MODULES" ]; then
    result web FAIL "run npm ci --include=dev --include=optional in ${prefix}web/ first"
else
    export PATH="$HOME/opt/node/bin:$PATH"
    if out=$({ cd "$package/web" && ln -sT "$WEB_NODE_MODULES" node_modules &&
               node_modules/.bin/vue-tsc -b && node_modules/.bin/vite build --outDir "$tmp/dist" --emptyOutDir --logLevel error; } 2>&1); then
        result web PASS "vue-tsc -b + vite build"
    else
        result web FAIL "vue-tsc -b + vite build"
        grep -E 'error|Error' <<< "$out" | head -20 | sed 's/^/         /'
    fi
fi

# --- i18n: literal t('...') keys exist in zh-CN and en; backend error codes have error.<code> (tools/check_i18n.py)
# Backend i18n is selected while scanning package-relative staged paths above.
if [ "$need_web" -eq 0 ] && [ "$need_i18n_backend" -eq 0 ]; then
    result i18n SKIP "no web/ or robot_console/*.py staged"
elif [ ! -f "$package/tools/check_i18n.py" ]; then
    result i18n SKIP "no tools/check_i18n.py"
else
    part=all
    [ "$need_web" -eq 1 ] && [ "$need_i18n_backend" -eq 0 ] && part=web
    [ "$need_web" -eq 0 ] && [ "$need_i18n_backend" -eq 1 ] && part=backend
    if out=$(python3 "$package/tools/check_i18n.py" --root "$package" --part "$part" 2>&1); then
        result i18n PASS "$(tail -1 <<< "$out")"
    else
        result i18n FAIL "$(tail -1 <<< "$out")"
        grep -E '^MISSING|Error' <<< "$out" | head -20 | sed 's/^/         /'
    fi
fi

printf '  %d s\n' "$SECONDS"
if [ "$fail" -ne 0 ]; then
    echo "Commit blocked. Fix the failures above (emergency only: git commit --no-verify)."
    exit 1
fi
