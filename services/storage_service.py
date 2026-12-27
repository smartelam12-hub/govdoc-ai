"""Private Document Storage Service (Supabase Storage + Local Private Fallback).

Files are NEVER stored as database BLOBs and NEVER served from public URLs.
Storage path convention: <user_id>/<application_id>/<sanitized_filename>
"""
from pathlib import Path
from typing import Optional
from config import Config


class StorageService:
    def __init__(self, supabase_client=None):
        self.supabase = supabase_client
        self.bucket = Config.SUPABASE_BUCKET
        self.local_root = Path(Config.LOCAL_UPLOAD_DIR).resolve()
        self.local_root.mkdir(parents=True, exist_ok=True)

    def _safe_local_path(self, storage_path: str) -> Path:
        candidate = (self.local_root / storage_path).resolve()
        # Prevent path traversal outside storage/uploads
        if not str(candidate).startswith(str(self.local_root)):
            raise ValueError("Invalid storage path.")
        return candidate

    def save_file(self, storage_path: str, file_bytes: bytes, mime_type: str) -> str:
        """Upload file bytes to private Supabase Storage or local private directory."""
        if self.supabase is not None:
            self.supabase.storage.from_(self.bucket).upload(
                path=storage_path,
                file=file_bytes,
                file_options={"content-type": mime_type, "upsert": "true"},
            )
            return storage_path

        target = self._safe_local_path(storage_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(file_bytes)
        return storage_path

    def get_local_copy_path(self, storage_path: str) -> Optional[str]:
        """Return a readable local path for OCR processing (downloads from Supabase if remote)."""
        if self.supabase is not None:
            data = self.supabase.storage.from_(self.bucket).download(storage_path)
            tmp_path = self._safe_local_path(f"_tmp/{storage_path.replace('/', '_')}")
            tmp_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path.write_bytes(data)
            return str(tmp_path)

        target = self._safe_local_path(storage_path)
        return str(target) if target.exists() else None

    def read_file_bytes(self, storage_path: str) -> Optional[bytes]:
        if self.supabase is not None:
            return self.supabase.storage.from_(self.bucket).download(storage_path)
        target = self._safe_local_path(storage_path)
        return target.read_bytes() if target.exists() else None

    def delete_file(self, storage_path: str) -> None:
        if self.supabase is not None:
            try:
                self.supabase.storage.from_(self.bucket).remove([storage_path])
            except Exception:
                pass
            return
        target = self._safe_local_path(storage_path)
        if target.exists():
            target.unlink()
