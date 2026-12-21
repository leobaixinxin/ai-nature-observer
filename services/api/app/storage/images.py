import os
import re
from pathlib import Path
from uuid import uuid4

PROJECT_ROOT = Path(__file__).resolve().parents[4]
STORAGE_KEY_PATTERN = re.compile(r"[0-9a-f]{32}\.(?:jpg|png|webp)\Z")


class LocalImageStorage:
    def __init__(self, root: Path) -> None:
        self.root = root if root.is_absolute() else PROJECT_ROOT / root

    def save(self, data: bytes, extension: str) -> str:
        key = f"{uuid4().hex}.{extension}"
        path = self.path(key)
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        temporary = self.root / f".{uuid4().hex}.tmp"
        try:
            descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "wb") as output:
                output.write(data)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        return key

    def path(self, key: str) -> Path:
        if not STORAGE_KEY_PATTERN.fullmatch(key):
            raise ValueError("Invalid storage key")
        return self.root / key

    def delete(self, key: str) -> None:
        self.path(key).unlink(missing_ok=True)
