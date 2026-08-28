"""
utils.py
Static data and small, reusable helper functions.
Keeping the extension->category mapping here (instead of scattered
if/elif chains) means adding a new file type is a one-line change.
"""

from pathlib import Path

# Extension -> category folder name.
# Keys are lowercase and include the leading dot, matching Path.suffix.
CATEGORY_MAP = {
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images",
    ".gif": "Images", ".bmp": "Images", ".svg": "Images", ".webp": "Images",
    # Documents
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".txt": "Documents", ".xlsx": "Documents", ".ppt": "Documents",
    ".pptx": "Documents", ".csv": "Documents",
    # Videos
    ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos", ".mov": "Videos",
    # Audio
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio", ".aac": "Audio",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives", ".tar": "Archives",
    # Applications
    ".exe": "Applications", ".msi": "Applications", ".apk": "Applications",
}

DEFAULT_CATEGORY = "Others"

# Names the organizer creates itself. Used to skip re-scanning its own
# output on a second run (see organizer.py: avoid recursive organization).
KNOWN_CATEGORY_FOLDERS = set(CATEGORY_MAP.values()) | {DEFAULT_CATEGORY}


def get_category(file_path: Path) -> str:
    """Return the category name for a single file, based on its extension.
    Case-insensitive: '.JPG' and '.jpg' both map to 'Images'."""
    suffix = file_path.suffix.lower()
    return CATEGORY_MAP.get(suffix, DEFAULT_CATEGORY)


def unique_destination(dest_path: Path) -> Path:
    """If dest_path already exists, append ' (1)', ' (2)', ... before the
    extension until a free name is found. Never overwrites an existing file."""
    if not dest_path.exists():
        return dest_path

    stem, suffix, parent = dest_path.stem, dest_path.suffix, dest_path.parent
    counter = 1
    while True:
        candidate = parent / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def human_readable_size(num_bytes: int) -> str:
    """Convert a byte count to a short human-readable string, e.g. '4.2 MB'."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"
