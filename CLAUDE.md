# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Aula AI** es un sistema de generacion automatizada de contenido educativo universitario. Permite crear cursos completos para Moodle mediante orquestacion de LLMs, generacion de PDFs, bancos de preguntas y recursos multimedia.

## Tech Stack

- **Backend**: FastAPI (Python 3.12+) - located in `backend/`
- **Frontend**: React 18 + TypeScript + Vite - located in `frontend/`
- **Database**: PostgreSQL 16+ | **Cache**: Redis 7+ | **Tasks**: Celery
- **External**: n8n (workflows), Google Drive (storage), Moodle WS (LMS)
- **LLM Providers**: OpenAI, Anthropic, Gemini (configurable via `DEFAULT_LLM_PROVIDER`)

## Development Commands

### Backend (run from `backend/`)

```bash
# Docker - starts api, worker, beat, postgres, redis, flower
docker compose up -d
docker compose down
docker compose logs -f api
docker compose exec api bash

# Database
docker compose exec api alembic upgrade head                              # Run migrations
docker compose exec api alembic revision --autogenerate -m "description"  # Create migration
docker compose exec api alembic downgrade -1                              # Rollback

# Tests (markers: @pytest.mark.unit, .integration, .e2e, .slow)
docker compose exec api pytest                     # All tests
docker compose exec api pytest tests/unit         # Unit only
docker compose exec api pytest -k "test_name"     # Specific test
docker compose exec api pytest --cov=app          # Coverage (80% min)

# Linting (ruff + mypy strict)
docker compose exec api ruff check .
docker compose exec api ruff format .
docker compose exec api mypy app

# Celery
docker compose exec worker celery -A app.infrastructure.celery.app inspect active
```

### Frontend (run from `frontend/`)

```bash
npm install && npm run dev    # Dev server (localhost:3000, proxies /api to :8000)
npm run build                 # Production build (tsc + vite)
npm run lint                  # ESLint
```

### Quick Start

```bash
# Terminal 1 - Backend (from backend/)
docker compose up -d && docker compose exec api alembic upgrade head

# Terminal 2 - Frontend (from frontend/)
npm install && npm run dev
```

Access: Frontend http://localhost:3000 | API Docs http://localhost:8000/docs | Flower http://localhost:5555

## Architecture

### Backend - Hexagonal Architecture (Ports & Adapters)

```
backend/app/
├── api/                    # Presentation Layer (FastAPI routes)
│   └── v1/                 # API version 1 endpoints
├── domain/                 # Business Logic Layer
│   ├── entities/           # Domain models
│   ├── services/           # Business logic services
│   └── interfaces/         # Ports (abstract interfaces)
├── infrastructure/         # Adapters Layer
│   ├── database/           # SQLAlchemy models & repositories
│   ├── cache/              # Redis implementation
│   ├── external/           # External API clients (n8n, Drive, Moodle, LLMs)
│   └── celery/             # Async task definitions
└── schemas/                # Pydantic request/response schemas
```

### Frontend Structure

```
frontend/src/
├── components/
│   ├── auth/       # LoginForm, RegisterForm, ProtectedRoute
│   ├── layout/     # Header, Sidebar, MainLayout
│   └── ui/         # Button, Card, Input, Badge, Skeleton (reusable)
├── pages/
│   ├── academic/   # University/Faculty/Career management, AcademicBrowserPage
│   ├── subjects/   # Subject CRUD and detail pages
│   └── generator/  # ContentGeneratorPage - cascading selects for content generation
├── services/       # API clients (authService, subjectService, contentService)
├── stores/         # Zustand stores (authStore with localStorage persistence)
├── hooks/          # React Query hooks (useSubjects, useContent, useAcademic)
├── lib/            # Utilities (query-client, error-handler)
└── types/          # TypeScript interfaces
```

### Frontend Patterns

- **Data Fetching**: React Query (@tanstack/react-query) with centralized query keys in `lib/query-client.ts`
- **State Management**: Zustand with localStorage persistence for auth
- **Forms**: React Hook Form + Zod validation
- **Styling**: Tailwind CSS with custom primary color palette
- **Error Handling**: Centralized error handler in `lib/error-handler.ts`, individual hooks handle toast notifications
- **API Client**: Axios with interceptors for JWT refresh and request queuing

### Key Frontend Hooks

**Subjects** (`hooks/useSubjects.ts`):
- `useSubjects(params?)` - Paginated list with `enabled: params !== undefined` guard
- `useSubject`, `useCreateSubject`, `useUpdateSubject`, `useDeleteSubject` - CRUD with cache invalidation

**Academic Hierarchy** (`hooks/useAcademic.ts`):
- `useUniversities`, `useFaculties(universityId)`, `useCareers(universityId, facultyId)` - Cascading data
- `useAcademicHierarchy`, `useAcademicCascade` - Combined queries for dropdowns

**Content & Workflows** (`hooks/useContent.ts`):
- `useGenerateContent`, `useGenerateQuestions`, `useGenerateAllContent` - Trigger n8n workflows
- `useWorkflows`, `useWorkflowStatus` - Monitor async operations

**Content Generation (criterios2)** (`hooks/useGenerator.ts`):
- `useGenerateTheory`, `useGenerateExercises`, `useGenerateMCQ`, `useGenerateVideoScript` - Direct LLM generation
- `useUnitArtifacts` - Get all generated artifacts for a unit
- `useUnitProfile`, `useUpsertUnitProfile` - Unit pedagogical configuration
- `useGenerationHistory`, `useMarkAsOfficial` - Version history management

**Utilities**:
- `usePagination` - URL-synced pagination state

### Key Backend Flows

1. **Content Generation (n8n)**: API → Celery Task → n8n Webhook → LLM → Drive Upload → Callback
2. **Question Generation (n8n)**: API → Celery Task → n8n Webhook → LLM → GIFT Export → Drive
3. **Moodle Course Build**: API → Celery Task → n8n Webhook → Moodle WS → Course Created
4. **Direct LLM Generation (criterios2)**: API → LLM Client → File Storage → Generation History

### Database Entities

- `users` - Authentication and roles (admin, engineer, teacher)
- `universities` → `faculties` → `careers` → `subjects` - Academic hierarchy
- `subjects` → `units` - Course structure
- `contents` - Generated theory content per unit
- `question_banks` - Generated questions per unit (JSONB)
- `resources` - Multimedia links (videos, infographics, presentations)
- `workflows` - n8n workflow execution tracking

**Criterios2 entities** (direct LLM generation):
- `unit_profiles` - Pedagogical configuration per unit (depth, style, exercise count, etc.)
- `prompt_templates` - Reusable prompts scoped to subject/career/global
- `video_scripts` - Generated video scripts with duration/tone/focus
- `generation_history` - Version history of all artifacts (theory, exercises, mcq, video_script)

**Full database documentation**: See `DATABASE.md` for complete table schemas, relationships, and field descriptions.

### Redis Usage

- DB 0: User sessions, JWT blacklist, refresh tokens
- DB 1: Application cache (subjects, units, statuses)
- DB 2: Celery broker and results

### External Clients (`infrastructure/external/`)

- **LLM** (`llm/`): Factory pattern for OpenAI/Anthropic/Gemini, selected via `DEFAULT_LLM_PROVIDER`
- **n8n** (`n8n_client.py`): Webhook triggers for workflows, HMAC signature verification
- **Google Drive** (`google_drive_client.py`): File upload/download, folder management
- **Moodle** (`moodle_client.py`): Course creation, section management, quiz import
- **File Storage** (`file_storage.py`): Local disk storage for generated content

### Centralized Utilities

**Celery Utils** (`infrastructure/celery/utils/`):
- `session.py`: `get_task_session()`, `run_async()`, `update_workflow_status()` - centralized task utilities
- `secure_http.py`: `post_to_n8n()`, `sanitize_error_message()` - secure HTTP utilities for tasks

**Email Templates** (`infrastructure/email/templates.py`):
- `render_verification_email()`, `render_password_reset_email()`, `render_workflow_notification_email()`, `render_role_change_email()`
- All templates use shared `BASE_STYLES` and `FOOTER_TEXT` constants

**Domain Constants** (`domain/constants.py`):
- `STATUS_COLORS`, `WORKFLOW_STATUS_LABELS`, `SUBJECT_STATUS_LABELS`, `UNIT_STATUS_LABELS`
- Helper functions: `get_status_color()`, `get_workflow_status_label()`, etc.

**Authorization Service** (`domain/services/authorization_service.py`):
- Centralized access control logic for subjects, units, and generation permissions
- Methods: `check_subject_access()`, `check_subject_modify_access()`, `check_unit_access()`, `check_generation_access()`

### LLM Client Architecture

The LLM factory (`llm/factory.py`) creates clients based on provider:
```python
from app.infrastructure.external.llm.factory import get_llm_client

# Get client with user-provided API key (overrides server config)
client = get_llm_client(provider="gemini", api_key="user_api_key")

# Get client using server-configured API key
client = get_llm_client(provider="anthropic")
```

**Default Models** (configurable in .env):
- OpenAI: `gpt-4o` (via `OPENAI_MODEL`)
- Anthropic: `claude-sonnet-4-20250514` (via `ANTHROPIC_MODEL`)
- Gemini: `gemini-2.0-flash` (via `GEMINI_MODEL`)

**GeminiClient Features** (`llm/gemini_client.py`):
- Uses `asyncio.to_thread()` to avoid blocking the event loop (Google's SDK is synchronous)
- Exponential backoff retry for rate limits (3 retries: 1s → 2s → 4s)
- Robust JSON extraction with 4 fallback strategies for parsing LLM responses
- Handles specific Google API exceptions (ResourceExhausted, PermissionDenied, etc.)

### File Storage Structure

Generated content is saved to `backend/storage/` (configurable via `FILE_STORAGE_PATH`):
```
storage/
└── {university}/
    └── {faculty}/
        └── {career}/
            └── {subject}/
                └── unit_{number}/
                    ├── theory/          # v1_20251201_123456.json
                    ├── exercises/       # v1_20251201_123456.json
                    ├── mcq/             # v1_20251201_123456.json (includes GIFT format)
                    └── video_scripts/   # v1_20251201_123456.md
```

### Celery Tasks

Tasks defined in `infrastructure/celery/tasks/` with these patterns:
- Rate limits: content (10/m), questions (20/m)
- Task time limit: 10 minutes (hard), 9 minutes (soft)
- Retry: max 3 retries with 1 minute delay
- Scheduled tasks: token cleanup (hourly), stale workflow check (every 5 min)

## Code Conventions

### API Endpoints

- REST naming: plural nouns, nested resources
- Pagination: `?page=1&size=20`
- Filters as query params: `?status=draft&university_id=uuid`
- Response format: `{ items: [], total: int, page: int, pages: int }`

### Backend Services

- Services are in `domain/services/`
- Depend only on interfaces (ports), not implementations
- Use dependency injection via FastAPI's `Depends()`

### Centralized Dependencies (`api/deps.py`)

All repository dependencies are centralized in `app/api/deps.py`:
```python
from app.api.deps import (
    get_university_repository,
    get_faculty_repository,
    get_career_repository,
    get_subject_repository,
    get_unit_repository,
    # ... etc
)

# In endpoint
async def list_subjects(
    repo: Annotated[SubjectRepository, Depends(get_subject_repository)],
):
```

Do NOT define repository dependencies locally in endpoint files - always import from `deps.py`.

### Frontend Components

- Use React Query hooks for all data fetching (never useEffect + fetch)
- Handle errors in individual hooks with `handleMutationError` from `lib/error-handler.ts`
- Use `memo()` for list item components to prevent unnecessary re-renders
- Use `useCallback` for functions passed as dependencies to useEffect

### Async Operations

- Long operations (>2s) go to Celery tasks
- n8n callbacks via webhooks at `/api/v1/webhooks/n8n/*`
- Real-time updates via WebSocket for workflow progress

### Error Handling

- Backend: HTTPException for API errors, custom domain exceptions in `domain/exceptions.py`
- Frontend: Centralized `extractErrorMessage()` handles Axios errors, validation errors, and status codes
- Celery tasks use `bind=True, max_retries=3`

## Environment Variables

Key variables (see `.env.example` for full list):
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `JWT_SECRET_KEY` - For token signing
- `N8N_WEBHOOK_BASE_URL` - n8n webhook endpoint
- `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` - LLM providers
- `DEFAULT_LLM_PROVIDER` - Active provider: `openai`, `anthropic`, or `gemini`
- `GOOGLE_SERVICE_ACCOUNT_FILE` - Drive API credentials
- `MOODLE_BASE_URL` + `MOODLE_WS_TOKEN` - Moodle integration

## Testing

### Test Commands
```bash
docker compose exec api pytest                           # All tests
docker compose exec api pytest tests/unit               # Unit tests only
docker compose exec api pytest tests/integration        # Integration tests only
docker compose exec api pytest -k "test_login"          # Run specific test by name
docker compose exec api pytest -v --tb=short            # Verbose with short traceback
```

### Test Database Setup
Integration tests use PostgreSQL (not SQLite) due to JSONB columns:
- Test database: `aula_test_db` (created automatically or via `CREATE DATABASE aula_test_db;`)
- Config in `tests/conftest.py` uses `POSTGRES_HOST` from environment

### Test Fixtures
- `test_user` - TEACHER role, email: `test@example.com`, password: `TestPass123!`
- `admin_user` - ADMIN role, email: `admin@example.com`, password: `AdminPass123!`
- `auth_headers` / `admin_auth_headers` - JWT Authorization headers
- `MockRedisCache` - Disables rate limiting in tests

### User Model Fields
The User model uses these field names (not aliases):
```python
User(
    email="test@example.com",
    password_hash="...",        # NOT hashed_password
    first_name="Test",          # NOT full_name
    last_name="User",
    role=UserRole.TEACHER,
    is_active=True,             # NOT status
    is_verified=True,           # NOT email_verified
)
```

## SQLAlchemy Async Patterns

**Important**: This project uses SQLAlchemy async with `asyncpg`. Lazy loading causes `MissingGreenlet` errors.

- Always use `selectinload()` for relationships accessed in API responses
- Chain loads for nested relationships: `selectinload(Subject.units).selectinload(Unit.question_bank)`
- Repository methods in `infrastructure/repositories/` must eagerly load all relationships used by endpoints

### Repository Base Classes (`infrastructure/repositories/base.py`)

**BaseRepository[ModelType]**: Generic CRUD operations for all models
- `get_by_id()`, `get_all()`, `count()`, `create()`, `update()`, `delete()`, `exists()`

**UnitChildRepository[ModelType]**: For models with 1:1 relationship to Unit (unit_id FK)
- Inherits from BaseRepository
- Adds: `get_by_unit()`, `create_or_update()`, `delete_by_unit()`
- Used by: `ContentRepository`, `QuestionBankRepository`, `ExerciseBankRepository`, `VideoScriptRepository`, `UnitProfileRepository`

```python
# Example: Creating a new unit-child repository
class MyArtifactRepository(UnitChildRepository[MyArtifact]):
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(db, MyArtifact)

    # Override get_by_unit() if you need eager loading
    async def get_by_unit(self, unit_id: str) -> MyArtifact | None:
        result = await self.db.execute(
            select(MyArtifact)
            .options(selectinload(MyArtifact.some_relation))
            .where(MyArtifact.unit_id == unit_id)
        )
        return result.scalar_one_or_none()
```

### Server Defaults in Models

When using PostgreSQL functions as defaults, wrap them with `text()`:
```python
from sqlalchemy import text

# Correct
id: Mapped[str] = mapped_column(
    UUID(as_uuid=False),
    primary_key=True,
    server_default=text("gen_random_uuid()"),  # Use text()
)

# Wrong - will fail with "invalid input syntax for type uuid"
server_default="gen_random_uuid()"  # String literal, not SQL function
```

## Nested Routes Pattern

Academic hierarchy uses fully nested REST routes in `api/v1/universities.py`:

```
/universities
/universities/{university_id}
/universities/{university_id}/faculties
/universities/{university_id}/faculties/{faculty_id}
/universities/{university_id}/faculties/{faculty_id}/careers
/universities/{university_id}/faculties/{faculty_id}/careers/{career_id}
```

For nested create/update, use `*Nested` schemas (e.g., `FacultyCreateNested`, `CareerCreateNested`) that omit parent ID from body since it comes from URL path.

Frontend hooks mirror this structure with parent ID dependencies:
- `useFaculties(universityId)` - Faculties for a university
- `useCareers(universityId, facultyId)` - Careers for a faculty
- `useCareer(universityId, facultyId, careerId)` - Single career

## Direct LLM Generation Endpoints (criterios2)

Content generation endpoints in `api/v1/generation.py`:

```
POST /units/{unit_id}/generate/theory      # Generate educational theory/textbook
POST /units/{unit_id}/generate/exercises   # Generate programming exercises
POST /units/{unit_id}/generate/mcq         # Generate multiple choice questions (GIFT format)
POST /units/{unit_id}/generate/video-script # Generate video narration script
GET  /units/{unit_id}/artifacts            # Get all generated artifacts for unit
```

Each endpoint:
1. Gets unit context (subject, master_prompt)
2. Builds artifact-specific prompt with pedagogical parameters
3. Calls LLM via factory (`get_llm_client()`)
4. Saves to `FileStorageService` hierarchy
5. Records version in `generation_history`

Frontend service: `contentGenerationService` in `services/generatorService.ts`

## Generation Response Types

The project has two distinct generation flows with different response types:

**1. n8n Workflow Generation** (`contentService.ts`):
```typescript
// For async workflow-based generation (long-running tasks)
WorkflowGenerationResponse {
  workflow_id: string
  message: string
  estimated_time_minutes?: number
}

// For bulk operations across all units
BulkWorkflowGenerationResponse {
  subject_id: string
  workflows: Array<{ unit_id, unit_number, workflow_id }>
  total_units: number
  message: string
}
```

**2. Direct LLM Generation (criterios2)** (`generatorService.ts`):
```typescript
// Synchronous LLM generation with immediate response
LLMGenerationResponse {
  status: string
  artifact_type: ArtifactType  // 'theory' | 'exercises' | 'mcq' | 'video_script'
  content: Record<string, unknown> | string | null
  file_path: string | null
  provider: string
  model: string
  tokens_used: number
  generated_at: string
  version: number
}
```

All generation response types are centralized in `types/index.ts`. Do NOT define response types locally in service files.

## Frontend Routing

Routes defined in `App.tsx`:
- `/academic` - Unified academic browser (4-column cascading: Universidad → Facultad → Carrera → Materia)
- `/universities` - Master-detail CRUD pages for academic hierarchy
- `/subjects` - Subject management with unit editing
- `/generator` - Content generator with cascading selects (Universidad → Facultad → Carrera → Materia)
- `/generator/wizard` - 6-step wizard for content generation with pedagogical configuration

## Generator Wizard (`GeneratorWizardPage.tsx`)

Multi-step wizard for configuring and generating educational content:

1. **Step 1 - Select Unit**: Cascading selection (universidad → facultad → carrera → materia → unidad)
2. **Step 2 - Perfil Pedagógico**: Configure teaching style, depth, approach
3. **Step 3 - Products**: Select what to generate (Theory mandatory, others optional)
4. **Step 4 - Fine-tune**: Per-artifact configuration (exercise count, MCQ destination, video duration)
5. **Step 5 - Preview**: Review configuration, enter LLM credentials (provider + API key required)
6. **Step 6 - Results**: Download and export generated content

Key patterns:
- Uses `WizardData` type from `types/index.ts` to track all wizard state
- Theory/Tutorial is mandatory - other products depend on it (`canProceed` validation)
- Units must have `learning_context` set (non-RED status) to proceed past Step 1
- LLM credentials (provider + api_key) are passed to each generation API call
- Sequential generation to avoid overwhelming LLM providers

## Unit Revision Tracking

Units have revision tracking for content versioning:
- `revision: string` - Format "REV.X" (e.g., "REV.0", "REV.1")
- `revision_date: string` - ISO timestamp of last revision change
- Revision auto-increments when `learning_context` is modified via `UnitRepository.increment_revision()`

## Unit Status Colors (3-color system)

Units display with color-coded status in the UI:
- **RED**: No `learning_context` - cannot proceed to generation
- **YELLOW**: Has `learning_context` but no generated content yet
- **GREEN**: Has generated content (theory, exercises, etc.)

## User Roles

- `admin` - Full system access, manages academic hierarchy
- `engineer` - Creates subjects, triggers content generation
- `teacher` - Views assigned subjects, reviews content

## Default Test User

After migrations, default admin: `admin@aula.com` (password set via seed script or manual reset)

## Important Implementation Details

### Backend: SQLAlchemy Async Delete

In SQLAlchemy async, `session.delete()` is synchronous - do NOT use `await`:
```python
# Correct
self.db.delete(db_obj)
await self.db.commit()

# Wrong - will cause issues
await self.db.delete(db_obj)  # delete() is not a coroutine
```

### Backend: HTTP Status Codes

Always use `status` constants from FastAPI instead of magic numbers:
```python
from fastapi import status

raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
# Not: raise HTTPException(status_code=404, detail="Not found")
```

### Backend: Datetime Usage

Use timezone-aware datetime (Python 3.12+ deprecates utcnow):
```python
from datetime import datetime, timezone

# Correct
datetime.now(timezone.utc)

# Deprecated
datetime.utcnow()
```

### Frontend: Error Checking in React Query

Use helper functions from `lib/error-handler.ts` for consistent error checking:
```typescript
import { isNotFoundError, isAuthError } from '@/lib/error-handler'

// In useQuery retry callback
retry: (failureCount, error) => {
  if (isNotFoundError(error)) return false  // Don't retry 404s
  if (isAuthError(error)) return false      // Don't retry auth errors
  return failureCount < 2
}
```

### Frontend: Hook Exports

All hooks must be exported from `hooks/index.ts` for barrel imports:
```typescript
// Good
import { useSubjects, useCreateSubject } from '@/hooks'

// Avoid
import { useSubjects } from '@/hooks/useSubjects'
```

### Frontend: Type Centralization

All TypeScript interfaces and types must be defined in `types/index.ts`. Do NOT define types locally in service files:
```typescript
// Good - import from centralized types
import type { LLMGenerationResponse, ArtifactInfo } from '@/types'

// Bad - duplicate type definitions in service files
interface GenerationResponse { ... }  // Don't do this
```

### Frontend: JWT Refresh Token

The token refresh logic is centralized in `services/api.ts`:
- `refreshAccessToken()` - Raw axios call to avoid interceptor loops
- Used by both API interceptors and `authService.refreshTokenRaw()`
- Refresh token stored in httpOnly cookie (backend-managed)

### Auth API Contract

Login returns access_token in body, refresh_token in httpOnly cookie:
```python
# POST /api/v1/auth/login
# Request: {"email": "...", "password": "..."}
# Response body: {"access_token": "...", "token_type": "bearer", "expires_in": 1800}
# Response cookie: refresh_token (httpOnly, path=/api/v1/auth)

# POST /api/v1/auth/refresh
# Request: cookie with refresh_token (automatic)
# Response body: {"access_token": "...", ...}
# Response cookie: new refresh_token

# POST /api/v1/auth/logout
# Does not require authentication - just clears cookies
# Always returns 200 with {"message": "Logged out successfully"}
```

### Frontend: LLM Credentials in Generation Requests

When generating content, LLM credentials are passed in the request body (not headers):
```typescript
// In generatorService.ts
export interface TheoryGenerationRequest {
  depth?: 'basic' | 'intermediate' | 'advanced'
  // ... other fields
  provider?: string   // 'openai' | 'anthropic' | 'gemini'
  api_key?: string    // User's API key for the selected provider
}
```

The wizard collects these in Step 5 and passes them to each generation mutation.

### Backend: Pessimistic Locking for Concurrent Updates

When updating entities that might have concurrent access (like triggering content generation), use pessimistic locking:
```python
# In repository - acquire row lock
async def get_for_update(self, id: str) -> Model | None:
    result = await self.db.execute(
        select(Model).with_for_update().where(Model.id == id)
    )
    return result.scalar_one_or_none()

# In endpoint - check and update atomically
locked_entity = await repo.get_for_update(entity_id)
if locked_entity.status == Status.PROCESSING:
    raise HTTPException(status_code=409, detail="Already processing")
await repo.update_status(locked_entity, Status.PROCESSING)
```

### Backend: Path Sanitization for File Storage

When building file paths from user-provided data, always sanitize to prevent path traversal:
```python
def sanitize_path_component(value: str) -> str:
    """Sanitize a string for use in file paths."""
    if not value:
        return "unknown"
    sanitized = value.replace("..", "").replace("/", "_").replace("\\", "_")
    sanitized = "".join(c for c in sanitized if c.isalnum() or c in " _-")
    return sanitized.strip() or "unknown"
```

### Pagination Utility

Use the centralized pagination helper in `app/lib/pagination.py`:
```python
from app.lib import calculate_skip

skip = calculate_skip(page=2, size=20)  # Returns 20
```

### Generator Wizard Components

The wizard steps are modular components in `pages/generator/components/`:
- `Step1UnitSelection.tsx` - Cascading selection
- `Step2ProfileConfig.tsx` - Pedagogical profile
- `Step3ProductSelection.tsx` - Product cards
- `Step4FinetuneConfig.tsx` - Detailed config
- `Step5Preview.tsx` - Preview and LLM credentials
- `Step6Results.tsx` - Results and downloads

State is managed via `useWizardState` hook in `pages/generator/hooks/`.
