#!/bin/bash
# Check the grader on every task, two containers at a time to stay light on memory.
export MSYS_NO_PATHCONV=1; here=$(pwd -W 2>/dev/null || pwd); python build.py fixtures && mkdir -p runs || exit 1
ls fixtures | grep -E "${1:-.}" | xargs -P 2 -I{} sh -c "docker run --rm --cpus 6 -m 1000m --network none -v '$here:/b:ro' bst-bench timeout 100 bash /b/selftest.sh /b/fixtures/{} > runs/self-{}.txt 2>&1"
cat runs/self-*
