#!/usr/bin/env bash
# Check, lint, test, and build the Tears binary from the Blood package in src/.
set -euo pipefail
cd "$(dirname "$0")/src"

blood check
blood lint
blood test
blood build tears.main -o ../tears

echo
echo "Built ./tears. Try: ./tears gate demo"
