#!/bin/bash
# Proves the grader: the reference solution with the hidden tests as its own tests must score full marks,
# and the untouched starter must not.
f=$1; lang=${f##*-}; ext=$([ $lang = rust ] && echo rs || echo blood); j=$(mktemp -d); cp -r $f/start/. $j
echo "$(basename $f) starter   $(bash /b/grade.sh $j $f $lang)"
if [ $lang = rust ]; then cp $f/ref.rs $j/src/lib.rs; cp $f/hidden.rs $j/tests/spec.rs; else cp $f/ref.blood $j/lib.blood; cp $f/hidden.blood $j/spec_tests.blood; fi
mkdir -p /tmp/k; echo "$(basename $f) reference $(KEEP=/tmp/k bash /b/grade.sh $j $f $lang)"
grep -hE 'error|refused|fail' /tmp/k/r.log | head -5
[ $lang = blood ] && (cd $j; blood lint 2>&1 | head -8); for b in $f/bug*.$ext; do (n=$(basename $b .$ext); grep -hE '^error|^refused|does not compile' /tmp/k/$n.log | grep -v 'test failed\|target' | head -2 | sed "s/^/  $n: /"); done
