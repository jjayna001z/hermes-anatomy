# labs/16-disk/Dockerfile: image ทดลองบท 16 (docker system df และลบของแบบปลอดภัย)
# compose สร้าง image ชื่อ lesson16-fat (= ชื่อ project + ชื่อ service) จากไฟล์นี้
FROM alpine:3.24.4
# ป้ายไว้ค้นหาของบทนี้: docker images --filter label=lesson=16
LABEL lesson="16"
# layer ใหญ่: ไฟล์ศูนย์ 40 MB (ไม่ขึ้นกับ VERSION จึงใช้ build cache ซ้ำได้)
RUN dd if=/dev/zero of=/fat.bin bs=1M count=40
# layer เล็ก: เปลี่ยนทุกครั้งที่ VERSION เปลี่ยน
ARG VERSION=v1
RUN echo "lesson16 image $VERSION" > /version.txt
