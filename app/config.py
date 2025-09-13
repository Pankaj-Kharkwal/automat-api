
import os
class Settings:
    api_key = os.getenv("API_KEY", "dev-key-change-me")
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    mongo_db = os.getenv("MONGO_DB", "pankh")
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    stream_exec = os.getenv("REDIS_STREAM_EXEC", "pankh.exec")
    stream_dlq = os.getenv("REDIS_STREAM_DLQ", "pankh.exec.dlq")
    consumer_group = os.getenv("REDIS_CONSUMER_GROUP", "exec")
settings = Settings()
