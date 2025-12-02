"""Academic Structure Schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.base import BaseSchema


# =============================================================================
# UNIVERSITY SCHEMAS
# =============================================================================


class UniversityCreate(BaseModel):
    """Schema for creating a university."""

    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    country: str | None = Field(None, max_length=100)
    logo_url: str | None = Field(None, max_length=500)
    description: str | None = None


class UniversityUpdate(BaseModel):
    """Schema for updating a university."""

    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    country: str | None = Field(None, max_length=100)
    logo_url: str | None = Field(None, max_length=500)
    description: str | None = None


class UniversityResponse(BaseSchema):
    """University response."""

    id: str
    name: str
    code: str
    country: str | None
    logo_url: str | None
    description: str | None
    faculties_count: int = 0
    created_at: datetime
    updated_at: datetime


class UniversityListResponse(BaseSchema):
    """University list item response."""

    id: str
    name: str
    code: str
    country: str | None
    faculties_count: int = 0


# =============================================================================
# FACULTY SCHEMAS
# =============================================================================


class FacultyCreateNested(BaseModel):
    """Schema for creating a faculty via nested route (university_id from path)."""

    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    description: str | None = None


class FacultyCreate(BaseModel):
    """Schema for creating a faculty."""

    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    university_id: str
    description: str | None = None


class FacultyUpdateNested(BaseModel):
    """Schema for updating a faculty via nested route (no university_id change allowed)."""

    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    description: str | None = None


class FacultyUpdate(BaseModel):
    """Schema for updating a faculty."""

    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    university_id: str | None = None
    description: str | None = None


class FacultyResponse(BaseSchema):
    """Faculty response."""

    id: str
    name: str
    code: str
    university_id: str
    university_name: str | None = None
    description: str | None
    careers_count: int = 0
    created_at: datetime
    updated_at: datetime


class FacultyListResponse(BaseSchema):
    """Faculty list item response."""

    id: str
    name: str
    code: str
    university_id: str
    university_name: str | None = None
    careers_count: int = 0


# =============================================================================
# CAREER SCHEMAS
# =============================================================================


class CareerCreateNested(BaseModel):
    """Schema for creating a career via nested route (faculty_id from path)."""

    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    duration_years: int = Field(default=5, ge=1, le=10)
    description: str | None = None


class CareerCreate(BaseModel):
    """Schema for creating a career."""

    name: str = Field(..., min_length=1, max_length=200)
    code: str = Field(..., min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    faculty_id: str
    duration_years: int = Field(default=5, ge=1, le=10)
    description: str | None = None


class CareerUpdateNested(BaseModel):
    """Schema for updating a career via nested route (no faculty_id change allowed)."""

    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    duration_years: int | None = Field(None, ge=1, le=10)
    description: str | None = None


class CareerUpdate(BaseModel):
    """Schema for updating a career."""

    name: str | None = Field(None, min_length=1, max_length=200)
    code: str | None = Field(None, min_length=1, max_length=20, pattern=r"^[A-Z0-9_-]+$")
    faculty_id: str | None = None
    duration_years: int | None = Field(None, ge=1, le=10)
    description: str | None = None


class CareerResponse(BaseSchema):
    """Career response."""

    id: str
    name: str
    code: str
    faculty_id: str
    faculty_name: str | None = None
    university_name: str | None = None
    duration_years: int
    description: str | None
    subjects_count: int = 0
    created_at: datetime
    updated_at: datetime


class CareerListResponse(BaseSchema):
    """Career list item response."""

    id: str
    name: str
    code: str
    faculty_id: str
    faculty_name: str | None = None
    university_name: str | None = None
    duration_years: int
    subjects_count: int = 0