import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "changeme-in-production")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-dev-secret-changeme")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)   # covers a full hotel shift
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    # MQTT broker — leave blank to disable the listener
    # Strip port if user accidentally included it in the host (e.g. "host:8883")
    _raw_mqtt_host = os.environ.get("MQTT_BROKER_HOST", "")
    MQTT_BROKER_HOST = _raw_mqtt_host.split(":")[0] if ":" in _raw_mqtt_host else _raw_mqtt_host
    MQTT_BROKER_PORT = int(os.environ.get("MQTT_BROKER_PORT", 1883))
    MQTT_BROKER_USER = os.environ.get("MQTT_BROKER_USER", "")
    MQTT_BROKER_PASSWORD = os.environ.get("MQTT_BROKER_PASSWORD", "")
    MQTT_BASE_TOPIC = os.environ.get("MQTT_BASE_TOPIC", "fuseguard")


class DevelopmentConfig(Config):
    DEBUG = True
    # Falls back to local SQLite so the app runs without any DB setup
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///fuseguard_dev.db"
    )


class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
