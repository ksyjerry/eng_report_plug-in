---
name: auto-detect
description: "Use this skill to automatically detect DOCX financial statement styles, table structures, and formatting conventions. Triggers: starting a new company's English FS update, identifying note heading styles, classifying table types. Run this FIRST before any editing."
---

# Auto-Detect Skill

## Overview

영문 재무제표 DOCX의 스타일, 테이블 구조, 서식 관례를 자동 감지한다.
회사마다 다른 DOCX 구조에 적응하기 위한 첫 번째 단계.

---

## 감지 항목

### 1. 주석 제목 스타일

```python
def detect_note_heading_style(tree):
    """주석 제목에 사용되는 pStyle 값을 자동 감지.
    
    방법: 본문에서 "1." ~ "42." 등 주석 번호 패턴을 가진 단락의 pStyle을 수집.
    가장 빈도 높은 스타일 = 주석 제목 스타일.
    
    알려진 패턴:
    - "2" (Heading 2) — 카카오엔터테인먼트
    - "ABCTitle" — SBL, HYBE 등
    - "afc" — 일부 회사
    """
    nsw = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    body = tree.getroot().find('{%s}body' % nsw)
    
    style_candidates = {}
    for p in body.findall('{%s}p' % nsw):
        pPr = p.find('{%s}pPr' % nsw)
        if pPr is None: continue
        pStyle = pPr.find('{%s}pStyle' % nsw)
        if pStyle is None: continue
        style_val = pStyle.get('{%s}val' % nsw)
        
        # 텍스트에서 주석 번호 패턴 확인
        texts = [t.text or '' for t in p.iter('{%s}t' % nsw)]
        title = ''.join(texts).strip()
        
        import re
        if re.match(r'^\d{1,2}\.', title):
            style_candidates[style_val] = style_candidates.get(style_val, 0) + 1
    
    if style_candidates:
        return max(style_candidates, key=style_candidates.get)
    return None
```

### 2. 테이블 유형 분류

```python
def classify_tables(tree):
    """모든 테이블을 유형(A~F)으로 분류.
    
    Returns: {table_idx: {"type": "A", "grid_cols": [...], "data_cols": [...], "unit": "..."}}
    """
    nsw = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    tables = tree.findall('.//{%s}tbl' % nsw)
    
    result = {}
    for ti, tbl in enumerate(tables):
        grid = tbl.find('.//{%s}tblGrid' % nsw)
        if grid is None: continue
        cols = [int(c.get('{%s}w' % nsw)) for c in grid.findall('{%s}gridCol' % nsw)]
        num_cols = len(cols)
        
        # 유형 판별
        if num_cols == 8:
            ttype = 'A'  # 본문 재무제표
        elif num_cols == 7:
            ttype = 'B'  # 주석 비교표
        elif num_cols == 13:
            ttype = 'C'  # 유동/비유동 분리
        elif num_cols == 15:
            ttype = 'D'  # 차입금 등
        elif num_cols >= 16:
            ttype = 'E'  # 이동표
        else:
            ttype = 'F'  # 기타
        
        # 단위 감지 (첫 행에서)
        rows = tbl.findall('{%s}tr' % nsw)
        unit = 'unknown'
        if rows:
            header_text = ''
            for cell in rows[0].findall('{%s}tc' % nsw):
                header_text += ''.join(t.text or '' for t in cell.iter('{%s}t' % nsw))
            if 'thousands' in header_text.lower():
                unit = 'thousands'
            elif 'millions' in header_text.lower():
                unit = 'millions'
            elif 'In Korean won' in header_text:
                unit = 'won'
        
        # 데이터 열 식별
        data_cols = [i for i, w in enumerate(cols) if w >= 800 and i > 0]
        
        result[ti] = {
            'type': ttype,
            'grid_cols': cols,
            'data_cols': data_cols,
            'unit': unit,
            'row_count': len(rows),
        }
    
    return result
```

### 3. 원화기호 패턴

```python
def detect_won_symbol(tree):
    """원화기호 문자와 위치 패턴을 감지.
    
    Returns: {"symbol": "\\" or "₩", "pattern": "first_row_only" or "all_rows"}
    """
    # 테이블 내에서 "\" 또는 "₩"가 포함된 셀 위치를 스캔
    ...
```

### 4. 숫자 포맷

```python
def detect_number_format(tree):
    """양수/음수/영의 표현 방식을 감지.
    
    Returns: {"positive": "comma", "negative": "paren" or "minus", "zero": "dash" or "0"}
    """
    ...
```

---

## 출력: DocxProfile

```python
@dataclass
class DocxProfile:
    note_heading_style: str          # "2", "ABCTitle", "afc"
    body_text_styles: list[str]      # ["ac", "ABC0"]
    table_types: dict[int, dict]     # {table_idx: {type, grid_cols, ...}}
    won_symbol: str                  # "\\" or "₩"
    number_format: dict              # {"positive": "comma", ...}
    note_count: int                  # 총 주석 수
    table_count: int                 # 총 테이블 수
```

이 프로파일이 이후 모든 Phase에서 참조된다.
