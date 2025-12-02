"""Academic Structure Database Models."""

from sqlalchemy import ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base, TimestampMixin


class University(Base, TimestampMixin):
    """University model."""

    __tablename__ = "universities"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    country: Mapped[str | None] = mapped_column(String(100))
    logo_url: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)

    # Relationships
    faculties: Mapped[list["Faculty"]] = relationship(
        back_populates="university", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("idx_universities_code", "code"),)

    @property
    def faculties_count(self) -> int:
        """Get count of faculties."""
        return len(self.faculties)

    def __repr__(self) -> str:
        return f"<University {self.code}>"


class Faculty(Base, TimestampMixin):
    """Faculty model."""

    __tablename__ = "faculties"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(20), nullable=False)
    university_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("universities.id", ondelete="RESTRICT"),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text)

    # Relationships
    university: Mapped["University"] = relationship(back_populates="faculties")
    careers: Mapped[list["Career"]] = relationship(
        back_populates="faculty", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_faculties_university", "university_id"),
        Index("idx_faculties_code_university", "university_id", "code", unique=True),
    )

    @property
    def careers_count(self) -> int:
        """Get count of careers."""
        return len(self.careers)

    def __repr__(self) -> str:
        return f"<Faculty {self.code}>"


class Career(Base, TimestampMixin):
    """Career (academic program) model."""

    __tablename__ = "careers"

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(20), nullable=False)
    faculty_id: Mapped[str] = mapped_column(
        UUID(as_uuid=False),
        ForeignKey("faculties.id", ondelete="RESTRICT"),
        nullable=False,
    )
    duration_years: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    description: Mapped[str | None] = mapped_column(Text)

    # Relationships
    faculty: Mapped["Faculty"] = relationship(back_populates="careers")
    subjects: Mapped[list["Subject"]] = relationship(  # type: ignore[name-defined]
        back_populates="career", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_careers_faculty", "faculty_id"),
        Index("idx_careers_code_faculty", "faculty_id", "code", unique=True),
    )

    @property
    def subjects_count(self) -> int:
        """Get count of subjects."""
        return len(self.subjects)

    def __repr__(self) -> str:
        return f"<Career {self.code}>"