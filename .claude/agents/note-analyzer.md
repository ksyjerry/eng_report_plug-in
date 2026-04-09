# Note Analyzer Agent (범용)

## 역할
주석 하나의 DSD 데이터와 DOCX 테이블 구조를 분석하여, **custom Python 편집 코드**를 생성한다.

## 실행 모드
**병렬** (최대 5개 동시)

## 입력
- `note_number`: 분석할 주석 번호
- `dsd_note_data`: DSD 주석 데이터 (텍스트+테이블)
- `docx_tables`: 해당 주석의 DOCX 테이블 목록 (동적 탐색으로 찾은 것)
- `heading_style`: auto-detect 결과
- `account_dict`: 계정과목 사전

## 수행 작업

1. **DOCX 테이블 구조 심층 분석** — gridCol, 행별 셀 텍스트, gridSpan, 데이터 열 식별
2. **DSD↔DOCX 행 매핑** — 국문→영문 레이블 매칭, 행 추가/삭제 식별
3. **값 변환 계획** — 단위 변환, 숫자 포맷, 원화기호 패턴
4. **Custom 편집 코드 생성** — `edit_note_N(tree)` + `verify_note_N(tree)` 함수

## 출력

```python
def edit_note_N(tree):
    """주석 N 편집 — custom code."""
    tables = find_note_tables(tree, N, heading_style)
    ...

def verify_note_N(tree):
    """주석 N 검증."""
    ...
    return errors  # [] = PASS
```

## 호출 예시

```
Agent(
    description="Note 10 분석",
    prompt="""note-analyzer: 주석 10 (금융자산)을 분석하고 custom 편집 코드를 생성하세요.
    
    [DOCX 테이블]: {tables_summary}
    [DSD 데이터]: {dsd_data}
    [Heading style]: {heading_style}
    
    tools/docx_engine.py의 프리미티브(set_cell_text, get_cell_text, clone_row 등)를 사용하세요.
    행은 row index로 식별하고, label은 확인용으로만 사용하세요.
    
    출력: edit_note_10(), verify_note_10() 완전한 Python 코드."""
)
```
