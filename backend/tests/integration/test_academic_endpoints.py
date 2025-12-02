"""Integration tests for academic structure endpoints."""

import pytest
from httpx import AsyncClient

from app.infrastructure.database.models.user import User


@pytest.mark.asyncio
class TestUniversityEndpoints:
    """Test suite for university API endpoints."""

    async def test_create_university_as_admin(
        self,
        client: AsyncClient,
        admin_user: User,
        admin_auth_headers: dict,
        sample_university_data: dict,
    ):
        """Test creating a university as admin."""
        response = await client.post(
            "/api/v1/universities",
            json=sample_university_data,
            headers=admin_auth_headers,
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_university_data["name"]
        assert data["code"] == sample_university_data["code"]
        assert "id" in data

    async def test_create_university_as_teacher_forbidden(
        self,
        client: AsyncClient,
        test_user: User,
        auth_headers: dict,
        sample_university_data: dict,
    ):
        """Test creating a university as teacher (should fail)."""
        response = await client.post(
            "/api/v1/universities",
            json=sample_university_data,
            headers=auth_headers,
        )

        assert response.status_code == 403

    async def test_list_universities(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test listing universities."""
        response = await client.get(
            "/api/v1/universities",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data

    async def test_get_university_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test getting non-existent university."""
        response = await client.get(
            "/api/v1/universities/00000000-0000-0000-0000-000000000000",
            headers=auth_headers,
        )

        assert response.status_code == 404


@pytest.mark.asyncio
class TestFacultyEndpoints:
    """Test suite for faculty API endpoints."""

    async def test_list_faculties(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test listing faculties."""
        response = await client.get(
            "/api/v1/faculties",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    async def test_create_faculty_requires_university(
        self,
        client: AsyncClient,
        admin_auth_headers: dict,
        sample_faculty_data: dict,
    ):
        """Test creating faculty without university fails."""
        response = await client.post(
            "/api/v1/faculties",
            json=sample_faculty_data,
            headers=admin_auth_headers,
        )

        # Should fail validation since university_id is required
        assert response.status_code == 422


@pytest.mark.asyncio
class TestCareerEndpoints:
    """Test suite for career API endpoints."""

    async def test_list_careers(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test listing careers."""
        response = await client.get(
            "/api/v1/careers",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    async def test_create_career_requires_faculty(
        self,
        client: AsyncClient,
        admin_auth_headers: dict,
        sample_career_data: dict,
    ):
        """Test creating career without faculty fails."""
        response = await client.post(
            "/api/v1/careers",
            json=sample_career_data,
            headers=admin_auth_headers,
        )

        # Should fail validation since faculty_id is required
        assert response.status_code == 422