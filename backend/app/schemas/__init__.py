"""Pydantic Schemas for API Request/Response."""

from app.schemas.base import PaginatedResponse, PaginationParams
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RefreshResponse,
    RegisterRequest,
    TokenPayload,
)
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.schemas.unit_profile import (
    GenerationHistoryListResponse,
    GenerationHistoryResponse,
    MarkOfficialRequest,
    PromptTemplateCreate,
    PromptTemplateListResponse,
    PromptTemplateResponse,
    PromptTemplateUpdate,
    UnitProfileCreate,
    UnitProfileResponse,
    UnitProfileUpdate,
    VideoScriptConfig,
    VideoScriptResponse,
)

__all__ = [
    "PaginatedResponse",
    "PaginationParams",
    "LoginRequest",
    "LoginResponse",
    "RefreshRequest",
    "RefreshResponse",
    "RegisterRequest",
    "TokenPayload",
    "UserCreate",
    "UserResponse",
    "UserUpdate",
    # Unit Profile schemas (criterios2)
    "UnitProfileCreate",
    "UnitProfileResponse",
    "UnitProfileUpdate",
    "PromptTemplateCreate",
    "PromptTemplateResponse",
    "PromptTemplateUpdate",
    "PromptTemplateListResponse",
    "VideoScriptConfig",
    "VideoScriptResponse",
    "GenerationHistoryResponse",
    "GenerationHistoryListResponse",
    "MarkOfficialRequest",
]