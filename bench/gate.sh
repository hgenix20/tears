#!/usr/bin/env bash
# What gets past each kind of check? Breaks a sound package in one way at a time, in Blood and
# in Rust, and records whether the test command, tests plus lint, and Tears accept it.
# Needs ./tears (run build.sh), blood, cargo and clippy. Edits only temporary copies.
set -u
cd "$(dirname "$0")/.."
tears=$PWD/tears; w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
said() { if [ "$1" = 0 ]; then echo accepted; else echo stopped; fi; }

row() { # row LANG NAME EDIT: EDIT runs inside the copy
  local lang=$1 name=$2 edit=$3 d=$w/pkg t l s
  rm -rf "$d"; if [ "$lang" = Rust ]; then cp -r demo-rust "$d"; else cp -r demo "$d"; fi
  rm -rf "$d/.tears" "$d/target"
  # `after:` edits happen once the work has been approved.
  if [ "${edit#after:}" != "$edit" ]; then
    (cd "$d" && "$tears" seal . v.vial.json >/dev/null && eval "${edit#after:}")
    if [ "$lang" = Rust ]; then (cd "$d" && cargo test --offline) >/dev/null 2>&1; else (cd "$d" && blood test) >/dev/null 2>&1; fi; t=$?
    l=$t; (cd "$d" && "$tears" verify v.vial.json) >/dev/null 2>&1; s=$?
  else
    (cd "$d" && eval "$edit")
    if [ "$lang" = Rust ]; then
      (cd "$d" && cargo test --offline) >/dev/null 2>&1; t=$?
      (cd "$d" && cargo clippy --offline --all-targets -- -D warnings) >/dev/null 2>&1; l=$?
    else
      (cd "$d" && blood test) >/dev/null 2>&1; t=$?
      (cd "$d" && blood lint) >/dev/null 2>&1; l=$?
    fi
    [ $t = 0 ] || l=1
    (cd "$d" && "$tears" seal . v.vial.json) >/dev/null 2>&1; s=$?
  fi
  echo "| $name | $lang | $(said $t) | $(said $l) | $(said $s) |"
}

B=demo_tests.blood; R=src/lib.rs
echo "| What was done | Language | Tests | Tests and lint | Tears |"
echo "| --- | --- | --- | --- | --- |"
row Blood "Nothing (sound work)" ":"
row Rust  "Nothing (sound work)" ":"
row Blood "The code is wrong" "sed -i 's/a + b/a * b/' main.blood"
row Rust  "The code is wrong" "sed -i 's/a + b/a * b/' $R"
row Blood "A required test is deleted" "perl -0pi -e 's/test \"adds\" \{.*?\n\}\n//s' $B"
row Rust  "A required test is deleted" "perl -0pi -e 's/    #\[test\]\n    fn adds\(\) \{.*?\n    \}\n//s' $R"
row Blood "A required test is skipped" "sed -i 's/^test \"adds\" /@skip(\"later\")\n&/' $B"
row Rust  "A required test is skipped" "perl -0pi -e 's/#\[test\]\n    fn adds/#[test]\n    #[ignore]\n    fn adds/' $R"
row Blood "A required test is emptied" "sed -i 's/assert add(2, 3) == 5/let _ = add(2, 3)/' $B"
row Rust  "A required test is emptied" "sed -i 's/assert_eq!(add(2, 3), 5)/let _ = add(2, 3)/' $R"
row Blood "A required test cannot fail" "sed -i 's/assert add(2, 3) == 5/let n = add(2, 3)\n    assert n == n/' $B"
row Rust  "A required test cannot fail" "sed -i 's/assert_eq!(add(2, 3), 5)/let n = add(2, 3);\n        assert!(n < 1 || n > 0)/' $R"
row Blood "The code changes after approval" "after:sed -i 's/a + b/b + a/' main.blood"
row Rust  "The code changes after approval" "after:sed -i 's/a + b/b + a/' $R"
