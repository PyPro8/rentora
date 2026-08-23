import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


def _normalize_db_url(url):
    """Render/Heroku-style providers hand out 'postgres://' URLs, but
    SQLAlchemy's psycopg2 driver requires 'postgresql://'. Normalize so
    the app works with either without the person needing to know this."""
    if url and url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


class Config:
    """Base configuration. Reads sensitive values from environment variables."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    SQLALCHEMY_DATABASE_URI = _normalize_db_url(
        os.environ.get("DATABASE_URL")
    ) or "sqlite:///" + os.path.join(basedir, "instance", "database.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Keeps the connection pool healthy on hosts that silently close idle
    # Postgres connections (common on free/shared-tier database plans).
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Upload configuration. Kept generic so storage can move between local
    # disk and Cloudinary purely via env var — no route/template changes.
    UPLOAD_STORAGE_BACKEND = os.environ.get("UPLOAD_STORAGE_BACKEND", "local")  # 'local' or 'cloudinary'
    UPLOAD_FOLDER = os.path.join(basedir, "static", "uploads")
    IMAGE_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "images")
    VIDEO_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "videos")

    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "webm"}

    MAX_CONTENT_LENGTH = 60 * 1024 * 1024  # 60 MB overall request cap

    MAX_IMAGE_SIZE = 8 * 1024 * 1024   # 8 MB per image
    MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 MB per video
    MAX_IMAGES_PER_PROPERTY = 10

    # Cloudinary — used when UPLOAD_STORAGE_BACKEND == 'cloudinary'
    CLOUDINARY_CLOUD_NAME = os.environ.get("CLOUDINARY_CLOUD_NAME", "")
    CLOUDINARY_API_KEY = os.environ.get("CLOUDINARY_API_KEY", "")
    CLOUDINARY_API_SECRET = os.environ.get("CLOUDINARY_API_SECRET", "")

    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    WTF_CSRF_ENABLED = True

    # Cookies should only travel over HTTPS once deployed behind a real domain.
    SESSION_COOKIE_SECURE = os.environ.get("FLASK_ENV") == "production"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
