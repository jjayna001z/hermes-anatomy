#!/bin/bash
# รันชุดทดลองเสริมของบท 52 (auto_load, external_dirs, write_approval, ledger, curator) ใน cloud
# run52x.sh <โฟลเดอร์ทดลองที่มี compose.yaml> <โฟลเดอร์เก็บผล> · ต้องเปิด mock5354.py ไว้ก่อน (port 8765)
set -u
L=$(cd "$(dirname "$0")/../lab52/extra" && pwd); T=$1; O=$2; D=hermes-data
mkdir -p "$T/$D" "$O"; cd "$T"
q() { grep -v "install out of sync"; }
X() { docker compose exec -T hermes hermes "$@" 2>&1 </dev/null | q; }
S() { docker compose exec -T hermes sh -c "$1" 2>&1 </dev/null | q; }
chat() { docker compose exec -T hermes hermes chat --query-file /opt/data/lab52/$1 --format stream-json 2>$O/$2.err </dev/null > $O/$2.jsonl; }
docker compose up -d >/dev/null 2>&1; sleep 25
MOCKKEY="sk-ant-api03-$(printf 'mock%.0s' 1 2 3 4 5 6 7 8 9 10)-AAAA"   # key ปลอมสำหรับ mock เท่านั้น
printf 'ANTHROPIC_API_KEY=%s\nANTHROPIC_BASE_URL=http://host.docker.internal:8765\n' "$MOCKKEY" >> $D/.env
for kv in "model.provider anthropic" "model.default claude-sonnet-5-5" "model.base_url http://host.docker.internal:8765"; do X config set $kv >/dev/null; done
docker compose restart >/dev/null 2>&1; sleep 20
mkdir -p $D/lab52/results $D/lab52/shared/closing-line $D/skills/lab52/shop-note
cp $L/closing-line.md $D/lab52/shared/closing-line/SKILL.md; cp $L/shop-note.md $D/skills/lab52/shop-note/SKILL.md; cp $L/x*.txt $D/lab52/
chown -R 10000:10000 $D/lab52 $D/skills/lab52
X config set skills.external_dirs [/opt/data/lab52/shared] > $O/ext-set.out
X skills list --source local > $O/ext-list.out
chat x1-ask.txt a1-index
X config set skills.auto_load [closing-line] > $O/auto-set.out
chat x1-ask.txt a2-autoload
S "grep -F 'API call #' /opt/data/logs/agent.log | tail -n 2" > $O/auto-api.out
X config unset skills.auto_load > $O/auto-unset.out; X config unset skills.external_dirs > $O/ext-unset.out
X config set skills.write_approval true > $O/wa-set.out
chat x3-edit.txt x3-edit
cat $D/pending/skills/*.json > $O/wa-pending.json; ID=$(basename $D/pending/skills/*.json .json)
X chat -q "/skills pending" > $O/wa-pending.out; X chat -q "/skills diff $ID" > $O/wa-diff.out
cat $D/skills/lab52/shop-note/SKILL.md > $O/note-before.md
X chat -q "/skills approve $ID" > $O/wa-approve.out; cat $D/skills/lab52/shop-note/SKILL.md > $O/note-after.md
X config unset skills.write_approval > $O/wa-unset.out
S "tail -n 1 /opt/data/skills/.curator_ledger.jsonl" > $O/ledger-raw.out
X curator ledger > $O/ledger.out; X curator rollback --list > $O/rb-list.out
E=$(python3 -c "import json;print(json.loads(open('$O/ledger-raw.out').read())['id'])")
X curator rollback $E --yes > $O/rb.out; cat $D/skills/lab52/shop-note/SKILL.md > $O/note-rb.md
S "grep -A 14 shop-note /opt/data/skills/.usage.json" > $O/usage-before.out
X curator adopt shop-note > $O/adopt.out
S "grep -A 14 shop-note /opt/data/skills/.usage.json" > $O/usage-after.out
python3 - "$D/skills/.usage.json" <<'P'
import json, sys
p = sys.argv[1]; d = json.load(open(p))
for k, v in d["shop-note"].items():
    if k.startswith("last_") and k.endswith("_at") and v:
        d["shop-note"][k] = "2026-01-01T00:00:00+00:00"
json.dump(d, open(p, "w"), indent=2, ensure_ascii=False)
P
S "grep -A 14 shop-note /opt/data/skills/.usage.json" > $O/usage-old.out
X curator run --dry-run > $O/cur-dry.out; X curator run > $O/cur-run.out
(cd $D/skills/.archive; ls) > $O/archive-dir.out; X curator list-archived > $O/archived.out
X curator restore shop-note > $O/restore.out
rm -r $D/skills/shop-note $D/lab52/shared
S "hermes config get skills.auto_load; hermes config get skills.external_dirs; hermes config get skills.write_approval" > $O/conf-final.out
S "grep -F -e 'tool skill_manage' -e 'API call #' /opt/data/logs/agent.log | tail -n 6" > $O/ag.out
tail -5 $D/logs/errors.log > $O/err.out
echo done > $O/DONE
