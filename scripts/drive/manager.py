"""
Google Drive download manager.

Uses a project-local temporary directory (ROOT/tmp) instead of the system
temp dirs (/tmp, /var/tmp, etc.) to avoid [Errno 2] No usable temporary
directory errors in restricted environments.
"""

import os
import tempfile as _tempfile
import tempfile
from pathlib import Path

_PROJECT_TMP = Path(__file__).resolve().parents[2] / "tmp"
_PROJECT_TMP.mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(_PROJECT_TMP)

# Project root: two levels up from this file (scripts/drive/manager.py -> root)
ROOT = Path(__file__).resolve().parent.parent.parent

# Use a project-local tmp dir so downloads never rely on system temp dirs.
TMP_DIR = ROOT / "tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)


def download_file(service, file_id: str, destination: Path) -> Path:
    """Download a file from Google Drive to *destination*.

    A project-local temporary file under ROOT/tmp is used as the staging area
    so that the download works even when standard system temp directories are
    not writable.

    Args:
        service: An authorised Google Drive API service instance.
        file_id: The Drive file ID to download.
        destination: Final path where the downloaded file should be saved.

    Returns:
        The resolved path of the saved file.
    """
    from googleapiclient.http import MediaIoBaseDownload  # type: ignore
    import io

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    request = service.files().get_media(fileId=file_id)

    # Write to a temp file inside the project-local tmp dir.
    with tempfile.NamedTemporaryFile(
        dir=TMP_DIR, delete=False, suffix=".part"
    ) as tmp_file:
        tmp_path = Path(tmp_file.name)
        downloader = MediaIoBaseDownload(tmp_file, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()

    # Atomically move the completed download to the final destination.
    tmp_path.replace(destination)
    return destination.resolve()


def download_folder(service, folder_id: str, destination: Path) -> list[Path]:
    """Recursively download all files in a Drive folder.

    Args:
        service: An authorised Google Drive API service instance.
        folder_id: The Drive folder ID to download.
        destination: Local directory where files should be saved.

    Returns:
        List of resolved paths for all downloaded files.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)

    query = f"'{folder_id}' in parents and trashed = false"
    results = (
        service.files()
        .list(q=query, fields="files(id, name, mimeType)")
        .execute()
    )
    items = results.get("files", [])

    downloaded: list[Path] = []
    for item in items:
        item_name: str = item["name"]
        item_id: str = item["id"]
        mime_type: str = item["mimeType"]

        if mime_type == "application/vnd.google-apps.folder":
            sub_dir = destination / item_name
            downloaded.extend(download_folder(service, item_id, sub_dir))
        else:
            file_path = destination / item_name
            downloaded.append(download_file(service, item_id, file_path))

    return downloaded
