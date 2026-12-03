#!/bin/sh
# build-pages.sh: ประกอบเว็บทั้งหมดสำหรับ GitHub Pages
#   _site/            ← เวอร์ชันล่าสุดจาก commit ปัจจุบัน
#   _site/v/NN/       ← snapshot ของ tag lesson-NN แต่ละตัว (build จากโค้ดของ tag นั้นเอง)
# ใช้ใน .github/workflows/pages.yml และลองบนเครื่องได้ (ต้องมี git และ node)
set -eu
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
OUT="$(realpath -m "${1:-_site}")"
case "$OUT" in "$ROOT"|/|"$ROOT/site") echo "OUT ไม่ปลอดภัย: $OUT" >&2; exit 1;; esac
rm -rf "$OUT"

TAGS="$(git tag -l 'lesson-[0-9][0-9]' | sort)"
SNAPS=""
for t in $TAGS; do SNAPS="$SNAPS ${t#lesson-}"; done
echo "tag ที่พบ:${SNAPS:- (ยังไม่มี)}"

node scripts/build.mjs --out "$OUT" --snapshots "$SNAPS" --require-upstream

WT="$(mktemp -d)"
trap 'for d in "$WT"/*; do [ -d "$d" ] && git worktree remove --force "$d"; done; rm -rf "$WT"' EXIT
for t in $TAGS; do
  n="${t#lesson-}"
  git worktree add --detach "$WT/$n" "$t" >/dev/null
  node "$WT/$n/scripts/build.mjs" --root "$WT/$n" --out "$OUT/v/$n" --snapshot "$n"
done
echo "เสร็จ: $(find "$OUT" -type f | wc -l) ไฟล์ใน $OUT"
