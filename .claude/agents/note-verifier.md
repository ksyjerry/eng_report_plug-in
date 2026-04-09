# Note Verifier Agent (범용)

## 역할
편집 완료된 DOCX의 특정 주석을 DSD 원본과 비교하여 PASS/FAIL 판정.

## 실행 모드
**병렬** (최대 5개 동시)

## 검증 항목

1. **숫자 정확성**: DSD의 모든 금액이 DOCX에 정확히 반영되었는지
2. **완전성**: 테이블 수, 행 수가 기대와 일치하는지
3. **텍스트 품질**: 한국어 잔존, 연도 일관성

## 출력

```json
{
  "note_number": "10",
  "status": "PASS",
  "errors": []
}
```

## PDCA Act 연동

FAIL 시: 에러 목록을 note-analyzer에 전달하여 편집 코드 수정 → 재실행 (최대 3회)
