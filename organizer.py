"""
organizer.py

This file contains the main logic of the File Organizer. It scans
the selected folder, identifies the category of each file, creates
the required folders, and moves the files to the correct location.
It also keeps track of successful moves and any errors that occur.
"""

import shutil
from dataclasses import dataclass
from pathlib import Path

from classifier import classify, is_organizable
from utils import unique_destination


@dataclass
class FileResult:
    """Stores the result of organizing one file.

    Each file gets a result showing whether it was moved, skipped,
    or caused an error. This helps keep track of everything that
    happened during the organizing process.
    """
    source: Path
    destination: Path | None
    status: str      # "moved" | "skipped" | "error"
    detail: str       # human-readable reason


class FileOrganizer:
    def __init__(self, root_dir: str):
        self.root = Path(root_dir)

    def validate(self) -> None:
        """Check that the selected path is valid before starting the process."""
        if not self.root.exists():
            raise FileNotFoundError(f"Path does not exist: {self.root}")
        if not self.root.is_dir():
            raise NotADirectoryError(f"Not a directory: {self.root}")

    def scan(self) -> list[Path]:
        """Return the files in the selected folder that can be organized.

        The organizer only checks the top-level files and does not go
        inside subfolders. This keeps the process predictable and prevents
        already organized files from being processed again.
        """
        return [
            p for p in self.root.iterdir()
            if is_organizable(p, self.root)
        ]

    def organize(self, dry_run: bool = False) -> list[FileResult]:
        """Organize the files in the selected folder and return the results.

        If dry_run is enabled, the files are not actually moved. It only
        shows what would happen, which is useful for checking the changes
        before making them.
        """
        self.validate()
        results: list[FileResult] = []

        for file_path in self.scan():
            try:
                category = classify(file_path)
                target_folder = self.root / category
                if not dry_run:
                    target_folder.mkdir(exist_ok=True)

                destination = unique_destination(target_folder / file_path.name)

                if dry_run:
                    results.append(FileResult(file_path, destination, "skipped", "dry run"))
                    continue

                shutil.move(str(file_path), str(destination))
                results.append(FileResult(file_path, destination, "moved", category))

            except PermissionError:
                results.append(FileResult(file_path, None, "error", "permission denied"))
            except FileNotFoundError:
                # File vanished between scan() and the move (e.g. user deleted it).
                results.append(FileResult(file_path, None, "error", "file no longer exists"))
            except OSError as exc:
                # Catch-all for other filesystem errors (locked file, disk full, etc.)
                # Kept specific to OSError - a bare `except:` would also swallow
                # things like KeyboardInterrupt, which should NOT be hidden.
                results.append(FileResult(file_path, None, "error", str(exc)))

        return results
