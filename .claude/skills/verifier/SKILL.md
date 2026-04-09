---
name: verifier
description: "Use this skill to verify English financial statement DOCX output against Korean DSD source. Provides 4-level verification: L1 numbers, L2 completeness, L3 XML integrity, L4 text quality. Essential for PDCA Check phase."
---

# Verifier Skill (범용)

## Overview

영문 재무제표 DOCX의 정확성, 완전성, 무결성, 텍스트 품질을 4레벨로 검증한다.

---

## 4-Level 검증

### Level 1: 숫자 정확성

```python
def verify_kpi(tree, dsd_data):
    """핵심 KPI 교차 검증: 자산총계, 부채총계, 매출, 영업이익, 당기순이익."""
    ...

def verify_note_numbers(tree, note_number, dsd_tables, unit_divisor):
    """주석 테이블의 모든 숫자를 DSD와 비교."""
    ...
```

### Level 2: 완전성

```python
def verify_all_notes(tree, expected_notes, heading_style):
    """모든 예상 주석이 DOCX에 존재하는지 확인."""
    ...

def verify_table_counts(tree, expected_counts):
    """각 주석의 테이블 수가 기대와 일치하는지."""
    ...
```

### Level 3: XML 무결성

```python
def verify_xml_integrity(content):
    """XML well-formedness, paraId 중복, xml:space 속성."""
    ...
```

### Level 4: 텍스트 품질

```python
def verify_no_korean(content):
    """한국어 잔존 검사 (허용 예외: 회사명, 폰트명)."""
    ...

def verify_year_consistency(content, current_year, prior_year):
    """연도 참조 일관성 (구 연도 잔존 확인)."""
    ...
```

## PDCA 통합

```python
def pdca_check(tree, content, dsd_data, config):
    """전체 검증 실행.
    
    Returns: {
        "status": "PASS" | "WARN" | "FAIL",
        "level_1": {...},
        "level_2": {...},
        "level_3": {...},
        "level_4": {...},
        "action_items": [...]
    }
    """
```
