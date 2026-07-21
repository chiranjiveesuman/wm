import os
import shutil
from pathlib import Path
from typing import Optional, BinaryIO
from urllib.parse import urljoin

from app.core.config import settings


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


def _get_storage_backend():
    if settings.MINIO_ENDPOINT:
        return MinioStorage()
    return LocalStorage()


class LocalStorage:
    def save(self, path: str, file: BinaryIO) -> str:
        dest = UPLOAD_DIR / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        with open(dest, "wb") as f:
            shutil.copyfileobj(file, f)
        return f"/uploads/{path}"

    def delete(self, path: str):
        full = UPLOAD_DIR / path
        if full.exists():
            full.unlink()

    def url(self, path: str) -> str:
        return urljoin(settings.APP_URL or "http://localhost:8000", f"/uploads/{path}")


class MinioStorage:
    def __init__(self):
        from minio import Minio
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        self.bucket = settings.MINIO_BUCKET or "uploads"
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def save(self, path: str, file: BinaryIO) -> str:
        from minio.error import S3Error
        try:
            self.client.put_object(self.bucket, path, file, length=-1, part_size=10*1024*1024)
            return f"/{self.bucket}/{path}"
        except S3Error as e:
            raise RuntimeError(f"MinIO upload failed: {e}")

    def delete(self, path: str):
        from minio.error import S3Error
        try:
            self.client.remove_object(self.bucket, path)
        except S3Error:
            pass

    def url(self, path: str) -> str:
        return f"/{self.bucket}/{path}"


storage = _get_storage_backend()


def save_upload(file: BinaryIO, filename: str, subdir: str = "general") -> str:
    ext = os.path.splitext(filename)[1]
    import uuid
    unique = f"{subdir}/{uuid.uuid4().hex}{ext}"
    return storage.save(unique, file)


def delete_upload(path: str):
    storage.delete(path)


def get_upload_url(path: str) -> str:
    return storage.url(path)
