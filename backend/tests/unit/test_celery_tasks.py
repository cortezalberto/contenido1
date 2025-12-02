"""Unit tests for Celery tasks."""

from unittest.mock import MagicMock, patch

import pytest

from app.infrastructure.celery.tasks.question_tasks import convert_questions_to_gift


class TestConvertQuestionsToGift:
    """Test suite for GIFT format conversion."""

    def test_convert_multiple_choice_question(self):
        """Test converting multiple choice question to GIFT."""
        questions = [
            {
                "stem": "What is 2+2?",
                "options": ["3", "4", "5", "6"],
                "correct_option": 1,  # Index of correct option
                "difficulty": "basic",
                "topic": "Math",
            }
        ]

        gift = convert_questions_to_gift(questions)

        assert "// Pregunta 1 - basic - Math" in gift
        assert "::P01_BAS::" in gift
        assert "=4" in gift  # Correct answer
        assert "~3" in gift  # Wrong answer
        assert "~5" in gift
        assert "~6" in gift

    def test_convert_question_with_feedback(self):
        """Test converting question with feedback."""
        questions = [
            {
                "stem": "Is Python interpreted?",
                "options": ["Yes", "No"],
                "correct_option": 0,
                "difficulty": "intermediate",
                "topic": "Programming",
                "feedback_correct": "Correct! Python is interpreted.",
                "feedback_incorrect": "Incorrect. Python is an interpreted language.",
            }
        ]

        gift = convert_questions_to_gift(questions)

        assert "// Pregunta 1 - intermediate - Programming" in gift
        assert "=Yes#Correct! Python is interpreted." in gift
        assert "~No#Incorrect. Python is an interpreted language." in gift

    def test_convert_multiple_questions(self):
        """Test converting multiple questions."""
        questions = [
            {
                "stem": "Q1",
                "options": ["A", "B"],
                "correct_option": 0,
                "difficulty": "basic",
                "topic": "General",
            },
            {
                "stem": "Q2",
                "options": ["X", "Y"],
                "correct_option": 1,
                "difficulty": "advanced",
                "topic": "Science",
            },
        ]

        gift = convert_questions_to_gift(questions)

        assert "// Pregunta 1 - basic - General" in gift
        assert "// Pregunta 2 - advanced - Science" in gift
        assert "::P01_BAS::" in gift
        assert "::P02_ADV::" in gift

    def test_escape_special_chars_in_stem(self):
        """Test that special characters are escaped in question stem."""
        questions = [
            {
                "stem": "What is this: {test}?",
                "options": ["A", "B"],
                "correct_option": 0,
                "difficulty": "intermediate",
                "topic": "General",
            }
        ]

        gift = convert_questions_to_gift(questions)

        assert "\\:" in gift  # Colon should be escaped
        assert "\\{" in gift  # Opening brace should be escaped
        assert "\\}" in gift  # Closing brace should be escaped

    def test_escape_special_chars_in_options(self):
        """Test that special characters are escaped in options."""
        questions = [
            {
                "stem": "Test",
                "options": ["Option: A", "Option: B"],
                "correct_option": 0,
                "difficulty": "intermediate",
                "topic": "General",
            }
        ]

        gift = convert_questions_to_gift(questions)

        assert "Option\\: A" in gift
        assert "Option\\: B" in gift

    def test_empty_questions_list(self):
        """Test converting empty questions list."""
        gift = convert_questions_to_gift([])

        assert gift == ""

    def test_default_values(self):
        """Test that default values are used when fields are missing."""
        questions = [
            {
                "stem": "Default test",
                "options": ["A"],
                "correct_option": 0,
            }
        ]

        gift = convert_questions_to_gift(questions)

        # Default difficulty is intermediate, topic is General
        assert "// Pregunta 1 - intermediate - General" in gift
        assert "::P01_INT::" in gift


class TestContentTasks:
    """Test suite for content generation tasks."""

    def test_generate_content_task_returns_not_implemented(self):
        """Test that content generation returns not_implemented status."""
        from app.infrastructure.celery.tasks.content_tasks import generate_content_task

        result = generate_content_task(
            subject_id="test-subject-id",
            workflow_id="test-workflow-id",
        )

        # Task returns not_implemented as n8n integration is disabled
        assert result["status"] == "not_implemented"


class TestEmailTasks:
    """Test suite for email tasks."""

    def test_send_email_skips_without_smtp(self):
        """Test that email sending skips when SMTP is not configured."""
        with patch("app.infrastructure.celery.tasks.email_tasks.settings") as mock_settings:
            mock_settings.smtp_host = None

            from app.infrastructure.celery.tasks.email_tasks import send_email_task

            result = send_email_task(
                to_email="test@example.com",
                subject="Test",
                body_html="<p>Test</p>",
            )

            assert result["status"] == "skipped"
            assert "SMTP not configured" in result["reason"]

    def test_cleanup_expired_tokens_returns_completed(self):
        """Test cleanup_expired_tokens task completion."""
        from app.infrastructure.celery.tasks.email_tasks import cleanup_expired_tokens

        result = cleanup_expired_tokens()

        assert result["status"] == "completed"
        assert "deleted_verification_tokens" in result
        assert "deleted_refresh_tokens" in result
