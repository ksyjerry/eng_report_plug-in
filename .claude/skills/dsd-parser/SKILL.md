---
name: dsd-parser
description: "Use this skill when parsing Korean DSD financial statement files to extract note-level text and table data. Works with any Korean company's DSD file. Triggers: reading .dsd files, extracting financial data, comparing FY current vs prior."
---

# DSD Parser Skill (범용)

## Overview

DSD(DART 전자공시) 파일에서 주석별 텍스트와 테이블 데이터를 구조화하여 추출한다.
어떤 한국 기업의 DSD 파일이든 처리 가능한 범용 파서.

---

## DSD 구조

```
*.dsd (ZIP)
├── contents.xml    # 본문 전체
└── meta.xml        # 메타데이터
```

## 주석 탐지 (핵심)

DSD XML에서 주석을 찾는 가장 정확한 방법: **ID 속성**

```python
import re

def find_all_notes(content):
    """ID="N. 제목" 패턴으로 모든 주석을 찾는다."""
    id_pattern = re.compile(r'ID="(\d+)\.\s+([^"]+)"')
    notes = []
    seen = set()
    for m in id_pattern.finditer(content):
        num = m.group(1)
        if num not in seen:
            seen.add(num)
            tag_start = content.rfind('<', 0, m.start())
            notes.append({
                'note_number': num,
                'title_ko': m.group(2).strip(),
                'start': tag_start,
            })
    notes.sort(key=lambda x: x['start'])
    # end 설정
    for i in range(len(notes) - 1):
        notes[i]['end'] = notes[i+1]['start']
    if notes:
        notes[-1]['end'] = len(content)
    return notes
```

## 본문 재무제표 추출

키워드 기반:
- `연 결 재 무 상 태 표` → Balance Sheet
- `연 결 포 괄 손 익 계 산 서` → Income Statement
- `연 결 자 본 변 동 표` → Statement of Changes in Equity
- `연 결 현 금 흐 름 표` → Cash Flow Statement

## 테이블 파싱

DSD 테이블의 열 구조 (회사 공통 패턴):
- 2열: `[과목, 금액]` — 단일 기간
- 3열: `[과목, 당기, 전기]` — 비교
- 5열: `[과목, 당기유동, 당기비유동, 전기유동, 전기비유동]` — 유동/비유동 분리
- 6열: `[과목, 주석, 당기세부, 당기합계, 전기세부, 전기합계]` — 본문 재무제표

## 단위 감지

DSD 테이블 앞에 `(단위: 원)`, `(단위: 천원)`, `(단위: 백만원)` 표기.

## 출력 포맷

```json
{
  "company": "회사명",
  "notes": [
    {"note_number": "1", "title_ko": "일반적 사항", "paragraphs": [...], "tables": [...]}
  ],
  "body_statements": {
    "balance_sheet": {...},
    "income_statement": {...}
  }
}
```
