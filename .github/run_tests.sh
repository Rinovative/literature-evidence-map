#!/usr/bin/env bash
# Run pytest with the arguments and, on a failure, show the failed tests as an annotation: GitHub shows a log only to who is signed in.
set -o pipefail
uv run --no-sync python -m pytest -q "$@" 2>&1 | tee pytest.log || {
  echo "::error title=Failed tests::$(grep -E '^(FAILED|ERROR|E  |tests/.*Error)|passed|failed' pytest.log | tail -n 200 | cut -c1-300 | sed 's/%/%25/g' | awk '{printf "%s%%0A", $0}')"
  exit 1
}
