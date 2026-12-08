# labs/17-multistage/Dockerfile: Dockerfile แบบหลาย stage ขนาดย่อ (บท 17)
# โครงเดียวกับ Dockerfile ของ hermes-agent: stage สร้างของ → stage สุดท้ายหยิบแค่ผลลัพธ์

# ---- stage 1: builder (เหมือน sqlite_build / frontend_build ของ Hermes) ----
FROM alpine:3.24.4 AS builder
# "เครื่องมือ" 20 MB ที่ใช้แค่ตอน build ไม่ควรติดไปใน image สุดท้าย
RUN dd if=/dev/zero of=/build-tools.bin bs=1M count=20
RUN mkdir /out && echo "hello from stage builder" > /out/message.txt

# ---- stage 2: final (เหมือน runtime ของ Hermes) ----
FROM alpine:3.24.4 AS final
LABEL lesson="17"
# ผู้ใช้ UID 10000 home อยู่ที่ /data (เหมือน Dockerfile:178 ของ Hermes)
RUN adduser -D -u 10000 -h /data app
WORKDIR /app
# หยิบแค่ผลลัพธ์จาก builder (เหมือน COPY --from= ของ Hermes)
COPY --from=builder /out/message.txt /app/message.txt
ENV APP_HOME=/data
USER app
VOLUME [ "/data" ]
# ENTRYPOINT = โปรแกรมที่รันเสมอ · CMD = argument เริ่มต้น (ทับได้ตอน run)
ENTRYPOINT [ "cat" ]
CMD [ "/app/message.txt" ]
