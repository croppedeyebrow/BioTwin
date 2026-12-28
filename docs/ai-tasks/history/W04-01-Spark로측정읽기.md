# W04-01 Spark로 측정 읽기

> ↑ [작업 목록](../README.md) · [도메인](_도메인.md) · [공통 규칙](../00-공통규칙.md) · [구조](../01-아키텍처.md)

| 항목 | 값 |
|---|---|
| 컨텍스트 | `history` |
| 브랜치 | `feat/w04-01-history-spark-read` |
| 주차 | 4 (01-18 ~ 01-24) |
| 예상 시간 | 7h (추정) |
| 선행 | W03-02 |
| 관련 기능 | F-04 |

## 유스케이스

같은 토픽을 Spark로 읽고, **멈췄다 켜도 이어서** 처리한다. 적재 실행마다 기록을 남긴다.

## 할 일

안쪽 층부터 바깥쪽으로 만든다.

### 1. 도메인

- `LoadRun` 애그리거트: `running → succeeded / failed`, 읽은 수·쓴 수
- 메시지 해석 함수는 Spark 없이 시험할 수 있게 순수 함수로

### 2. DB

- `NNNN_history_load_run`: `history.load_run`(실행 ID, 작업 이름, 묶음 번호, 상태, 건수, 시작·종료)
- `(작업 이름, 묶음 번호)`에 고유 제약

### 3. 백엔드

- `stream/history/read_measurements.py`: Structured Streaming, `checkpointLocation` 필수
- `foreachBatch`에서 `LoadRun`을 기록한다. 같은 묶음이 다시 와도 한 줄이다
- 우선 로컬 Parquet에 쓴다. Iceberg는 W05-01
- API: `GET /v1/history/load-runs`

### 4. 인프라

- Spark `4.1.4`를 **컨테이너로** 돌린다. `compose.yaml`의 `spark` 묶음(profile)
- Kafka 주소는 `kafka:19092`
- `local[2]`, `--driver-memory 2g`로 시작
- 체크포인트는 볼륨에 둔다

### 5. 프론트

- 적재 현황 표: 작업, 상태, 건수, 마지막 실행 (SCR-02 아래쪽)

## 시험

| 번호 | 확인할 것 |
|---|---|
| TC-HIS-001 | 해석 함수가 정상과 비정상을 가른다 |
| TC-HIS-002 | 강제 종료 후 다시 켜면 멈춘 곳부터 처리한다 |
| TC-HIS-003 | 같은 묶음을 다시 처리해도 `load_run`은 한 줄이다 |

## 완료 조건

- [ ] Spark가 읽은 건수와 토픽 건수가 같다
- [ ] 처리 속도와 최대 메모리를 기록했다
- [ ] 화면에서 적재 실행을 봤다
- [ ] [공통 완료의 정의](../00-공통규칙.md#7-완료의-정의)를 만족한다

## 주의할 점

- Spark 4.2 이상으로 올리지 않는다. Iceberg 지원 범위 때문이다.
- 메모리를 가장 많이 쓴다. 다른 앱을 끄고 시작한다.
- 윈도우에 Java와 Spark를 직접 설치하지 않는다. 컨테이너로만 돌린다.

## 밀릴 때 줄일 것

화면을 미루고 API까지만 만든다.

## AI 지시문

```text
작업: BioTwin W04-01 Spark로 측정 읽기
브랜치: feat/w04-01-history-spark-read (최신 master에서 새로 만든다)

먼저 읽어라
- CLAUDE.md, docs/ai-tasks/00-공통규칙.md, 01-아키텍처.md, 02-도메인지도.md
- docs/ai-tasks/history/_도메인.md
- docs/ai-tasks/history/W04-01-Spark로측정읽기.md
- contracts/events/, compose.yaml, docs/ai-tasks/01-아키텍처.md

진행 순서
1. 바꿀 파일 목록, 층별 순서, 헷갈리는 점을 먼저 보여 주고 멈춰라.
2. 확인을 받으면 도메인 → DB → 백엔드 → 인프라 → 프론트 순서로 문서의 "할 일"을 만든다.
3. 한 층이 끝날 때마다 시험을 돌리고 결과를 보여 준다.
4. 커밋 전에 멈춰라.

규칙
- 다른 컨텍스트의 코드와 테이블을 직접 쓰지 않는다.
- domain/ 에는 DB, Kafka, HTTP, 파일 코드를 넣지 않는다.
- ORM을 쓰지 않는다. .env를 읽거나 출력하지 않는다.
- 데이터를 지우는 명령을 실행하지 않는다.
- 측정하지 않은 숫자는 빈칸으로 둔다.
- 새로 넣어도 되는 라이브러리: pyspark (Spark 이미지에 든 것)

끝나면 완료 조건을 하나씩 짚어 통과/미통과를 표로 보여 줘라.
```
