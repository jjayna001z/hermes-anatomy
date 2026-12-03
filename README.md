# hermes-anatomy

บทเรียนเรียนรู้ Hermes Agent (NousResearch/hermes-agent) ตั้งแต่ติดตั้งบน Windows จนเข้าใจ anatomy ภายในทุกชั้น

- เนื้อหาแต่ละบท: GitHub Issues (หนึ่งบทต่อหนึ่ง issue)
- โค้ดต้นทาง: `upstream/hermes-agent` (git submodule ปักหมุด commit)

## Commit ที่ปักหมุด

| submodule | commit | release | Docker image |
|---|---|---|---|
| `upstream/hermes-agent` | [`a6d60eda`](https://github.com/NousResearch/hermes-agent/commit/a6d60eda2aa6d0bf59189a79647ca8e35600a141) (2026-12-01) | `v0.23.6` | `nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b` |

ทุกบทอ้างอิง path:line จาก commit นี้ และรัน Hermes ด้วย image ข้างบนซึ่งสร้างจาก commit เดียวกัน (เช็กได้จาก `/opt/hermes/install-stamp.json` ใน container) การเลื่อน commit ต้องได้รับอนุมัติก่อน
