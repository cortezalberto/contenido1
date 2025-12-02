"""External service clients for third-party integrations."""

from app.infrastructure.external.llm import (
    BaseLLMClient,
    LLMResponse,
    OpenAIClient,
    AnthropicClient,
    get_llm_client,
)
from app.infrastructure.external.n8n_client import (
    N8NClient,
    N8NClientError,
    N8NWebhookResponse,
    N8NWorkflowType,
    get_n8n_client,
)
from app.infrastructure.external.google_drive_client import (
    GoogleDriveClient,
    GoogleDriveClientError,
    DriveFile,
    DriveFolder,
    get_google_drive_client,
)
from app.infrastructure.external.moodle_client import (
    MoodleClient,
    MoodleClientError,
    MoodleCourse,
    MoodleSection,
    MoodleResource,
    get_moodle_client,
)
from app.infrastructure.external.file_storage import (
    FileStorageService,
    FileStorageError,
    StoredFile,
    get_file_storage,
)

__all__ = [
    # LLM
    "BaseLLMClient",
    "LLMResponse",
    "OpenAIClient",
    "AnthropicClient",
    "get_llm_client",
    # n8n
    "N8NClient",
    "N8NClientError",
    "N8NWebhookResponse",
    "N8NWorkflowType",
    "get_n8n_client",
    # Google Drive
    "GoogleDriveClient",
    "GoogleDriveClientError",
    "DriveFile",
    "DriveFolder",
    "get_google_drive_client",
    # Moodle
    "MoodleClient",
    "MoodleClientError",
    "MoodleCourse",
    "MoodleSection",
    "MoodleResource",
    "get_moodle_client",
    # File Storage (criterios2)
    "FileStorageService",
    "FileStorageError",
    "StoredFile",
    "get_file_storage",
]