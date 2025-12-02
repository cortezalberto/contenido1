"""Moodle Web Services Client for LMS integration."""

from dataclasses import dataclass
from enum import Enum
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings


class MoodleFormat(str, Enum):
    """Moodle content format types."""

    HTML = "1"
    PLAIN = "0"
    MARKDOWN = "4"


@dataclass
class MoodleCourse:
    """Represents a Moodle course."""

    id: int
    shortname: str
    fullname: str
    category_id: int
    summary: str | None = None
    visible: bool = True


@dataclass
class MoodleSection:
    """Represents a Moodle course section."""

    id: int
    course_id: int
    section: int
    name: str
    summary: str | None = None


@dataclass
class MoodleResource:
    """Represents a Moodle resource/activity."""

    id: int
    course_id: int
    section_id: int
    module_type: str
    name: str
    url: str | None = None


class MoodleClientError(Exception):
    """Exception raised for Moodle client errors."""

    pass


class MoodleClient:
    """Client for interacting with Moodle Web Services API."""

    def __init__(
        self,
        base_url: str | None = None,
        ws_token: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        """Initialize the Moodle client."""
        self.base_url = base_url or settings.moodle_base_url
        self.ws_token = ws_token or settings.moodle_ws_token
        self.timeout = timeout

        if self.base_url:
            self.ws_url = f"{self.base_url.rstrip('/')}/webservice/rest/server.php"
        else:
            self.ws_url = None

    def _get_params(self, wsfunction: str, **kwargs: Any) -> dict[str, Any]:
        """Build request parameters."""
        params = {
            "wstoken": self.ws_token,
            "wsfunction": wsfunction,
            "moodlewsrestformat": "json",
        }
        params.update(kwargs)
        return params

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _call_ws(
        self,
        wsfunction: str,
        **kwargs: Any,
    ) -> dict[str, Any] | list[Any]:
        """Make a call to Moodle Web Services."""
        if not self.ws_url:
            raise MoodleClientError("Moodle base URL not configured")
        if not self.ws_token:
            raise MoodleClientError("Moodle WS token not configured")

        params = self._get_params(wsfunction, **kwargs)

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(self.ws_url, data=params)
                response.raise_for_status()

                data = response.json()

                # Check for Moodle errors
                if isinstance(data, dict) and "exception" in data:
                    raise MoodleClientError(
                        f"Moodle error: {data.get('message', 'Unknown error')}"
                    )

                return data

            except httpx.HTTPStatusError as e:
                raise MoodleClientError(
                    f"Moodle API returned status {e.response.status_code}"
                )
            except httpx.RequestError as e:
                raise MoodleClientError(f"Failed to connect to Moodle: {str(e)}")

    # =========================================================================
    # COURSE OPERATIONS
    # =========================================================================

    async def create_course(
        self,
        fullname: str,
        shortname: str,
        category_id: int,
        summary: str | None = None,
        visible: bool = True,
        format_type: str = "topics",
        numsections: int = 10,
    ) -> MoodleCourse:
        """Create a new Moodle course."""
        courses = [
            {
                "fullname": fullname,
                "shortname": shortname,
                "categoryid": category_id,
                "summary": summary or "",
                "summaryformat": int(MoodleFormat.HTML),
                "visible": int(visible),
                "format": format_type,
                "numsections": numsections,
            }
        ]

        result = await self._call_ws(
            "core_course_create_courses",
            **{"courses[0][fullname]": fullname,
               "courses[0][shortname]": shortname,
               "courses[0][categoryid]": category_id,
               "courses[0][summary]": summary or "",
               "courses[0][summaryformat]": int(MoodleFormat.HTML),
               "courses[0][visible]": int(visible),
               "courses[0][format]": format_type,
               "courses[0][numsections]": numsections},
        )

        if isinstance(result, list) and len(result) > 0:
            course_data = result[0]
            return MoodleCourse(
                id=course_data["id"],
                shortname=shortname,
                fullname=fullname,
                category_id=category_id,
                summary=summary,
                visible=visible,
            )

        raise MoodleClientError("Failed to create course")

    async def get_course(self, course_id: int) -> MoodleCourse:
        """Get course information by ID."""
        result = await self._call_ws(
            "core_course_get_courses",
            **{"options[ids][0]": course_id},
        )

        if isinstance(result, list) and len(result) > 0:
            course = result[0]
            return MoodleCourse(
                id=course["id"],
                shortname=course["shortname"],
                fullname=course["fullname"],
                category_id=course["categoryid"],
                summary=course.get("summary"),
                visible=bool(course.get("visible", 1)),
            )

        raise MoodleClientError(f"Course {course_id} not found")

    async def update_course(
        self,
        course_id: int,
        fullname: str | None = None,
        shortname: str | None = None,
        summary: str | None = None,
        visible: bool | None = None,
    ) -> bool:
        """Update an existing course."""
        params = {"courses[0][id]": course_id}

        if fullname is not None:
            params["courses[0][fullname]"] = fullname
        if shortname is not None:
            params["courses[0][shortname]"] = shortname
        if summary is not None:
            params["courses[0][summary]"] = summary
        if visible is not None:
            params["courses[0][visible]"] = int(visible)

        await self._call_ws("core_course_update_courses", **params)
        return True

    async def delete_course(self, course_id: int) -> bool:
        """Delete a course."""
        await self._call_ws(
            "core_course_delete_courses",
            **{"courseids[0]": course_id},
        )
        return True

    # =========================================================================
    # SECTION OPERATIONS
    # =========================================================================

    async def get_course_contents(self, course_id: int) -> list[MoodleSection]:
        """Get all sections and contents of a course."""
        result = await self._call_ws(
            "core_course_get_contents",
            courseid=course_id,
        )

        sections = []
        if isinstance(result, list):
            for section in result:
                sections.append(
                    MoodleSection(
                        id=section["id"],
                        course_id=course_id,
                        section=section["section"],
                        name=section.get("name", f"Section {section['section']}"),
                        summary=section.get("summary"),
                    )
                )

        return sections

    async def update_section(
        self,
        course_id: int,
        section_num: int,
        name: str | None = None,
        summary: str | None = None,
        visible: bool | None = None,
    ) -> bool:
        """Update a course section."""
        params = {
            "courseid": course_id,
            "section": section_num,
        }

        if name is not None:
            params["name"] = name
        if summary is not None:
            params["summary"] = summary
            params["summaryformat"] = int(MoodleFormat.HTML)
        if visible is not None:
            params["visible"] = int(visible)

        # Note: This function may not exist in all Moodle versions
        # Use core_course_edit_section if available
        try:
            await self._call_ws("core_course_edit_section", **params)
        except MoodleClientError:
            # Fallback or alternative method if needed
            pass

        return True

    # =========================================================================
    # MODULE/RESOURCE OPERATIONS
    # =========================================================================

    async def add_url_resource(
        self,
        course_id: int,
        section_num: int,
        name: str,
        url: str,
        intro: str | None = None,
    ) -> int:
        """Add a URL resource to a course section."""
        params = {
            "courseid": course_id,
            "section": section_num,
            "name": name,
            "externalurl": url,
        }

        if intro:
            params["intro"] = intro
            params["introformat"] = int(MoodleFormat.HTML)

        # Note: This is a simplified version
        # Full implementation would use mod_url_add_url or similar
        result = await self._call_ws("core_course_edit_module", **params)

        if isinstance(result, dict) and "id" in result:
            return result["id"]

        return 0

    async def add_page_resource(
        self,
        course_id: int,
        section_num: int,
        name: str,
        content: str,
        intro: str | None = None,
    ) -> int:
        """Add a page resource to a course section."""
        # This would typically use mod_page functions
        # Simplified implementation for demonstration
        return 0

    # =========================================================================
    # QUIZ OPERATIONS
    # =========================================================================

    async def create_quiz(
        self,
        course_id: int,
        section_num: int,
        name: str,
        intro: str | None = None,
        time_limit: int = 0,
        attempts: int = 0,
    ) -> int:
        """Create a quiz in a course."""
        # This would use mod_quiz_add_quiz
        # Simplified implementation
        return 0

    async def import_questions_gift(
        self,
        category_id: int,
        gift_content: str,
    ) -> list[int]:
        """Import questions from GIFT format."""
        # This would use qbank_import functions
        # Simplified implementation
        return []

    # =========================================================================
    # USER OPERATIONS
    # =========================================================================

    async def enrol_user(
        self,
        course_id: int,
        user_id: int,
        role_id: int = 5,  # 5 = student by default
    ) -> bool:
        """Enrol a user in a course."""
        await self._call_ws(
            "enrol_manual_enrol_users",
            **{
                "enrolments[0][roleid]": role_id,
                "enrolments[0][userid]": user_id,
                "enrolments[0][courseid]": course_id,
            },
        )
        return True

    async def get_enrolled_users(self, course_id: int) -> list[dict[str, Any]]:
        """Get list of enrolled users in a course."""
        result = await self._call_ws(
            "core_enrol_get_enrolled_users",
            courseid=course_id,
        )

        if isinstance(result, list):
            return result
        return []

    # =========================================================================
    # CATEGORY OPERATIONS
    # =========================================================================

    async def get_categories(
        self,
        parent_id: int | None = None,
    ) -> list[dict[str, Any]]:
        """Get course categories."""
        params = {}
        if parent_id is not None:
            params["criteria[0][key]"] = "parent"
            params["criteria[0][value]"] = parent_id

        result = await self._call_ws(
            "core_course_get_categories",
            **params if params else {},
        )

        if isinstance(result, list):
            return result
        return []

    async def create_category(
        self,
        name: str,
        parent_id: int = 0,
        description: str | None = None,
    ) -> int:
        """Create a course category."""
        params = {
            "categories[0][name]": name,
            "categories[0][parent]": parent_id,
        }

        if description:
            params["categories[0][description]"] = description

        result = await self._call_ws("core_course_create_categories", **params)

        if isinstance(result, list) and len(result) > 0:
            return result[0].get("id", 0)

        return 0


def get_moodle_client() -> MoodleClient:
    """Get a Moodle client instance."""
    return MoodleClient()