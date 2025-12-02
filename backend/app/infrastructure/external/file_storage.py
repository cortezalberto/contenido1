"""File Storage Service - Local disk storage for generated content (criterios2)."""

import json
from pathlib import Path
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Literal

from app.config import settings


class FileStorageError(Exception):
    """Base exception for file storage operations."""

    pass


@dataclass
class StoredFile:
    """Represents a stored file."""

    path: str
    filename: str
    size: int
    content_type: str
    created_at: datetime
    url: str


class FileStorageService:
    """
    File storage service for managing generated content files.

    Organizes files in a hierarchical folder structure:
    storage/
    └── university_code/
        └── faculty_code/
            └── career_code/
                └── subject_code/
                    └── unit_number/
                        ├── theory/
                        │   ├── v1_2024-01-15.pdf
                        │   └── v2_2024-01-16.pdf
                        ├── exercises/
                        │   └── v1_2024-01-15.pdf
                        ├── mcq/
                        │   ├── v1_2024-01-15.gift
                        │   └── v1_2024-01-15.xml
                        └── video_scripts/
                            └── v1_2024-01-15.txt
    """

    ARTIFACT_FOLDERS = {
        "theory": "theory",
        "exercises": "exercises",
        "mcq": "mcq",
        "video_script": "video_scripts",
    }

    CONTENT_TYPES = {
        ".pdf": "application/pdf",
        ".gift": "text/plain",
        ".xml": "application/xml",
        ".txt": "text/plain",
        ".json": "application/json",
        ".md": "text/markdown",
        ".html": "text/html",
        ".zip": "application/zip",
    }

    def __init__(self, base_path: str | None = None):
        """Initialize the file storage service."""
        self.base_path = Path(base_path or settings.FILE_STORAGE_PATH)
        self._ensure_base_directory()

    def _ensure_base_directory(self) -> None:
        """Ensure the base storage directory exists."""
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_unit_path(
        self,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
    ) -> Path:
        """Get the path for a unit's storage folder."""
        return (
            self.base_path
            / self._sanitize(university_code)
            / self._sanitize(faculty_code)
            / self._sanitize(career_code)
            / self._sanitize(subject_code)
            / f"unit_{unit_number}"
        )

    def _get_artifact_path(
        self,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
        artifact_type: Literal["theory", "exercises", "mcq", "video_script"],
    ) -> Path:
        """Get the path for an artifact type folder within a unit."""
        unit_path = self._get_unit_path(
            university_code, faculty_code, career_code, subject_code, unit_number
        )
        folder_name = self.ARTIFACT_FOLDERS.get(artifact_type, artifact_type)
        return unit_path / folder_name

    def _sanitize(self, name: str) -> str:
        """Sanitize a name for use in file paths."""
        # Replace spaces and special characters
        sanitized = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        return sanitized.lower()

    def _generate_filename(
        self,
        artifact_type: str,
        version: int,
        extension: str,
    ) -> str:
        """Generate a versioned filename."""
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        return f"v{version}_{timestamp}{extension}"

    def _get_content_type(self, filename: str) -> str:
        """Get the content type for a file."""
        ext = Path(filename).suffix.lower()
        return self.CONTENT_TYPES.get(ext, "application/octet-stream")

    def _get_file_url(self, file_path: Path) -> str:
        """Generate a URL for accessing the file."""
        # Relative path from base storage
        relative_path = file_path.relative_to(self.base_path)
        # URL for static file serving
        return f"/api/v1/files/{relative_path.as_posix()}"

    async def save_file(
        self,
        content: bytes | str,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
        artifact_type: Literal["theory", "exercises", "mcq", "video_script"],
        version: int,
        extension: str,
    ) -> StoredFile:
        """
        Save a file to the storage.

        Args:
            content: File content (bytes or string)
            university_code: University code for path
            faculty_code: Faculty code for path
            career_code: Career code for path
            subject_code: Subject code for path
            unit_number: Unit number
            artifact_type: Type of artifact (theory, exercises, mcq, video_script)
            version: Version number
            extension: File extension (e.g., '.pdf', '.gift')

        Returns:
            StoredFile with file metadata
        """
        # Ensure extension starts with dot
        if not extension.startswith("."):
            extension = f".{extension}"

        # Get artifact folder path
        artifact_path = self._get_artifact_path(
            university_code,
            faculty_code,
            career_code,
            subject_code,
            unit_number,
            artifact_type,
        )

        # Create directories if needed
        artifact_path.mkdir(parents=True, exist_ok=True)

        # Generate filename
        filename = self._generate_filename(artifact_type, version, extension)
        file_path = artifact_path / filename

        # Write content
        if isinstance(content, str):
            file_path.write_text(content, encoding="utf-8")
        else:
            file_path.write_bytes(content)

        # Get file stats
        stats = file_path.stat()

        return StoredFile(
            path=str(file_path),
            filename=filename,
            size=stats.st_size,
            content_type=self._get_content_type(filename),
            created_at=datetime.fromtimestamp(stats.st_ctime, tz=timezone.utc),
            url=self._get_file_url(file_path),
        )

    async def save_json(
        self,
        data: dict,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
        artifact_type: Literal["theory", "exercises", "mcq", "video_script"],
        version: int,
    ) -> StoredFile:
        """Save JSON data to storage."""
        content = json.dumps(data, ensure_ascii=False, indent=2)
        return await self.save_file(
            content=content,
            university_code=university_code,
            faculty_code=faculty_code,
            career_code=career_code,
            subject_code=subject_code,
            unit_number=unit_number,
            artifact_type=artifact_type,
            version=version,
            extension=".json",
        )

    async def get_file(self, file_path: str) -> bytes:
        """
        Read a file from storage.

        Args:
            file_path: Absolute path to the file

        Returns:
            File contents as bytes

        Raises:
            FileStorageError: If file not found or cannot be read
        """
        path = Path(file_path)
        if not path.exists():
            raise FileStorageError(f"File not found: {file_path}")

        if not path.is_file():
            raise FileStorageError(f"Not a file: {file_path}")

        try:
            return path.read_bytes()
        except Exception as e:
            raise FileStorageError(f"Error reading file: {e}") from e

    async def get_text_file(self, file_path: str) -> str:
        """Read a text file from storage."""
        content = await self.get_file(file_path)
        return content.decode("utf-8")

    async def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.

        Args:
            file_path: Absolute path to the file

        Returns:
            True if deleted, False if not found
        """
        path = Path(file_path)
        if not path.exists():
            return False

        try:
            path.unlink()
            return True
        except Exception as e:
            raise FileStorageError(f"Error deleting file: {e}") from e

    async def list_versions(
        self,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
        artifact_type: Literal["theory", "exercises", "mcq", "video_script"],
    ) -> list[StoredFile]:
        """
        List all versions of an artifact.

        Returns:
            List of StoredFile objects sorted by version (newest first)
        """
        artifact_path = self._get_artifact_path(
            university_code,
            faculty_code,
            career_code,
            subject_code,
            unit_number,
            artifact_type,
        )

        if not artifact_path.exists():
            return []

        files = []
        for file_path in artifact_path.iterdir():
            if file_path.is_file():
                stats = file_path.stat()
                files.append(
                    StoredFile(
                        path=str(file_path),
                        filename=file_path.name,
                        size=stats.st_size,
                        content_type=self._get_content_type(file_path.name),
                        created_at=datetime.fromtimestamp(stats.st_ctime, tz=timezone.utc),
                        url=self._get_file_url(file_path),
                    )
                )

        # Sort by creation time (newest first)
        files.sort(key=lambda f: f.created_at, reverse=True)
        return files

    async def cleanup_old_versions(
        self,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
        artifact_type: Literal["theory", "exercises", "mcq", "video_script"],
        keep_versions: int = 5,
    ) -> int:
        """
        Remove old versions of an artifact, keeping only the newest ones.

        Args:
            keep_versions: Number of versions to keep

        Returns:
            Number of files deleted
        """
        files = await self.list_versions(
            university_code,
            faculty_code,
            career_code,
            subject_code,
            unit_number,
            artifact_type,
        )

        deleted = 0
        for file in files[keep_versions:]:
            if await self.delete_file(file.path):
                deleted += 1

        return deleted

    async def get_unit_size(
        self,
        university_code: str,
        faculty_code: str,
        career_code: str,
        subject_code: str,
        unit_number: int,
    ) -> int:
        """Get total size of all files for a unit in bytes."""
        unit_path = self._get_unit_path(
            university_code, faculty_code, career_code, subject_code, unit_number
        )

        if not unit_path.exists():
            return 0

        total_size = 0
        for file_path in unit_path.rglob("*"):
            if file_path.is_file():
                total_size += file_path.stat().st_size

        return total_size


# Singleton instance
_file_storage: FileStorageService | None = None


def get_file_storage() -> FileStorageService:
    """Get the file storage service instance."""
    global _file_storage
    if _file_storage is None:
        _file_storage = FileStorageService()
    return _file_storage