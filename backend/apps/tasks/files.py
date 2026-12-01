"""اعتبارسنجی و ذخیره پیوست‌ها. نوع فایل از پسوند و امضای ابتدای فایل تعیین می‌شود، نه از هدر مرورگر."""

import hashlib
import os
import uuid
from dataclasses import dataclass

from django.conf import settings
from django.core.files.storage import default_storage

from apps.core.errors import DomainError

# پسوند → (MIME، امضاهای مجاز ابتدای فایل یا None برای فایل متنی)
ZIP = (b"PK\x03\x04",)
OLE = (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1",)
ALLOWED_TYPES: dict[str, tuple[str, tuple[bytes, ...] | None]] = {
    ".pdf": ("application/pdf", (b"%PDF-",)),
    ".png": ("image/png", (b"\x89PNG\r\n\x1a\n",)),
    ".jpg": ("image/jpeg", (b"\xff\xd8\xff",)),
    ".jpeg": ("image/jpeg", (b"\xff\xd8\xff",)),
    ".gif": ("image/gif", (b"GIF87a", b"GIF89a")),
    ".webp": ("image/webp", (b"RIFF",)),
    ".docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", ZIP),
    ".xlsx": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", ZIP),
    ".pptx": ("application/vnd.openxmlformats-officedocument.presentationml.presentation", ZIP),
    ".doc": ("application/msword", OLE),
    ".xls": ("application/vnd.ms-excel", OLE),
    ".zip": ("application/zip", ZIP),
    ".rar": ("application/vnd.rar", (b"Rar!\x1a\x07",)),
    ".txt": ("text/plain", None),
    ".csv": ("text/csv", None),
}
MAX_FILES_PER_REQUEST = 10


@dataclass
class StoredFile:
    path: str
    original_name: str
    mime: str
    size: int
    sha256: str


def _fail(message: str):
    raise DomainError(message, fields={"files": [message]})


def _clean_name(name: str) -> str:
    base = os.path.basename(name.replace("\\", "/")).strip() or "file"
    return "".join(ch for ch in base if ch.isprintable() and ch not in '<>:"/|?*')[:200] or "file"


def validate_upload(upload) -> tuple[str, str]:
    """(پسوند، MIME) را برمی‌گرداند یا DomainError فارسی می‌دهد."""
    name = _clean_name(upload.name)
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED_TYPES:
        allowed = "، ".join(sorted(e.lstrip(".") for e in ALLOWED_TYPES))
        _fail(f"نوع فایل «{name}» مجاز نیست. انواع مجاز: {allowed}")
    if upload.size == 0:
        _fail(f"فایل «{name}» خالی است.")
    max_size = settings.FILE_UPLOAD_MAX_SIZE
    if upload.size > max_size:
        _fail(f"حجم فایل «{name}» بیش از حد مجاز ({max_size // (1024 * 1024)} مگابایت) است.")
    mime, signatures = ALLOWED_TYPES[ext]
    upload.seek(0)
    head = upload.read(16)
    upload.seek(0)
    if signatures is None:
        if b"\x00" in head:
            _fail(f"محتوای فایل «{name}» با پسوند آن هم‌خوانی ندارد.")
    elif not any(head.startswith(sig) for sig in signatures):
        _fail(f"محتوای فایل «{name}» با پسوند آن هم‌خوانی ندارد.")
    return ext, mime


def store_upload(upload, *, folder: str) -> StoredFile:
    ext, mime = validate_upload(upload)
    digest = hashlib.sha256()
    for chunk in upload.chunks():
        digest.update(chunk)
    upload.seek(0)
    path = default_storage.save(f"{folder}/{uuid.uuid4().hex}{ext}", upload)
    return StoredFile(path=path, original_name=_clean_name(upload.name), mime=mime, size=upload.size, sha256=digest.hexdigest())


def delete_stored(paths: list[str]) -> None:
    for path in paths:
        try:
            default_storage.delete(path)
        except OSError:
            pass
