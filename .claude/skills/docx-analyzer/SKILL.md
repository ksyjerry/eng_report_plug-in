---
name: docx-analyzer
description: "Use this skill to analyze the structure of English DOCX financial statements. Triggers: finding note boundaries, mapping tables to notes, understanding table column roles. Uses auto-detect results for company-specific style adaptation."
---

# DOCX Analyzer Skill (범용)

## Overview

영문 재무제표 DOCX의 구조를 분석한다. auto-detect로 감지된 스타일을 기반으로, 회사에 관계없이 주석 경계와 테이블 매핑을 수행한다.

---

## 동적 주석 경계 탐지

```python
def find_note_boundaries(tree, heading_style):
    """감지된 heading_style을 사용하여 주석 경계를 찾는다.
    
    Args:
        heading_style: auto-detect에서 감지된 값 ("2", "ABCTitle" 등)
    """
    nsw = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    body = tree.getroot().find('{%s}body' % nsw)
    
    boundaries = []
    all_elements = list(body)
    
    for idx, elem in enumerate(all_elements):
        if elem.tag != '{%s}p' % nsw:
            continue
        pPr = elem.find('{%s}pPr' % nsw)
        if pPr is None: continue
        pStyle = pPr.find('{%s}pStyle' % nsw)
        if pStyle is None or pStyle.get('{%s}val' % nsw) != heading_style:
            continue
        
        texts = [t.text or '' for t in elem.iter('{%s}t' % nsw)]
        title = ''.join(texts).strip()
        
        import re
        m = re.match(r'^(\d+)\.', title)
        if m and not re.match(r'^\d+\.\d+', title):  # 하위섹션 제외
            boundaries.append({
                'note_number': m.group(1),
                'title': title[len(m.group(0)):].strip(),
                'elem_idx': idx,
            })
    
    return boundaries
```

## 동적 테이블→주석 매핑

```python
def map_tables_to_notes(tree, boundaries):
    """각 주석 영역 내의 테이블 인덱스를 매핑.
    
    핵심: 하드코딩 인덱스 대신, 주석 경계 사이의 테이블을 동적으로 찾는다.
    """
    ...
```

## 테이블 열 역할 분류

```python
def classify_columns(grid_cols):
    """gridCol 너비로 열 역할을 분류.
    
    Returns: {col_idx: "LABEL" | "SPACER" | "WON" | "DATA" | "NOTE_REF"}
    
    규칙:
    - width < 100: SPACER
    - width 100~350: WON (원화기호) 또는 NOTE_REF
    - width > 2000 and col 0: LABEL
    - width >= 800: DATA
    """
    ...
```

## 주석 매핑 (DSD↔DOCX)

```python
def match_notes(dsd_notes, docx_boundaries, account_dict):
    """DSD 주석과 DOCX 주석을 매칭하고 신규/삭제를 식별.
    
    매칭 기준:
    1. 번호 일치 (가장 높은 우선순위)
    2. 제목 번역 매칭 (계정과목 사전 활용)
    3. 테이블 구조 유사도
    
    Returns: [{"dsd_num": "1", "docx_num": "1", "type": "matched|new|deleted"}]
    """
    ...
```
