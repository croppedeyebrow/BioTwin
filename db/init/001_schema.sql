-- 목적: BioTwin 화면용 시계열 저장소의 첫 테이블
-- 기능: 배치 정보, 센서 측정
-- 연관: compose.yaml(db), backend/src/biotwin/smoke.py
-- 주의: DB를 처음 만들 때 한 번만 실행된다.
CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE batch (
    batch_id    text PRIMARY KEY,
    started_at  timestamptz NOT NULL,
    ended_at    timestamptz,
    conditions  jsonb NOT NULL DEFAULT '{}',
    deviation   text,                          -- 주입한 일탈(정답 라벨), 정상이면 NULL
    source      text NOT NULL CHECK (source IN ('simulated', 'public'))
);

CREATE TABLE measurement (
    batch_id    text NOT NULL REFERENCES batch (batch_id),
    sensor_id   text NOT NULL,
    ts          timestamptz NOT NULL,          -- 센서가 잰 시각
    received_at timestamptz NOT NULL DEFAULT now(),
    phase       text NOT NULL,
    value       double precision,              -- 결측이면 NULL
    unit        text NOT NULL,
    quality     text NOT NULL DEFAULT 'unchecked',
    PRIMARY KEY (batch_id, sensor_id, ts)      -- 중복 메시지를 막는 키
);

SELECT create_hypertable('measurement', by_range('ts', INTERVAL '1 day'));
