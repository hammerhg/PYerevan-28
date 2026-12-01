#!/usr/bin/env bash
# Optional internet-dependent real PyPI verification. No package installation.
set -euo pipefail
command -v pypi-attestations >/dev/null || { echo 'Install pypi-attestations in a dedicated clean environment before rehearsal.'; exit 1; }
wheel='https://files.pythonhosted.org/packages/d7/73/c16e5f3f0d37c60947e70865c255a58dc408780a6474de0523afd0ec553a/sampleproject-4.0.0-py3-none-any.whl'
set -x
pypi-attestations verify pypi --repository https://github.com/pypa/sampleproject "$wheel"
set +x
printf '\nSame wheel; deliberately wrong expected repository:\n'
set -x
if pypi-attestations verify pypi --repository https://github.com/pypa/pip "$wheel"; then
  echo 'Unexpected success: abort demo.' >&2; exit 1
else
  set +x
  echo 'Rejected. Confirm the displayed reason is identity mismatch, not a network error.'
fi
