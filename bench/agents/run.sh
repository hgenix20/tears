#!/bin/bash
# run.sh TASK LANG SWEAT TEARS PROMPT: one build. The hidden tests and planted bugs are not in this container.
task=$1; lang=$2; sweat=$3; tears=$4; style=$5
cp /b/agent /usr/local/bin/agent; chmod +x /usr/local/bin/agent
[ $sweat = 1 ] && cp /b/bin/sweat /usr/local/bin/; [ $tears = 1 ] && cp /b/bin/tears /usr/local/bin/
mkdir -p /work; cp -r /start /work/job; cd /work/job; [ $tears = 1 ] && cp /oath.json tears.oath.json
if [ $lang = rust ]; then check="cargo test && cargo clippy --all-targets -- -D warnings"; else check="blood test && blood lint"; fi
body=$(cat /prompt.txt)
s=$(date +%s%N)
if [ $sweat = 1 ]; then
  python3 - "$body" "$check" $tears <<'P'
import json,sys
json.dump({"package":"/work/job","agent":["agent","{brief}"],"tears":["tears"] if sys.argv[3]=="1" else [],"hydration":4,"minutes":6,
 "steps":[{"id":"build","goal":sys.argv[1],"check":["sh","-c",sys.argv[2]],"drips":3}]},open("/work/plan.json","w"))
P
  cd /work; sweat run plan.json > /out/log.txt 2>&1; code=$?
else
  p="$body"
  [ $style = full ] && p="$p

You are done when this passes:
    $check"
  [ $tears = 1 ] && p="$p

Then run this, and fix what it refuses until it passes:
    tears seal .

Do not change tears.oath.json. It says what the work must do."
  timeout 720 agent "$p" > /out/log.txt 2>&1; code=$?
  [ $tears = 1 ] && [ $code = 0 ] && { tears verify tears.vial.json . | grep -q 'OK (passed)'; code=$?; }
fi
e=$(date +%s%N)
echo "{\"finished\":$([ $code = 0 ] && echo true || echo false),\"seconds\":$(( (e-s)/1000000000 ))}" > /out/run.json
cd /work/job; rm -rf target; cp -r /work/job /out/job; cp -r /root/.claude/projects /out/sessions 2>/dev/null; true
