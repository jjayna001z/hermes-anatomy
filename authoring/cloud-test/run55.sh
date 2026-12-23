#!/bin/bash
# รันการทดลองบท 55 ทั้งชุดใน cloud: run55.sh <โฟลเดอร์ทดลองที่มี compose.yaml> <โฟลเดอร์เก็บผล>
# ต้องเปิด mock5354.py ไว้ก่อน (port 8765) · ใช้เวลาราว 7 นาที เพราะต้องรอ cron ติ๊กจริง
set -u
L=$(cd "$(dirname "$0")/../lab55" && pwd); T=$1; O=$2; D=hermes-data; B=lab55-barista; W=lab55-twin; P=$D/profiles/$B
mkdir -p "$T/$D" "$O"; cd "$T"
q() { grep -v "install out of sync"; }
X() { docker compose exec -T hermes hermes "$@" 2>&1 </dev/null | q; }
S() { docker compose exec -T hermes sh -c "$1" 2>&1 </dev/null | q; }
own() { chown -R 10000:10000 $D/lab55 $D/workspace $D/memories $D/profiles 2>/dev/null; }
wtype() { for f in "$@"; do [ -f "$f" ] && { printf '\n%s\n\n\n' "$(echo "$f" | sed 's|^hermes-data|D:\\hermes-learn\\hermes-data|; s|/|\\|g')"; cat "$f"; echo; }; done; }
chat() { timeout 100 docker compose exec -T hermes hermes ${3:-} chat --query-file /opt/data/lab55/$1 --format stream-json > $O/$2.jsonl 2>$O/$2.err </dev/null; cp $O/$2.jsonl $D/lab55/results/; }
docker compose up -d >/dev/null 2>&1; sleep 25
MOCKKEY="sk-ant-api03-$(printf 'mock%.0s' 1 2 3 4 5 6 7 8 9 10)-AAAA"   # key ปลอมสำหรับ mock เท่านั้น
printf 'ANTHROPIC_API_KEY=%s\nANTHROPIC_BASE_URL=http://host.docker.internal:8765\n' "$MOCKKEY" >> $D/.env
for kv in "model.provider anthropic" "model.default claude-sonnet-5-5" "model.base_url http://host.docker.internal:8765"; do X config set $kv >/dev/null; done
# ของที่ผู้เรียนมีจากบท 51: USER.md ของ default
mkdir -p $D/lab55/results $D/workspace $D/memories; printf 'ชื่อเล่น: บอส · ชอบให้ตอบสั้น ๆ เป็นข้อ ๆ ไม่เกิน 3 ข้อ' > $D/memories/USER.md; own
docker compose restart >/dev/null 2>&1; sleep 25
# ① สร้าง
X profile list > $O/55-list0.out
X profile create $B --description "coffee shop helper" > $O/55-create.out
ls -A $P > $O/55-dir.out
grep multiplex_profiles $D/config.yaml > $O/55-mux.out
cp $L/SOUL.md $P/; cp $L/p*.txt $D/lab55/; own
# ② ความจำแยกกัน
chat p1-remember.txt a1-remember "-p $B"
wtype $D/memories/*.md $P/memories/*.md > $O/55-mem.out
chat p2-ask.txt a2-barista "-p $B"; chat p2-ask.txt a3-default
X -p $B sessions list --all --limit 3 > $O/55-sess-b.out; X sessions list --all --limit 3 > $O/55-sess-d.out
# ③ ไม่ใช่กำแพง
cp $L/owner-note.txt $D/workspace/; own
chat p3-peek.txt a4-peek "-p $B"
# ④ โคลน
X profile create $W --clone-from $B > $O/55-clone.out
wtype $D/profiles/$W/memories/*.md > $O/55-mem-twin.out; X -p $W sessions list --all --limit 3 > $O/55-sess-w.out
# ⑤ profile use
X profile use $B > $O/55-use.out; X profile > $O/55-status-b.out; cat $D/active_profile > $O/55-active.out
X profile use default > $O/55-use-d.out; X profile > $O/55-status-d.out
# ⑥ cron และการพัก
mkdir -p $P/scripts; cp $L/lab55_ping.py $P/scripts/; own
X -p $B cron create "every 1m" --name lab55-ping --script lab55_ping.py --no-agent --deliver local > $O/55-cron-create.out
X -p $B cron list > $O/55-cron-b.out; X cron list > $O/55-cron-d.out
sleep 135; X -p $B cron runs --limit 3 > $O/55-runs1.out
X -p $B gateway stop > $O/55-stop.out; X profile list > $O/55-list1.out
sleep 130; date -u > $O/55-date2.out; X -p $B cron runs --limit 3 > $O/55-runs2.out
X -p $B gateway start > $O/55-start.out
# ⑦ ส่งออก
X profile export $B -o /opt/data/lab55/results/barista.tar.gz > $O/55-export.out
S "tar -tzf /opt/data/lab55/results/barista.tar.gz | grep -E '/([.]env|SOUL[.]md|config[.]yaml|MEMORY[.]md|USER[.]md|state[.]db|jobs[.]json)$'" > $O/55-tar.out
# ⑧ token และ log
S "grep -H -F 'API call #' /opt/data/logs/agent.log /opt/data/profiles/$B/logs/agent.log | tail -n 8" > $O/55-api.out
S "grep -F '[MULTIPLEX]' /opt/data/logs/gateway.log | tail -n 8" > $O/55-gw.out
S "grep -H -F ERROR /opt/data/logs/errors.log /opt/data/profiles/$B/logs/errors.log | tail -n 5" > $O/55-err.out
# ⑨ เก็บกวาด
X profile delete $W --yes > $O/55-del-w.out; X profile delete $B --yes > $O/55-del-b.out
X profile import /opt/data/lab55/results/barista.tar.gz > $O/55-import.out; X -p $B sessions list --all --limit 3 > $O/55-sess-imp.out; X profile delete $B --yes >/dev/null
X profile list > $O/55-list2.out; ls -A $D/profiles > $O/55-dir2.out; grep multiplex_profiles $D/config.yaml > $O/55-mux2.out
echo done > $O/DONE
