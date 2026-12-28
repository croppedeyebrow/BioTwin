# W05-02 정제 테이블과 스키마 변경

> ↑ [작업 목록](../README.md) · [공통 규칙](../00-공통규칙.md) · [구조](../01-아키텍처.md)

| 항목 | 값 |
|---|---|
| 브랜치 | `feat/w05-02-iceberg-curated` |
| 주차 | 5 (01-25 ~ 01-31) |
| 예상 시간 | 5h |
| 선행 | W05-01 |
| 관련 기능 | F-05 |
| 시험 | TC-LAKE-004~006 |

## 목적

원본 → 정제 계층을 만들고, **운영 중에 열을 추가해도 깨지지 않는지** 확인한다.
Iceberg를 고른 이유가 바로 이것이라 직접 해 봐야 한다.

## 할 일

### 1. `stream/write_curated.py`

`lake.curated.measurement`: 단위 통일, 시각 정규화, 중복 제거, 타입 확정.

### 2. 스키마 변경 실험 — `docs/measurements/w05-schema-evolution.md`

1. 테이블에 데이터를 쌓는다
2. `ALTER TABLE ... ADD COLUMN quality_score double` 로 열을 추가한다
3. 옛 데이터를 읽으면 새 열이 `NULL`로 나오는지 확인
4. 열 이름 바꾸기(`RENAME COLUMN`)도 해 보고 옛 스냅샷이 읽히는지 확인
5. 결과를 표로 기록

### 3. 시험

| 시험 | 확인할 것 |
|---|---|
| TC-LAKE-004 | 정제 테이블에 중복 행이 없다 |
| TC-LAKE-005 | 열 추가 후에도 옛 데이터를 읽을 수 있다 |
| TC-LAKE-006 | 단위가 변수 정의와 일치한다 |

## 완료 조건

- [ ] 원본·정제 두 계층이 있다
- [ ] 스키마 변경 실험 기록이 있다 (성공·실패 모두)
- [ ] 세 시험 통과

## 주의할 점

- 분석용(analytics) 계층은 11주차 Airflow에서 만든다. 여기서는 정제까지만.
- 실험하다 실패해도 기록한다. 실패 기록이 더 쓸모 있다.

## 커밋 계획

1. `test(stream): 정제 테이블 중복·단위 시험 추가`
2. `feat(stream): Iceberg 정제 계층 추가`
3. `docs(measurements): 스키마 변경 실험 기록`

## AI 지시문

```text
작업: BioTwin W05-02 Iceberg 정제 테이블
브랜치: feat/w05-02-iceberg-curated (master에서 새로 만든다)

먼저 CLAUDE.md, docs/ai-tasks/00-공통규칙.md, docs/ai-tasks/01-아키텍처.md,
docs/ai-tasks/w05/W05-02-Iceberg정제.md 를 읽어라. 이어서 stream/write_raw.py, backend/src/biotwin/variables.py 를 읽어라.

할 일은 위 문서의 "할 일" 절 그대로다.

규칙
- 파일 맨 위에 목적·기능·연관·작업 네 줄 주석을 쓴다.
- ORM을 쓰지 않는다. SQL을 직접 쓴다.
- 비밀값을 코드에 넣지 않는다. .env는 읽거나 출력하지 않는다.
- docker compose down -v 같은 데이터를 지우는 명령은 실행하지 않는다.
- 측정하지 않은 성능 수치를 문서에 적지 않는다.
- 이 문서에 없는 범위는 하지 않는다. 필요해 보이면 멈추고 물어라.

끝나면 검사와 시험 결과를 보여 주고, 커밋 전에 멈춰라.
```
