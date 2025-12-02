"""Google Drive API Client for file storage."""

import io
import mimetypes
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseUpload

from app.config import settings


@dataclass
class DriveFile:
    """Represents a file in Google Drive."""

    id: str
    name: str
    mime_type: str
    web_view_link: str | None = None
    web_content_link: str | None = None
    parent_id: str | None = None


@dataclass
class DriveFolder:
    """Represents a folder in Google Drive."""

    id: str
    name: str
    parent_id: str | None = None


class GoogleDriveClientError(Exception):
    """Exception raised for Google Drive client errors."""

    pass


class GoogleDriveClient:
    """Client for interacting with Google Drive API."""

    SCOPES = ["https://www.googleapis.com/auth/drive"]

    def __init__(
        self,
        service_account_file: str | None = None,
        root_folder_id: str | None = None,
    ) -> None:
        """Initialize the Google Drive client."""
        self.service_account_file = (
            service_account_file or settings.google_service_account_file
        )
        self.root_folder_id = root_folder_id or settings.google_drive_root_folder_id
        self._service = None

    def _get_service(self):
        """Get or create the Drive service."""
        if self._service is None:
            if not self.service_account_file:
                raise GoogleDriveClientError(
                    "Google service account file not configured"
                )

            credentials = service_account.Credentials.from_service_account_file(
                self.service_account_file,
                scopes=self.SCOPES,
            )
            self._service = build("drive", "v3", credentials=credentials)

        return self._service

    def create_folder(
        self,
        name: str,
        parent_id: str | None = None,
    ) -> DriveFolder:
        """Create a folder in Google Drive."""
        service = self._get_service()
        parent = parent_id or self.root_folder_id

        file_metadata = {
            "name": name,
            "mimeType": "application/vnd.google-apps.folder",
        }

        if parent:
            file_metadata["parents"] = [parent]

        try:
            folder = service.files().create(
                body=file_metadata,
                fields="id, name, parents",
            ).execute()

            return DriveFolder(
                id=folder["id"],
                name=folder["name"],
                parent_id=folder.get("parents", [None])[0] if folder.get("parents") else None,
            )
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to create folder: {str(e)}")

    def upload_file(
        self,
        file_path: str | Path,
        folder_id: str | None = None,
        file_name: str | None = None,
    ) -> DriveFile:
        """Upload a file from disk to Google Drive."""
        service = self._get_service()
        file_path = Path(file_path)

        if not file_path.exists():
            raise GoogleDriveClientError(f"File not found: {file_path}")

        name = file_name or file_path.name
        mime_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
        parent = folder_id or self.root_folder_id

        file_metadata = {"name": name}
        if parent:
            file_metadata["parents"] = [parent]

        media = MediaFileUpload(str(file_path), mimetype=mime_type)

        try:
            file = service.files().create(
                body=file_metadata,
                media_body=media,
                fields="id, name, mimeType, webViewLink, webContentLink",
            ).execute()

            return DriveFile(
                id=file["id"],
                name=file["name"],
                mime_type=file["mimeType"],
                web_view_link=file.get("webViewLink"),
                web_content_link=file.get("webContentLink"),
                parent_id=parent,
            )
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to upload file: {str(e)}")

    def upload_content(
        self,
        content: bytes | str | BinaryIO,
        file_name: str,
        mime_type: str,
        folder_id: str | None = None,
    ) -> DriveFile:
        """Upload content directly to Google Drive."""
        service = self._get_service()
        parent = folder_id or self.root_folder_id

        file_metadata = {"name": file_name}
        if parent:
            file_metadata["parents"] = [parent]

        if isinstance(content, str):
            content = content.encode("utf-8")

        if isinstance(content, bytes):
            content = io.BytesIO(content)

        media = MediaIoBaseUpload(content, mimetype=mime_type)

        try:
            file = service.files().create(
                body=file_metadata,
                media_body=media,
                fields="id, name, mimeType, webViewLink, webContentLink",
            ).execute()

            return DriveFile(
                id=file["id"],
                name=file["name"],
                mime_type=file["mimeType"],
                web_view_link=file.get("webViewLink"),
                web_content_link=file.get("webContentLink"),
                parent_id=parent,
            )
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to upload content: {str(e)}")

    def get_file(self, file_id: str) -> DriveFile:
        """Get file metadata from Google Drive."""
        service = self._get_service()

        try:
            file = service.files().get(
                fileId=file_id,
                fields="id, name, mimeType, webViewLink, webContentLink, parents",
            ).execute()

            return DriveFile(
                id=file["id"],
                name=file["name"],
                mime_type=file["mimeType"],
                web_view_link=file.get("webViewLink"),
                web_content_link=file.get("webContentLink"),
                parent_id=file.get("parents", [None])[0] if file.get("parents") else None,
            )
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to get file: {str(e)}")

    def download_file(self, file_id: str) -> bytes:
        """Download file content from Google Drive."""
        service = self._get_service()

        try:
            request = service.files().get_media(fileId=file_id)
            content = io.BytesIO()
            downloader = request.execute()

            if isinstance(downloader, bytes):
                return downloader

            return content.getvalue()
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to download file: {str(e)}")

    def delete_file(self, file_id: str) -> bool:
        """Delete a file from Google Drive."""
        service = self._get_service()

        try:
            service.files().delete(fileId=file_id).execute()
            return True
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to delete file: {str(e)}")

    def set_public_permission(self, file_id: str) -> str:
        """Make a file publicly accessible and return the link."""
        service = self._get_service()

        permission = {
            "type": "anyone",
            "role": "reader",
        }

        try:
            service.permissions().create(
                fileId=file_id,
                body=permission,
            ).execute()

            file = service.files().get(
                fileId=file_id,
                fields="webViewLink",
            ).execute()

            return file.get("webViewLink", "")
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to set permission: {str(e)}")

    def list_files(
        self,
        folder_id: str | None = None,
        mime_type: str | None = None,
        page_size: int = 100,
    ) -> list[DriveFile]:
        """List files in a folder."""
        service = self._get_service()
        parent = folder_id or self.root_folder_id

        query_parts = []
        if parent:
            query_parts.append(f"'{parent}' in parents")
        if mime_type:
            query_parts.append(f"mimeType='{mime_type}'")

        query = " and ".join(query_parts) if query_parts else None

        try:
            results = service.files().list(
                q=query,
                pageSize=page_size,
                fields="files(id, name, mimeType, webViewLink, webContentLink, parents)",
            ).execute()

            files = results.get("files", [])

            return [
                DriveFile(
                    id=f["id"],
                    name=f["name"],
                    mime_type=f["mimeType"],
                    web_view_link=f.get("webViewLink"),
                    web_content_link=f.get("webContentLink"),
                    parent_id=f.get("parents", [None])[0] if f.get("parents") else None,
                )
                for f in files
            ]
        except Exception as e:
            raise GoogleDriveClientError(f"Failed to list files: {str(e)}")


def get_google_drive_client() -> GoogleDriveClient:
    """Get a Google Drive client instance."""
    return GoogleDriveClient()