#!/bin/sh
# Run every Shape Draw test in headless Blender: sh tests/run_tests.sh
set -e
here=$(cd "$(dirname "$0")" && pwd)
blender=${BLENDER:-blender}
for t in test_new.py test_e2e.py test_consistency.py; do
    echo "=== $t"
    "$blender" --background --factory-startup --python "$here/$t" 2>&1 | grep -E '^  (OK|FAIL)|RESULT:|^  -' || true
done
