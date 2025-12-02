# DATABASE.md

Documentacion completa del esquema de base de datos para **Aula AI**.

**Base de datos**: PostgreSQL 16+
**ORM**: SQLAlchemy 2.x (async con asyncpg)

---

## Tabla de Contenidos

1. [Convenciones Generales](#convenciones-generales)
2. [Autenticacion y Usuarios](#autenticacion-y-usuarios)
3. [Estructura Academica](#estructura-academica)
4. [Materias y Unidades](#materias-y-unidades)
5. [Contenido Generado](#contenido-generado)
6. [Configuracion de Generacion (criterios2)](#configuracion-de-generacion-criterios2)
7. [Workflows](#workflows)
8. [Enumeraciones](#enumeraciones)
9. [Diagrama ER](#diagrama-er)
10. [Patron de Repositorios](#patron-de-repositorios)
11. [Notas de Implementacion](#notas-de-implementacion)

---

## Convenciones Generales

### Campos Comunes (TimestampMixin)

Todas las tablas (excepto `generation_history`) incluyen:

| Campo | Tipo | Descripcion |
|-------|------|-------------|
| `id` | UUID | Primary key, generado automaticamente |
| `created_at` | TIMESTAMP WITH TZ | Fecha de creacion (server_default: now()) |
| `updated_at` | TIMESTAMP WITH TZ | Fecha de actualizacion (auto-update) |

### Convenciones de Nombres

- **Tablas**: plural en snake_case (`users`, `subjects`, `question_banks`)
- **Foreign Keys**: `{tabla_singular}_id` (ej: `user_id`, `subject_id`)
- **Indices**: `idx_{tabla}_{campos}` (ej: `idx_subjects_career`)
- **UUIDs**: Almacenados como `UUID(as_uuid=False)` - strings en Python

---

## Autenticacion y Usuarios

### `users`

Usuarios del sistema con autenticacion y roles.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `email` | VARCHAR(255) | NO | - | Email unico (indexado) |
| `password_hash` | VARCHAR(255) | NO | - | Hash bcrypt |
| `first_name` | VARCHAR(50) | NO | - | Nombre |
| `last_name` | VARCHAR(50) | NO | - | Apellido |
| `role` | VARCHAR(20) | NO | 'pending' | Rol del usuario |
| `is_active` | BOOLEAN | NO | true | Cuenta activa |
| `is_verified` | BOOLEAN | NO | false | Email verificado |
| `last_login` | TIMESTAMP | SI | null | Ultimo inicio de sesion |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Roles disponibles**: `pending`, `admin`, `engineer`, `teacher`

**Indices**:
- `users_email_key` (UNIQUE)

---

### `email_verifications`

Tokens de verificacion de email.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `user_id` | UUID | NO | - | FK → users.id (CASCADE) |
| `token_hash` | VARCHAR(255) | NO | - | Hash del token |
| `expires_at` | TIMESTAMP | NO | - | Fecha de expiracion |
| `used_at` | TIMESTAMP | SI | null | Fecha de uso |
| `created_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_email_verifications_user`

---

### `refresh_tokens`

Tokens de refresco para JWT.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `user_id` | UUID | NO | - | FK → users.id (CASCADE) |
| `token_hash` | VARCHAR(255) | NO | - | Hash unico del token |
| `expires_at` | TIMESTAMP | NO | - | Fecha de expiracion |
| `revoked_at` | TIMESTAMP | SI | null | Fecha de revocacion |
| `user_agent` | VARCHAR(500) | SI | null | User agent del cliente |
| `ip_address` | VARCHAR(45) | SI | null | IP del cliente |
| `created_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_refresh_tokens_user`
- `idx_refresh_tokens_hash`

---

### `password_reset_tokens`

Tokens para recuperacion de contrasena.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `user_id` | UUID | NO | - | FK → users.id (CASCADE) |
| `token_hash` | VARCHAR(255) | NO | - | Hash del token |
| `expires_at` | TIMESTAMP | NO | - | Fecha de expiracion |
| `used_at` | TIMESTAMP | SI | null | Fecha de uso |
| `created_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_password_reset_tokens_user`

---

## Estructura Academica

### `universities`

Universidades registradas en el sistema.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `name` | VARCHAR(200) | NO | - | Nombre completo |
| `code` | VARCHAR(20) | NO | - | Codigo unico (ej: "UNT") |
| `country` | VARCHAR(100) | SI | null | Pais |
| `logo_url` | VARCHAR(500) | SI | null | URL del logo |
| `description` | TEXT | SI | null | Descripcion |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `universities_code_key` (UNIQUE)
- `idx_universities_code`

---

### `faculties`

Facultades dentro de universidades.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `name` | VARCHAR(200) | NO | - | Nombre de la facultad |
| `code` | VARCHAR(20) | NO | - | Codigo (unico por universidad) |
| `university_id` | UUID | NO | - | FK → universities.id (RESTRICT) |
| `description` | TEXT | SI | null | Descripcion |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_faculties_university`
- `idx_faculties_code_university` (UNIQUE: university_id + code)

---

### `careers`

Carreras/programas academicos dentro de facultades.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `name` | VARCHAR(200) | NO | - | Nombre de la carrera |
| `code` | VARCHAR(20) | NO | - | Codigo (unico por facultad) |
| `faculty_id` | UUID | NO | - | FK → faculties.id (RESTRICT) |
| `duration_years` | INTEGER | NO | 5 | Duracion en anos |
| `description` | TEXT | SI | null | Descripcion |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_careers_faculty`
- `idx_careers_code_faculty` (UNIQUE: faculty_id + code)

---

## Materias y Unidades

### `subjects`

Materias/asignaturas de una carrera.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `name` | VARCHAR(200) | NO | - | Nombre de la materia |
| `code` | VARCHAR(20) | NO | - | Codigo de materia |
| `career_id` | UUID | NO | - | FK → careers.id (RESTRICT) |
| `num_units` | INTEGER | NO | 8 | Cantidad de unidades |
| `num_partials` | INTEGER | NO | 2 | Cantidad de parciales |
| `num_globals` | INTEGER | NO | 1 | Cantidad de globales |
| `year` | INTEGER | SI | null | Ano de cursada |
| `semester` | INTEGER | SI | null | Semestre (1 o 2) |
| `responsible` | VARCHAR(200) | SI | null | Docente responsable |
| `description` | TEXT | SI | null | Descripcion |
| `master_prompt` | TEXT | SI | null | Prompt maestro para LLM |
| `status` | VARCHAR(30) | NO | 'draft' | Estado del workflow |
| `moodle_course_id` | INTEGER | SI | null | ID curso en Moodle |
| `moodle_course_url` | VARCHAR(500) | SI | null | URL del curso Moodle |
| `created_by` | UUID | SI | null | FK → users.id (SET NULL) |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Status values**: Ver [SubjectStatus](#subjectstatus)

**Indices**:
- `idx_subjects_career`
- `idx_subjects_status`
- `idx_subjects_unique_period` (UNIQUE: career_id + code + year + semester)

---

### `units`

Unidades/capitulos de una materia.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `subject_id` | UUID | NO | - | FK → subjects.id (CASCADE) |
| `number` | INTEGER | NO | - | Numero de unidad (1, 2, 3...) |
| `title` | VARCHAR(200) | SI | null | Titulo de la unidad |
| `description` | TEXT | SI | null | Descripcion breve |
| `learning_context` | TEXT | SI | null | Contexto pedagogico para LLM |
| `status` | VARCHAR(30) | NO | 'empty' | Estado de generacion |
| `revision` | VARCHAR(20) | NO | 'REV.0' | Version de revision |
| `revision_date` | TIMESTAMP | NO | now() | Fecha de ultima revision |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Status values**: Ver [UnitStatus](#unitstatus)

**Indices**:
- `idx_units_subject`
- `idx_units_subject_number` (UNIQUE: subject_id + number)

---

## Contenido Generado

### `contents`

Contenido teorico generado por LLM (tutorial/apunte).

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) UNIQUE |
| `structured_content` | JSONB | SI | null | Estructura completa del tutorial |
| `learning_objectives` | JSONB | SI | null | Lista de objetivos |
| `sections` | JSONB | SI | null | Secciones del contenido |
| `examples` | JSONB | SI | null | Ejemplos aplicados |
| `mini_activities` | JSONB | SI | null | Actividades de autoevaluacion |
| `reflection_questions` | JSONB | SI | null | Preguntas de reflexion |
| `html_content` | TEXT | SI | null | Contenido HTML (legacy) |
| `markdown_content` | TEXT | SI | null | Contenido Markdown |
| `summary` | TEXT | SI | null | Resumen final |
| `pdf_url` | VARCHAR(500) | SI | null | URL del PDF generado |
| `drive_file_id` | VARCHAR(100) | SI | null | ID en Google Drive |
| `word_count` | INTEGER | SI | null | Conteo de palabras |
| `num_sections` | INTEGER | SI | null | Numero de secciones |
| `num_examples` | INTEGER | SI | null | Numero de ejemplos |
| `num_objectives` | INTEGER | SI | null | Numero de objetivos |
| `generated_at` | TIMESTAMP | SI | null | Fecha de generacion |
| `llm_provider` | VARCHAR(50) | SI | null | Proveedor LLM usado |
| `llm_model` | VARCHAR(50) | SI | null | Modelo LLM usado |
| `generation_time_seconds` | INTEGER | SI | null | Tiempo de generacion |
| `generation_config` | JSONB | SI | null | Config usada para generar |
| `last_edited_by` | UUID | SI | null | FK → users.id (SET NULL) |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_contents_unit`
- `contents_unit_id_key` (UNIQUE)

---

### `question_banks`

Banco de preguntas multiple choice (formato Moodle).

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) UNIQUE |
| `questions` | JSONB | NO | [] | Array de preguntas |
| `basic_count` | INTEGER | NO | 0 | Preguntas nivel basico |
| `intermediate_count` | INTEGER | NO | 0 | Preguntas nivel intermedio |
| `advanced_count` | INTEGER | NO | 0 | Preguntas nivel avanzado |
| `total_questions` | INTEGER | NO | 0 | Total de preguntas |
| `gift_content` | TEXT | SI | null | Formato GIFT para Moodle |
| `xml_content` | TEXT | SI | null | Formato XML Moodle |
| `gift_url` | VARCHAR(500) | SI | null | URL archivo GIFT |
| `xml_url` | VARCHAR(500) | SI | null | URL archivo XML |
| `drive_file_id` | VARCHAR(100) | SI | null | ID en Google Drive |
| `generated_at` | TIMESTAMP | SI | null | Fecha de generacion |
| `llm_provider` | VARCHAR(50) | SI | null | Proveedor LLM |
| `llm_model` | VARCHAR(50) | SI | null | Modelo LLM |
| `generation_config` | JSONB | SI | null | Config de generacion |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Estructura de `questions` (JSONB array)**:
```json
[
  {
    "stem": "Pregunta...",
    "options": ["Opcion A", "Opcion B", "Opcion C", "Opcion D"],
    "correct_option": 0,
    "feedback_correct": "Correcto porque...",
    "feedback_incorrect": "Incorrecto porque...",
    "difficulty": "basic|intermediate|advanced",
    "topic": "Tema relacionado"
  }
]
```

**Indices**:
- `idx_question_banks_unit`
- `question_banks_unit_id_key` (UNIQUE)

---

### `exercise_banks`

Banco de ejercicios de programacion.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) UNIQUE |
| `exercises` | JSONB | NO | [] | Array de ejercicios |
| `programming_language` | VARCHAR(30) | NO | 'python' | Lenguaje de programacion |
| `basic_count` | INTEGER | NO | 0 | Ejercicios basicos |
| `intermediate_count` | INTEGER | NO | 0 | Ejercicios intermedios |
| `advanced_count` | INTEGER | NO | 0 | Ejercicios avanzados |
| `total_exercises` | INTEGER | NO | 0 | Total de ejercicios |
| `pdf_url` | VARCHAR(500) | SI | null | URL del PDF |
| `drive_file_id` | VARCHAR(100) | SI | null | ID en Google Drive |
| `generated_at` | TIMESTAMP | SI | null | Fecha de generacion |
| `llm_provider` | VARCHAR(50) | SI | null | Proveedor LLM |
| `llm_model` | VARCHAR(50) | SI | null | Modelo LLM |
| `generation_config` | JSONB | SI | null | Config de generacion |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Estructura de `exercises` (JSONB array)**:
```json
[
  {
    "id": "uuid",
    "title": "Titulo del ejercicio",
    "statement": "Enunciado completo...",
    "language": "python",
    "level": "basic|intermediate|advanced",
    "input_example": "Ejemplo de entrada",
    "output_example": "Ejemplo de salida",
    "hints": ["Pista 1", "Pista 2"],
    "solution": "Codigo de solucion...",
    "topics": ["arrays", "loops"]
  }
]
```

**Indices**:
- `idx_exercise_banks_unit`
- `exercise_banks_unit_id_key` (UNIQUE)

---

### `resources`

Recursos multimedia (videos, infografias, presentaciones).

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) |
| `type` | VARCHAR(50) | NO | - | Tipo de recurso |
| `url` | VARCHAR(500) | NO | - | URL del recurso |
| `drive_file_id` | VARCHAR(100) | SI | null | ID en Google Drive |
| `source` | VARCHAR(50) | NO | 'manual' | Fuente del recurso |
| `title` | VARCHAR(200) | SI | null | Titulo |
| `description` | TEXT | SI | null | Descripcion |
| `created_by` | UUID | SI | null | FK → users.id (SET NULL) |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Resource types**: `video`, `infographic`, `presentation`, `gamma_pdf`
**Resource sources**: `notebooklm`, `gamma`, `canva`, `manual`

**Indices**:
- `idx_resources_unit`
- `idx_resources_unit_type` (UNIQUE: unit_id + type)

---

## Configuracion de Generacion (criterios2)

### `prompt_templates`

Plantillas de prompts reutilizables.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `name` | VARCHAR(100) | NO | - | Nombre de la plantilla |
| `description` | TEXT | SI | null | Descripcion |
| `subject_id` | UUID | SI | null | FK → subjects.id (CASCADE) |
| `career_id` | UUID | SI | null | FK → careers.id (CASCADE) |
| `is_global` | BOOLEAN | NO | false | Si es plantilla global |
| `explanation_style` | VARCHAR(20) | NO | 'intermediate' | Estilo de explicacion |
| `pedagogical_approach` | VARCHAR(30) | NO | 'step_by_step' | Enfoque pedagogico |
| `content_type` | VARCHAR(20) | NO | 'mixed' | Tipo de contenido |
| `theory_prompt_base` | TEXT | SI | null | Prompt base para teoria |
| `exercises_prompt_base` | TEXT | SI | null | Prompt base para ejercicios |
| `mcq_prompt_base` | TEXT | SI | null | Prompt base para MCQ |
| `video_script_prompt_base` | TEXT | SI | null | Prompt base para video |
| `special_instructions` | TEXT | SI | null | Instrucciones especiales |
| `created_by` | UUID | SI | null | FK → users.id (SET NULL) |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Scope de templates**:
- `is_global = true`: Disponible para todos
- `career_id` set: Solo para esa carrera
- `subject_id` set: Solo para esa materia

**Indices**:
- `idx_prompt_templates_subject`
- `idx_prompt_templates_career`
- `idx_prompt_templates_global`

---

### `unit_profiles`

Perfil de configuracion pedagogica por unidad.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) UNIQUE |
| **Configuracion Pedagogica** |
| `explanation_style` | VARCHAR(20) | NO | 'intermediate' | Nivel de explicacion |
| `pedagogical_approach` | VARCHAR(30) | NO | 'step_by_step' | Enfoque pedagogico |
| `programming_language` | VARCHAR(20) | SI | null | Lenguaje (si aplica) |
| `content_type` | VARCHAR(20) | NO | 'mixed' | Tipo de contenido |
| **Configuracion de Teoria** |
| `theory_depth` | VARCHAR(20) | NO | 'intermediate' | Profundidad |
| `theory_extension` | INTEGER | NO | 10 | Paginas objetivo |
| `theory_style` | VARCHAR(30) | NO | 'didactic' | Estilo de escritura |
| **Configuracion de Ejercicios** |
| `exercise_count` | INTEGER | NO | 20 | Cantidad de ejercicios |
| `exercise_types` | VARCHAR(20) | NO | 'mixed' | Tipos de ejercicios |
| `exercise_difficulty` | INTEGER | NO | 2 | Dificultad (1-3) |
| `include_solutions` | VARCHAR(20) | NO | 'hints' | Incluir soluciones |
| **Configuracion MCQ** |
| `mcq_count` | INTEGER | NO | 15 | Cantidad de preguntas |
| `mcq_destination` | VARCHAR(20) | NO | 'moodle' | Destino (formato) |
| `mcq_include_justification` | BOOLEAN | NO | true | Incluir justificacion |
| **Configuracion Video** |
| `video_duration` | INTEGER | NO | 5 | Duracion en minutos |
| `video_tone` | VARCHAR(20) | NO | 'approachable' | Tono del video |
| `video_focus` | VARCHAR(30) | NO | 'conceptual' | Enfoque del video |
| **Personalizacion** |
| `custom_prompt_base` | TEXT | SI | null | Prompt personalizado |
| `custom_instructions` | TEXT | SI | null | Instrucciones adicionales |
| `template_id` | UUID | SI | null | FK → prompt_templates.id |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_unit_profiles_unit`
- `unit_profiles_unit_id_key` (UNIQUE)

---

### `video_scripts`

Guiones de video generados.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) UNIQUE |
| `script_content` | TEXT | NO | - | Contenido del guion |
| `duration_minutes` | INTEGER | NO | - | Duracion objetivo |
| `tone` | VARCHAR(20) | NO | - | Tono del guion |
| `focus` | VARCHAR(30) | NO | - | Enfoque del guion |
| `word_count` | INTEGER | SI | null | Conteo de palabras |
| `estimated_duration_seconds` | INTEGER | SI | null | Duracion estimada real |
| `llm_provider` | VARCHAR(50) | SI | null | Proveedor LLM |
| `llm_model` | VARCHAR(50) | SI | null | Modelo LLM |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Indices**:
- `idx_video_scripts_unit`
- `video_scripts_unit_id_key` (UNIQUE)

---

### `generation_history`

Historial de todas las generaciones para trazabilidad.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | gen_random_uuid() | Primary key |
| `unit_id` | UUID | NO | - | FK → units.id (CASCADE) |
| `artifact_type` | VARCHAR(20) | NO | - | Tipo de artefacto |
| `version` | INTEGER | NO | 1 | Numero de version |
| `content_snapshot` | JSONB | NO | - | Snapshot del contenido |
| `llm_provider` | VARCHAR(20) | NO | - | Proveedor usado |
| `llm_model` | VARCHAR(50) | NO | - | Modelo usado |
| `parameters_used` | JSONB | NO | - | Parametros de generacion |
| `prompt_used` | TEXT | SI | null | Prompt usado (truncado) |
| `is_official` | BOOLEAN | NO | false | Marcado como oficial |
| `generated_by` | UUID | SI | null | FK → users.id (SET NULL) |
| `generated_at` | TIMESTAMP | NO | now() | Fecha de generacion |

**Artifact types**: `theory`, `exercises`, `mcq`, `video_script`

**Indices**:
- `idx_generation_history_unit_artifact`
- `idx_generation_history_official`

---

## Workflows

### `workflows`

Seguimiento de ejecucion de workflows n8n.

| Campo | Tipo | Null | Default | Descripcion |
|-------|------|------|---------|-------------|
| `id` | UUID | NO | uuid4() | Primary key |
| `subject_id` | UUID | NO | - | FK → subjects.id (CASCADE) |
| `type` | VARCHAR(50) | NO | - | Tipo de workflow |
| `status` | VARCHAR(20) | NO | 'pending' | Estado actual |
| `started_at` | TIMESTAMP | SI | null | Inicio de ejecucion |
| `completed_at` | TIMESTAMP | SI | null | Fin de ejecucion |
| `n8n_execution_id` | VARCHAR(100) | SI | null | ID de ejecucion n8n |
| `progress_percent` | INTEGER | NO | 0 | Progreso (0-100) |
| `error_message` | TEXT | SI | null | Mensaje de error |
| `metadata` | JSONB | SI | null | Metadatos adicionales |
| `retry_count` | INTEGER | NO | 0 | Intentos realizados |
| `max_retries` | INTEGER | NO | 3 | Maximo de reintentos |
| `created_by` | UUID | SI | null | FK → users.id (SET NULL) |
| `created_at` | TIMESTAMP | NO | now() | - |
| `updated_at` | TIMESTAMP | NO | now() | - |

**Workflow types**: Ver [WorkflowType](#workflowtype)
**Workflow status**: Ver [WorkflowStatus](#workflowstatus)

**Indices**:
- `idx_workflows_subject`
- `idx_workflows_status`
- `idx_workflows_type_status`

---

## Enumeraciones

### SubjectStatus

Estado de la materia en el workflow de generacion.

| Valor | Descripcion |
|-------|-------------|
| `draft` | Borrador inicial |
| `prompt_defined` | Master prompt definido |
| `generating` | En proceso de generacion |
| `content_ready` | Contenido generado |
| `questions_ready` | Preguntas generadas |
| `resources_pending` | Recursos pendientes |
| `ready` | Listo para publicar |
| `published` | Publicado en Moodle |
| `generation_failed` | Fallo en generacion |

### UnitStatus

Estado de la unidad en generacion de contenido.

| Valor | Descripcion |
|-------|-------------|
| `empty` | Sin contenido (sin learning_context) |
| `generating` | En proceso de generacion |
| `content_ready` | Teoria generada |
| `questions_ready` | Preguntas generadas |
| `resources_pending` | Recursos pendientes |
| `complete` | Todo completo |
| `failed` | Fallo en generacion |

### WorkflowType

Tipos de workflows de n8n.

| Valor | Descripcion |
|-------|-------------|
| `content_generation` | Generacion de contenido teorico |
| `question_generation` | Generacion de preguntas |
| `exercise_generation` | Generacion de ejercicios |
| `resource_generation` | Generacion de recursos |
| `moodle_build` | Construccion de curso Moodle |

### WorkflowStatus

Estados de ejecucion de workflows.

| Valor | Descripcion |
|-------|-------------|
| `pending` | Pendiente de inicio |
| `queued` | En cola |
| `processing` | En proceso |
| `retrying` | Reintentando |
| `completed` | Completado exitosamente |
| `failed` | Fallido |
| `cancelled` | Cancelado |

### ExplanationStyle

Nivel de profundidad de explicaciones.

| Valor | Descripcion |
|-------|-------------|
| `basic` | Basico (para ingresantes) |
| `intermediate` | Intermedio |
| `advanced` | Avanzado (tecnico) |

### PedagogicalApproach

Enfoque pedagogico del contenido.

| Valor | Descripcion |
|-------|-------------|
| `step_by_step` | Paso a paso con ejemplos |
| `theoretical` | Teorico/conceptual |
| `exam_prep` | Preparacion para examen |

### ContentType

Tipo de contenido de la unidad.

| Valor | Descripcion |
|-------|-------------|
| `programming` | Contenido de programacion |
| `theoretical` | Contenido teorico puro |
| `mixed` | Mixto |

### ProgrammingLanguage

Lenguajes de programacion soportados.

| Valor |
|-------|
| `python` |
| `java` |
| `javascript` |
| `c` |
| `cpp` |
| `csharp` |
| `pseudocode` |

### ArtifactType

Tipos de artefactos generables.

| Valor | Descripcion |
|-------|-------------|
| `theory` | Contenido teorico/tutorial |
| `exercises` | Ejercicios de programacion |
| `mcq` | Preguntas multiple choice |
| `video_script` | Guion de video |

---

## Diagrama ER

```
┌─────────────────┐
│   universities  │
├─────────────────┤
│ id (PK)         │
│ name            │
│ code (UNIQUE)   │
└────────┬────────┘
         │ 1
         │
         │ N
┌────────┴────────┐
│    faculties    │
├─────────────────┤
│ id (PK)         │
│ university_id   │──┐
│ name, code      │  │
└────────┬────────┘  │
         │ 1         │
         │           │
         │ N         │
┌────────┴────────┐  │
│     careers     │  │
├─────────────────┤  │
│ id (PK)         │  │
│ faculty_id      │──┘
│ name, code      │
└────────┬────────┘
         │ 1
         │
         │ N
┌────────┴────────┐      ┌─────────────────┐
│    subjects     │      │      users      │
├─────────────────┤      ├─────────────────┤
│ id (PK)         │      │ id (PK)         │
│ career_id       │      │ email (UNIQUE)  │
│ created_by      │──────│ role            │
│ name, code      │      │ password_hash   │
│ master_prompt   │      └────────┬────────┘
│ status          │               │
└────────┬────────┘               │
         │ 1                      │
         │                        │
         │ N                      │
┌────────┴────────┐               │
│      units      │               │
├─────────────────┤               │
│ id (PK)         │               │
│ subject_id      │               │
│ number          │               │
│ title           │               │
│ learning_context│               │
│ status          │               │
│ revision        │               │
└────────┬────────┘               │
         │ 1                      │
         │                        │
    ┌────┴────┬────────┬─────┐   │
    │         │        │     │   │
    │ N       │ 1      │ 1   │ 1 │
    ▼         ▼        ▼     ▼   │
┌───────┐ ┌───────┐ ┌─────┐ ┌────┴───────┐
│content│ │ques-  │ │exer-│ │ unit_      │
│   s   │ │tion_  │ │cise_│ │ profiles   │
│       │ │banks  │ │banks│ │            │
└───────┘ └───────┘ └─────┘ └────────────┘
    │         │        │           │
    └─────────┴────────┴───────────┘
                  │
                  ▼
         ┌─────────────────┐
         │ generation_     │
         │ history         │
         │ (versionado)    │
         └─────────────────┘
```

### Relaciones Clave

| Tabla Padre | Tabla Hijo | Relacion | On Delete |
|-------------|------------|----------|-----------|
| universities | faculties | 1:N | RESTRICT |
| faculties | careers | 1:N | RESTRICT |
| careers | subjects | 1:N | RESTRICT |
| subjects | units | 1:N | CASCADE |
| subjects | workflows | 1:N | CASCADE |
| units | contents | 1:1 | CASCADE |
| units | question_banks | 1:1 | CASCADE |
| units | exercise_banks | 1:1 | CASCADE |
| units | resources | 1:N | CASCADE |
| units | unit_profiles | 1:1 | CASCADE |
| units | video_scripts | 1:1 | CASCADE |
| units | generation_history | 1:N | CASCADE |
| users | subjects | 1:N | SET NULL |
| users | workflows | 1:N | SET NULL |

---

## Patron de Repositorios

### Clases Base (`infrastructure/repositories/base.py`)

El acceso a datos se realiza mediante repositorios que heredan de clases base genéricas:

**BaseRepository[ModelType]**
- CRUD genérico para cualquier modelo
- Métodos: `get_by_id()`, `get_all()`, `count()`, `create()`, `update()`, `delete()`, `exists()`

**UnitChildRepository[ModelType]**
- Para modelos con relación 1:1 a `units` (FK `unit_id`)
- Hereda de `BaseRepository`
- Métodos adicionales: `get_by_unit()`, `create_or_update()`, `delete_by_unit()`

### Repositorios por Tabla

| Tabla | Repositorio | Clase Base | Notas |
|-------|-------------|------------|-------|
| `users` | `UserRepository` | `BaseRepository` | + métodos de auth |
| `universities` | `UniversityRepository` | `BaseRepository` | |
| `faculties` | `FacultyRepository` | `BaseRepository` | |
| `careers` | `CareerRepository` | `BaseRepository` | |
| `subjects` | `SubjectRepository` | `BaseRepository` | + `get_with_relations()` |
| `units` | `UnitRepository` | `BaseRepository` | + `increment_revision()` |
| `contents` | `ContentRepository` | `UnitChildRepository` | 1:1 con unit |
| `question_banks` | `QuestionBankRepository` | `UnitChildRepository` | 1:1 con unit |
| `exercise_banks` | `ExerciseBankRepository` | `UnitChildRepository` | + `update_stats()` |
| `unit_profiles` | `UnitProfileRepository` | `UnitChildRepository` | Override `get_by_unit()` con selectinload |
| `video_scripts` | `VideoScriptRepository` | `UnitChildRepository` | 1:1 con unit |
| `workflows` | `WorkflowRepository` | `BaseRepository` | + `get_stale_workflows()` |
| `generation_history` | `GenerationHistoryRepository` | `BaseRepository` | |

### Ejemplo de Uso

```python
from app.infrastructure.repositories.subject_repository import (
    ContentRepository,
    UnitRepository,
)

# UnitChildRepository - operaciones por unit_id
content = await content_repo.get_by_unit(unit_id)
content = await content_repo.create_or_update(unit_id, {"html_content": "..."})
await content_repo.delete_by_unit(unit_id)

# BaseRepository - CRUD estándar
unit = await unit_repo.get_by_id(unit_id)
units = await unit_repo.get_all(skip=0, limit=10)
```

---

## Notas de Implementacion

### JSONB vs Tablas Separadas

Se usa JSONB para:
- `questions` en `question_banks`: Array de preguntas que se exportan como unidad
- `exercises` en `exercise_banks`: Array de ejercicios por unidad
- `content_snapshot` en `generation_history`: Snapshot inmutable para auditoria
- `parameters_used`: Configuracion flexible que puede variar

### Indices de Rendimiento

Los indices criticos para queries frecuentes:
- `idx_subjects_career`: Listar materias por carrera
- `idx_units_subject`: Listar unidades por materia
- `idx_generation_history_unit_artifact`: Buscar historial por tipo
- `idx_workflows_type_status`: Dashboard de workflows

### Constraints Importantes

- `ON DELETE RESTRICT` en jerarquia academica: Evita borrado en cascada accidental
- `ON DELETE CASCADE` en contenido: Borra contenido al eliminar unidad/materia
- `ON DELETE SET NULL` en auditorias: Preserva registros si se elimina usuario
