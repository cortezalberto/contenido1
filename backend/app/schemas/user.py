"""User Schemas."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.domain.entities.user import UserRole
from app.schemas.base import BaseSchema


class UserCreate(BaseModel):
    """Schema for creating a user (admin use)."""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    role: UserRole = Field(default=UserRole.PENDING)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)


class UserUpdate(BaseModel):
    """Schema for updating a user."""

    first_name: str | None = Field(None, min_length=1, max_length=50)
    last_name: str | None = Field(None, min_length=1, max_length=50)
    is_active: bool | None = None


class UserRoleUpdate(BaseModel):
    """Schema for updating user role (admin only)."""

    role: UserRole


class UserResponse(BaseSchema):
    """Full user response."""

    id: str
    email: str
    first_name: str
    last_name: str
    role: str
    is_active: bool
    is_verified: bool
    last_login: datetime | None
    created_at: datetime
    updated_at: datetime

    @property
    def full_name(self) -> str:
        """Get user's full name."""
        return f"{self.first_name} {self.last_name}"


class UserListResponse(BaseSchema):
    """User list item response."""

    id: str
    email: str
    first_name: str
    last_name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime


class UserProfileResponse(BaseSchema):
    """User profile response (self)."""

    id: str
    email: str
    first_name: str
    last_name: str
    role: str
    is_active: bool
    is_verified: bool
    last_login: datetime | None
    created_at: datetime