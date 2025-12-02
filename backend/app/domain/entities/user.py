"""User Domain Entity."""

from enum import StrEnum


class UserRole(StrEnum):
    """User roles in the system."""

    PENDING = "pending"
    ADMIN = "admin"
    ENGINEER = "engineer"
    TEACHER = "teacher"


class UserStatus(StrEnum):
    """User account status."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"