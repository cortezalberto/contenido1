"""User Management Endpoints - HU-005."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import AdminUser, CurrentUser, get_user_repository
from app.domain.entities.user import UserRole
from app.infrastructure.celery.tasks.email_tasks import send_role_change_notification_task
from app.infrastructure.repositories.user_repository import UserRepository
from app.schemas.base import PaginatedResponse
from app.schemas.user import (
    UserListResponse,
    UserResponse,
    UserRoleUpdate,
    UserUpdate,
)

router = APIRouter()


# =============================================================================
# LIST USERS (Admin Only)
# =============================================================================


@router.get(
    "",
    response_model=PaginatedResponse[UserListResponse],
    summary="List all users",
    description="Get paginated list of users. Admin only.",
)
async def list_users(
    _current_user: AdminUser,
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    role: UserRole | None = None,
    search: str | None = None,
    is_active: bool | None = None,
) -> PaginatedResponse[UserListResponse]:
    """
    List all users with pagination and filters.

    - **page**: Page number (default 1)
    - **size**: Items per page (default 20, max 100)
    - **role**: Filter by role (optional)
    - **search**: Search in email, first_name, last_name (optional)
    - **is_active**: Filter by active status (optional)
    """
    skip = (page - 1) * size
    users, total = await user_repo.get_users_paginated(
        skip=skip,
        limit=size,
        role=role,
        search=search,
        is_active=is_active,
    )

    items = [
        UserListResponse(
            id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            role=user.role,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
        )
        for user in users
    ]

    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        size=size,
    )


# =============================================================================
# GET USER BY ID (Admin Only)
# =============================================================================


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Get a specific user by ID. Admin only.",
)
async def get_user(
    user_id: str,
    _current_user: AdminUser,
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserResponse:
    """Get user by ID."""
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return UserResponse.model_validate(user)


# =============================================================================
# UPDATE USER (Admin or Self)
# =============================================================================


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update user profile. Users can update themselves, admins can update anyone.",
)
async def update_user(
    user_id: str,
    data: UserUpdate,
    current_user: CurrentUser,
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserResponse:
    """
    Update user profile.

    - Users can update their own profile (first_name, last_name)
    - Admins can update any user including is_active status
    """
    # Check permissions
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update other users",
        )

    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Non-admins cannot change is_active
    update_data = data.model_dump(exclude_unset=True)
    if current_user.role != UserRole.ADMIN:
        update_data.pop("is_active", None)

    updated_user = await user_repo.update(user, update_data)
    return UserResponse.model_validate(updated_user)


# =============================================================================
# UPDATE USER ROLE (Admin Only) - HU-005
# =============================================================================


@router.put(
    "/{user_id}/role",
    response_model=UserResponse,
    summary="Update user role",
    description="Change a user's role. Admin only.",
)
async def update_user_role(
    user_id: str,
    data: UserRoleUpdate,
    _current_user: AdminUser,
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserResponse:
    """
    Update user's role.

    - **role**: New role (pending, admin, engineer, teacher)

    Admin only endpoint.
    """
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    old_role = user.role
    updated_user = await user_repo.update_role(user, data.role)

    # Send notification email about role change
    send_role_change_notification_task.delay(
        to_email=user.email,
        user_name=f"{user.first_name} {user.last_name}",
        old_role=old_role.value,
        new_role=data.role.value,
    )

    return UserResponse.model_validate(updated_user)


# =============================================================================
# DELETE USER (Admin Only)
# =============================================================================


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Delete a user. Admin only.",
)
async def delete_user(
    user_id: str,
    current_user: AdminUser,
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> None:
    """Delete a user. Admin only. Cannot delete yourself."""
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself",
        )

    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    await user_repo.delete(user)