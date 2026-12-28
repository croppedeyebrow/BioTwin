# BioTwin

바이오 배양 공정의 **시뮬레이션 기반** 디지털 트윈. 센서 데이터를 수집·검증·저장하고 이상을 찾는다.

- 데이터: 직접 만든 시뮬레이션 데이터 (실제 공장 데이터가 아님)
- 구성: 노트북 1대, Kafka 1대. 고가용성이 아님

## 실행

1. `.env.example`을 `.env`로 복사하고 비밀번호를 바꾼다
2. `docker compose up -d --wait`
3. 토픽을 만든다
4. `cd backend` 후 `uv run python -m biotwin.smoke`
