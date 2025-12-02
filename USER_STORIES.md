# Historias de Usuario - Aula AI

Este documento contiene las historias de usuario detalladas para el desarrollo del sistema **Aula AI**. Cada historia sigue el formato estandar y esta diseñada para ser interpretada por sistemas de IA que generen codigo de backend (FastAPI) y frontend (React/Next.js).

---

## Indice de Epicas

1. [EP-01: Autenticacion y Autorizacion](#ep-01-autenticacion-y-autorizacion)
2. [EP-02: Gestion de Estructura Academica](#ep-02-gestion-de-estructura-academica)
3. [EP-03: Gestion de Materias](#ep-03-gestion-de-materias)
4. [EP-04: Generacion de Contenido con IA](#ep-04-generacion-de-contenido-con-ia)
5. [EP-05: Generacion de Banco de Preguntas](#ep-05-generacion-de-banco-de-preguntas)
6. [EP-06: Recursos Multimedia (Human-in-the-Loop)](#ep-06-recursos-multimedia-human-in-the-loop)
7. [EP-07: Integracion con Google Drive](#ep-07-integracion-con-google-drive)
8. [EP-08: Construccion de Cursos Moodle](#ep-08-construccion-de-cursos-moodle)
9. [EP-09: Dashboard y Monitoreo](#ep-09-dashboard-y-monitoreo)
10. [EP-10: Configuracion del Sistema](#ep-10-configuracion-del-sistema)

---

## EP-01: Autenticacion y Autorizacion

### HU-001: Registro de Usuario

**Como** visitante del sistema
**Quiero** registrarme con mi correo electronico y contraseña
**Para** obtener acceso al sistema segun el rol que me asignen

#### Criterios de Aceptacion

```gherkin
Feature: Registro de Usuario

  Scenario: Registro exitoso con datos validos
    Given el usuario no esta registrado en el sistema
    When completa el formulario con:
      | campo           | valor                    |
      | email           | usuario@universidad.edu  |
      | password        | SecurePass123!           |
      | confirm_password| SecurePass123!           |
      | first_name      | Juan                     |
      | last_name       | Perez                    |
    And hace clic en "Registrarse"
    Then el sistema crea la cuenta con rol "pending"
    And envia un email de verificacion
    And muestra mensaje "Revisa tu correo para verificar tu cuenta"

  Scenario: Registro fallido por email duplicado
    Given existe un usuario con email "existente@universidad.edu"
    When un nuevo usuario intenta registrarse con el mismo email
    Then el sistema muestra error "El email ya esta registrado"
    And no crea una nueva cuenta

  Scenario: Registro fallido por contraseña debil
    Given el usuario completa el formulario
    When ingresa password "123456"
    Then el sistema muestra error "La contraseña debe tener minimo 8 caracteres, mayuscula, minuscula, numero y caracter especial"

  Scenario: Verificacion de email
    Given el usuario recibio el email de verificacion
    When hace clic en el link de verificacion (valido por 24h)
    Then su cuenta pasa a estado "active"
    And puede iniciar sesion
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/auth/register
Request Body:
  email: string (email format, required)
  password: string (min 8 chars, required)
  confirm_password: string (must match password)
  first_name: string (max 50 chars, required)
  last_name: string (max 50 chars, required)

Response 201:
  id: uuid
  email: string
  first_name: string
  last_name: string
  role: "pending"
  is_active: false
  created_at: datetime

Response 400:
  detail: string (error message)

Response 409:
  detail: "Email already registered"

Side Effects:
  - Crear registro en tabla users
  - Generar token de verificacion (UUID, expira en 24h)
  - Guardar token hasheado en tabla email_verifications
  - Enviar email via Celery task (async)
  - Log de auditoria
```

**Frontend (React/Next.js)**:
```yaml
Page: /register
Components:
  - RegisterForm
    - EmailInput (validacion formato email)
    - PasswordInput (con indicador de fortaleza)
    - ConfirmPasswordInput (validacion match)
    - FirstNameInput
    - LastNameInput
    - SubmitButton (deshabilitado si form invalido)
  - PasswordStrengthIndicator
  - FormErrorMessages

State Management:
  - Form state con react-hook-form
  - Validation con zod schema
  - Loading state durante submit
  - Error handling con toast notifications

Validaciones Client-Side:
  - Email: formato valido
  - Password: min 8 chars, 1 mayuscula, 1 minuscula, 1 numero, 1 especial
  - Confirm password: match exacto
  - First/Last name: no vacio, max 50 chars
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    role VARCHAR(20) DEFAULT 'pending' CHECK (role IN ('pending', 'admin', 'engineer', 'teacher')),
    is_active BOOLEAN DEFAULT FALSE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE email_verifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_email_verifications_user ON email_verifications(user_id);
```

---

### HU-002: Inicio de Sesion

**Como** usuario registrado y verificado
**Quiero** iniciar sesion con mi email y contraseña
**Para** acceder a las funcionalidades del sistema segun mi rol

#### Criterios de Aceptacion

```gherkin
Feature: Inicio de Sesion

  Scenario: Login exitoso
    Given el usuario tiene cuenta verificada y activa
    When ingresa credenciales correctas
    Then recibe access_token (JWT, 30 min) y refresh_token (7 dias)
    And es redirigido al dashboard
    And su sesion queda registrada en Redis

  Scenario: Login fallido por credenciales incorrectas
    Given el usuario existe en el sistema
    When ingresa contraseña incorrecta
    Then el sistema muestra "Credenciales invalidas"
    And incrementa contador de intentos fallidos
    And no revela si el email existe o no

  Scenario: Cuenta bloqueada por intentos fallidos
    Given el usuario ha fallado 5 intentos de login en 15 minutos
    When intenta login nuevamente
    Then el sistema muestra "Cuenta bloqueada temporalmente. Intente en 15 minutos"
    And registra el evento de seguridad

  Scenario: Login con cuenta no verificada
    Given el usuario no ha verificado su email
    When intenta iniciar sesion
    Then el sistema muestra "Debes verificar tu email antes de iniciar sesion"
    And ofrece opcion de reenviar email de verificacion
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/auth/login
Request Body:
  email: string (required)
  password: string (required)

Response 200:
  access_token: string (JWT)
  refresh_token: string (JWT)
  token_type: "bearer"
  expires_in: 1800 (seconds)
  user:
    id: uuid
    email: string
    first_name: string
    last_name: string
    role: string

Response 401:
  detail: "Invalid credentials"

Response 403:
  detail: "Account locked" | "Email not verified"

Security:
  - Verificar password con bcrypt
  - Rate limiting: 5 intentos por 15 min por IP
  - Lockout: 15 min despues de 5 intentos fallidos
  - Guardar refresh_token hasheado en Redis (key: user:{id}:refresh_tokens)
  - Log de todos los intentos de login
```

**Redis Keys**:
```yaml
Session Management:
  - user:{user_id}:refresh_tokens -> SET de refresh tokens activos (TTL: 7 dias)
  - user:{user_id}:sessions -> Hash con info de sesiones activas
  - login_attempts:{ip} -> Contador de intentos (TTL: 15 min)
  - locked:{user_id} -> Flag de bloqueo (TTL: 15 min)
  - blacklist:{jti} -> JWT IDs revocados (TTL: igual a expiracion del token)
```

**Frontend (React/Next.js)**:
```yaml
Page: /login
Components:
  - LoginForm
    - EmailInput
    - PasswordInput (con toggle show/hide)
    - RememberMeCheckbox
    - SubmitButton
    - ForgotPasswordLink
    - RegisterLink
  - SocialLoginButtons (opcional, para SSO futuro)

State Management:
  - AuthContext (global)
  - Tokens en httpOnly cookies (access_token) y localStorage (refresh_token)
  - Auto-refresh de token antes de expiracion
  - Redirect automatico si ya esta autenticado
```

---

### HU-003: Refresh de Token

**Como** usuario autenticado
**Quiero** que mi sesion se mantenga activa sin necesidad de re-login
**Para** tener una experiencia fluida mientras uso la aplicacion

#### Criterios de Aceptacion

```gherkin
Feature: Refresh Token

  Scenario: Refresh exitoso
    Given el access_token esta por expirar (menos de 5 min)
    And el refresh_token es valido
    When el frontend solicita un nuevo access_token
    Then recibe nuevo access_token
    And el refresh_token anterior se invalida
    And recibe nuevo refresh_token (rotacion)

  Scenario: Refresh fallido por token expirado
    Given el refresh_token ha expirado
    When se intenta refresh
    Then el sistema responde 401
    And el usuario es redirigido al login

  Scenario: Refresh fallido por token revocado
    Given el usuario hizo logout en otro dispositivo
    And el refresh_token fue agregado a blacklist
    When intenta refresh
    Then el sistema responde 401
    And el usuario debe re-autenticarse
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/auth/refresh
Request Body:
  refresh_token: string (required)

Response 200:
  access_token: string (new JWT)
  refresh_token: string (new, rotated)
  token_type: "bearer"
  expires_in: 1800

Response 401:
  detail: "Invalid or expired refresh token"

Logic:
  1. Decodificar refresh_token
  2. Verificar que no este en blacklist (Redis)
  3. Verificar que el token_hash exista en user:{id}:refresh_tokens
  4. Invalidar refresh_token anterior (agregar a blacklist)
  5. Generar nuevos tokens
  6. Actualizar Redis con nuevo refresh_token
```

---

### HU-004: Cierre de Sesion

**Como** usuario autenticado
**Quiero** cerrar mi sesion de forma segura
**Para** proteger mi cuenta cuando no estoy usando el sistema

#### Criterios de Aceptacion

```gherkin
Feature: Logout

  Scenario: Logout de sesion actual
    Given el usuario esta autenticado
    When hace clic en "Cerrar Sesion"
    Then su access_token es agregado a blacklist
    And su refresh_token es invalidado
    And es redirigido al login
    And sus datos locales son limpiados

  Scenario: Logout de todas las sesiones
    Given el usuario tiene sesiones activas en multiples dispositivos
    When selecciona "Cerrar todas las sesiones"
    Then todos sus refresh_tokens son invalidados
    And todos sus access_tokens activos van a blacklist
    And debe re-autenticarse en todos los dispositivos
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/auth/logout
Headers:
  Authorization: Bearer {access_token}
Request Body:
  all_sessions: boolean (optional, default false)

Response 200:
  message: "Logged out successfully"

Logic:
  1. Extraer JTI del access_token
  2. Agregar JTI a blacklist en Redis (TTL: tiempo restante del token)
  3. Si all_sessions=true:
     - Eliminar todos los refresh_tokens del usuario en Redis
     - Agregar todos los JTIs activos a blacklist
  4. Eliminar refresh_token actual de Redis
```

---

### HU-005: Gestion de Roles y Permisos

**Como** administrador
**Quiero** asignar y modificar roles de usuarios
**Para** controlar el acceso a las funcionalidades del sistema

#### Criterios de Aceptacion

```gherkin
Feature: Gestion de Roles

  Scenario: Asignar rol a usuario nuevo
    Given un usuario tiene rol "pending"
    When el administrador le asigna rol "engineer"
    Then el usuario recibe notificacion por email
    And puede acceder a funcionalidades de ingeniero
    And el cambio queda en log de auditoria

  Scenario: Cambiar rol de usuario existente
    Given un usuario tiene rol "teacher"
    When el administrador cambia su rol a "engineer"
    Then sus permisos se actualizan inmediatamente
    And sus tokens existentes mantienen el rol anterior hasta refresh
    And el cambio queda registrado

  Scenario: Listar usuarios por rol
    Given existen usuarios con diferentes roles
    When el administrador filtra por rol "engineer"
    Then ve solo los usuarios con ese rol
    And puede paginar resultados
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: GET /api/v1/users
Query Params:
  role: string (optional filter)
  page: int (default 1)
  size: int (default 20, max 100)
  search: string (buscar por nombre/email)

Response 200:
  items: array of User
  total: int
  page: int
  size: int
  pages: int

---

Endpoint: PUT /api/v1/users/{user_id}/role
Headers:
  Authorization: Bearer {admin_token}
Request Body:
  role: "admin" | "engineer" | "teacher"

Response 200:
  id: uuid
  email: string
  role: string (updated)
  updated_at: datetime

Response 403:
  detail: "Only admins can change roles"

Response 404:
  detail: "User not found"

Permissions Matrix:
  - admin: all endpoints
  - engineer: CRUD subjects, generate content, build moodle
  - teacher: read subjects, edit content, register resources
  - pending: read own profile only
```

**Decorador de Permisos**:
```python
# Backend implementation hint
from functools import wraps
from fastapi import HTTPException, Depends
from app.api.deps import get_current_user

def require_roles(*allowed_roles):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, current_user=Depends(get_current_user), **kwargs):
            if current_user.role not in allowed_roles:
                raise HTTPException(status_code=403, detail="Insufficient permissions")
            return await func(*args, current_user=current_user, **kwargs)
        return wrapper
    return decorator

# Usage: @require_roles("admin", "engineer")
```

---

## EP-02: Gestion de Estructura Academica

### HU-006: CRUD de Universidades

**Como** administrador
**Quiero** gestionar las universidades en el sistema
**Para** organizar la estructura academica base

#### Criterios de Aceptacion

```gherkin
Feature: Gestion de Universidades

  Scenario: Crear universidad
    Given el usuario es administrador
    When crea una universidad con:
      | campo    | valor                                |
      | name     | Universidad Tecnologica Nacional     |
      | code     | UTN                                  |
      | country  | Argentina                            |
      | logo_url | https://storage.../utn-logo.png      |
    Then la universidad se guarda en la base de datos
    And aparece en el listado de universidades

  Scenario: Crear universidad con codigo duplicado
    Given existe universidad con codigo "UTN"
    When se intenta crear otra con mismo codigo
    Then el sistema muestra error "El codigo de universidad ya existe"

  Scenario: Listar universidades
    Given existen 50 universidades
    When el administrador accede al listado
    Then ve las primeras 20 universidades
    And puede paginar para ver mas
    And puede buscar por nombre o codigo

  Scenario: Editar universidad
    Given existe la universidad "UTN"
    When el administrador actualiza el nombre a "UTN Argentina"
    Then el cambio se refleja inmediatamente
    And las facultades asociadas mantienen la relacion

  Scenario: Eliminar universidad
    Given existe universidad sin facultades asociadas
    When el administrador la elimina
    Then desaparece del sistema

  Scenario: Eliminar universidad con dependencias
    Given existe universidad con facultades asociadas
    When el administrador intenta eliminarla
    Then el sistema muestra "No se puede eliminar: tiene facultades asociadas"
    And sugiere eliminar primero las dependencias
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoints:
  GET    /api/v1/universities
  POST   /api/v1/universities
  GET    /api/v1/universities/{id}
  PUT    /api/v1/universities/{id}
  DELETE /api/v1/universities/{id}

Schemas:
  UniversityCreate:
    name: str (max 200, required)
    code: str (max 20, unique, required)
    country: str (max 100, optional)
    logo_url: str (url format, optional)

  UniversityUpdate:
    name: str (optional)
    code: str (optional)
    country: str (optional)
    logo_url: str (optional)

  UniversityResponse:
    id: uuid
    name: str
    code: str
    country: str | None
    logo_url: str | None
    faculties_count: int
    created_at: datetime
    updated_at: datetime
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE universities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    country VARCHAR(100),
    logo_url VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_universities_code ON universities(code);
CREATE INDEX idx_universities_name ON universities USING gin(to_tsvector('spanish', name));
```

**Frontend (React/Next.js)**:
```yaml
Pages:
  /admin/universities - Listado con busqueda y paginacion
  /admin/universities/new - Formulario de creacion
  /admin/universities/{id}/edit - Formulario de edicion

Components:
  - UniversityList
    - SearchInput
    - UniversityTable (columns: logo, name, code, country, faculties, actions)
    - Pagination
  - UniversityForm
    - NameInput
    - CodeInput (uppercase, no spaces)
    - CountrySelect
    - LogoUpload (drag & drop, preview)
    - SubmitButton, CancelButton
  - DeleteConfirmationModal
```

---

### HU-007: CRUD de Facultades

**Como** administrador
**Quiero** gestionar las facultades de cada universidad
**Para** organizar la estructura academica intermedia

#### Criterios de Aceptacion

```gherkin
Feature: Gestion de Facultades

  Scenario: Crear facultad
    Given existe la universidad "UTN"
    When el administrador crea facultad:
      | campo         | valor                           |
      | name          | Facultad Regional Buenos Aires  |
      | code          | FRBA                            |
      | university_id | {uuid_de_utn}                   |
    Then la facultad se asocia a la universidad
    And aparece en el listado de facultades de UTN

  Scenario: Listar facultades de una universidad
    Given la universidad UTN tiene 5 facultades
    When el administrador ve las facultades de UTN
    Then ve las 5 facultades con sus carreras asociadas

  Scenario: Mover facultad a otra universidad
    Given la facultad FRBA pertenece a UTN
    When el administrador cambia su universidad a UBA
    Then las carreras de FRBA mantienen la relacion
    And FRBA aparece ahora bajo UBA
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoints:
  GET    /api/v1/universities/{university_id}/faculties
  POST   /api/v1/faculties
  GET    /api/v1/faculties/{id}
  PUT    /api/v1/faculties/{id}
  DELETE /api/v1/faculties/{id}

Schemas:
  FacultyCreate:
    name: str (max 200, required)
    code: str (max 20, required)
    university_id: uuid (required)

  FacultyResponse:
    id: uuid
    name: str
    code: str
    university_id: uuid
    university_name: str
    careers_count: int
    created_at: datetime
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE faculties (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    code VARCHAR(20) NOT NULL,
    university_id UUID NOT NULL REFERENCES universities(id) ON DELETE RESTRICT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(university_id, code)
);

CREATE INDEX idx_faculties_university ON faculties(university_id);
```

---

### HU-008: CRUD de Carreras

**Como** administrador
**Quiero** gestionar las carreras de cada facultad
**Para** completar la estructura academica

#### Criterios de Aceptacion

```gherkin
Feature: Gestion de Carreras

  Scenario: Crear carrera
    Given existe la facultad FRBA
    When el administrador crea carrera:
      | campo       | valor                                |
      | name        | Ingenieria en Sistemas de Informacion|
      | code        | K10                                  |
      | duration    | 5                                    |
      | faculty_id  | {uuid_de_frba}                       |
    Then la carrera se asocia a la facultad
    And puede recibir materias

  Scenario: Listar carreras con filtros
    Given existen carreras en multiples facultades
    When el administrador filtra por facultad FRBA
    Then ve solo las carreras de FRBA
    And puede ver cuantas materias tiene cada una
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoints:
  GET    /api/v1/faculties/{faculty_id}/careers
  POST   /api/v1/careers
  GET    /api/v1/careers/{id}
  PUT    /api/v1/careers/{id}
  DELETE /api/v1/careers/{id}

Schemas:
  CareerCreate:
    name: str (max 200, required)
    code: str (max 20, required)
    duration_years: int (1-10, required)
    faculty_id: uuid (required)

  CareerResponse:
    id: uuid
    name: str
    code: str
    duration_years: int
    faculty_id: uuid
    faculty_name: str
    university_name: str
    subjects_count: int
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE careers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    code VARCHAR(20) NOT NULL,
    duration_years INTEGER NOT NULL CHECK (duration_years BETWEEN 1 AND 10),
    faculty_id UUID NOT NULL REFERENCES faculties(id) ON DELETE RESTRICT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(faculty_id, code)
);

CREATE INDEX idx_careers_faculty ON careers(faculty_id);
```

---

## EP-03: Gestion de Materias

### HU-009: Crear Materia con Datos Academicos

**Como** ingeniero de sistemas
**Quiero** registrar una materia con todos sus datos academicos
**Para** que el sistema pueda generar contenidos estructurados

#### Criterios de Aceptacion

```gherkin
Feature: Crear Materia

  Scenario: Crear materia completa
    Given existe la carrera "Ingenieria en Sistemas"
    When el ingeniero crea materia con:
      | campo         | valor                    |
      | name          | Programacion I           |
      | code          | K1001                    |
      | career_id     | {uuid}                   |
      | num_units     | 8                        |
      | num_partials  | 2                        |
      | num_globals   | 1                        |
      | year          | 2025                     |
      | semester      | 1                        |
      | responsible   | Dr. Juan Perez           |
    Then la materia se crea con estado "draft"
    And se crean 8 registros de unidades vacias
    And aparece en el dashboard del ingeniero

  Scenario: Crear materia con datos minimos
    Given existe la carrera
    When el ingeniero crea materia solo con nombre, codigo y unidades
    Then la materia se crea
    And los campos opcionales quedan null

  Scenario: Validar numero de unidades
    Given el ingeniero esta creando una materia
    When ingresa num_units = 0 o mayor a 20
    Then el sistema muestra error de validacion
    And no permite guardar
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/subjects
Headers:
  Authorization: Bearer {engineer_or_admin_token}

Request Body:
  name: str (max 200, required)
  code: str (max 20, required)
  career_id: uuid (required)
  num_units: int (1-20, required)
  num_partials: int (0-10, default 2)
  num_globals: int (0-5, default 1)
  year: int (2020-2100, optional)
  semester: int (1 or 2, optional)
  responsible: str (max 200, optional)
  description: str (max 2000, optional)

Response 201:
  id: uuid
  name: str
  code: str
  career_id: uuid
  career_name: str
  faculty_name: str
  university_name: str
  num_units: int
  num_partials: int
  num_globals: int
  year: int | None
  semester: int | None
  responsible: str | None
  description: str | None
  status: "draft"
  units: array of Unit (8 items, all empty)
  created_at: datetime

Side Effects:
  - Crear N registros en tabla units con number 1..N
  - Invalidar cache de listado de materias
  - Log de auditoria
```

**Modelo de Base de Datos**:
```sql
CREATE TYPE subject_status AS ENUM (
    'draft',           -- Recien creada
    'prompt_defined',  -- Tiene prompt maestro
    'generating',      -- Generando contenido
    'content_ready',   -- Contenido generado
    'questions_ready', -- Preguntas generadas
    'resources_pending', -- Esperando recursos multimedia
    'ready',           -- Todo listo para Moodle
    'published'        -- Publicada en Moodle
);

CREATE TABLE subjects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    code VARCHAR(20) NOT NULL,
    career_id UUID NOT NULL REFERENCES careers(id) ON DELETE RESTRICT,
    num_units INTEGER NOT NULL CHECK (num_units BETWEEN 1 AND 20),
    num_partials INTEGER DEFAULT 2,
    num_globals INTEGER DEFAULT 1,
    year INTEGER CHECK (year BETWEEN 2020 AND 2100),
    semester INTEGER CHECK (semester IN (1, 2)),
    responsible VARCHAR(200),
    description TEXT,
    master_prompt TEXT,
    status subject_status DEFAULT 'draft',
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(career_id, code, year, semester)
);

CREATE TABLE units (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    number INTEGER NOT NULL CHECK (number >= 1),
    title VARCHAR(200),
    status VARCHAR(20) DEFAULT 'empty',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(subject_id, number)
);

CREATE INDEX idx_subjects_career ON subjects(career_id);
CREATE INDEX idx_subjects_status ON subjects(status);
CREATE INDEX idx_units_subject ON units(subject_id);
```

**Frontend (React/Next.js)**:
```yaml
Pages:
  /subjects - Dashboard de materias (cards con estado)
  /subjects/new - Formulario de creacion
  /subjects/{id} - Detalle de materia (tabs: info, unidades, estado)

Components:
  - SubjectForm
    - BasicInfoSection (name, code, responsible)
    - AcademicInfoSection (career selector cascada: uni->fac->career)
    - StructureSection (num_units slider, num_partials, num_globals)
    - PeriodSection (year, semester)
    - DescriptionTextarea
  - SubjectCard
    - StatusBadge (color por estado)
    - ProgressIndicator (unidades completadas)
    - QuickActions (edit, generate, view)
  - CareerCascadeSelector
    - UniversityDropdown
    - FacultyDropdown (filtered by university)
    - CareerDropdown (filtered by faculty)
```

---

### HU-010: Ver Dashboard de Materias

**Como** usuario autenticado (ingeniero o docente)
**Quiero** ver un dashboard con todas las materias a las que tengo acceso
**Para** tener una vision general del estado de cada una

#### Criterios de Aceptacion

```gherkin
Feature: Dashboard de Materias

  Scenario: Ver materias como ingeniero
    Given el usuario es ingeniero
    When accede al dashboard
    Then ve todas las materias del sistema
    And cada tarjeta muestra:
      | informacion           |
      | Nombre de materia     |
      | Universidad/Facultad  |
      | Carrera               |
      | Estado actual         |
      | Progreso de unidades  |
      | Acciones rapidas      |

  Scenario: Ver materias como docente
    Given el usuario es docente asignado a 3 materias
    When accede al dashboard
    Then ve solo las 3 materias asignadas
    And puede ver pero no crear nuevas materias

  Scenario: Filtrar materias
    Given existen 50 materias
    When el ingeniero filtra por:
      | filtro      | valor           |
      | universidad | UTN             |
      | estado      | content_ready   |
      | busqueda    | "Programacion"  |
    Then ve solo las materias que coinciden
    And los filtros se guardan en URL (shareable)

  Scenario: Ordenar materias
    Given existen materias
    When el usuario ordena por "fecha de actualizacion"
    Then las materias mas recientes aparecen primero
    And puede cambiar a orden ascendente/descendente
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: GET /api/v1/subjects
Query Params:
  page: int (default 1)
  size: int (default 20)
  search: str (buscar en nombre/codigo)
  university_id: uuid (filter)
  faculty_id: uuid (filter)
  career_id: uuid (filter)
  status: subject_status (filter)
  sort_by: "name" | "updated_at" | "status" (default "updated_at")
  sort_order: "asc" | "desc" (default "desc")

Response 200:
  items: array of SubjectSummary
  total: int
  page: int
  size: int
  pages: int

SubjectSummary:
  id: uuid
  name: str
  code: str
  career_name: str
  faculty_name: str
  university_name: str
  status: subject_status
  units_total: int
  units_completed: int  # Unidades con contenido
  has_prompt: bool
  has_questions: bool
  moodle_url: str | None
  updated_at: datetime

Cache:
  - Key: subjects:list:{hash_of_params}
  - TTL: 5 minutes
  - Invalidate on: subject create/update/delete
```

**Frontend (React/Next.js)**:
```yaml
Page: /subjects (Dashboard)

Components:
  - SubjectFilters
    - UniversityCascade (universidad -> facultad -> carrera)
    - StatusSelect (multiselect con chips)
    - SearchInput (debounced)
    - SortSelect
    - ClearFiltersButton
  - SubjectGrid
    - SubjectCard (repeated)
      - StatusBadge (colored by status)
      - UnitsProgressBar
      - QuickActionButtons
    - LoadingSkeletons
    - EmptyState
  - Pagination

State:
  - URL search params for filters (useSearchParams)
  - React Query for data fetching with caching
  - Optimistic updates on status changes
```

---

### HU-011: Definir Prompt Maestro de Materia

**Como** ingeniero de sistemas
**Quiero** ingresar un prompt detallado que describa la materia
**Para** que el sistema pueda generar contenido teorico estructurado

#### Criterios de Aceptacion

```gherkin
Feature: Definir Prompt Maestro

  Scenario: Ingresar prompt maestro
    Given existe la materia "Programacion I" en estado "draft"
    When el ingeniero ingresa el prompt:
      """
      Materia: Programacion I
      Carrera: Ingenieria en Sistemas

      Objetivos:
      - Introducir conceptos fundamentales de programacion
      - Desarrollar pensamiento algoritmico
      - Dominar estructuras de control y datos basicas

      Programa Analitico:
      1. Introduccion a la programacion
      2. Variables y tipos de datos
      3. Estructuras de control
      4. Funciones y modularizacion
      5. Arrays y colecciones
      6. Introduccion a POO
      7. Archivos y persistencia
      8. Proyecto integrador

      Competencias a desarrollar:
      - Resolucion de problemas
      - Pensamiento logico
      - Trabajo en equipo
      """
    Then el prompt se guarda en la materia
    And el estado cambia a "prompt_defined"
    And se habilita el boton "Generar Contenido"

  Scenario: Validar longitud minima de prompt
    Given el ingeniero esta ingresando un prompt
    When el texto tiene menos de 100 caracteres
    Then el sistema muestra advertencia "El prompt es muy corto para generar contenido de calidad"
    And permite guardar pero con advertencia

  Scenario: Usar plantilla de prompt
    Given el ingeniero esta en la pantalla de prompt
    When selecciona "Usar plantilla"
    Then se carga un template con secciones sugeridas:
      | seccion                |
      | Objetivos generales    |
      | Programa analitico     |
      | Competencias           |
      | Bibliografia sugerida  |
      | Metodologia            |
    And puede completar cada seccion
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: PUT /api/v1/subjects/{subject_id}/prompt
Headers:
  Authorization: Bearer {engineer_token}

Request Body:
  master_prompt: str (min 100, max 50000, required)

Response 200:
  id: uuid
  name: str
  master_prompt: str
  status: "prompt_defined"
  updated_at: datetime

Validations:
  - Subject must exist
  - User must be engineer or admin
  - Prompt must be >= 100 chars
  - Subject status allows prompt update (draft or prompt_defined)

Side Effects:
  - Update subject.master_prompt
  - Update subject.status to "prompt_defined"
  - Invalidate subject cache
  - Log change in audit_log
```

**Frontend (React/Next.js)**:
```yaml
Page: /subjects/{id}/prompt

Components:
  - PromptEditor
    - RichTextEditor (markdown support)
    - CharacterCount
    - TemplateSelector
    - PreviewToggle (ver como quedaria formateado)
  - PromptTemplates
    - TemplateCard (title, description, preview)
    - ApplyTemplateButton
  - PromptTips
    - Collapsible section with best practices
  - SavePromptButton
    - Disabled if < 100 chars
    - Warning modal if < 500 chars
  - GenerateContentButton
    - Only visible if prompt defined
    - Confirmation modal with estimated time
```

---

## EP-04: Generacion de Contenido con IA

### HU-012: Generar Contenido Teorico por Unidad

**Como** ingeniero de sistemas
**Quiero** que el sistema genere contenido teorico para cada unidad a partir del prompt maestro
**Para** tener PDFs de teoria listos para los estudiantes

#### Criterios de Aceptacion

```gherkin
Feature: Generar Contenido Teorico

  Scenario: Iniciar generacion de contenido
    Given la materia tiene prompt definido
    And tiene 8 unidades
    When el ingeniero hace clic en "Generar Contenido"
    Then el sistema:
      | accion                                        |
      | Cambia estado a "generating"                  |
      | Dispara webhook a n8n                         |
      | Muestra barra de progreso                     |
      | Deshabilita boton de generar                  |
    And el proceso continua en background

  Scenario: Generacion exitosa
    Given el workflow de n8n termino exitosamente
    When n8n llama al callback del backend
    Then para cada unidad:
      | resultado                           |
      | Se guarda HTML del contenido        |
      | Se registra URL del PDF en Drive    |
      | Se actualiza estado de la unidad    |
    And el estado de la materia cambia a "content_ready"
    And el usuario recibe notificacion

  Scenario: Ver progreso de generacion
    Given la generacion esta en curso
    When el ingeniero ve el detalle de la materia
    Then ve:
      | unidad   | estado      | progreso |
      | Unidad 1 | completed   | PDF listo|
      | Unidad 2 | completed   | PDF listo|
      | Unidad 3 | processing  | 45%      |
      | Unidad 4 | pending     | -        |
      | ...      | pending     | -        |

  Scenario: Error en generacion
    Given ocurre un error durante la generacion
    When n8n reporta el error
    Then el estado cambia a "generation_failed"
    And se muestra el error al usuario
    And se permite reintentar
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/subjects/{subject_id}/generate-content
Headers:
  Authorization: Bearer {engineer_token}

Response 202:
  workflow_id: str
  message: "Content generation started"
  estimated_time_minutes: int

Logic:
  1. Validar estado de materia (debe ser prompt_defined o content_ready)
  2. Cambiar estado a "generating"
  3. Crear registro en workflows table
  4. Encolar Celery task: generate_content_task
  5. Retornar inmediatamente (async)

Celery Task:
  @celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
  def generate_content_task(self, subject_id: str, workflow_id: str):
      # 1. Obtener materia y prompt
      # 2. Llamar a n8n webhook con payload
      # 3. Esperar callback o poll status
      # 4. Manejar errores con retry

n8n Webhook Payload:
  {
    "workflow_id": "uuid",
    "subject_id": "uuid",
    "subject_name": "Programacion I",
    "master_prompt": "...",
    "num_units": 8,
    "units": [
      {"number": 1, "title": "Introduccion"},
      ...
    ],
    "callback_url": "https://api.domain/api/v1/webhooks/n8n/content-generated",
    "llm_config": {
      "provider": "openai",
      "model": "gpt-4o",
      "temperature": 0.7
    }
  }

---

Endpoint: POST /api/v1/webhooks/n8n/content-generated
(Called by n8n when content is ready)

Request Body:
  workflow_id: str
  status: "success" | "partial" | "failed"
  units: array of:
    number: int
    title: str
    html_content: str
    pdf_url: str
    drive_file_id: str
  errors: array of:
    unit_number: int
    error_message: str

Logic:
  1. Validar workflow_id existe y esta en progreso
  2. Para cada unidad exitosa:
     - Crear/actualizar content record
     - Actualizar unit status
  3. Actualizar workflow status
  4. Si todas las unidades OK: subject.status = "content_ready"
  5. Si hay errores parciales: subject.status = "content_partial"
  6. Notificar al usuario (WebSocket o email)
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE contents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL REFERENCES units(id) ON DELETE CASCADE,
    html_content TEXT,
    pdf_url VARCHAR(500),
    drive_file_id VARCHAR(100),
    word_count INTEGER,
    generated_at TIMESTAMP WITH TIME ZONE,
    llm_provider VARCHAR(50),
    llm_model VARCHAR(50),
    generation_time_seconds INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(unit_id)
);

CREATE TABLE workflows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subject_id UUID NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL, -- 'content_generation', 'question_generation', 'moodle_build'
    status VARCHAR(20) DEFAULT 'pending', -- pending, processing, completed, failed, cancelled
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    n8n_execution_id VARCHAR(100),
    progress_percent INTEGER DEFAULT 0,
    error_message TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_contents_unit ON contents(unit_id);
CREATE INDEX idx_workflows_subject ON workflows(subject_id);
CREATE INDEX idx_workflows_status ON workflows(status);
```

**Frontend (React/Next.js)**:
```yaml
Components:
  - GenerateContentButton
    - Disabled if not prompt_defined
    - Confirmation modal
    - Loading state during API call
  - GenerationProgress
    - Overall progress bar
    - Per-unit status list
    - Real-time updates via WebSocket
    - Cancel button (if supported)
  - ContentPreview
    - Tab per unit
    - HTML rendered content
    - PDF viewer (embedded or link)
    - Download button
  - GenerationErrorPanel
    - Error message display
    - Retry button
    - Contact support link

WebSocket:
  - Connect to ws://api/ws/workflows/{workflow_id}
  - Receive: { unit_number, status, progress, pdf_url }
  - Update UI in real-time
```

---

### HU-013: Previsualizar y Editar Contenido Generado

**Como** docente o ingeniero
**Quiero** previsualizar y poder editar el contenido generado por IA
**Para** asegurar la calidad y corregir errores antes de publicar

#### Criterios de Aceptacion

```gherkin
Feature: Previsualizar y Editar Contenido

  Scenario: Ver contenido de una unidad
    Given la unidad 1 tiene contenido generado
    When el usuario accede al detalle de la unidad
    Then ve:
      | elemento                    |
      | Titulo de la unidad         |
      | Contenido HTML renderizado  |
      | Link al PDF en Drive        |
      | Metadata (palabras, fecha)  |
      | Boton "Editar"              |

  Scenario: Editar contenido
    Given el usuario esta viendo el contenido de una unidad
    When hace clic en "Editar"
    Then se abre un editor de texto enriquecido
    And puede modificar el contenido HTML
    And ve preview en tiempo real

  Scenario: Guardar cambios
    Given el usuario edito el contenido
    When guarda los cambios
    Then el HTML se actualiza en la BD
    And se regenera el PDF automaticamente
    And se sube el nuevo PDF a Drive (reemplaza anterior)
    And se registra la edicion en historial

  Scenario: Regenerar contenido de una unidad
    Given el usuario no esta conforme con el contenido
    When hace clic en "Regenerar esta unidad"
    Then puede ajustar el prompt especifico para esa unidad
    And el sistema regenera solo esa unidad
    And el contenido anterior se guarda en historial
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: GET /api/v1/units/{unit_id}/content
Response 200:
  id: uuid
  unit_id: uuid
  unit_number: int
  unit_title: str
  html_content: str
  pdf_url: str
  word_count: int
  generated_at: datetime
  last_edited_at: datetime | None
  last_edited_by: str | None

---

Endpoint: PUT /api/v1/units/{unit_id}/content
Request Body:
  html_content: str (required)
  regenerate_pdf: bool (default true)

Response 200:
  id: uuid
  html_content: str
  pdf_url: str (new URL if regenerated)
  updated_at: datetime

Side Effects:
  - Update content.html_content
  - If regenerate_pdf:
    - Enqueue Celery task to convert HTML to PDF
    - Upload to Drive
    - Update pdf_url and drive_file_id
  - Create history record
  - Invalidate cache

---

Endpoint: POST /api/v1/units/{unit_id}/regenerate
Request Body:
  custom_prompt: str (optional, additional instructions)

Response 202:
  workflow_id: str
  message: "Regeneration started"
```

---

## EP-05: Generacion de Banco de Preguntas

### HU-014: Generar Preguntas Moodle por Unidad

**Como** ingeniero o docente
**Quiero** generar 20 preguntas por unidad en formato Moodle
**Para** tener evaluaciones listas para importar

#### Criterios de Aceptacion

```gherkin
Feature: Generar Banco de Preguntas

  Scenario: Generar preguntas para una unidad
    Given la unidad tiene contenido generado
    When el usuario hace clic en "Generar Preguntas"
    Then el sistema:
      | accion                               |
      | Envia contenido al LLM via n8n       |
      | Genera 20 preguntas variadas         |
      | Incluye multiple choice y V/F        |
      | Balancea por nivel de dificultad     |
      | Guarda en formato GIFT               |
      | Sube archivo a Drive                 |

  Scenario: Configurar generacion de preguntas
    Given el usuario va a generar preguntas
    When configura parametros:
      | parametro              | valor    |
      | cantidad               | 20       |
      | tipos                  | MC, TF   |
      | dificultad_facil       | 30%      |
      | dificultad_media       | 50%      |
      | dificultad_dificil     | 20%      |
      | formato                | GIFT     |
    Then las preguntas se generan segun configuracion

  Scenario: Previsualizar preguntas
    Given las preguntas fueron generadas
    When el usuario las previsualiza
    Then ve cada pregunta con:
      | elemento            |
      | Texto de la pregunta|
      | Opciones de respuesta|
      | Respuesta correcta  |
      | Nivel de dificultad |
      | Tipo de pregunta    |
    And puede editar individualmente

  Scenario: Exportar preguntas
    Given las preguntas estan listas
    When el usuario descarga el archivo
    Then obtiene archivo .gift listo para Moodle
    And el archivo sigue la sintaxis correcta
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/units/{unit_id}/generate-questions
Request Body:
  quantity: int (default 20, max 50)
  types: array of "multiple_choice" | "true_false" | "short_answer"
  difficulty_distribution:
    easy: int (percentage, default 30)
    medium: int (percentage, default 50)
    hard: int (percentage, default 20)
  format: "gift" | "xml" (default "gift")
  custom_instructions: str (optional)

Response 202:
  workflow_id: str
  message: "Question generation started"

---

Endpoint: POST /api/v1/webhooks/n8n/questions-generated
Request Body:
  workflow_id: str
  unit_id: str
  status: "success" | "failed"
  questions: array of:
    text: str
    type: str
    options: array of str (for MC)
    correct_answer: str | int
    difficulty: "easy" | "medium" | "hard"
    explanation: str (optional)
  gift_content: str
  gift_url: str
  drive_file_id: str

---

Endpoint: GET /api/v1/units/{unit_id}/questions
Response 200:
  id: uuid
  unit_id: uuid
  questions: array of Question
  gift_url: str
  xml_url: str | None
  generated_at: datetime

Endpoint: PUT /api/v1/units/{unit_id}/questions/{question_index}
Request Body:
  text: str
  options: array
  correct_answer: str | int
  difficulty: str

Response 200:
  updated question
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE question_banks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL REFERENCES units(id) ON DELETE CASCADE,
    questions JSONB NOT NULL, -- Array of question objects
    gift_content TEXT,
    xml_content TEXT,
    gift_url VARCHAR(500),
    xml_url VARCHAR(500),
    drive_file_id VARCHAR(100),
    total_questions INTEGER,
    generated_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(unit_id)
);

-- Question JSON structure:
-- {
--   "text": "...",
--   "type": "multiple_choice",
--   "options": ["A", "B", "C", "D"],
--   "correct_answer": 0,
--   "difficulty": "medium",
--   "explanation": "..."
-- }
```

**Frontend (React/Next.js)**:
```yaml
Components:
  - QuestionGeneratorConfig
    - QuantitySlider (5-50)
    - TypeCheckboxes (MC, TF, SA)
    - DifficultyDistributionSliders
    - FormatSelector (GIFT/XML)
    - CustomInstructionsTextarea
  - QuestionList
    - QuestionCard (expandable)
      - QuestionText
      - OptionsDisplay
      - CorrectAnswerIndicator
      - DifficultyBadge
      - EditButton
    - BulkActions (export, regenerate all)
  - QuestionEditor
    - Modal or slide-out panel
    - QuestionTextInput
    - OptionInputs (dynamic add/remove)
    - CorrectAnswerSelector
    - DifficultySelect
    - SaveButton, CancelButton
  - ExportButton
    - Download GIFT file
    - Copy to clipboard
    - Preview raw format
```

---

## EP-06: Recursos Multimedia (Human-in-the-Loop)

### HU-015: Preparar Paquete para NotebookLM

**Como** ingeniero
**Quiero** que el sistema prepare todo lo necesario para generar videos en NotebookLM
**Para** agilizar el proceso manual de creacion multimedia

#### Criterios de Aceptacion

```gherkin
Feature: Paquete NotebookLM

  Scenario: Preparar paquete para una unidad
    Given la unidad tiene contenido PDF generado
    When el ingeniero hace clic en "Preparar para NotebookLM"
    Then el sistema genera:
      | recurso                          |
      | Link directo al PDF en Drive     |
      | Guion sugerido para video        |
      | Prompt optimizado para NotebookLM|
      | Instrucciones paso a paso        |
    And muestra todo en un panel copiable

  Scenario: Registrar video generado
    Given el ingeniero genero el video en NotebookLM
    When pega la URL del video
    Then el sistema:
      | accion                           |
      | Valida que sea URL de Drive/YT   |
      | Guarda la URL en la unidad       |
      | Marca recurso "video" como listo |
      | Actualiza progreso de la materia |
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: GET /api/v1/units/{unit_id}/notebooklm-package
Response 200:
  unit_id: uuid
  unit_title: str
  pdf_url: str
  suggested_script: str
  notebooklm_prompt: str
  instructions: array of str

---

Endpoint: POST /api/v1/units/{unit_id}/resources
Request Body:
  type: "video" | "infographic" | "presentation" | "gamma_pdf"
  url: str (valid URL required)
  source: "notebooklm" | "gamma" | "canva" | "manual"
  title: str (optional)

Response 201:
  id: uuid
  unit_id: uuid
  type: str
  url: str
  source: str
  title: str
  created_at: datetime

---

Endpoint: GET /api/v1/units/{unit_id}/resources
Response 200:
  array of Resource
```

**Modelo de Base de Datos**:
```sql
CREATE TABLE resources (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL REFERENCES units(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL, -- video, infographic, presentation, gamma_pdf
    url VARCHAR(500) NOT NULL,
    drive_file_id VARCHAR(100),
    source VARCHAR(50), -- notebooklm, gamma, canva, manual
    title VARCHAR(200),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(unit_id, type)
);

CREATE INDEX idx_resources_unit ON resources(unit_id);
```

---

### HU-016: Preparar Contenido para Gamma

**Como** ingeniero
**Quiero** enviar el contenido de cada unidad a Gamma
**Para** obtener presentaciones profesionales con plantilla de la catedra

#### Criterios de Aceptacion

```gherkin
Feature: Integracion Gamma

  Scenario: Preparar contenido para Gamma
    Given la unidad tiene contenido HTML
    When el ingeniero prepara para Gamma
    Then el sistema genera:
      | recurso                          |
      | Contenido formateado para slides |
      | Estructura de presentacion       |
      | Notas para cada slide            |
    And permite copiar al portapapeles
    And da link directo a Gamma

  Scenario: Registrar PDF de Gamma
    Given el ingeniero creo la presentacion en Gamma
    When sube el PDF o pega la URL
    Then el sistema registra el recurso
    And lo asocia a la unidad
```

---

## EP-07: Integracion con Google Drive

### HU-017: Estructura Automatica de Carpetas

**Como** sistema
**Quiero** crear automaticamente la estructura de carpetas en Drive
**Para** mantener organizados todos los recursos de cada materia

#### Criterios de Aceptacion

```gherkin
Feature: Estructura de Carpetas Drive

  Scenario: Crear estructura al generar contenido
    Given se inicia generacion de contenido para "UTN/FRBA/K10/Programacion_I"
    When n8n procesa el workflow
    Then crea en Drive:
      """
      /Aula_AI/
        /UTN/
          /FRBA/
            /K10_Programacion_I_2025_1/
              /Unidad_1/
                teoria_U1.pdf
                preguntas_U1.gift
                video_U1.mp4 (placeholder)
                infografia_U1.png (placeholder)
                gamma_U1.pdf (placeholder)
              /Unidad_2/
                ...
              /metadata.json
      """

  Scenario: Obtener URLs de recursos
    Given existen archivos en Drive para la materia
    When el backend solicita los recursos de la unidad 1
    Then recibe:
      | recurso      | url                              |
      | pdf_teoria   | https://drive.google.com/file/d/...|
      | gift         | https://drive.google.com/file/d/...|
      | video        | null (si no existe)              |
```

#### Especificaciones Tecnicas

**n8n Workflow**:
```yaml
Workflow: create-drive-structure
Trigger: Webhook from backend

Steps:
  1. Parse payload (university, faculty, career, subject, units)
  2. Check if root folder exists (/Aula_AI)
  3. Create university folder if not exists
  4. Create faculty folder if not exists
  5. Create subject folder (with year/semester)
  6. For each unit:
     - Create unit folder
     - Create placeholder files or empty structure
  7. Create metadata.json with:
     - subject_id
     - created_at
     - structure version
  8. Return folder IDs and structure to callback
```

---

## EP-08: Construccion de Cursos Moodle

### HU-018: Construir Curso Completo en Moodle

**Como** ingeniero
**Quiero** que el sistema cree automaticamente el curso en Moodle
**Para** tener el aula virtual lista para publicar

#### Criterios de Aceptacion

```gherkin
Feature: Construccion Curso Moodle

  Scenario: Construir curso nuevo
    Given la materia tiene todos los recursos listos
    When el ingeniero hace clic en "Construir Curso Moodle"
    Then el sistema via n8n:
      | accion                                   |
      | Crea curso en Moodle (si no existe)      |
      | Crea seccion por cada unidad             |
      | Agrega pagina HTML con links a recursos  |
      | Importa cuestionarios desde GIFT         |
      | Configura estructura segun plantilla     |
    And al finalizar muestra link al curso

  Scenario: Actualizar curso existente
    Given la materia ya tiene curso en Moodle
    And se modifico contenido de la unidad 3
    When el ingeniero actualiza el curso
    Then el sistema:
      | accion                                |
      | Actualiza solo la seccion modificada  |
      | Mantiene el resto sin cambios         |
      | Registra version de actualizacion     |

  Scenario: Ver estado de construccion
    Given la construccion esta en progreso
    When el ingeniero revisa el estado
    Then ve:
      | paso                        | estado    |
      | Crear curso                 | completado|
      | Crear secciones             | completado|
      | Subir recursos Unidad 1     | en progreso|
      | Subir recursos Unidad 2     | pendiente |
      | Importar cuestionarios      | pendiente |
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: POST /api/v1/subjects/{subject_id}/build-moodle
Headers:
  Authorization: Bearer {engineer_token}

Request Body:
  course_category_id: int (Moodle category, optional)
  template_id: str (optional, use default if not provided)
  update_existing: bool (default false)

Response 202:
  workflow_id: str
  message: "Moodle course build started"

---

Endpoint: GET /api/v1/subjects/{subject_id}/moodle-status
Response 200:
  moodle_course_id: int | None
  moodle_course_url: str | None
  build_status: "not_built" | "building" | "built" | "failed"
  last_build_at: datetime | None
  last_build_workflow_id: str | None
  sections: array of:
    unit_number: int
    section_id: int | None
    status: str

---

Endpoint: POST /api/v1/webhooks/n8n/moodle-built
Request Body:
  workflow_id: str
  status: "success" | "partial" | "failed"
  moodle_course_id: int
  moodle_course_url: str
  sections_created: array
  quizzes_imported: array
  errors: array
```

**n8n Workflow**:
```yaml
Workflow: build-moodle-course
Trigger: Webhook from backend

Steps:
  1. Parse payload (subject_id, template, resources)
  2. Call Moodle WS: core_course_create_courses (if new)
  3. Call Moodle WS: core_course_update_courses (set format, sections)
  4. For each unit:
     a. Create section via Moodle WS
     b. Build HTML content with embedded links:
        - PDF teoria
        - Video (if available)
        - Infografia (if available)
        - PDF Gamma (if available)
     c. Create page resource via mod_page
     d. Import questions from GIFT file
     e. Create quiz via mod_quiz (optional)
  5. Return complete status to callback
```

**Moodle Web Services Required**:
```yaml
Functions:
  - core_course_create_courses
  - core_course_update_courses
  - core_course_get_contents
  - mod_page_create_page
  - mod_quiz_create_quiz
  - mod_quiz_add_questions
  - core_question_import_questions
  - core_files_upload

Token Permissions:
  - moodle/course:create
  - moodle/course:update
  - mod/page:addinstance
  - mod/quiz:addinstance
  - moodle/question:import
```

---

## EP-09: Dashboard y Monitoreo

### HU-019: Ver Estado General del Sistema

**Como** administrador o ingeniero
**Quiero** ver un dashboard con metricas del sistema
**Para** monitorear la salud y progreso general

#### Criterios de Aceptacion

```gherkin
Feature: Dashboard de Monitoreo

  Scenario: Ver metricas generales
    Given el usuario es administrador
    When accede al dashboard de administracion
    Then ve:
      | metrica                       | valor ejemplo |
      | Total materias                | 45            |
      | Materias publicadas           | 30            |
      | Materias en progreso          | 10            |
      | Workflows activos             | 3             |
      | Errores ultimas 24h           | 2             |
      | Uso de LLM (tokens)           | 1.2M          |

  Scenario: Ver logs de workflows
    Given existen workflows ejecutados
    When el admin ve el historial
    Then puede filtrar por:
      | filtro     |
      | Tipo       |
      | Estado     |
      | Fecha      |
      | Materia    |
    And ver detalles de cada ejecucion
```

---

### HU-020: Recibir Notificaciones

**Como** usuario
**Quiero** recibir notificaciones cuando completen procesos largos
**Para** no tener que estar monitoreando constantemente

#### Criterios de Aceptacion

```gherkin
Feature: Sistema de Notificaciones

  Scenario: Notificacion de generacion completada
    Given el ingeniero inicio generacion de contenido
    And el proceso toma 10 minutos
    When el proceso termina exitosamente
    Then el usuario recibe:
      | canal           | mensaje                                    |
      | In-app (toast)  | "Contenido generado para Programacion I"   |
      | Email (opcional)| Email con resumen y link                   |

  Scenario: Notificacion de error
    Given un workflow fallo
    When se detecta el error
    Then el usuario recibe:
      | canal    | mensaje                                   |
      | In-app   | "Error en generacion: [descripcion]"      |
      | Email    | Email con detalles tecnicos para soporte  |
```

---

## EP-10: Configuracion del Sistema

### HU-021: Configurar Integraciones

**Como** administrador
**Quiero** configurar las integraciones con servicios externos
**Para** que el sistema pueda comunicarse con n8n, Moodle, Drive, etc.

#### Criterios de Aceptacion

```gherkin
Feature: Configuracion de Integraciones

  Scenario: Configurar n8n
    Given el admin accede a configuracion
    When configura n8n con:
      | campo           | valor                      |
      | webhook_url     | https://n8n.domain/webhook |
      | api_key         | ****                       |
    Then el sistema valida la conexion
    And guarda la configuracion encriptada

  Scenario: Configurar Moodle
    Given el admin configura Moodle
    When ingresa:
      | campo      | valor                        |
      | url        | https://moodle.universidad.edu|
      | ws_token   | ****                          |
    Then el sistema verifica que los WS necesarios estan habilitados
    And muestra estado de cada funcion requerida

  Scenario: Configurar proveedor LLM
    Given el admin configura OpenAI
    When ingresa API key y selecciona modelo default
    Then el sistema verifica la key con una llamada de prueba
    And muestra creditos/cuota disponible
```

#### Especificaciones Tecnicas

**Backend (FastAPI)**:
```yaml
Endpoint: GET /api/v1/admin/integrations
Response 200:
  n8n:
    configured: bool
    webhook_url: str (masked)
    last_test: datetime
    status: "ok" | "error" | "not_tested"
  moodle:
    configured: bool
    url: str
    functions_available: array of str
    status: str
  google_drive:
    configured: bool
    service_account: str (email only)
    root_folder_id: str
    status: str
  llm:
    provider: str
    model: str
    status: str

---

Endpoint: PUT /api/v1/admin/integrations/{integration}
Request Body: varies by integration

Response 200:
  status: "ok" | "error"
  message: str
  details: object
```

---

### HU-022: Gestionar Plantillas de Curso

**Como** administrador
**Quiero** definir plantillas de estructura de curso Moodle
**Para** estandarizar como se arman los cursos

#### Criterios de Aceptacion

```gherkin
Feature: Plantillas de Curso

  Scenario: Crear plantilla
    Given el admin accede a plantillas
    When crea plantilla con:
      | elemento          | configuracion              |
      | nombre            | "Plantilla UTN Standard"   |
      | formato_curso     | topics                     |
      | secciones_extra   | ["Bienvenida", "Recursos"] |
      | estructura_unidad | [pagina, quiz, foro]       |
    Then la plantilla queda disponible para usar

  Scenario: Usar plantilla
    Given existe la plantilla "UTN Standard"
    When el ingeniero construye un curso
    Then puede seleccionar esa plantilla
    And el curso se arma siguiendo su estructura
```

---

## Notas de Implementacion

### Prioridades de Desarrollo

```
Fase 1 - MVP (Sprint 1-3):
  - HU-001 a HU-005: Autenticacion completa
  - HU-006 a HU-008: Estructura academica basica
  - HU-009 a HU-011: Gestion de materias y prompts

Fase 2 - Generacion IA (Sprint 4-6):
  - HU-012 a HU-013: Generacion de contenido
  - HU-014: Generacion de preguntas
  - HU-017: Integracion Drive

Fase 3 - Moodle Integration (Sprint 7-8):
  - HU-018: Construccion de cursos
  - HU-019 a HU-020: Monitoreo y notificaciones

Fase 4 - Polish (Sprint 9-10):
  - HU-015 a HU-016: Flujos semi-automaticos
  - HU-021 a HU-022: Configuracion avanzada
```

### Dependencias Entre Historias

```
HU-001 → HU-002 → HU-003 → HU-004 (Auth flow)
HU-006 → HU-007 → HU-008 → HU-009 (Academic structure)
HU-009 → HU-011 → HU-012 → HU-014 (Content generation flow)
HU-012 → HU-013 (Content preview/edit)
HU-014 → HU-018 (Questions → Moodle)
HU-017 → HU-012, HU-014, HU-018 (Drive is prerequisite)
```

### Consideraciones Tecnicas

1. **Concurrencia**: Usar Celery para todas las operaciones largas (generacion, uploads, Moodle sync)
2. **Cache**: Redis para sesiones, estados de workflow, y consultas frecuentes
3. **Idempotencia**: Todos los webhooks deben ser idempotentes (usar workflow_id como key)
4. **Retry Logic**: Implementar exponential backoff para llamadas a APIs externas
5. **Rate Limiting**: Respetar limites de OpenAI, Google Drive, Moodle
6. **Audit Log**: Registrar todas las acciones criticas para debugging y compliance

---

## Glosario

| Termino | Definicion |
|---------|------------|
| GIFT | Formato de texto para importar preguntas a Moodle |
| LLM | Large Language Model (GPT-4, Claude, Gemini) |
| n8n | Plataforma de automatizacion de workflows |
| Webhook | Endpoint HTTP que recibe notificaciones de eventos |
| Moodle WS | Web Services de Moodle para integracion via API |
| Human-in-the-loop | Proceso que requiere intervencion humana |

---

*Documento generado para interpretacion por sistemas de IA. Cada historia incluye criterios de aceptacion en formato Gherkin y especificaciones tecnicas detalladas para backend FastAPI y frontend React/Next.js.*
