---
name: table-editor
description: "Use this skill to understand and edit DOCX financial statement tables. Provides table type classification, low-level XML editing primitives, and the AI Code Generator pattern for creating custom edit code per table. Each table requires custom code - there is NO universal function."
---

# Table Editor Skill (범용)

## Overview

DOCX 테이블을 편집하기 위한 프리미티브 함수와 AI Code Generator 패턴을 제공한다.
**핵심 원칙**: 각 주석/테이블은 구조가 모두 다르므로, AI가 구조를 분석하고 custom 편집 코드를 생성한다.

---

## 프리미티브 함수 (tools/docx_engine.py에 구현)

### set_cell_text — 셀 텍스트 교체 (서식 보존)

```python
def set_cell_text(row_elem, cell_idx, new_text):
    """행의 N번째 셀 텍스트를 교체. <w:rPr> 서식은 보존."""
    nsw = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    nsx = 'http://www.w3.org/XML/1998/namespace'
    cells = row_elem.findall('{%s}tc' % nsw)
    if cell_idx >= len(cells): return
    cell = cells[cell_idx]
    t_elements = list(cell.iter('{%s}t' % nsw))
    if t_elements:
        t_elements[0].text = new_text
        t_elements[0].set('{%s}space' % nsx, 'preserve')
        for t in t_elements[1:]: t.text = ''
    else:
        from lxml import etree
        p = cell.find('{%s}p' % nsw)
        if p is None: p = etree.SubElement(cell, '{%s}p' % nsw)
        r = etree.SubElement(p, '{%s}r' % nsw)
        t = etree.SubElement(r, '{%s}t' % nsw)
        t.text = new_text
        t.set('{%s}space' % nsx, 'preserve')
```

### get_cell_text — 셀 텍스트 읽기

```python
def get_cell_text(row_elem, cell_idx):
    nsw = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    cells = row_elem.findall('{%s}tc' % nsw)
    if cell_idx >= len(cells): return ''
    return ''.join(t.text or '' for t in cells[cell_idx].iter('{%s}t' % nsw)).strip()
```

### clone_row — 행 복제 (paraId 재생성)

```python
def clone_row(row_elem):
    from copy import deepcopy
    import random
    ns14 = 'http://schemas.microsoft.com/office/word/2010/wordml'
    new_row = deepcopy(row_elem)
    for p in new_row.iter():
        for attr in ['paraId', 'textId']:
            full = '{%s}%s' % (ns14, attr)
            if full in p.attrib:
                p.attrib[full] = ''.join(random.choices('0123456789ABCDEF', k=8))
    return new_row
```

### format_number — 숫자 포맷팅

```python
def format_number(value, unit='thousands'):
    """DSD 원 단위 값을 DOCX 포맷으로 변환."""
    if isinstance(value, str):
        raw = value.replace(',', '').strip()
        if not raw or raw in ('-', '－'): return '-'
        try: value = int(raw)
        except ValueError: return value  # 텍스트는 pass-through
    
    if unit == 'thousands': value = value // 1000
    elif unit == 'millions': value = value // 1000000
    
    if value == 0: return '-'
    if value < 0: return '(%s)' % format(abs(value), ',')
    return format(value, ',')
```

---

## AI Code Generator 패턴

### 호출 방법

note-analyzer agent가 아래 패턴으로 custom 편집 코드를 생성:

```python
# 1. 테이블 구조 분석
analysis = analyze_table(tree, table_idx)
# → {type: "B", grid_cols: [...], data_cols: [3,6], rows: [...]}

# 2. DSD 데이터와 매핑 계획
mapping = plan_mapping(analysis, dsd_table_data)
# → [{docx_row: 2, dsd_row: 1, cy_col: 3, py_col: 6}, ...]

# 3. Custom 편집 함수 생성
def edit_note_N(tree):
    tables = find_note_tables(tree, N, heading_style)
    tbl = tables[0]
    rows = tbl.findall('{nsw}tr')
    
    # 행별로 값 설정
    set_cell_text(rows[2], 3, "505,480,814")  # 당기
    set_cell_text(rows[2], 6, "533,011,625")  # 전기
    ...

# 4. Custom 검증 함수 생성
def verify_note_N(tree):
    ...
    return errors  # 빈 리스트 = PASS
```

### 테이블 유형별 전략

| Type | 데이터 열 | 특이사항 |
|------|----------|---------|
| A (8열) | col4, col7 | 원화기호(\)가 일부 행만. 소계 행 label 비어있음 |
| B (7열) | col3, col6 | 가장 흔함. 원화기호 그룹 첫 행만 |
| C (13열) | col3,6,9,12 | 헤더 2행 (연도 + Current/Non-current) |
| D (15열) | 구조별 상이 | 텍스트 열(대출기관, 종류 등) 포함 |
| E (16열+) | 구조별 상이 | 이동표: 기초/증감/기말 |
| F (기타) | AI가 분석 | 주식수, 관계기업 상세 등 |

### 절대 쓰면 안 되는 열

- **SPACER**: width < 100
- **WON_SYMBOL**: width 100~350이고 텍스트가 `\` 또는 `₩`
- **NOTE_REF**: 주석 참조 번호 열

---

## 연도 Roll Forward

```python
def rollforward_years(content, old_cy, old_py):
    """<w:t> 태그 내 연도를 교체. split <w:t> 처리 포함.
    
    핵심: 단순 문자열 치환이 아니라, 당기/전기 컨텍스트를 판별하여 교체.
    - "December 31, {old_cy}" → "December 31, {new_cy}" (당기말)
    - "and {old_py}" → "and {new_py}" (전기 참조)
    """
```
