#!/bin/sh
# labs/14-network/reply.sh: ตอบ HTTP แบบง่ายที่สุด (nc เรียกสคริปต์นี้หนึ่งครั้งต่อหนึ่ง connection)
# อ่านบรรทัดแรกของ request แล้วอ่าน header ทิ้งจนเจอบรรทัดว่าง
read -r method path _
while read -r line; do
  [ "$line" = "$(printf '\r')" ] || [ -z "$line" ] && break
done
body="hello from $WHO (container $(hostname), listening on $BIND:80)"
echo "[$WHO] $method $path" >&2
printf 'HTTP/1.0 200 OK\r\nContent-Type: text/plain\r\nContent-Length: %s\r\nConnection: close\r\n\r\n%s\n' "$(( ${#body} + 1 ))" "$body"
