# industry-weekly-briefing

식품 · 식품소재 · 화장품 · 화장품소재 · 펫푸드소재 5개 산업의 주간 뉴스 브리핑을 만드는 Claude 스킬입니다.

웹 검색으로 최근 1주 뉴스를 모아 4개 항목(최신성·신뢰도·사업 관련성·실행 가능성)으로 채점·선별하고, 기사마다 "그래서 우리에겐?"을 해석해 **Top 3 → 산업별 기사 → 액션 아이템 → 다음 주 모니터링 포인트** 순으로 정리합니다. 요청하면 고정 양식의 A4 PDF로 출력합니다.

## 구성

```
industry-weekly-briefing/
├── SKILL.md                     # 맥락·역할·평가 기준·절차·출력 구성·가드레일
├── references/
│   └── search-queries.md        # 산업 × 관점별 검색 쿼리 예시 (영·한·러·중)
├── assets/
│   └── template.html            # PDF 양식 (A4, 본문 11pt)
└── scripts/
    ├── build_pdf.sh             # HTML → PDF 변환 (headless Chrome) + 점검 실행
    └── check_pdf.py             # 쪽수·글자 크기·한글 깨짐·제목 고립 점검, 쪽별 PNG 생성
```

## 사용 예

- "이번 주 산업 주간 브리핑 만들어줘"
- "펫푸드 소재 동향만 정리해줘"
- "방금 브리핑 PDF로 만들어줘"

## PDF 빌드

```bash
bash scripts/build_pdf.sh briefing.html "5대 산업 주간 브리핑 YYYY-MM-DD.pdf"
```

필요 도구: Google Chrome 또는 Chromium, Python 3 + pdfplumber, poppler-utils(pdftoppm, pdffonts), Noto Sans CJK KR 글꼴.

## 설치

이 폴더를 압축해 `.skill`(zip)로 만들거나, Claude의 스킬 관리 화면에서 업로드해 사용합니다.
