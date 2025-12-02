"""Workflow Database Model."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.entities.workflow import WorkflowStatus, WorkflowType
from app.infrastructure.database.base import Base, TimestampMixin


class Workflow(Base, TimestampMixin):
    """Workflow execution tracking model."""

    __tablename__ = "workflows"

    subject_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=WorkflowStatus.PENDING
    )
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    n8n_execution_id: Mapped[str | None] = mapped_column(String(100))
    progress_percent: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text)
    workflow_metadata: Mapped[dict | None] = mapped_column("metadata", JSONB)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    max_retries: Mapped[int] = mapped_column(Integer, default=3)

    # Audit
    created_by: Mapped[str | None] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    # Relationships
    subject: Mapped["Subject"] = relationship(back_populates="workflows")  # type: ignore[name-defined]

    __table_args__ = (
        Index("idx_workflows_subject", "subject_id"),
        Index("idx_workflows_status", "status"),
        Index("idx_workflows_type_status", "type", "status"),
    )

    @property
    def is_in_progress(self) -> bool:
        """Check if workflow is still running."""
        return self.status in [
            WorkflowStatus.PENDING,
            WorkflowStatus.QUEUED,
            WorkflowStatus.PROCESSING,
            WorkflowStatus.RETRYING,
        ]

    @property
    def can_retry(self) -> bool:
        """Check if workflow can be retried."""
        return (
            self.status == WorkflowStatus.FAILED
            and self.retry_count < self.max_retries
        )

    def __repr__(self) -> str:
        return f"<Workflow {self.type} status={self.status}>"