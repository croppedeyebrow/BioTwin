"""목적: 초기 세팅이 끝났는지 확인한다.

기능: Kafka 주고받기, DB 중복 막기, S3 쓰고 읽기를 한 번씩 해 본다.
연관: config.py, compose.yaml, db/init/001_schema.sql
실행: uv run python -m biotwin.smoke
"""

import uuid

import boto3
import psycopg
from botocore.config import Config
from botocore.exceptions import ClientError
from confluent_kafka import Consumer, Producer

from biotwin.config import Settings

SMOKE_TOPIC = "biotwin.smoke.v1"


def check_kafka(s: Settings) -> str:
    token = uuid.uuid4().hex
    errors: list[str] = []
    producer = Producer({"bootstrap.servers": s.kafka_bootstrap, "message.timeout.ms": 10000})
    producer.produce(
        SMOKE_TOPIC,
        key="smoke",
        value=token,
        on_delivery=lambda err, _msg: errors.append(str(err)) if err else None,
    )
    if producer.flush(15) or errors:
        raise RuntimeError(f"보내기 실패: {errors or '시간 초과'}")

    consumer = Consumer(
        {
            "bootstrap.servers": s.kafka_bootstrap,
            "group.id": f"smoke-{token}",
            "auto.offset.reset": "earliest",
        }
    )
    try:
        consumer.subscribe([SMOKE_TOPIC])
        for _ in range(30):
            msg = consumer.poll(1.0)
            if msg and not msg.error() and msg.value().decode() == token:
                return "보낸 메시지를 다시 읽음"
    finally:
        consumer.close()
    raise RuntimeError("보낸 메시지를 읽지 못함")


def check_db(s: Settings) -> str:
    conn = psycopg.connect(
        host=s.db_host,
        port=s.db_port,
        user=s.db_user,
        password=s.db_password,
        dbname=s.db_name,
        connect_timeout=5,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO batch (batch_id, started_at, source) "
                "VALUES ('SMOKE', now(), 'simulated')"
            )
            for _ in range(2):  # 같은 측정을 두 번 넣는다
                cur.execute(
                    "INSERT INTO measurement (batch_id, sensor_id, ts, phase, value, unit) "
                    "VALUES ('SMOKE', 'pH', '2027-01-01T00:00:00Z', 'growth', 7.1, 'pH') "
                    "ON CONFLICT DO NOTHING"
                )
            cur.execute("SELECT count(*) FROM measurement WHERE batch_id = 'SMOKE'")
            count = cur.fetchone()[0]
    finally:
        conn.rollback()  # 시험 데이터는 남기지 않는다
        conn.close()
    if count != 1:
        raise RuntimeError(f"중복이 막히지 않음: {count}줄")
    return "같은 측정 2번 → 1줄"


def check_s3(s: Settings) -> str:
    s3 = boto3.client(
        "s3",
        endpoint_url=s.s3_endpoint,
        aws_access_key_id=s.s3_access_key,
        aws_secret_access_key=s.s3_secret_key,
        region_name="us-east-1",
        config=Config(s3={"addressing_style": "path"}, connect_timeout=5),
    )
    try:
        s3.head_bucket(Bucket=s.s3_bucket)
    except ClientError:
        s3.create_bucket(Bucket=s.s3_bucket)
    s3.put_object(Bucket=s.s3_bucket, Key="smoke/hello.txt", Body=b"biotwin")
    body = s3.get_object(Bucket=s.s3_bucket, Key="smoke/hello.txt")["Body"].read()
    if body != b"biotwin":
        raise RuntimeError("쓴 내용과 읽은 내용이 다름")
    return f"버킷 {s.s3_bucket}에 쓰고 읽음"


def main() -> int:
    settings = Settings()
    failed = 0
    for name, check in (("Kafka", check_kafka), ("DB", check_db), ("S3", check_s3)):
        try:
            print(f"[성공] {name}: {check(settings)}")
        except Exception as exc:  # noqa: BLE001 - 하나가 실패해도 나머지를 본다
            failed += 1
            print(f"[실패] {name}: {exc}")
    return failed


if __name__ == "__main__":
    raise SystemExit(main())
