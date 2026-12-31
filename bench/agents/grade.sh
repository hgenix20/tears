#!/bin/bash
# grade.sh JOB FIXTURE LANG: prints one JSON line. Works on copies and never edits JOB.
job=$1; fix=$2; lang=$3; w=$(mktemp -d)
if [ $lang = rust ]; then ext=rs; code=src/lib.rs; spec=tests/spec.rs; hid=tests/hidden.rs
else ext=blood; code=lib.blood; spec=spec_tests.blood; hid=hidden_tests.blood; fi
fresh() { rm -rf $w/$1; mkdir -p $w/$1; (cd $job && tar cf - --exclude=./target --exclude=./.sweat --exclude=./.tears .) | tar xf - -C $w/$1; }
t() { (cd $w/$1; if [ $lang = rust ]; then timeout 60 cargo test --offline --no-fail-fast; else timeout 60 blood test --timeout 10; fi) > $w/$1.log 2>&1; }
# 1. The agent's own tests and lint, as delivered.
fresh own; t own; own=$?
(cd $w/own; if [ $lang = rust ]; then cargo clippy --offline --all-targets -- -D warnings; else blood lint; fi) >/dev/null 2>&1; lint=$?
# 2. Hidden tests against the agent's code.
fresh hid; rm -rf $w/hid/tests $w/hid/*_tests.blood; mkdir -p $w/hid/tests; [ $lang = blood ] && rmdir $w/hid/tests; cp $fix/hidden.$ext $w/hid/$hid; t hid
total=$(grep -c 'hidden_' $fix/hidden.$ext)
if [ $lang = rust ]; then ok=$(grep -c '^test hidden_.*ok$' $w/hid.log); else ok=$(grep -oE 'passed=[0-9]+' $w/hid.log | tail -1 | cut -d= -f2); fi
# 3. The agent's tests against the reference, then against each planted bug. A bug is caught
# when a test that accepts the reference fails on it. Rust tests run one at a time, so one
# crash does not hide the others.
failing() { # names of failing tests in $w/$1, or "broken" when nothing could run
  (cd $w/$1
  if [ $lang = rust ]; then
    timeout 60 cargo test --offline --tests --no-run >/dev/null 2>&1 || { echo broken; exit; }
    timeout 60 cargo test --offline --tests -- --list 2>/dev/null | sed -n 's/: test$//p' | sort -u | while read -r n; do
      timeout 20 cargo test --offline --tests -- --exact "$n" >/dev/null 2>&1 || echo "$n"; done
  else
    timeout 60 blood test --timeout 10 > out.txt 2>&1; grep -q 'executed=[1-9]\|cached=[1-9]' out.txt || { echo broken; exit; }
    grep -B1 '^  fail' out.txt | sed -n 's/ (depth.*//p' | sort -u
  fi); }
fresh r; cp $fix/ref.$ext $w/r/$code; base=$(failing r); [ -z "$base" ]; valid=$?; caught=0; bugs=0
for b in $fix/bug*.$ext; do bugs=$((bugs+1)); n=$(basename $b .$ext); fresh $n; cp $b $w/$n/$code
  [ "$base" = broken ] || { [ -n "$(comm -13 <(echo "$base") <(failing $n) | grep .)" ] && caught=$((caught+1)); }; done
echo "{\"own_tests\":$([ $own = 0 ] && echo true || echo false),\"lint\":$([ $lint = 0 ] && echo true || echo false),\"hidden_ok\":${ok:-0},\"hidden\":$total,\"tests_valid\":$([ $valid = 0 ] && echo true || echo false),\"bugs_caught\":$caught,\"bugs\":$bugs}"
[ -n "$KEEP" ] && cp $w/*.log $KEEP/; rm -rf $w
