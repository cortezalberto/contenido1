"""Celery Task Session Utilities.

Centralized session management for Celery tasks to avoid code duplication
and ensure consistent database connection handling across all tasks.
"""

import asyncio
import contextlib
from collections.abc import AsyncIterator, Coroutine
from datetime import datetime, timezone
from typing import Any, TypeVar

from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings
from app.domain.entities.workflow import WorkflowStatus
from app.infrastructure.database.models import Workflow

T = TypeVar("T")


@contextlib.asynccontextmanager
async def get_task_session() -> AsyncIterator[AsyncSession]:
    """Create a fresh database session for Celery tasks.

    This creates a new engine and session for each task to avoid
    issues with event loops and forked processes.

    Usage:
        async with get_task_session() as db:
            result = await db.execute(...)

    Yields:
        AsyncSession: A fresh database session for the task.
    """
    engine: AsyncEngine = create_async_engine(
        settings.database_url,
        echo=False,
        pool_size=1,
        max_overflow=0,
        pool_pre_ping=True,
    )
    session_maker = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    session = session_maker()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
        await engine.dispose()


def run_async(coro: Coroutine[Any, Any, T]) -> T:
    """Run async code in sync context.

    Creates a fresh event loop for each task execution.
    This is necessary because Celery tasks run in a synchronous context
    but we need to execute async database operations.

    Args:
        coro: The coroutine to execute.

    Returns:
        The result of the coroutine.
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


async def update_workflow_status(
    db: AsyncSession,
    workflow_id: str,
    status: WorkflowStatus,
    error_message: str | None = None,
    result_data: dict | None = None,
) -> None:
    """Update workflow status in the database.

    This is a centralized function for updating workflow status,
    used by all Celery tasks to avoid code duplication.

    Args:
        db: The database session.
        workflow_id: The workflow ID to update.
        status: The new workflow status.
        error_message: Optional error message if status is FAILED.
        result_data: Optional result data if status is COMPLETED.
    """
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalar_one_or_none()
    if workflow:
        workflow.status = status
        if error_message:
            workflow.error_message = error_message
        if result_data:
            workflow.result_data = result_data
        if status in (WorkflowStatus.COMPLETED, WorkflowStatus.FAILED):
            workflow.completed_at = datetime.now(timezone.utc)
        await db.commit()