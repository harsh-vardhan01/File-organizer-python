"""
classifier.py

This file is responsible for identifying the category of each file
based on its extension. It only decides which folder a file belongs
to and does not move files or create folders. Keeping this logic
separate makes the code easier to understand and test.
"""

from pathlib import Path
from utils import get_category, KNOWN_CATEGORY_FOLDERS


def is_organizable(file_path: Path, root: Path) -> bool:
    """Check whether the given path is a file that can be organized.

    Directories are ignored because the organizer only works with files.
    Files that are already inside one of the organizer's category folders
    are also skipped so they are not processed again on the next run.
    """
    if not file_path.is_file():
        return False

    # Skip files that are already inside one of the category folders
    # under the selected directory, so they are not organized again.
    if file_path.parent.name in KNOWN_CATEGORY_FOLDERS and file_path.parent.parent == root:
        return False

    return True


def classify(file_path: Path) -> str:
    """Return the category for the given file.

    Files with unknown extensions or no extension are placed
    in the 'Others' category.
    """
    return get_category(file_path)
