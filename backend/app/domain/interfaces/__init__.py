"""Domain Interfaces - Ports for Hexagonal Architecture."""

from app.domain.interfaces.repositories import (
    IBaseRepository,
    ISubjectRepository,
    IUnitRepository,
    IUserRepository,
    IWorkflowRepository,
)

__all__ = [
    "IBaseRepository",
    "IUserRepository",
    "ISubjectRepository",
    "IUnitRepository",
    "IWorkflowRepository",
]