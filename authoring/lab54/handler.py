# handler.py: hook แบบที่ 1 (gateway hook) Hermes เรียก handle() ทุกครั้งที่เกิด event ใน HOOK.yaml
import json
from datetime import datetime

LOG = "/opt/data/lab54/results/events.jsonl"


def handle(event_type, context):
    row = {
        "at": datetime.now().strftime("%H:%M:%S"),
        "event": event_type,
        "session": str(context.get("session_id", ""))[:14],
        "message": str(context.get("message", ""))[:40],
        "response": str(context.get("response", ""))[:40],
    }
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
