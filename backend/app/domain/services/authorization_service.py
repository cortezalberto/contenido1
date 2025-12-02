"""Authorization Service.

Centralized authorization logic for access control.
Follows hexagonal architecture by keeping business rules in the domain layer.
"""

from fastapi import HTTPException, status

from app.domain.entities.user import UserRole
from app.infrastructure.database.models import Subject, Unit, User


class AuthorizationService:
    """Service for handling authorization checks."""

    @staticmethod
    def check_subject_access(subject: Subject, user: User) -> None:
        """Check if user has access to a subject.

        Access rules:
        - Admin: Full access to all subjects
        - Engineer: Full access to all subjects (can generate content)
        - Teacher: Access only to subjects they created or are assigned to

        Args:
            subject: The subject to check access for
            user: The user requesting access

        Raises:
            HTTPException: If user doesn't have access
        """
        # Admins have full access
        if user.role == UserRole.ADMIN:
            return

        # Engineers have full access (they create/manage content)
        if user.role == UserRole.ENGINEER:
            return

        # Subject creator has access
        if subject.created_by == user.id:
            return

        # Teachers need explicit assignment (would check assignment table)
        # For now, teachers can only see subjects they created
        if user.role == UserRole.TEACHER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this subject",
            )

        # Default deny
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    @staticmethod
    def check_subject_modify_access(subject: Subject, user: User) -> None:
        """Check if user can modify a subject.

        Modification rules:
        - Admin: Can modify all subjects
        - Engineer: Can modify all subjects
        - Teacher: Can only modify subjects they created

        Args:
            subject: The subject to check access for
            user: The user requesting modification

        Raises:
            HTTPException: If user can't modify
        """
        if user.role == UserRole.ADMIN:
            return

        if user.role == UserRole.ENGINEER:
            return

        if subject.created_by == user.id:
            return

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to modify this subject",
        )

    @staticmethod
    def check_unit_access(unit: Unit, user: User) -> None:
        """Check if user has access to a unit.

        Access is determined by subject access.

        Args:
            unit: The unit to check access for
            user: The user requesting access

        Raises:
            HTTPException: If user doesn't have access
        """
        if not unit.subject:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Unit's subject not found",
            )
        AuthorizationService.check_subject_access(unit.subject, user)

    @staticmethod
    def check_generation_access(user: User) -> None:
        """Check if user can trigger content generation.

        Only Admins and Engineers can generate content.

        Args:
            user: The user requesting generation

        Raises:
            HTTPException: If user can't generate
        """
        if user.role not in (UserRole.ADMIN, UserRole.ENGINEER):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only engineers and admins can generate content",
            )

    @staticmethod
    def check_admin_access(user: User) -> None:
        """Check if user has admin access.

        Args:
            user: The user to check

        Raises:
            HTTPException: If user is not admin
        """
        if user.role != UserRole.ADMIN:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required",
            )

    @staticmethod
    def is_admin(user: User) -> bool:
        """Check if user is admin without raising."""
        return user.role == UserRole.ADMIN

    @staticmethod
    def is_engineer_or_admin(user: User) -> bool:
        """Check if user is engineer or admin without raising."""
        return user.role in (UserRole.ADMIN, UserRole.ENGINEER)

    @staticmethod
    def can_access_subject(subject: Subject, user: User) -> bool:
        """Check if user can access subject without raising.

        Returns:
            True if user has access, False otherwise
        """
        if user.role in (UserRole.ADMIN, UserRole.ENGINEER):
            return True
        return subject.created_by == user.id