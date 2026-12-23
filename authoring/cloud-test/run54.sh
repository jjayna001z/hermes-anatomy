#!/bin/bash
# รันการทดลองบท 54 ทั้งชุดใน cloud: run54.sh <โฟลเดอร์ทดลองที่มี compose.yaml> <โฟลเดอร์เก็บผล>
# ต้องเปิด mock5354.py ไว้ก่อน (port 8765) · ใช้เวลาราว 5 นาที
set -u
L=$(cd "$(dirname "$0")/../lab54" && pwd); T=$1; O=$2; D=hermes-data
mkdir -p "$T/$D" "$O"; cd "$T"
X="docker compose exec -T hermes hermes"; P="docker compose exec -T -u hermes hermes python3 -"; q() { grep -v "install out of sync"; }
own() { chown -R 10000:10000 $D/lab54 $D/plugins $D/hooks; }
chat() { timeout 100 $X chat ${3:-} --query-file /opt/data/lab54/$1 --format stream-json > $O/$2.jsonl 2>$O/$2.err; cp $O/$2.jsonl $D/lab54/results/$2.jsonl; }
docker compose up -d >/dev/null 2>&1; sleep 25
MOCKKEY="sk-ant-api03-$(printf 'mock%.0s' 1 2 3 4 5 6 7 8 9 10)-AAAA"   # key ปลอมสำหรับ mock เท่านั้น
printf 'ANTHROPIC_API_KEY=%s\nANTHROPIC_BASE_URL=http://host.docker.internal:8765\n' "$MOCKKEY" >> $D/.env
for kv in "model.provider anthropic" "model.default claude-sonnet-5-5" "model.base_url http://host.docker.internal:8765"; do $X config set $kv >/dev/null 2>&1; done
mkdir -p $D/lab54/results $D/hooks/lab54-bell $D/plugins
ls -A $D/hooks > $O/54-dir.out
cp $L/HOOK.yaml $L/handler.py $D/hooks/lab54-bell/; own
docker compose restart > $O/54-restart.out 2>&1; sleep 25
docker compose logs 2>&1 | grep "\[hooks\]" > $O/54-hooklog.out
cp $D/lab54/results/events.jsonl $O/54-events0.out
cp $L/prices.json $L/p1-quote.txt $L/p2-secret.txt $L/guard.py $L/secret-recipe.txt $L/payload.json $D/lab54/; own
chat p1-quote.txt q1-no-plugin
mkdir -p $D/plugins/lab54-shop; cp $L/plugin.yaml $L/__init__.py $D/plugins/lab54-shop/; own
$X plugins list --user --plain 2>&1 | q > $O/54-plist0.out
$X plugins validate /opt/data/plugins/lab54-shop 2>&1 | q > $O/54-validate.out
grep -F -e 'loadable' -e 'declared tools' -e 'declared hooks' -e 'security scan' -e 'Validation' $O/54-validate.out > $O/54-validate-short.out
$X plugins enable lab54-shop 2>&1 | q > $O/54-enable.out
$X plugins list --user --plain 2>&1 | q > $O/54-plist1.out
chat p1-quote.txt q2-plugin
cp $D/lab54/results/tools.jsonl $O/54-tools1.out
$X config set hooks.pre_tool_call "[{matcher: 'read_file|terminal', command: python3 /opt/data/lab54/guard.py, timeout: 10}]" 2>&1 | q > $O/54-set.out
$X hooks list 2>&1 | q > $O/54-hlist0.out
$X hooks test pre_tool_call --for-tool read_file --payload-file /opt/data/lab54/payload.json 2>&1 | q > $O/54-htest.out
chat p2-secret.txt s3-no-consent
chat p2-secret.txt s4-guard --accept-hooks
$X hooks list 2>&1 | q > $O/54-hlist1.out
S() { docker compose exec -T hermes sh -c "$1" 2>&1 </dev/null | q; }
HX() { $X "$@" 2>&1 </dev/null | q; }
S "grep -F -e 'read_file' /opt/data/lab54/results/tools.jsonl | tail -n 4" > $O/54-tools-short.out
S "grep -o -E 'gateway:startup|agent:start|agent:end' /opt/data/lab54/results/events.jsonl | sort | uniq -c" > $O/54-events-short.out
$P lab54 - < $L/../lab50/answer.py > $O/54-answers-all.out 2>&1
grep -a "agent.shell_hooks: shell\|tool shop_quote\|Tool read_file returned" $D/logs/agent.log > $O/54-ag.out
# ---- แบบฝึกเพิ่ม (doctor, modify, approve, pre_llm_call, --safe-mode, /price)
HX hooks doctor > $O/54x-doctor1.out
cp $L/guard2.py $D/lab54/guard.py; cp $L/stock-note.py $L/menu-*.txt $L/stock.txt $L/trash.txt $L/p3-menu.txt $L/p4-delete.txt $L/p5-stock.txt $D/lab54/; own
HX hooks doctor > $O/54x-doctor2.out
chat p3-menu.txt x1-modify; chat p4-delete.txt x2-approve
python3 "$L/../cloud-test/approve54.py" "$T" > $O/54x-approve.out 2>&1      # แชตโต้ตอบ กด Allow once (ต้องมี pexpect, pyte)
S "grep -F -e 'terminal' /opt/data/lab54/results/tools.jsonl | tail -n 2; ls /opt/data/lab54/trash.txt" > $O/54x-tools-term.out 2>&1
HX config set hooks.pre_llm_call "[{command: python3 /opt/data/lab54/stock-note.py, timeout: 10}]" > $O/54x-set-llm.out
HX hooks test pre_llm_call > $O/54x-htest-llm.out
HX hooks revoke "python3 /opt/data/lab54/guard.py" > $O/54x-revoke1.out
chat p5-stock.txt x3-stock --accept-hooks
HX hooks doctor > $O/54x-doctor3.out
chat p5-stock.txt x4-safe "--safe-mode --provider anthropic --model claude-sonnet-5-5"
cp $L/init2.py $D/plugins/lab54-shop/__init__.py; own
HX plugins disable lab54-shop > $O/54x-pdis.out; HX plugins enable lab54-shop > $O/54x-pen.out
HX chat -q "/price ลาเต้" > $O/54x-price.out
cp $D/lab54/results/tools.jsonl $O/54-tools2.out; cp $D/lab54/results/events.jsonl $O/54-events.out
tail -8 $D/logs/errors.log > $O/54-err.out; grep -c ERROR $D/logs/errors.log > $O/54-errcount.out
S "grep -F -e 'tool terminal' -e 'auto-approved' /opt/data/logs/agent.log | tail -n 4" > $O/54x-ag.out
# ---- เก็บกวาด
$X plugins disable lab54-shop 2>&1 | q > $O/54-disable.out
$X hooks revoke "python3 /opt/data/lab54/guard.py" 2>&1 | q > $O/54-revoke.out
$X hooks revoke "python3 /opt/data/lab54/stock-note.py" 2>&1 | q > $O/54x-revoke2.out
$X config unset hooks.pre_tool_call 2>&1 | q > $O/54-unset.out
$X config unset hooks.pre_llm_call 2>&1 | q > $O/54x-unset2.out
rm -r $D/hooks/lab54-bell $D/plugins/lab54-shop
docker compose restart >/dev/null 2>&1; sleep 25
$X hooks list 2>&1 | q > $O/54-hlist2.out; $X plugins list --user --plain 2>&1 | q > $O/54-plist2.out
echo done > $O/DONE
