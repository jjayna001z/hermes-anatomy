#!/bin/bash
# รันการทดลองบท 52 ใน cloud (ต่อจาก hermes-data ของบท 50-51) เก็บผลลง /home/user/w/out52
set -u
cd /tmp/t50
O=/home/user/w/out52; rm -rf $O; mkdir -p $O
X="docker compose exec -T hermes hermes"; C="$X chat"; P="docker compose exec -T -u hermes hermes python3 -"
L=/home/user/w/l52/lab; R=hermes-data/lab52/results
docker compose up -d >/dev/null 2>&1
(cd hermes-data/skills && ls -la) > $O/52-dir-before.out
$X skills list --source local 2>&1 > $O/52-list-local-before.out
$X prompt-size 2>&1 | grep -v pnpm | sed -n 1,8p > $O/52-psize-before.out
mkdir -p $R; cp $L/today.md $L/p*.txt hermes-data/lab52/; sudo mkdir -p hermes-data/skills/lab52/team-daily-report; sudo cp $L/SKILL.md hermes-data/skills/lab52/team-daily-report/SKILL.md; sudo chown -R 10000:10000 hermes-data/lab52 hermes-data/skills/lab52
$P < $L/skillshow.py > $O/52-show-before.out 2>&1
$X skills list --source local 2>&1 > $O/52-list-local.out
$X prompt-size 2>&1 | grep -v pnpm | sed -n 1,8p > $O/52-psize-after.out
timeout 110 $C --query-file /opt/data/lab52/p1-report.txt --format stream-json > /tmp/x.jsonl 2>$O/52-r1.err; cp /tmp/x.jsonl $R/r1-with-skill.jsonl; cp /tmp/x.jsonl $O/52-r1.jsonl; sleep 1
$P < $L/skillshow.py > $O/52-show-after1.out 2>&1
$X config set skills.disabled '["team-daily-report"]' > $O/52-disable.out 2>&1
$X skills list --source local 2>&1 > $O/52-list-disabled.out
timeout 110 $C --query-file /opt/data/lab52/p1-report.txt --format stream-json > /tmp/x.jsonl 2>$O/52-r2.err; cp /tmp/x.jsonl $R/r2-no-skill.jsonl; cp /tmp/x.jsonl $O/52-r2.jsonl; sleep 1
$X config set skills.disabled '[]' > $O/52-enable.out 2>&1
timeout 110 $C --query-file /opt/data/lab52/p3-create.txt --format stream-json > /tmp/x.jsonl 2>$O/52-c3.err; cp /tmp/x.jsonl $R/c3-create.jsonl; cp /tmp/x.jsonl $O/52-c3.jsonl; sleep 1
(cd hermes-data/skills/lab52 && find . -type f | sort) > $O/52-find.out; sudo cat hermes-data/skills/lab52/thai-date/SKILL.md > $O/52-thai-date.out 2>&1
$P < $L/skillshow.py > $O/52-show-after3.out 2>&1
timeout 110 $C --query-file /opt/data/lab52/p4-date.txt --format stream-json > /tmp/x.jsonl 2>$O/52-d4.err; cp /tmp/x.jsonl $R/d4-use-new.jsonl; cp /tmp/x.jsonl $O/52-d4.jsonl; sleep 1
$P lab52 < /home/user/w/g/lab50/tokens.py > $O/52-tokens.out 2>&1
$P < $L/skillshow.py > $O/52-show-final.out 2>&1
grep -n 'skill_view\|skill_manage' hermes-data/logs/agent.log | tail -12 > $O/52-ag-skill.out
grep -n 'API call #' hermes-data/logs/agent.log | tail -10 > $O/52-ag-api.out
grep -n 'inbound message\|response ready' hermes-data/logs/gateway.log | tail -8 > $O/52-gw.out
grep -n 'WARNING\|ERROR' hermes-data/logs/errors.log | tail -6 > $O/52-err.out
$X curator status 2>&1 | grep -v pnpm | head -20 > $O/52-curator.out
