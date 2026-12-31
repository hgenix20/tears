#!/usr/bin/env bash
# Check, lint, test, and build the Tears binary from the Blood package in src/.
set -euo pipefail
cd "$(dirname "$0")/src"

blood check
blood lint
# The Rust tests need cargo and clippy.
if cargo clippy --version >/dev/null 2>&1; then blood test; else blood test --skip-tag rust; fi
blood build tears.main -o ../tears

echo
echo "Built ./tears. Try: ./tears seal demo"
