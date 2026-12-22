#!/bin/bash
# รันการทดลองบท 53 ทั้งชุดใน cloud: run53.sh <โฟลเดอร์ทดลองที่มี compose.yaml> <โฟลเดอร์เก็บผล>
# ต้องเปิด mock5354.py ไว้ก่อน (port 8765) · ใช้เวลาราว 13 นาที เพราะต้องรอ cron ติ๊กจริงและปิดเครื่อง 5 นาที
set -u
L=$(cd "$(dirname "$0")/../lab53" && pwd); T=$1; O=$2; D=hermes-data
mkdir -p "$T/$D" "$O"; cd "$T"
X="docker compose exec -T hermes hermes"; P="docker compose exec -T -u hermes hermes python3 -"; q() { grep -v "install out of sync"; }
show() { $P "${@:2}" < $L/cronshow.py > $O/$1 2>&1; }
docker compose up -d >/dev/null 2>&1; sleep 25
MOCKKEY="sk-ant-api03-$(printf 'mock%.0s' 1 2 3 4 5 6 7 8 9 10)-AAAA"   # key ปลอมสำหรับ mock เท่านั้น
printf 'ANTHROPIC_API_KEY=%s\nANTHROPIC_BASE_URL=http://host.docker.internal:8765\n' "$MOCKKEY" >> $D/.env
for kv in "model.provider anthropic" "model.default claude-sonnet-5-5" "model.base_url http://host.docker.internal:8765"; do $X config set $kv >/dev/null 2>&1; done
docker compose restart >/dev/null 2>&1; sleep 20
$X cron status 2>&1 | q > $O/53-status.out
(cd $D/cron && ls -lA) > $O/53-dir.out
mkdir -p $D/lab53/results $D/scripts $D/skills/lab53/stock-brief
cp $L/stock.csv $L/p1-friday.txt $D/lab53/; cp $L/lab53_*.py $D/scripts/; cp $L/SKILL.md $D/skills/lab53/stock-brief/
chown -R 10000:10000 $D/lab53 $D/scripts $D/skills/lab53
$X cron create "every 1m" --name lab53-low --script lab53_low.py --no-agent --deliver local 2>&1 | q > $O/53-create-low.out
sleep 130; show 53-show-low.out
$X cron create "0 8 * * 1-5" --name lab53-brief --skill stock-brief --monitor-script lab53_stock.py --deliver local 2>&1 | q > $O/53-create-brief.out
$X cron run lab53-brief 2>&1 | q > $O/53-run1.out; show 53-last1.out last lab53-brief
$X cron run lab53-brief 2>&1 | q > $O/53-run2.out; show 53-last2.out last lab53-brief
sed -i 's/^นมข้นจืด,10,10/นมข้นจืด,3,10/' $D/lab53/stock.csv
$X cron run lab53-brief 2>&1 | q > $O/53-run3.out; show 53-last3.out last lab53-brief
sleep 130; show 53-last-low.out last lab53-low
timeout 100 $X chat --query-file /opt/data/lab53/p1-friday.txt --format stream-json > $O/53-c1.jsonl 2>$O/53-c1.err; cp $O/53-c1.jsonl $D/lab53/results/c1-friday.jsonl
$X cron list 2>&1 | q > $O/53-list.out
docker compose stop > $O/53-stop.out 2>&1; sleep 300; docker compose up -d > $O/53-up.out 2>&1; sleep 90
$X cron runs --limit 6 2>&1 | q > $O/53-runs.out
show 53-show-after.out
show 53-tokens.out tokens
grep -a "cron.scheduler: Job\|cron.scheduler: Running\|cron.jobs" $D/logs/agent.log | tail -14 > $O/53-ag.out
cat $D/logs/errors.log | tail -6 > $O/53-err.out
for j in lab53-low lab53-brief lab53-friday; do $X cron remove $j 2>&1 | q; done > $O/53-remove.out
$X cron list 2>&1 | q > $O/53-list-final.out
echo done > $O/DONE
