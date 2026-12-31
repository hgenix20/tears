#!/usr/bin/env bash
# End-to-end regression for the Tears gate, run against copies of the Bloom package.
#
# usage: ci/regression.sh [path/to/tears]
# env:   BLOOM=path/to/bloom/src   (default: the sibling checkout)
#
# Every "blocked" case is paired with a control that must pass, so a gate that
# rejects everything fails this script too. Originals are only ever copied.
set -uo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tears="$(realpath "${1:-$root/tears}")"
bloom="${BLOOM:-$root/../bloom/src}"
[ -x "$tears" ] || { echo "no tears binary at $tears" >&2; exit 2; }
[ -f "$bloom/package.blood" ] || { echo "no Bloom package at $bloom (set BLOOM)" >&2; exit 2; }
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
failures=0

# expect NAME WANT_EXIT WANT_TEXT COMMAND...
expect() {
    local name="$1" want="$2" text="$3" out code
    shift 3
    out="$("$@" 2>&1)"
    code=$?
    if [ "$code" -eq "$want" ] && [[ "$out" == *"$text"* ]]; then
        echo "ok    $name"
    else
        echo "FAIL  $name: exit $code (want $want), wanted text '$text', got:"
        sed 's/^/      /' <<<"$out"
        failures=$((failures + 1))
    fi
}
fresh() { rm -rf "$work/src"; cp -r "$bloom" "$work/src"; cd "$work" || exit 2; }
gate() { "$tears" gate src out.json; }
rename_test() { sed -i "s/^test \"step is deterministic\"/test \"$1\"/" src/kernel_tests.blood; }

echo "# version"
declared="$(sed -n 's/^ *version: "\(.*\)".*/\1/p' "$root/src/package.blood")"
expect "binary reports the package version $declared" 0 "tears $declared" "$tears" version

echo "# contract is required"
fresh; expect "unmodified Bloom passes" 0 "bundle:" gate
fresh; echo '{ nope' > src/tears.contract.json; expect "invalid contract is blocked" 1 "contract: invalid" gate
fresh; rm src/tears.contract.json; expect "missing contract is blocked" 1 "contract: missing" gate
fresh; echo '{"assumptions":[],"requirements":[]}' > src/tears.contract.json; expect "empty contract is blocked" 1 "contract: empty" gate

echo "# requirements match whole test names"
fresh; rename_test "todo later step is deterministic"; expect "longer test name does not count (gate)" 1 "unmapped" gate
expect "longer test name does not count (contract)" 1 "no test for R3" "$tears" contract src
fresh; rename_test "todo.step is deterministic"; expect "dotted test name does not count" 1 "unmapped" gate
fresh; expect "exact names map (contract)" 0 "3 requirements mapped" "$tears" contract src

echo "# overlapping work is serialized"
cat > "$work/o.json" <<'J'
[{"id":"wrap","touched":["kernel.blood"]},{"id":"page","touched":["app.js"]},{"id":"seed","touched":["kernel.blood"]}]
J
expect "shared file stays on one worker" 0 "wrap seed" "$tears" schedule "$work/o.json" 2
expect "one worker can run everything" 0 "worker 0: wrap page seed" "$tears" schedule "$work/o.json" 1

echo "# evidence is tied to the source"
fresh; gate >/dev/null 2>&1
expect "untouched source verifies" 0 "bundle OK (passed)" "$tears" verify out.json
mv src moved; expect "moved source verifies when named" 0 "bundle OK (passed)" "$tears" verify out.json moved; mv moved src
expect "absent source does not verify" 1 "source" "$tears" verify out.json absent
sed -i 's/DAMP: f32 = 0.985/DAMP: f32 = 9.0/' src/kernel.blood
expect "edited source does not verify" 1 "source" "$tears" verify out.json
fresh; gate >/dev/null 2>&1; sed -i 's/integration/Integration/' src/tears.contract.json
expect "edited contract does not verify" 1 "source" "$tears" verify out.json
fresh; "$tears" gate src src/tears.evidence.json >/dev/null 2>&1
expect "bundle written inside the package verifies" 0 "bundle OK (passed)" "$tears" verify src/tears.evidence.json

echo
echo "$failures failure(s)"
[ "$failures" -eq 0 ]
