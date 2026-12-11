#!/usr/bin/env bash
# 사용법: bash build_pdf.sh <input.html> <output.pdf>
# HTML을 PDF로 변환하고, 쪽수·본문 글자 크기·한글 글꼴·제목 고립을 점검한 뒤 쪽별 PNG를 만든다.
set -euo pipefail

IN="${1:?입력 HTML 경로가 필요합니다}"
OUT="${2:?출력 PDF 경로가 필요합니다}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

[ -f "$IN" ] || { echo "입력 파일 없음: $IN"; exit 1; }
mkdir -p "$(dirname "$OUT")"

# 1) 한글 글꼴 확인
if ! fc-list :lang=ko family | grep -qi "Noto Sans CJK KR"; then
  echo "[경고] Noto Sans CJK KR 글꼴이 없습니다. 한글이 깨질 수 있습니다 (예: apt-get install fonts-noto-cjk)."
fi

# 2) 변환 (Chrome 우선, 없으면 Chromium)
CHROME=""
for c in google-chrome google-chrome-stable chromium chromium-browser; do
  if command -v "$c" >/dev/null 2>&1; then CHROME="$c"; break; fi
done
[ -n "$CHROME" ] || { echo "Chrome/Chromium이 없습니다."; exit 1; }

ABS_IN="$(cd "$(dirname "$IN")" && pwd)/$(basename "$IN")"
"$CHROME" --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$OUT" "file://$ABS_IN" >/dev/null 2>&1

[ -s "$OUT" ] || { echo "PDF 생성 실패"; exit 1; }
echo "PDF 생성: $OUT"

# 3) 점검 + 쪽별 PNG
PNG_DIR="$(dirname "$OUT")/pages"
mkdir -p "$PNG_DIR"
python3 "$HERE/check_pdf.py" "$OUT" "$PNG_DIR"
