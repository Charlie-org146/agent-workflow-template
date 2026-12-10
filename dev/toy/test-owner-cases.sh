#!/usr/bin/env bash
# Runs the owner-case tests: one command on a machine and in GitHub Actions (TEST-2).
# Usage: bash dev/toy/test-owner-cases.sh [test name] [pytest options, for example -m "not case"]
# A first argument that is not an option picks the test(s) by name (pytest -k).
set -eu
cd "$(dirname "$0")/../.."
python3 -m pytest --version >/dev/null 2>&1 || python3 -m pip install -q pytest
if [ "$#" -gt 0 ] && [ "${1#-}" = "$1" ]; then
  name=$1
  shift
  set -- -k "$name" "$@"
fi
PYTHONPATH="$PWD/skills/workflow-docs/scripts${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m pytest -q -p case_runner -W ignore::pytest.PytestUnknownMarkWarning dev/toy/test_owner_cases.py "$@"
