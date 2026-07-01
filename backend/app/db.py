from pymongo import MongoClient
from pymongo.database import Database

from . import config

_client: MongoClient | None = None


def get_client() -> MongoClient:
    """Lazy, module-level client so warm serverless invocations reuse the pool."""
    global _client
    if _client is None:
        if not config.MONGODB_URI:
            raise RuntimeError("MONGODB_URI is not set")
        _client = MongoClient(
            config.MONGODB_URI,
            serverSelectionTimeoutMS=8000,
            appname="insightflow",
        )
    return _client


def get_db() -> Database:
    return get_client()[config.MONGODB_DB]


def datasets():
    return get_db()["datasets"]


def ping() -> bool:
    try:
        get_client().admin.command("ping")
        return True
    except Exception:
        return False
