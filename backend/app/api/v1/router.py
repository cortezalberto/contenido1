"""API V1 Router - Aggregates all endpoint routers."""

from fastapi import APIRouter

from app.api.v1 import (
    auth,
    careers,
    content,
    exercises,
    faculties,
    generation,
    generation_history,
    moodle,
    prompt_templates,
    questions,
    subjects,
    unit_profiles,
    units,
    universities,
    users,
    video_scripts,
    webhooks,
    workflows,
)

api_router = APIRouter()

# Authentication
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])

# Users
api_router.include_router(users.router, prefix="/users", tags=["Users"])

# Academic Structure
api_router.include_router(
    universities.router, prefix="/universities", tags=["Universities"]
)
api_router.include_router(faculties.router, prefix="/faculties", tags=["Faculties"])
api_router.include_router(careers.router, prefix="/careers", tags=["Careers"])

# Subjects and Units
api_router.include_router(subjects.router, prefix="/subjects", tags=["Subjects"])
api_router.include_router(units.router, prefix="/units", tags=["Units"])

# Content Generation
api_router.include_router(content.router, prefix="/content", tags=["Content"])
api_router.include_router(questions.router, prefix="/questions", tags=["Questions"])
api_router.include_router(exercises.router, prefix="/exercises", tags=["Exercises"])

# Workflows and Webhooks
api_router.include_router(workflows.router, prefix="/workflows", tags=["Workflows"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["Webhooks"])

# Moodle Integration
api_router.include_router(moodle.router, prefix="/moodle", tags=["Moodle"])

# criterios2 - Unit Profiles and Generation
api_router.include_router(
    unit_profiles.router, prefix="", tags=["Unit Profiles"]
)
api_router.include_router(
    prompt_templates.router, prefix="/prompt-templates", tags=["Prompt Templates"]
)
api_router.include_router(
    video_scripts.router, prefix="", tags=["Video Scripts"]
)
api_router.include_router(
    generation_history.router, prefix="", tags=["Generation History"]
)

# Content Generation with LLM (criterios2)
api_router.include_router(
    generation.router, prefix="", tags=["Generation"]
)