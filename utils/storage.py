"""File storage abstraction.

Every route in the app calls save_image()/save_video()/delete_file() from
this module instead of touching the filesystem directly. That means
switching UPLOAD_STORAGE_BACKEND from 'local' to 'cloudinary' later only
requires implementing the cloudinary branch below — no route or template
changes needed. Whatever backend is used, these functions return a URL
(relative path for local, full URL for cloud) that gets stored directly
in PropertyImage.image_url / PropertyVideo.video_url.
"""
import os
import uuid

from flask import current_app
from werkzeug.utils import secure_filename


def _allowed_extension(filename, allowed_set):
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_set


def _unique_filename(original_filename):
    ext = original_filename.rsplit(".", 1)[1].lower()
    safe_stem = secure_filename(original_filename.rsplit(".", 1)[0])[:40] or "file"
    return f"{safe_stem}-{uuid.uuid4().hex[:12]}.{ext}"


def is_allowed_image(filename):
    return _allowed_extension(filename, current_app.config["ALLOWED_IMAGE_EXTENSIONS"])


def is_allowed_video(filename):
    return _allowed_extension(filename, current_app.config["ALLOWED_VIDEO_EXTENSIONS"])


def save_image(file_storage):
    """Save an uploaded image and return the URL/path to store in the DB."""
    return _save(file_storage, kind="image")


def save_video(file_storage):
    """Save an uploaded video and return the URL/path to store in the DB."""
    return _save(file_storage, kind="video")


def _save(file_storage, kind):
    backend = current_app.config["UPLOAD_STORAGE_BACKEND"]

    if backend == "local":
        return _save_local(file_storage, kind)
    elif backend == "cloudinary":
        return _save_cloudinary(file_storage, kind)
    else:
        raise ValueError(f"Unknown UPLOAD_STORAGE_BACKEND: {backend}")


def _save_local(file_storage, kind):
    folder_key = "IMAGE_UPLOAD_FOLDER" if kind == "image" else "VIDEO_UPLOAD_FOLDER"
    folder = current_app.config[folder_key]
    os.makedirs(folder, exist_ok=True)

    filename = _unique_filename(file_storage.filename)
    filepath = os.path.join(folder, filename)
    file_storage.save(filepath)

    subdir = "images" if kind == "image" else "videos"
    # URL path used by templates via url_for('static', filename=...)
    return f"uploads/{subdir}/{filename}"


def _cloudinary_configured():
    cfg = current_app.config
    return bool(cfg["CLOUDINARY_CLOUD_NAME"] and cfg["CLOUDINARY_API_KEY"] and cfg["CLOUDINARY_API_SECRET"])


def _cloudinary_client():
    """Lazily import and configure the cloudinary SDK. Imported here (not at
    module load) so the app still runs on the local backend without the
    `cloudinary` package installed at all."""
    import cloudinary

    cfg = current_app.config
    cloudinary.config(
        cloud_name=cfg["CLOUDINARY_CLOUD_NAME"],
        api_key=cfg["CLOUDINARY_API_KEY"],
        api_secret=cfg["CLOUDINARY_API_SECRET"],
        secure=True,
    )
    return cloudinary


def _save_cloudinary(file_storage, kind):
    """Upload directly to Cloudinary and return the resulting secure URL,
    which is stored as-is in PropertyImage.image_url / PropertyVideo.video_url.

    Images are uploaded through Cloudinary's incoming transformation so
    every listing photo is capped at a sensible max size and served
    already optimized (auto format/quality) — this is what keeps property
    photos looking sharp and consistent ("classy") without the lister
    needing to resize anything themselves.
    """
    if not _cloudinary_configured():
        raise RuntimeError(
            "UPLOAD_STORAGE_BACKEND is 'cloudinary' but CLOUDINARY_CLOUD_NAME / "
            "CLOUDINARY_API_KEY / CLOUDINARY_API_SECRET are not set. Add them to "
            "your environment, or set UPLOAD_STORAGE_BACKEND=local."
        )

    cloudinary = _cloudinary_client()
    import cloudinary.uploader

    resource_type = "image" if kind == "image" else "video"
    upload_kwargs = {
        "resource_type": resource_type,
        "folder": f"rentora/{kind}s",
        "unique_filename": True,
        "overwrite": False,
    }

    if kind == "image":
        # Cap dimensions and let Cloudinary pick the best format/quality
        # per-viewer (webp/avif where supported) automatically.
        upload_kwargs["transformation"] = [
            {"width": 1600, "height": 1600, "crop": "limit"},
            {"quality": "auto", "fetch_format": "auto"},
        ]

    result = cloudinary.uploader.upload(file_storage, **upload_kwargs)
    return result["secure_url"]


def delete_file(relative_path):
    """Delete a previously saved file from whichever backend stored it."""
    backend = current_app.config["UPLOAD_STORAGE_BACKEND"]

    if backend == "local":
        _delete_local(relative_path)
    elif backend == "cloudinary":
        _delete_cloudinary(relative_path)


def _delete_local(relative_path):
    if not relative_path or not relative_path.startswith("uploads/"):
        return

    full_path = os.path.join(current_app.root_path, "static", relative_path)
    try:
        if os.path.isfile(full_path):
            os.remove(full_path)
    except OSError:
        pass


def _delete_cloudinary(url):
    """Best-effort delete by re-deriving the Cloudinary public_id from the
    stored secure URL. If this fails for any reason we swallow the error —
    a stray file left on Cloudinary is a nuisance, not a correctness bug,
    and should never block the user's delete/edit action in the app."""
    if not _cloudinary_configured() or not url:
        return

    try:
        cloudinary = _cloudinary_client()
        import cloudinary.uploader

        resource_type = "video" if "/video/upload/" in url else "image"
        # Public ID is the path segment between '/upload/.../' and the
        # file extension, e.g. '.../upload/v123/rentora/images/abc' -> 'rentora/images/abc'
        after_upload = url.split("/upload/", 1)[1]
        parts = after_upload.split("/", 1)
        path_after_version = parts[1] if len(parts) > 1 and parts[0].startswith("v") else after_upload
        public_id = path_after_version.rsplit(".", 1)[0]

        cloudinary.uploader.destroy(public_id, resource_type=resource_type)
    except Exception:
        pass
