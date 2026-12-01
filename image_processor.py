from io import BytesIO
from pathlib import Path
from uuid import uuid4

from PIL import Image
from streamlit.runtime.uploaded_file_manager import UploadedFile

from config import MAX_IMAGE_SIZE_BYTES, UPLOAD_DIR

SUPPORTED_TYPES = {"image/jpeg", "image/png", "image/webp"}


def validate_and_save(uploaded_file: UploadedFile):
    if uploaded_file.type not in SUPPORTED_TYPES:
        raise ValueError("Unsupported file type. Upload a JPG, PNG, or WebP image.")
    data = uploaded_file.getvalue()
    if len(data) > MAX_IMAGE_SIZE_BYTES:
        raise ValueError("The image is too large. The maximum size is configurable in MB.")

    try:
        image = Image.open(BytesIO(data))
        image.verify()
    except Exception as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc

    filename = f"{uuid4().hex}{Path(uploaded_file.name).suffix.lower() or '.jpg'}"
    path = UPLOAD_DIR / filename
    path.write_bytes(data)
    return str(path)


def to_data_url(path: str) -> str:
    image = Image.open(path).convert("RGB")
    output = BytesIO()
    image.save(output, format="JPEG", quality=90)
    import base64

    encoded = base64.b64encode(output.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"
