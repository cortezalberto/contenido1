"""Workflow Repository."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.database.models.workflow import Workflow
from app.infrastructure.repositories.base import BaseRepository


class WorkflowRepository(BaseRepository[Workflow]):
    """Repository for Workflow model operations."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, Workflow)

    async def get_with_relations(self, id: str) -> Workflow | None:
        """Get workflow with subject loaded."""
        result = await self.db.execute(
            select(Workflow)
            .options(selectinload(Workflow.subject))
            .where(Workflow.id == id)
        )
        return result.scalar_one_or_none()

    async def get_by_subject(self, subject_id: str) -> list[Workflow]:
        """Get all workflows for a subject."""
        result = await self.db.execute(
            select(Workflow)
            .where(Workflow.subject_id == subject_id)
            .order_by(Workflow.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_active_by_subject(self, subject_id: str) -> Workflow | None:
        """Get active (in-progress) workflow for a subject."""
        result = await self.db.execute(
            select(Workflow).where(
                Workflow.subject_id == subject_id,
                Workflow.status.in_([
                    WorkflowStatus.PENDING,
                    WorkflowStatus.QUEUED,
                    WorkflowStatus.PROCESSING,
                    WorkflowStatus.RETRYING,
                ]),
            )
        )
        return result.scalar_one_or_none()

    async def get_all_paginated(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        subject_id: str | None = None,
        workflow_type: WorkflowType | None = None,
        workflow_status: WorkflowStatus | None = None,
    ) -> tuple[list[Workflow], int]:
        """Get workflows with pagination."""
        query = select(Workflow).options(selectinload(Workflow.subject))
        count_query = select(func.count()).select_from(Workflow)

        if subject_id:
            query = query.where(Workflow.subject_id == subject_id)
            count_query = count_query.where(Workflow.subject_id == subject_id)

        if workflow_type:
            query = query.where(Workflow.type == workflow_type)
            count_query = count_query.where(Workflow.type == workflow_type)

        if workflow_status:
            query = query.where(Workflow.status == workflow_status)
            count_query = count_query.where(Workflow.status == workflow_status)

        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0

        query = query.order_by(Workflow.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(query)
        workflows = list(result.scalars().all())

        return workflows, total

    async def update_status(
        self,
        workflow: Workflow,
        status: WorkflowStatus,
        error_message: str | None = None,
    ) -> Workflow:
        """Update workflow status."""
        workflow.status = status
        if error_message:
            workflow.error_message = error_message

        if status == WorkflowStatus.PROCESSING and not workflow.started_at:
            workflow.started_at = datetime.now(timezone.utc)
        elif status in [
            WorkflowStatus.COMPLETED,
            WorkflowStatus.PARTIAL,
            WorkflowStatus.FAILED,
            WorkflowStatus.CANCELLED,
        ]:
            workflow.completed_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(workflow)
        return workflow

    async def update_progress(
        self, workflow: Workflow, progress: int
    ) -> Workflow:
        """Update workflow progress percentage."""
        workflow.progress_percent = min(100, max(0, progress))
        await self.db.commit()
        await self.db.refresh(workflow)
        return workflow

    async def prepare_for_retry(self, workflow: Workflow) -> Workflow:
        """Prepare workflow for retry."""
        workflow.status = WorkflowStatus.PENDING
        workflow.retry_count += 1
        workflow.progress_percent = 0
        workflow.error_message = None
        workflow.started_at = None
        workflow.completed_at = None
        await self.db.commit()
        await self.db.refresh(workflow)
        return workflow

    async def get_stale_workflows(
        self,
        stale_threshold_hours: int = 1,
    ) -> list[Workflow]:
        """
        Get workflows that have been running for too long.

        A workflow is considered stale if:
        - Status is PROCESSING, QUEUED, or RETRYING
        - Started more than stale_threshold_hours ago (or created if not started)
        """
        now = datetime.now(timezone.utc)
        threshold = now - timedelta(hours=stale_threshold_hours)

        result = await self.db.execute(
            select(Workflow)
            .options(selectinload(Workflow.subject))
            .where(
                Workflow.status.in_([
                    WorkflowStatus.PROCESSING,
                    WorkflowStatus.QUEUED,
                    WorkflowStatus.RETRYING,
                ]),
                # Either started_at is older than threshold, or if not started,
                # created_at is older than threshold
                func.coalesce(Workflow.started_at, Workflow.created_at) < threshold,
            )
        )
        return list(result.scalars().all())

    async def mark_as_stale(self, workflow: Workflow) -> Workflow:
        """Mark a workflow as failed due to being stale."""
        return await self.update_status(
            workflow,
            WorkflowStatus.FAILED,
            "Workflow timed out - marked as stale",
        )