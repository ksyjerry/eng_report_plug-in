---
name: translator
description: "Use this skill for translating Korean financial statement text to English. Provides diff-based translation (only translate changes), account dictionary, and IFRS standard terminology. Maintains consistency with existing English text style."
---

# Translator Skill (범용)

## Overview

국문 재무제표 텍스트를 영문으로 번역한다.
**핵심 원칙**: 기존 영문을 최대한 유지하고, 변경된 부분만 번역한다.

---

## 번역 3원칙

1. **Unchanged → Keep**: FY(N-1) 국문과 FY(N) 국문이 동일하면, 기존 영문 그대로 유지
2. **Modified → Adapt**: 변경된 부분만 기존 스타일로 번역
3. **Added → Translate new**: 신규 텍스트는 기존 톤 참조하여 번역

## Diff 기반 워크플로우

```python
import difflib

def analyze_changes(fy_prior_ko, fy_current_ko):
    """FY(N-1) 국문과 FY(N) 국문을 비교하여 변경 유형 분류."""
    # 연도/기수 정규화 후 비교
    norm_prior = normalize_years(fy_prior_ko)
    norm_current = normalize_years(fy_current_ko)
    
    similarity = difflib.SequenceMatcher(None, norm_prior, norm_current).ratio()
    
    if similarity >= 0.99: return 'IDENTICAL'
    if similarity >= 0.95: return 'YEAR_ONLY'
    if similarity >= 0.80: return 'MINOR_CHANGE'
    return 'MAJOR_CHANGE'
```

## 번역 품질 기준

### DO
- Big 4 감사보고서 수준의 공식 영문
- IFRS 표준 용어 (fair value, amortized cost, impairment 등)
- 기존 영문 주석의 문체/톤 유지
- 날짜: "December 31, 2025" 형식
- 금액: "\xxx million" 형식

### DO NOT
- 의역 금지 (특히 법률/회계 용어)
- 숫자 반올림/변환 금지
- 한국어 잔존 금지 (회사명 제외)
- 기존에 없는 내용 추가 금지

## 계정과목 사전 (tools/account_dict.py)

주요 항목 150+ 수록. 새 회사 적용 시 확장 가능.

## AI 번역 프롬프트

```python
SYSTEM_PROMPT = """You are a professional financial statement translator 
specializing in Korean-to-English IFRS-compliant consolidated financial statements.
Use formal English consistent with Big 4 audit firm standards.
When prior year English is provided, match its style and terminology exactly."""
```
