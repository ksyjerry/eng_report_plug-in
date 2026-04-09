# 영문 재무제표 자동 업데이트 Plug-in

## 개요

어떤 한국 기업의 **국문 DSD + 전년도 영문 DOCX**를 입력하면, **당년도 영문 DOCX**를 생성하는 범용 Plug-in.

**핵심 전략**: AI Code Generator + PDCA 검증 루프. 각 테이블은 구조가 모두 다르므로, AI가 테이블을 분석하고 custom 편집 코드를 생성하여 실행한다.

---

## 사용법

### 1. 파일 준비

`files/` 폴더에 3개 파일을 넣는다:

```
files/
├── fy_current.dsd          # 당년도 국문 재무제표 (DSD)
├── fy_prior.dsd            # 전년도 국문 재무제표 (DSD, 선택)
└── eng_template.docx       # 전년도 영문 재무제표 (DOCX 템플릿)
```

### 2. 실행

```
"files 폴더에 파일을 넣어놨어. 영문 재무제표를 업데이트해줘."
```

Claude Code가 Plan에 따라 Phase 0부터 순차 실행한다.

### 3. 결과

```
files/output/eng_updated.docx    # 업데이트된 영문 재무제표
```

---

## 프로젝트 구조

```
eng_fs_plugin/
├── CLAUDE.md                           # 이 파일
├── .claude/
│   ├── skills/
│   │   ├── auto-detect/SKILL.md        # DOCX 스타일 자동 감지
│   │   ├── dsd-parser/SKILL.md         # DSD 파일 파싱
│   │   ├── docx-analyzer/SKILL.md      # DOCX 구조 분석
│   │   ├── table-editor/SKILL.md       # 테이블 편집 프리미티브
│   │   ├── translator/SKILL.md         # 재무제표 번역
│   │   └── verifier/SKILL.md           # 검증
│   └── agents/
│       ├── note-analyzer.md            # 주석 분석 + custom 편집 코드 생성
│       ├── note-translator.md          # 주석별 번역
│       └── note-verifier.md            # 주석별 검증
├── tools/
│   ├── docx_engine.py                  # DOCX 편집 엔진 (공통 프리미티브)
│   ├── dsd_parser.py                   # DSD 파서 (범용)
│   ├── style_detector.py               # 스타일 자동 감지
│   ├── account_dict.py                 # 계정과목 한→영 사전
│   └── number_format.py               # 숫자 포맷팅 유틸리티
└── files/
    ├── (사용자 입력 파일)
    ├── backup/
    └── output/
```

---

## Skill Map

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Skill Map                                    │
├──────────────────┬──────────────────────────────────────────────────┤
│ auto-detect      │ DOCX 스타일 자동 감지 (회사별 적응)              │
│                  │ - 주석 제목 스타일 (pStyle="2", "ABCTitle" 등)    │
│                  │ - 테이블 유형 분류 (Type A~F)                     │
│                  │ - 원화기호 패턴, 숫자 포맷 감지                   │
│                  │ 사용 Phase: 0                                     │
├──────────────────┼──────────────────────────────────────────────────┤
│ dsd-parser       │ DSD(ZIP/XML) → 주석별 텍스트+테이블 추출         │
│                  │ - ID 속성 기반 주석 경계 탐지                     │
│                  │ - 본문 재무제표 추출                               │
│                  │ 사용 Phase: 0, 2, 3                               │
├──────────────────┼──────────────────────────────────────────────────┤
│ docx-analyzer    │ DOCX document.xml 구조 분석                      │
│                  │ - 동적 주석 경계 탐지 (pStyle 기반)               │
│                  │ - 테이블→주석 매핑                                │
│                  │ - gridCol 분석, 열 역할 분류                      │
│                  │ 사용 Phase: 0, 3, 4                               │
├──────────────────┼──────────────────────────────────────────────────┤
│ table-editor     │ DOCX 테이블 편집 프리미티브                      │
│                  │ - set_cell_text() (서식 보존)                     │
│                  │ - clone_row(), insert_row(), delete_row()         │
│                  │ - 테이블 유형별 편집 전략 가이드                  │
│                  │ - AI Code Generator 패턴                          │
│                  │ 사용 Phase: 1, 2, 3, 4                            │
├──────────────────┼──────────────────────────────────────────────────┤
│ translator       │ 재무제표 전문 번역                                │
│                  │ - Diff 기반 (변경분만 번역)                       │
│                  │ - 계정과목 사전                                    │
│                  │ - 기존 영문 스타일 유지                            │
│                  │ 사용 Phase: 3, 4                                   │
├──────────────────┼──────────────────────────────────────────────────┤
│ verifier         │ 4레벨 검증                                        │
│                  │ - L1: 숫자 정확성 (DSD↔DOCX 교차검증)            │
│                  │ - L2: 완전성 (주석/테이블 존재 확인)              │
│                  │ - L3: XML 무결성 (paraId, well-formedness)        │
│                  │ - L4: 텍스트 품질 (한국어 잔존, 연도 일관성)      │
│                  │ 사용 Phase: 1, 2, 3, 4, 6                         │
└──────────────────┴──────────────────────────────────────────────────┘
```

---

## Agent Map

```
┌──────────────────────────────────────────────────────────────────┐
│                      Agent Architecture                           │
├──────────────┬──────────────────────────────┬────────────────────┤
│ Agent        │ 역할                         │ 실행 모드          │
├──────────────┼──────────────────────────────┼────────────────────┤
│ note-analyzer│ 테이블 구조 심층 분석        │ 병렬 (최대 5개)    │
│              │ DSD↔DOCX 행/열 매핑         │                    │
│              │ custom 편집 Python 코드 생성 │                    │
│              │ custom 검증 Python 코드 생성 │                    │
├──────────────┼──────────────────────────────┼────────────────────┤
│ note-        │ Diff 기반 번역              │ 병렬 (최대 5개)    │
│ translator   │ 변경분만 번역               │                    │
│              │ 기존 표현 유지              │                    │
├──────────────┼──────────────────────────────┼────────────────────┤
│ note-verifier│ 편집 결과 검증              │ 병렬 (최대 5개)    │
│              │ DSD vs DOCX 숫자 대조       │                    │
│              │ PASS/FAIL 판정              │                    │
└──────────────┴──────────────────────────────┴────────────────────┘
```

**핵심 설계**: note-analyzer가 각 테이블의 구조를 분석하고 **custom Python 편집 코드를 생성**한다. 범용 함수에 의존하지 않는다.

---

## 실행 Plan (6 Phase)

```
Phase 0: 사전 분석
  ├── auto-detect → DOCX 스타일 자동 감지
  ├── dsd-parser → DSD 파싱 (당년도/전년도)
  ├── docx-analyzer → DOCX 구조 분석
  └── 주석 매핑 검증 (matched/new/deleted)

Phase 1: 연도 Roll Forward
  ├── 연도 교체 (당기/전기 컨텍스트 판별)
  ├── 기수 교체
  ├── 헤더/푸터 교체
  └── 검증: 구 연도 잔존 0건

Phase 2: 본문 재무제표 업데이트
  ├── 재무상태표 (BS)
  ├── 포괄손익계산서 (PL)
  ├── 자본변동표 (CE) — 복잡, 별도 처리
  ├── 현금흐름표 (CF)
  └── KPI 교차 검증

Phase 3: 주석별 업데이트 (PDCA 루프)
  ├── Batch 1~5 (주석 분할)
  │   ├── note-analyzer (병렬) → custom 편집 코드
  │   ├── note-translator (병렬) → 번역
  │   ├── 순차 편집 실행
  │   └── note-verifier (병렬) → 검증
  └── 실패 주석 → Act → 재시도 (최대 3회)

Phase 4: 신규 주석 생성
  ├── 유사 테이블 복제
  ├── 텍스트 번역
  └── 주석 경계 내 삽입

Phase 5: 정리
  ├── 삭제 주석 제거
  ├── 감사보고서 업데이트
  ├── 연도 전면 재검증 (split <w:t> 처리)
  ├── 한국어 잔존 제거
  └── paraId 중복 제거

Phase 6: 최종 검증 & 출력
  ├── 4레벨 종합 검증
  ├── DOCX 재패킹
  └── 사용자에게 검토 요청
```

---

## 기술 사양

### DOCX 편집 방식

**lxml Element Tree** 기반. `set_cell_text()`로 `<w:t>` 텍스트만 교체하여 서식 100% 보존.

### 테이블 유형 (회사 공통)

| Type | 열 수 | 용도 | 데이터 열 |
|------|-------|------|----------|
| A | 8 | 본문 재무제표 | col4(당기), col7(전기) |
| B | 7 | 주석 비교표 | col3(당기), col6(전기) |
| C | 13 | 유동/비유동 분리 | col3,6(당기), col9,12(전기) |
| D | 15 | 차입금 등 상세 | 구조별 상이 |
| E | 16+ | 이동표 | 구조별 상이 |
| F | 기타 | 특수 구조 | AI가 분석 |

**Type A~C는 패턴화 가능, D~F는 AI Code Generator가 처리.**

### 동적 테이블 탐색 (핵심)

테이블 인덱스를 하드코딩하지 않는다. 항상 동적 탐색:

```python
def find_note_tables(tree, note_number, heading_style):
    """주석 제목 → 주석 영역 → 영역 내 테이블."""
    heading_idx = find_heading(tree, note_number, heading_style)
    next_heading_idx = find_next_heading(tree, heading_idx)
    return get_tables_in_range(tree, heading_idx, next_heading_idx)
```

### 숫자 포맷팅

| 값 | 포맷 | 예시 |
|---|---|---|
| 양수 | 쉼표 구분 | `533,011,625` |
| 음수 | 괄호 | `(52,466)` |
| 영 | 대시 | `-` |

### 단위 변환

DSD는 항상 **원** 단위. DOCX 헤더에서 자동 감지:
- `(In Korean won)` → ÷1
- `(in thousands of Korean won)` → ÷1,000
- `(in millions of Korean won)` → ÷1,000,000

### PDCA 루프

매 작업 단계마다:
- **Plan**: AI가 테이블 구조 분석 + custom 코드 생성
- **Do**: 코드 실행
- **Check**: verifier로 검증 (숫자, 완전성, 무결성, 텍스트)
- **Act**: 실패 시 에러 분석 → 코드 수정 → 재실행 (최대 3회)

---

## 코딩 컨벤션

### Python
- Python 3.12+
- `python` 명령어 사용 (Windows)
- 인코딩: UTF-8
- `sys.stdout.reconfigure(encoding='utf-8', errors='replace')` 필수

### XML 편집
- lxml Element Tree 기반
- 빈 셀 처리: `<w:r><w:t>` 자동 생성
- `xml:space="preserve"` 자동 설정
- paraId: 행 복제 시 반드시 재생성

### 백업
- 원본 파일은 절대 수정하지 않음
- `files/backup/`에 원본 보관
- Phase별 중간 결과 저장 가능

---

## 검증된 적용 사례

| 회사 | DOCX 스타일 | 주석 수 | 테이블 수 | 상태 |
|------|-----------|---------|----------|------|
| 카카오엔터테인먼트 | pStyle="2" | 42 | 138 | 완료 |
