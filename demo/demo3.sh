#!/usr/bin/env bash
# Slide 44: inspect a simulated filesystem from a clean shell. Never execute it.
set -euo pipefail
pause() { if [[ "${1:-}" == "--pause" ]]; then read -r -p "[Press Enter to continue] " _; fi; }
work=$(mktemp -d "${TMPDIR:-/tmp}/pycon-demo3.XXXXXX")
trap 'rm -rf -- "$work"' EXIT
cd "$work"
site=suspect-venv/lib/python3.12/site-packages
mkdir -p "$site" suspect-repo/.vscode
printf '%s\n' '# Normal path-only entry' './demo_lib' > "$site/normal.pth"
printf '%s\n' '# Benign training marker; never executed' 'import sys' > "$site/review-me.pth"
printf '%s\n' '# Inert training marker; inspect as text only' > "$site/sitecustomize.py"
printf '%s\n' '# Inert training marker; review any changes before running pytest' > suspect-repo/conftest.py
printf '%s\n' '{"demo": "inert configuration marker"}' > suspect-repo/.vscode/settings.json
printf '\n=== 1. INVENTORY STARTUP FILES (STATIC COPY) ===\n'
set -x
find ./suspect-venv -type f -name '*.pth' -print
set +x
pause "${1:-}"
printf '\n=== 2. FLAG EXECUTABLE .pth LINES ===\n'
set -x
# Python site recognizes lines beginning with import followed by space or tab.
# grep is a heuristic; matching a line is not proof of malware.
find ./suspect-venv -type f -name '*.pth' -exec grep -nHE '^import[[:blank:]]' {} + || [[ $? == 1 ]]
set +x
pause "${1:-}"
printf '\n=== 3. HUNT ADDITIONAL EXECUTION SURFACES ===\n'
set -x
find ./suspect-venv ./suspect-repo -type f \( -name 'sitecustomize.py' -o -name 'usercustomize.py' -o -name 'conftest.py' -o -path '*/.vscode/*' \) -print
set +x
printf '\nTAKEAWAY: a .pth import line is a lead, not a verdict. Inspect from a clean host; do not launch Python, pip or pytest in the suspect environment.\n'
