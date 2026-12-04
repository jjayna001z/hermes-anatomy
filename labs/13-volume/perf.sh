#!/bin/sh
# labs/13-volume/perf.sh: เขียนไฟล์เล็ก 1000 ไฟล์ แล้วจับเวลา เทียบ named volume (/data) กับ bind mount (/shared)
# รันใน container: sh /lab/perf.sh   (ลบไฟล์ทดสอบเองตอนจบ)
for dir in /data /shared; do
  echo "== $dir: write 1000 small files =="
  mkdir -p "$dir/perf"
  # time = จับเวลาคำสั่ง แล้วพิมพ์ real (เวลาจริงที่ผ่านไป)
  time sh -c 'i=1; while [ $i -le 1000 ]; do echo $i > "$1/perf/f$i.txt"; i=$((i + 1)); done' sh "$dir"
  rm -rf "$dir/perf"
done
