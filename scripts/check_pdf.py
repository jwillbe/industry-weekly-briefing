"""브리핑 PDF 점검: 쪽수, 본문 글자 크기, 한글 글꼴 내장·깨짐, 쪽 끝 제목 고립. 쪽별 PNG 생성.

사용법: python3 check_pdf.py <file.pdf> <png_dir>
종료 코드: 0 = 통과(경고 포함 가능), 1 = 수정 필요
"""
import re
import subprocess
import sys
from collections import Counter

import logging
import pdfplumber

logging.getLogger("pdfminer").setLevel(logging.ERROR)

BODY_MIN, BODY_MAX = 10.5, 11.5
PAGE_TARGET, PAGE_MAX = 3, 4
H2_SIZE = 13.5           # template.html의 h2 크기
ORPHAN_ZONE = 0.85       # 쪽 높이의 아래 15% 안에 제목이 있고 그 뒤 본문이 거의 없으면 고립

HANGUL = re.compile(r"[가-힣]")


def main(pdf_path, png_dir):
    problems, warnings = [], []

    with pdfplumber.open(pdf_path) as pdf:
        n = len(pdf.pages)
        sizes = Counter()
        text_all = ""
        for i, page in enumerate(pdf.pages, 1):
            chars = page.chars
            text_all += page.extract_text() or ""
            for ch in chars:
                if ch["text"].strip():
                    sizes[round(ch["size"] * 2) / 2] += 1

            # 제목 고립: h2 크기 글자가 있는 줄 중 가장 아래 것
            heads = [c for c in chars if abs(c["size"] - H2_SIZE) < 0.3 and c["text"].strip()]
            if heads and i < n:
                last_top = max(c["top"] for c in heads)
                below = [c for c in chars if c["top"] > last_top + H2_SIZE and c["size"] < H2_SIZE - 0.5
                         and c["text"].strip()]
                if last_top > page.height * ORPHAN_ZONE and len(below) < 40:
                    title = "".join(c["text"] for c in heads if abs(c["top"] - last_top) < 1)
                    problems.append(f"{i}쪽 끝에 섹션 제목 '{title}'이(가) 혼자 남음")

    # 쪽수
    if n > PAGE_MAX:
        problems.append(f"쪽수 {n}쪽 — 최대 {PAGE_MAX}쪽 초과. 글자를 줄이지 말고 내용을 줄일 것")
    elif n > PAGE_TARGET:
        warnings.append(f"쪽수 {n}쪽 — 목표 {PAGE_TARGET}쪽 내외(허용 범위)")

    # 본문 글자 크기 = 가장 많이 쓰인 크기
    body = sizes.most_common(1)[0][0] if sizes else 0
    if not (BODY_MIN <= body <= BODY_MAX):
        problems.append(f"본문 글자 크기 {body}pt — 기준 {BODY_MIN}~{BODY_MAX}pt 벗어남")

    # 한글 깨짐
    if not HANGUL.search(text_all):
        problems.append("추출된 텍스트에 한글이 없음 — 글꼴 문제로 깨졌을 가능성")
    if "\ufffd" in text_all or "□" in text_all:
        problems.append("대체 문자(� 또는 □) 발견 — 한글 깨짐 의심")

    # 글꼴 내장
    try:
        fonts = subprocess.run(["pdffonts", pdf_path], capture_output=True, text=True).stdout
        if "CJK" not in fonts and "KR" not in fonts:
            warnings.append("CJK 한글 글꼴이 내장 목록에 보이지 않음 — PNG로 눈 확인 필요")
        for line in fonts.splitlines()[2:]:
            cols = line.split()
            if len(cols) >= 5 and cols[-5] == "no":   # emb 열
                warnings.append(f"내장되지 않은 글꼴: {cols[0]}")
    except FileNotFoundError:
        warnings.append("pdffonts 없음 — 글꼴 내장 점검 생략")

    # 쪽별 PNG
    subprocess.run(["pdftoppm", "-png", "-r", "80", pdf_path, f"{png_dir}/page"], check=False)

    print(f"쪽수: {n} | 본문 글자 크기: {body}pt")
    for w in warnings:
        print("[경고]", w)
    for p in problems:
        print("[수정 필요]", p)
    if not problems:
        print("점검 통과")
    print(f"쪽별 이미지: {png_dir}/page-*.png  ← Read로 열어 직접 확인할 것")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
