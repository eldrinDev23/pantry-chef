import os
from dotenv import load_dotenv
load_dotenv()


def _database_uri():
    uri = os.environ.get("DATABASE_URL")
    if uri:
        # SQLAlchemy 2.x requires the postgresql:// scheme rather than postgres://.
        return uri.replace("postgres://", "postgresql://", 1)
    if os.environ.get("VERCEL"):
        # Vercel's deployment filesystem is read-only outside /tmp.
        return "sqlite:////tmp/recipes.db"
    return "sqlite:///recipes.db"


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _database_uri()
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    HF_API_TOKEN = os.environ.get("HF_API_TOKEN", "")
    HF_MODEL = os.environ.get("HF_MODEL", "meta-llama/Llama-3.1-8B-Instruct")

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    HF_API_TOKEN = ""
