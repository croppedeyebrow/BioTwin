# W05-01 Iceberg 카탈로그와 원본 테이블

> ↑ [작업 목록](../README.md) · [공통 규칙](../00-공통규칙.md) · [구조](../01-아키텍처.md)

| 항목 | 값 |
|---|---|
| 브랜치 | `feat/w05-01-iceberg-raw` |
| 주차 | 5 (01-25 ~ 01-31) |
| 예상 시간 | 6h |
| 선행 | W04-01 |
| 관련 기능 | F-05 |
| 시험 | TC-LAKE-001~003 |

## 목적

Spark가 읽은 측정값을 **S3(SeaweedFS) 위의 Iceberg 테이블**에 쌓는다. 원본 계층(raw)을 먼저 만든다.

## 할 일

### 1. 카탈로그 방식 정하기 — `docs/adr/ADR-003-iceberg-catalog.md`

후보를 비교하고 하나를 고른다.

| 방식 | 장점 | 단점 |
|---|---|---|
| Hadoop 카탈로그 (파일 기반) | 설정이 가장 단순 | 동시 쓰기에 약함, 운영에서 안 씀 |
| JDBC 카탈로그 (PostgreSQL) | 이미 있는 DB를 쓴다 | 테이블 하나 더 관리 |
| REST 카탈로그 | 운영 표준에 가장 가까움 | 서비스를 하나 더 띄움 |

선택과 버린 이유를 적는다. 노트북 1대라는 조건을 근거에 넣는다.

### 2. `stream/write_raw.py`

- Spark 스트림의 출력을 Iceberg `lake.raw.measurement`에 append
- S3 설정: 엔드포인트 `127.0.0.1:9000`, path-style 접근, 버킷 `lakehouse`
- 파티션: `days(occurred_at)` + `batch_id` (배치 단위 조회가 많다)
- 체크포인트를 유지해 재시작해도 중복 쓰기가 없게 한다

### 3. 시험

| 시험 | 확인할 것 |
|---|---|
| TC-LAKE-001 | 쓴 행 수 = 읽은 행 수 |
| TC-LAKE-002 | 재시작 후 같은 데이터가 두 번 쌓이지 않는다 |
| TC-LAKE-003 | 이전 시점 조회(time travel)로 과거 스냅샷을 읽을 수 있다 |

## 완료 조건

- [ ] `SELECT count(*) FROM lake.raw.measurement` 가 보낸 건수와 맞는다
- [ ] 스냅샷 목록이 보이고, 이전 시점 조회가 된다
- [ ] ADR-003 작성
- [ ] 세 시험 통과

## 주의할 점

- SeaweedFS는 path-style 주소를 쓴다. virtual-host style로 두면 붙지 않는다.
- S3 자격 증명은 `.env`에서만 읽는다. Spark 설정 파일에 적지 않는다.
- 작은 파일이 많이 생긴다. 합치기는 11주차(W11-02)에서 한다.

## 커밋 계획

1. `docs(adr): ADR-003 Iceberg 카탈로그 선택`
2. `feat(stream): Iceberg 원본 테이블 쓰기 추가`

## AI 지시문

```text
작업: BioTwin W05-01 Iceberg 원본 테이블
브랜치: feat/w05-01-iceberg-raw (master에서 새로 만든다)

먼저 CLAUDE.md, docs/ai-tasks/00-공통규칙.md, docs/ai-tasks/01-아키텍처.md,
docs/ai-tasks/w05/W05-01-Iceberg원본.md 를 읽어라. 이어서 stream/read_measurements.py, backend/src/biotwin/config.py, compose.yaml 를 읽어라.

할 일은 위 문서의 "할 일" 절 그대로다.

규칙
- 파일 맨 위에 목적·기능·연관·작업 네 줄 주석을 쓴다.
- ORM을 쓰지 않는다. SQL을 직접 쓴다.
- 비밀값을 코드에 넣지 않는다. .env는 읽거나 출력하지 않는다.
- docker compose down -v 같은 데이터를 지우는 명령은 실행하지 않는다.
- 측정하지 않은 성능 수치를 문서에 적지 않는다.
- 이 문서에 없는 범위는 하지 않는다. 필요해 보이면 멈추고 물어라.
- Iceberg 1.12.0 + Spark 4.1.4 조합을 바꾸지 않는다.
- 카탈로그 방식은 ADR을 먼저 쓰고 사람 확인을 받은 뒤 구현한다.

끝나면 검사와 시험 결과를 보여 주고, 커밋 전에 멈춰라.
```
