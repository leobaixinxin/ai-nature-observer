import hashlib
import warnings
from dataclasses import dataclass
from io import BytesIO

from PIL import Image, UnidentifiedImageError

MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
ALLOWED_IMAGES = {
    "image/jpeg": ("JPEG", "jpg"),
    "image/png": ("PNG", "png"),
    "image/webp": ("WEBP", "webp"),
}


class ImageValidationError(ValueError):
    def __init__(self, detail: str, status_code: int = 422) -> None:
        super().__init__(detail)
        self.status_code = status_code


@dataclass(frozen=True)
class ValidatedImage:
    data: bytes
    mime_type: str
    extension: str
    width: int
    height: int
    checksum: str


def validate_image(data: bytes, declared_mime: str | None) -> ValidatedImage:
    if declared_mime not in ALLOWED_IMAGES:
        raise ImageValidationError("Only JPEG, PNG, and WebP images are supported", 415)
    if not data:
        raise ImageValidationError("Image is empty")
    if len(data) > MAX_IMAGE_BYTES:
        raise ImageValidationError("Image exceeds the 10 MB limit", 413)

    expected_format, extension = ALLOWED_IMAGES[declared_mime]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as image:
                if image.format != expected_format:
                    raise ImageValidationError("Image content does not match its MIME type")
                width, height = image.size
                if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                    raise ImageValidationError("Image dimensions exceed the supported limit")
                image.load()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombWarning) as exc:
        raise ImageValidationError("Image content is invalid") from exc

    return ValidatedImage(
        data=data,
        mime_type=declared_mime,
        extension=extension,
        width=width,
        height=height,
        checksum=hashlib.sha256(data).hexdigest(),
    )
