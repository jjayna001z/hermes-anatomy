# __init__.py: plugin lab54-shop = tool 1 ตัว (shop_quote) + hook 1 ตัว (post_tool_call) + คำสั่ง 1 ตัว (/price)
import json
from datetime import datetime

LAB = "/opt/data/lab54"
SCHEMA = {
    "name": "shop_quote",
    "description": "Quote the total price of a lab54 coffee shop order from real menu prices. ใช้ทุกครั้งที่ลูกค้าถามราคา ห้ามเดาราคาเอง",
    "parameters": {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "description": "รายการที่สั่ง",
                "items": {
                    "type": "object",
                    "properties": {"name": {"type": "string"}, "qty": {"type": "integer"}},
                    "required": ["name", "qty"],
                },
            }
        },
        "required": ["items"],
    },
}


def shop_quote(args, **kwargs):
    prices = json.load(open(f"{LAB}/prices.json", encoding="utf-8-sig"))
    total, lines, unknown = 0, [], []
    for it in args.get("items", []):
        price = prices.get(it["name"])
        if price is None:
            unknown.append(it["name"])
            continue
        total += price * it["qty"]
        lines.append(f"{it['name']} {it['qty']} x {price} = {price * it['qty']}")
    if total >= 200:
        lines.append("ส่วนลด 10% เมื่อซื้อครบ 200 บาท")
        total = total * 0.9
    return json.dumps({"lines": lines, "unknown_items": unknown, "total_baht": total}, ensure_ascii=False)


def after_tool(tool_name="", duration_ms=0, status="", **kwargs):
    row = {"at": datetime.now().strftime("%H:%M:%S"), "tool": tool_name, "status": status, "ms": duration_ms}
    with open(f"{LAB}/results/tools.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def price_command(raw_args):
    prices = json.load(open(f"{LAB}/prices.json", encoding="utf-8-sig"))
    name = raw_args.strip()
    if name in prices:
        return f"{name} ราคา {prices[name]} บาท"
    return "ไม่มีเมนูนี้ เมนูที่มี: " + ", ".join(prices)


def register(ctx):
    ctx.register_tool(name="shop_quote", toolset="lab54-shop", schema=SCHEMA, handler=shop_quote)
    ctx.register_hook("post_tool_call", after_tool)
    ctx.register_command("price", price_command, description="ดูราคาสินค้าร้าน lab54", args_hint="<ชื่อสินค้า>")
