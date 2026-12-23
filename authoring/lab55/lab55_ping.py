# lab55_ping.py: งานเล็ก ๆ ของมะลิ พิมพ์เวลาออกมา 1 บรรทัด (ไม่เรียก Claude)
from datetime import datetime

print("มะลิยังเฝ้าร้านอยู่", datetime.now().strftime("%H:%M"))
