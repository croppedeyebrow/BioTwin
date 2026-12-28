# W04-01 Spark Structured Streaming으로 Kafka 읽기

> ↑ [작업 목록](../README.md) · [공통 규칙](../00-공통규칙.md) · [구조](../01-아키텍처.md)

| 항목 | 값 |
|---|---|
| 브랜치 | `feat/w04-01-spark-kafka` |
| 주차 | 4 (01-18 ~ 01-24) |
| 예상 시간 | 7h |
| 선행 | W03-03 |
| 관련 기능 | F-04 |
| 시험 | TC-STR-001~003 |

## 목적

같은 Kafka 토픽을 Spark로도 읽는다. 체크포인트로 **재시작해도 이어서 처리**되게 한다.

## 할 일

### 1. 환경

- Spark `4.1.4`, Iceberg `1.12.0`. **4.2 이상으로 올리지 않는다** (Iceberg 지원 범위)
- 초기 세팅 노트 12절의 확인 명령을 먼저 돌려 본다
- `stream/` 폴더에 작업을 둔다

### 2. `stream/read_measurements.py`

- `spark.readStream.format("kafka")`로 `biotwin.measurement.v1` 구독
- JSON을 W03-01 형식대로 파싱
- 파싱 실패한 행을 따로 센다
- 일단 출력은 콘솔과 로컬 Parquet. Iceberg는 5주차
- `checkpointLocation`을 반드시 지정한다

### 3. 재시작 확인

1. 스트림을 켜고 데이터를 흘린다
2. `Ctrl+C`로 죽인다
3. 다시 켠다 → 멈춘 지점부터 이어서 처리하는지 확인

### 4. 시험

| 시험 | 확인할 것 |
|---|---|
| TC-STR-001 | 파싱 함수가 정상·비정상 메시지를 올바로 가른다 (Spark 없이 단위 시험) |
| TC-STR-002 | 재시작 후 이미 처리한 구간을 다시 처리하지 않는다 |
| TC-STR-003 | 체크포인트 폴더를 지우면 처음부터 다시 읽는다 |

## 완료 조건

- [ ] Spark가 Kafka를 읽어 콘솔에 측정값이 흐른다
- [ ] 재시작 후 이어서 처리된다
- [ ] 처리 속도(초당 건수)를 `docs/measurements/`에 기록
- [ ] 메모리 사용량을 기록 (16GB 노트북 근거)

## 주의할 점

- **메모리를 가장 많이 쓰는 주차다.** 다른 앱을 끄고, `--driver-memory 2g`로 시작한다.
- Spark 이미지를 처음 받을 때 파일이 많아 오래 걸린다.
- 체크포인트 폴더는 `data/`나 `warehouse/` 아래에 두어 커밋되지 않게 한다.
- 로컬 모드(`local[2]`)로 한다. 클러스터는 8주차 이후.

## 커밋 계획

1. `test(stream): 메시지 파싱 단위 시험 추가`
2. `feat(stream): Spark Structured Streaming Kafka 읽기 추가`
3. `docs(measurements): Spark 처리 속도·메모리 기록`

## AI 지시문

```text
작업: BioTwin W04-01 Spark로 Kafka 읽기
브랜치: feat/w04-01-spark-kafka (master에서 새로 만든다)

먼저 CLAUDE.md, docs/ai-tasks/00-공통규칙.md, docs/ai-tasks/01-아키텍처.md,
docs/ai-tasks/w04/W04-01-Spark읽기.md 를 읽어라. 이어서 backend/src/biotwin/schema.py, compose.yaml, docs/ai-tasks/01-아키텍처.md 를 읽어라.

할 일은 위 문서의 "할 일" 절 그대로다.

규칙
- 파일 맨 위에 목적·기능·연관·작업 네 줄 주석을 쓴다.
- ORM을 쓰지 않는다. SQL을 직접 쓴다.
- 비밀값을 코드에 넣지 않는다. .env는 읽거나 출력하지 않는다.
- docker compose down -v 같은 데이터를 지우는 명령은 실행하지 않는다.
- 측정하지 않은 성능 수치를 문서에 적지 않는다.
- 이 문서에 없는 범위는 하지 않는다. 필요해 보이면 멈추고 물어라.
- Spark 4.1.4 + Iceberg 1.12.0 조합을 바꾸지 않는다.
- local[2], driver-memory 2g로 시작한다.

끝나면 uv run ruff check . 와 uv run pytest -q 결과를 보여 주고, 커밋 전에 멈춰라.
```
