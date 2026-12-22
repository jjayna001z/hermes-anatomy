#!/bin/bash
# รันการทดลองบท 53 ทั้งชุดใน cloud: run53.sh <โฟลเดอร์ทดลองที่มี compose.yaml> <โฟลเดอร์เก็บผล>
# ต้องเปิด mock5354.py ไว้ก่อน (port 8765) · ใช้เวลาราว 15 นาที เพราะต้องรอ cron ติ๊กจริงและปิดเครื่อง 6 นาที
# grep -E ในไฟล์นี้ใช้แทน findstr ของ Windows (ผลเป็นบรรทัดเดียวกัน)
set -u
L=$(cd "$(dirname "$0")/../lab53" && pwd); T=$1; O=$2; D=hermes-data
mkdir -p "$T/$D" "$O"; cd "$T"
q() { grep -v "install out of sync"; }
X() { docker compose exec -T hermes hermes "$@" 2>&1 </dev/null | q; }
S() { docker compose exec -T hermes sh -c "$1" 2>&1 </dev/null | q; }
idof() { grep -m1 "Created job" "$O/$1" | sed 's/.*: //'; }
last() { S "ls -t /opt/data/cron/output/$1/*.md | head -n 1 | xargs tail -v -n $2"; }
docker compose up -d >/dev/null 2>&1; sleep 25
MOCKKEY="sk-ant-api03-$(printf 'mock%.0s' 1 2 3 4 5 6 7 8 9 10)-AAAA"   # key ปลอมสำหรับ mock เท่านั้น
printf 'ANTHROPIC_API_KEY=%s\nANTHROPIC_BASE_URL=http://host.docker.internal:8765\n' "$MOCKKEY" >> $D/.env
for kv in "model.provider anthropic" "model.default claude-sonnet-5-5" "model.base_url http://host.docker.internal:8765"; do X config set $kv >/dev/null; done
docker compose restart >/dev/null 2>&1; sleep 20
X cron status > $O/53-status.out
mkdir -p $D/lab53/results $D/scripts $D/skills/lab53/stock-brief
cp $L/stock.csv $L/p1-friday.txt $D/lab53/; cp $L/lab53_*.py $D/scripts/; cp $L/SKILL.md $D/skills/lab53/stock-brief/
chown -R 10000:10000 $D/lab53 $D/scripts $D/skills/lab53
# ① งาน no-agent
X cron create "every 1m" --name lab53-low --script lab53_low.py --no-agent --deliver local > $O/53-create-low.out; LOW=$(idof 53-create-low.out)
sleep 200
X cron runs $LOW --limit 3 > $O/53-runs-low.out
grep -E '"name"|"next_run_at"|"last_run_at"|"last_status"' $D/cron/jobs.json > $O/53-jobs-json.out
(cd $D/cron/output/$LOW; for f in *.md; do printf '\n%s\n\n\n' "$f"; cat "$f"; echo; done) > $O/53-type-low.out
X cron runs lab53-low > $O/53-runs-name.out
# ② งานที่มีตัวเฝ้า
X cron create "0 8 * * 1-5" --name lab53-brief --skill stock-brief --monitor-script lab53_stock.py --deliver local > $O/53-create-brief.out; BRIEF=$(idof 53-create-brief.out)
X cron run lab53-brief > $O/53-run1.out; last $BRIEF 5 > $O/53-last1.out; cp $D/cron/output/$BRIEF/*.md $O/53-full1.md
X cron run lab53-brief > $O/53-run2.out; last $BRIEF 5 > $O/53-last2.out
sed -i 's/^นมข้นจืด,10,10/นมข้นจืด,3,10/' $D/lab53/stock.csv
X cron run lab53-brief > $O/53-run3.out; last $BRIEF 28 > $O/53-last3.out
ls $D/cron/output/$BRIEF > $O/53-dir-brief.out
sleep 130; last $LOW 5 > $O/53-last-low.out
# ③ สั่งในแชต
timeout 100 docker compose exec -T hermes hermes chat --query-file /opt/data/lab53/p1-friday.txt --format stream-json > $O/53-c1.jsonl 2>$O/53-c1.err </dev/null; cp $O/53-c1.jsonl $D/lab53/results/c1-friday.jsonl
LIST="hermes cron list | grep -F -e 'Name:' -e 'Schedule:' -e 'Mode:' -e 'Changed:' -e 'Next run:'"
S "$LIST" > $O/53-list-short.out
# ④ ปลายทาง
X cron create "0 8 * * *" --name lab53-broken --script lab53_broken.py --no-agent --deliver bot-chat --failure-deliver local > $O/53-create-broken.out
X cron run lab53-broken > $O/53-broken1.out; X cron incidents > $O/53-incidents.out; X sessions list --limit 3 > $O/53-sess-before.out
X cron edit lab53-broken --failure-deliver bot-chat > $O/53-edit-broken.out
X cron run lab53-broken > $O/53-broken2.out; sleep 10; X sessions list --limit 3 > $O/53-sess-after.out
X cron edit lab53-low --deliver all > $O/53-edit-all.out; X cron run lab53-low > $O/53-run-all.out
S "hermes cron list | grep -A 12 'lab53-low' | grep -F -e 'Name:' -e 'Deliver:' -e 'Execution:' -e 'not delivered: '" > $O/53-list-all.out
X cron edit lab53-low --deliver inbox > $O/53-edit-inbox.out
X cron edit lab53-low --deliver local > $O/53-edit-local.out
# ⑤ ปิดเครื่อง 6 นาที เทียบ 3 งาน
X cron create "every 1m" --name lab53-skip --script lab53_low.py --no-agent --deliver local --catch-up off > $O/53-create-skip.out
X cron create "in 3m" --name lab53-once --script lab53_low.py --no-agent --deliver local > $O/53-create-once.out
docker compose stop > $O/53-stop.out 2>&1; sleep 360; docker compose up -d > $O/53-up.out 2>&1; sleep 120
X cron runs --limit 10 > $O/53-runs.out
S "hermes cron list | grep -F -e 'Name:' -e 'Schedule:'" > $O/53-list-after.out
# ⑥ token และ log
BOT=$(grep "Bot Chat" $O/53-sess-after.out | grep -o 'local-[0-9a-f]\{8\}')
X sessions export --session-id $BOT --format md /opt/data/lab53/results/bot-chat > $O/53-export-bot.out; cat $D/lab53/results/bot-chat/*.md > $O/53-bot-chat.md
S "grep -F 'API call #' /opt/data/logs/agent.log | tail -n 8" > $O/53-api.out
X sessions list --source cron --limit 5 > $O/53-sess-cron.out
grep -a "cron.scheduler: Job\|cron.scheduler: Running\|cron.jobs\|cron.missed" $D/logs/agent.log | tail -30 > $O/53-ag.out
tail -8 $D/logs/errors.log > $O/53-err.out
# ⑦ จำนวนไฟล์ผล
ls $D/cron/output/$LOW > $O/53-dir-low-before.out
X config set cron.output_retention 3 > $O/53-ret-set.out; X cron run lab53-low > $O/53-ret-run.out
ls $D/cron/output/$LOW > $O/53-dir-low-after.out
X config unset cron.output_retention > $O/53-ret-unset.out
for j in lab53-low lab53-brief lab53-friday lab53-broken lab53-skip lab53-once; do X cron remove $j; done > $O/53-remove.out
X cron list > $O/53-list-final.out
echo done > $O/DONE
