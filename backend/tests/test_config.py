"""목적: 서버 없이 도는 기본 시험. 연관: src/biotwin/config.py"""

from biotwin.config import Settings


def test_settings_defaults() -> None:
    s = Settings(
        _env_file=None,
        db_user="u",
        db_name="d",
        db_password="p",
        s3_access_key="a",
        s3_secret_key="k",
    )
    assert s.kafka_bootstrap == "127.0.0.1:9092"
    assert s.db_port == 5433
