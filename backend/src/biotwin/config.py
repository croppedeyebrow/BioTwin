"""목적: 접속 정보를 한 곳에서 읽는다.

기능: 저장소 맨 위의 .env를 읽어 Settings로 만든다.
연관: .env.example, compose.yaml, smoke.py
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    db_user: str
    db_name: str
    db_password: str
    db_host: str = "127.0.0.1"
    db_port: int = 5433
    kafka_bootstrap: str = "127.0.0.1:9092"
    s3_endpoint: str = "http://127.0.0.1:9000"
    s3_access_key: str
    s3_secret_key: str
    s3_bucket: str = "lakehouse"
