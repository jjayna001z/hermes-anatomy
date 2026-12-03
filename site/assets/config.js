// ค่าตั้งของเว็บบทเรียน ไฟล์นี้ถูกเขียนทับตอน build (scripts/build.mjs)
// ตอนรันด้วย dev server (docker compose up) จะใช้ค่าตามไฟล์นี้ตรง ๆ
window.HERMES_ANATOMY = {
  mode: "dev",            // dev | latest | snapshot
  version: null,          // เช่น "00" เมื่อเป็น snapshot ของ tag lesson-00
  snapshots: [],          // รายการ snapshot ที่มีบน GitHub Pages เช่น ["00", "01"]
  builtAt: null,
  repo: "jjayna001z/hermes-anatomy",
  upstream: {
    repo: "NousResearch/hermes-agent",
    tag: "v0.23.6",
    commit: "a6d60eda2aa6d0bf59189a79647ca8e35600a141",
    image: "nousresearch/hermes-agent:v0.23.6@sha256:0baca7f8fc79c3cac0b06d3537e8d2e98b5ee1283f2d7d73a763d42cabfa579b"
  }
};
