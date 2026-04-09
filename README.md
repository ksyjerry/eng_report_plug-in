# English Financial Statement Update Plug-in

한국 기업의 **국문 DSD + 전년도 영문 DOCX**를 입력하면, **당년도 영문 DOCX**를 자동 생성하는 Claude Code Plug-in.

## 사용 방법

1. `files/` 폴더에 **DSD 2개 + 영문 DOCX 1개**를 넣고
2. Claude Code에서 이 폴더를 열고
3. **"영문 재무제표를 업데이트해줘"** 라고 하면 끝

### 입력 파일

```
files/
├── fy_current.dsd      # 당년도 국문 재무제표 (DSD)
├── fy_prior.dsd        # 전년도 국문 재무제표 (DSD, 비교용)
└── eng_template.docx   # 전년도 영문 재무제표 (DOCX 템플릿)
```

### 출력 파일

```
files/output/eng_updated.docx   # 업데이트된 영문 재무제표
```

## 아키텍처

### 핵심 전략

**AI Code Generator + PDCA 검증 루프**

각 테이블은 회사마다 구조가 다르므로, AI가 테이블을 분석하고 **custom 편집 코드를 생성**하여 실행합니다.

### 6 Phase 워크플로우

```
Phase 0: 사전 분석 (스타일 감지, DSD 파싱, DOCX 분석, 주석 매핑)
Phase 1: 연도 Roll Forward (당기/전기 컨텍스트 판별)
Phase 2: 본문 재무제표 업데이트 (BS, PL, CE, CF)
Phase 3: 주석별 업데이트 (PDCA 루프, 병렬 처리)
Phase 4: 신규 주석 생성 (유사 테이블 복제)
Phase 5: 정리 (삭제 주석, 감사보고서, 한국어 제거)
Phase 6: 최종 검증 & 출력
```

### 구성 요소

| 구분 | 파일 | 설명 |
|------|------|------|
| **Skills** (6개) | `.claude/skills/` | auto-detect, dsd-parser, docx-analyzer, table-editor, translator, verifier |
| **Agents** (3개) | `.claude/agents/` | note-analyzer, note-translator, note-verifier |
| **Tools** (5개) | `tools/` | docx_engine, dsd_parser, style_detector, account_dict, number_format |

### Skills Map

```
auto-detect    → DOCX 스타일 자동 감지 (회사별 적응)
dsd-parser     → DSD(ZIP/XML) → 주석별 텍스트+테이블 추출
docx-analyzer  → DOCX 주석 경계 탐지, 테이블 매핑
table-editor   → 테이블 편집 프리미티브 + AI Code Generator
translator     → Diff 기반 번역 (변경분만, 기존 스타일 유지)
verifier       → 4레벨 검증 (숫자, 완전성, XML, 텍스트)
```

### Agents Map

```
note-analyzer   → 테이블 구조 분석 → custom 편집 코드 생성 (병렬)
note-translator → 변경 텍스트 번역 (병렬)
note-verifier   → 편집 결과 검증 PASS/FAIL (병렬)
```

## 검증 실적

| 회사 | 주석 수 | 테이블 수 | 상태 |
|------|---------|----------|------|
| 카카오엔터테인먼트 FY25 | 42 | 138 | 완료 |

## 요구사항

- Python 3.12+
- `lxml` 라이브러리
- Claude Code CLI
