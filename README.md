el ba# Aula AI - Plataforma de Generación Automatizada de Contenido Educativo

<p align="center">
  <img src="docs/images/logo.png" alt="Aula AI Logo" width="200"/>
</p>

<p align="center">
  <a href="#"><img src="https://img.shields.io/badge/Python-3.12+-blue.svg" alt="Python"></a>
  <a href="#"><img src="https://img.shields.io/badge/FastAPI-0.115+-green.svg" alt="FastAPI"></a>
  <a href="#"><img src="https://img.shields.io/badge/React-18+-61DAFB.svg" alt="React"></a>
  <a href="#"><img src="https://img.shields.io/badge/PostgreSQL-16+-336791.svg" alt="PostgreSQL"></a>
  <a href="#"><img src="https://img.shields.io/badge/Docker-Compose-2496ED.svg" alt="Docker"></a>
  <a href="#"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License"></a>
</p>

---

## Tabla de Contenidos

1. [Introducción](#1-introducción)
2. [Características Principales](#2-características-principales)
3. [Requisitos del Sistema](#3-requisitos-del-sistema)
4. [Instalación y Configuración](#4-instalación-y-configuración)
5. [Guía de Inicio Rápido](#5-guía-de-inicio-rápido)
6. [Manual de Usuario](#6-manual-de-usuario)
   - [6.1 Autenticación y Gestión de Cuenta](#61-autenticación-y-gestión-de-cuenta)
   - [6.2 Panel de Control (Dashboard)](#62-panel-de-control-dashboard)
   - [6.3 Gestión de Estructura Académica](#63-gestión-de-estructura-académica)
   - [6.4 Gestión de Materias](#64-gestión-de-materias)
   - [6.5 Generación de Contenido](#65-generación-de-contenido)
   - [6.6 Gestión de Workflows](#66-gestión-de-workflows)
7. [Roles y Permisos](#7-roles-y-permisos)
8. [Integraciones Externas](#8-integraciones-externas)
9. [API Reference](#9-api-reference)
10. [Arquitectura del Sistema](#10-arquitectura-del-sistema)
11. [Solución de Problemas](#11-solución-de-problemas)
12. [Contribución](#12-contribución)
13. [Licencia](#13-licencia)

---

## 1. Introducción

### ¿Qué es Aula AI?

**Aula AI** es una plataforma integral diseñada para automatizar la creación de contenido educativo universitario mediante inteligencia artificial. El sistema permite a docentes e ingenieros de sistemas generar de forma automatizada:

- **Tutoriales y Material Teórico**: Contenido estructurado con objetivos de aprendizaje, secciones, ejemplos y actividades.
- **Bancos de Preguntas**: Preguntas de opción múltiple en formato GIFT (compatible con Moodle).
- **Ejercicios de Programación**: Problemas prácticos con soluciones, hints y casos de prueba.
- **Guiones de Video**: Scripts listos para grabar videos educativos.
- **Cursos Completos para Moodle**: Integración directa para crear y publicar cursos.

### ¿Para quién está diseñado?

| Rol | Descripción |
|-----|-------------|
| **Administradores** | Gestionan la estructura académica (universidades, facultades, carreras) y usuarios del sistema. |
| **Ingenieros de Sistemas** | Crean materias, configuran prompts de generación y producen contenido educativo. |
| **Docentes** | Revisan y utilizan el contenido generado en sus clases. |

### Beneficios Clave

- ⏱️ **Ahorro de Tiempo**: Genera contenido completo en minutos, no en horas.
- 🎯 **Personalización**: Configura el nivel, estilo y enfoque pedagógico.
- 📚 **Consistencia**: Mantiene un estilo uniforme en todo el material.
- 🔄 **Iteración Rápida**: Regenera contenido hasta obtener el resultado deseado.
- 📤 **Exportación Directa**: PDFs, formato GIFT y cursos Moodle listos para usar.

---

## 2. Características Principales

### Generación de Contenido con IA

| Característica | Descripción |
|---------------|-------------|
| **Múltiples Proveedores LLM** | OpenAI (GPT-4o), Anthropic (Claude), Google (Gemini) |
| **Teoría Estructurada** | Objetivos, secciones, ejemplos, mini-actividades, reflexiones |
| **Preguntas MCQ** | Con retroalimentación, niveles de dificultad, exportación GIFT |
| **Ejercicios de Código** | Python, Java, JavaScript, C, C++, C#, Pseudocódigo |
| **Guiones de Video** | Configurables en duración, tono y enfoque |

### Gestión Académica Jerárquica

```
Universidad
└── Facultad
    └── Carrera
        └── Materia
            └── Unidades (1-N)
                ├── Contenido Teórico
                ├── Banco de Preguntas
                ├── Ejercicios
                └── Recursos Multimedia
```

### Integraciones

- **Google Drive**: Almacenamiento automático de PDFs y archivos generados.
- **Moodle LMS**: Creación directa de cursos, secciones y cuestionarios.
- **n8n**: Orquestación de workflows asíncronos.

### Características Técnicas

- ✅ Autenticación JWT con tokens de refresco seguros (httpOnly cookies)
- ✅ Procesamiento asíncrono con Celery
- ✅ Caché con Redis para rendimiento óptimo
- ✅ API RESTful documentada con OpenAPI/Swagger
- ✅ Interfaz responsiva (móvil, tablet, desktop)

---

## 3. Requisitos del Sistema

### Requisitos Mínimos

| Componente | Requisito |
|------------|-----------|
| **Sistema Operativo** | Windows 10/11, macOS 12+, Ubuntu 20.04+ |
| **Docker** | v24.0 o superior |
| **Docker Compose** | v2.20 o superior |
| **RAM** | 8 GB mínimo (16 GB recomendado) |
| **Almacenamiento** | 20 GB libres |
| **Conexión a Internet** | Requerida para APIs de LLM |

### Cuentas y Credenciales Necesarias

| Servicio | Propósito | Obligatorio |
|----------|-----------|-------------|
| **OpenAI / Anthropic / Google AI** | Generación de contenido | Sí (al menos uno) |
| **Google Cloud** | Almacenamiento en Drive | Opcional |
| **Moodle** | Publicación de cursos | Opcional |
| **n8n** | Workflows avanzados | Opcional |

---

## 4. Instalación y Configuración

### 4.1 Clonar el Repositorio

```bash
git clone https://github.com/tu-organizacion/aula-ai.git
cd aula-ai
```

### 4.2 Configurar Variables de Entorno

Copie el archivo de ejemplo y configure sus credenciales:

```bash
cp backend/.env.example backend/.env
```

Edite `backend/.env` con sus valores:

```ini
# =============================================================================
# APLICACIÓN
# =============================================================================
APP_NAME=aula-ai
APP_ENV=development
DEBUG=true
SECRET_KEY=tu-clave-secreta-minimo-32-caracteres

# =============================================================================
# BASE DE DATOS (PostgreSQL)
# =============================================================================
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=aula_db
POSTGRES_USER=aula_user
POSTGRES_PASSWORD=tu_contraseña_segura

# =============================================================================
# REDIS
# =============================================================================
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=tu_contraseña_redis

# =============================================================================
# AUTENTICACIÓN JWT
# =============================================================================
JWT_SECRET_KEY=tu-jwt-secret-minimo-32-caracteres
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# =============================================================================
# PROVEEDORES LLM (Configure al menos uno)
# =============================================================================
# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# Google Gemini
GEMINI_API_KEY=AIza...
GEMINI_MODEL=gemini-1.5-flash

# Proveedor por defecto: openai, anthropic, o gemini
DEFAULT_LLM_PROVIDER=gemini

# =============================================================================
# GOOGLE DRIVE (Opcional)
# =============================================================================
GOOGLE_SERVICE_ACCOUNT_FILE=/app/secrets/google-credentials.json
GOOGLE_DRIVE_ROOT_FOLDER_ID=id_de_carpeta_raiz

# =============================================================================
# MOODLE (Opcional)
# =============================================================================
MOODLE_BASE_URL=https://tu-moodle.edu
MOODLE_WS_TOKEN=token_de_web_services

# =============================================================================
# EMAIL SMTP (Opcional, para verificación de correo)
# =============================================================================
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_correo@gmail.com
SMTP_PASSWORD=contraseña_de_aplicacion
SMTP_FROM_EMAIL=noreply@aula-ai.com
SMTP_FROM_NAME=Aula AI
```

### 4.3 Iniciar los Servicios

```bash
cd backend

# Levantar todos los contenedores
docker compose up -d

# Verificar que los servicios están corriendo
docker compose ps

# Ejecutar migraciones de base de datos
docker compose exec api alembic upgrade head
```

### 4.4 Iniciar el Frontend

En una terminal separada:

```bash
cd frontend

# Instalar dependencias
npm install

# Iniciar servidor de desarrollo
npm run dev
```

### 4.5 Acceder a la Aplicación

| Servicio | URL |
|----------|-----|
| **Frontend** | http://localhost:3000 |
| **API Docs (Swagger)** | http://localhost:8000/docs |
| **API Docs (ReDoc)** | http://localhost:8000/redoc |
| **Flower (Monitor Celery)** | http://localhost:5555 |

---

## 5. Guía de Inicio Rápido

Siga estos pasos para crear su primer contenido educativo:

### Paso 1: Crear una Cuenta

1. Navegue a http://localhost:3000/register
2. Complete el formulario de registro:
   - Nombre y Apellido
   - Correo electrónico válido
   - Contraseña segura (mínimo 8 caracteres, mayúscula, minúscula, número y símbolo)
3. Haga clic en **"Registrarse"**
4. Verifique su correo electrónico si está configurado SMTP

### Paso 2: Crear Estructura Académica

1. Inicie sesión y navegue a **Académico** → **Estructura**
2. Cree una **Universidad** haciendo clic en "+ Nueva Universidad"
3. Seleccione la universidad y cree una **Facultad**
4. Seleccione la facultad y cree una **Carrera**

### Paso 3: Crear una Materia

1. Seleccione una carrera en el navegador académico
2. Haga clic en **"+ Nueva Materia"**
3. Complete los campos:
   - **Nombre**: Ej. "Programación I"
   - **Código**: Ej. "PROG1"
   - **Semestre**: 1-12
   - **Master Prompt**: Instrucciones para la IA sobre el estilo y contenido

**Ejemplo de Master Prompt:**
```
Esta materia es Programación I para estudiantes de primer año de Ingeniería en Sistemas.
El contenido debe ser accesible para principiantes sin experiencia previa.
Usar Python como lenguaje principal con ejemplos prácticos.
Enfoque didáctico con muchos ejemplos paso a paso.
Incluir buenas prácticas de programación desde el inicio.
```

### Paso 4: Configurar Unidades

1. Acceda al detalle de la materia
2. Haga clic en **"+ Agregar Unidad"**
3. Cree las unidades del curso:
   - Unidad 1: "Introducción a la Programación"
   - Unidad 2: "Variables y Tipos de Datos"
   - Unidad 3: "Estructuras de Control"
   - etc.

### Paso 5: Generar Contenido

**Opción A: Generación por Unidad (Manual)**
1. Vaya a **Generación** → **Generador**
2. Seleccione la materia en los selectores cascada
3. Para cada unidad, haga clic en los botones:
   - **"Generar Tutorial"** - Crea el contenido teórico
   - **"Generar Preguntas"** - Crea banco de MCQ
   - **"Generar Ejercicios"** - Crea problemas de programación

**Opción B: Asistente Guiado (Wizard)**
1. Vaya a **Generación** → **Asistente**
2. Siga los 6 pasos:
   - Paso 1: Seleccionar unidad
   - Paso 2: Configurar perfil pedagógico
   - Paso 3: Elegir productos a generar
   - Paso 4: Ajustar configuración detallada
   - Paso 5: Revisar y generar
   - Paso 6: Descargar resultados

### Paso 6: Descargar Contenido

Una vez generado:
- Los **PDFs de teoría** aparecen con icono de enlace externo
- Los **archivos GIFT** (preguntas) pueden importarse a Moodle
- Los **ejercicios** incluyen soluciones y casos de prueba

---

## 6. Manual de Usuario

### 6.1 Autenticación y Gestión de Cuenta

#### Inicio de Sesión

1. Acceda a http://localhost:3000/login
2. Ingrese su correo electrónico y contraseña
3. Haga clic en **"Iniciar Sesión"**

El sistema utiliza autenticación JWT con:
- **Token de acceso**: 30 minutos de validez
- **Token de refresco**: 7 días, almacenado de forma segura

#### Registro de Nueva Cuenta

1. Haga clic en **"¿No tienes cuenta? Regístrate"**
2. Complete todos los campos requeridos
3. La contraseña debe cumplir:
   - Mínimo 8 caracteres
   - Al menos una mayúscula
   - Al menos una minúscula
   - Al menos un número
   - Al menos un carácter especial (!@#$%^&*)

#### Recuperación de Contraseña

1. En la pantalla de login, haga clic en **"¿Olvidaste tu contraseña?"**
2. Ingrese su correo electrónico
3. Recibirá un enlace de recuperación (si SMTP está configurado)
4. Siga el enlace para establecer una nueva contraseña

#### Cerrar Sesión

1. Haga clic en su avatar/nombre en la esquina superior derecha
2. Seleccione **"Cerrar Sesión"**
3. Todos los tokens serán invalidados

---

### 6.2 Panel de Control (Dashboard)

El Dashboard es la pantalla principal tras iniciar sesión.

#### Elementos del Dashboard

**Tarjetas de Estadísticas** (fila superior):
| Tarjeta | Descripción |
|---------|-------------|
| Total de Materias | Cantidad de materias en el sistema |
| Contenido Generado | Unidades con teoría generada |
| Bancos de Preguntas | Unidades con MCQ generados |
| Workflows Activos | Tareas de generación en curso |

**Materias Recientes**:
- Lista las últimas 5 materias creadas o modificadas
- Muestra nombre, código y estado
- Acceso rápido al detalle de cada materia

**Workflows Recientes**:
- Muestra los últimos 5 procesos de generación
- Estados: Completado ✅ | En Progreso 🔄 | Error ❌ | Pendiente ⏳

---

### 6.3 Gestión de Estructura Académica

La estructura académica en Aula AI sigue una **jerarquía obligatoria** que debe crearse de forma secuencial:

```
Universidad → Facultad → Carrera → Materia → Unidades
```

> ⚠️ **Importante**: No puede crear una Facultad sin antes tener una Universidad. No puede crear una Carrera sin tener una Facultad. No puede crear una Materia sin tener una Carrera. No puede crear Unidades sin tener una Materia.

#### Navegador Académico

Acceda desde **Académico** → **Estructura** o `/academic`

Esta pantalla presenta 4 columnas interactivas en cascada:

```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│ Universidad │  Facultad   │   Carrera   │  Materias   │
├─────────────┼─────────────┼─────────────┼─────────────┤
│ [+ Nueva]   │ (bloqueado) │ (bloqueado) │ (bloqueado) │
│             │             │             │             │
│ ○ Univ A    │   vacío     │    vacío    │    vacío    │
│ ○ Univ B    │             │             │             │
└─────────────┴─────────────┴─────────────┴─────────────┘

Después de seleccionar "Univ A":

┌─────────────┬─────────────┬─────────────┬─────────────┐
│ Universidad │  Facultad   │   Carrera   │  Materias   │
├─────────────┼─────────────┼─────────────┼─────────────┤
│ [+ Nueva]   │ [+ Nueva]   │ (bloqueado) │ (bloqueado) │
│             │             │             │             │
│ ● Univ A    │ ○ Ingeniería│    vacío    │    vacío    │
│ ○ Univ B    │ ○ Ciencias  │             │             │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

**Funcionamiento en Cascada (Secuencial):**
1. Seleccione una **Universidad** → Se habilita crear/ver Facultades
2. Seleccione una **Facultad** → Se habilita crear/ver Carreras
3. Seleccione una **Carrera** → Se habilita crear/ver Materias
4. Las columnas siguientes permanecen bloqueadas hasta seleccionar el nivel anterior

**Acciones Disponibles:**
- **Crear**: Botón "+ Nueva" (solo habilitado si el nivel padre está seleccionado)
- **Editar**: Icono de lápiz ✏️ junto a cada elemento
- **Eliminar**: Icono de papelera 🗑️ (solo si no tiene elementos hijos)

---

#### Flujo Completo de Creación (Paso a Paso)

A continuación se describe el proceso completo para configurar una estructura académica desde cero:

##### Paso 1: Crear Universidad

1. Haga clic en **"+ Nueva Universidad"** (primera columna)
2. Complete el formulario:
   - **Nombre**: Nombre completo de la universidad (ej. "Universidad Nacional Autónoma de México")
   - **Código**: Abreviatura única (ej. "UNAM")
   - **País**: País de origen
   - **Descripción**: Información adicional (opcional)
3. Haga clic en **"Guardar"**
4. La universidad aparecerá en la lista

##### Paso 2: Crear Facultad (requiere Universidad)

1. **Seleccione la universidad** que acaba de crear en la primera columna
2. La columna de Facultades se habilitará
3. Haga clic en **"+ Nueva"** en la columna de Facultades
4. Complete:
   - **Nombre**: Nombre de la facultad (ej. "Facultad de Ingeniería")
   - **Código**: Abreviatura única dentro de la universidad (ej. "FI")
5. Haga clic en **"Guardar"**
6. La facultad aparecerá vinculada a la universidad seleccionada

##### Paso 3: Crear Carrera (requiere Facultad)

1. Con la universidad seleccionada, **seleccione la facultad** en la segunda columna
2. La columna de Carreras se habilitará
3. Haga clic en **"+ Nueva"** en la columna de Carreras
4. Complete:
   - **Nombre**: Nombre de la carrera (ej. "Ingeniería en Sistemas Computacionales")
   - **Código**: Abreviatura (ej. "ISC")
   - **Duración**: Años de duración (por defecto 5)
5. Haga clic en **"Guardar"**
6. La carrera quedará vinculada a la facultad y universidad seleccionadas

##### Paso 4: Crear Materia (requiere Carrera)

1. Con universidad y facultad seleccionadas, **seleccione la carrera** en la tercera columna
2. La columna de Materias se habilitará
3. Haga clic en **"+ Nueva"** en la columna de Materias
4. Complete el formulario de materia (ver sección 6.4 para detalles)
5. La materia quedará vinculada a la carrera seleccionada

##### Paso 5: Crear Unidades (requiere Materia)

1. Acceda al **detalle de la materia** haciendo clic en su nombre
2. En la pantalla de detalle, haga clic en **"+ Agregar Unidad"**
3. Cree las unidades del curso en orden:
   - Unidad 1: "Introducción y Conceptos Básicos"
   - Unidad 2: "Tema Principal 1"
   - Unidad 3: "Tema Principal 2"
   - etc.
4. Cada unidad quedará vinculada a la materia

---

#### Diagrama de Dependencias

```
┌─────────────────────────────────────────────────────────────────┐
│                     JERARQUÍA ACADÉMICA                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   UNIVERSIDAD (obligatorio primero)                              │
│        │                                                         │
│        ▼                                                         │
│   FACULTAD (requiere universidad padre)                          │
│        │                                                         │
│        ▼                                                         │
│   CARRERA (requiere facultad padre)                              │
│        │                                                         │
│        ▼                                                         │
│   MATERIA (requiere carrera padre)                               │
│        │                                                         │
│        ▼                                                         │
│   UNIDADES (requiere materia padre)                              │
│        │                                                         │
│        ▼                                                         │
│   CONTENIDO GENERADO (teoría, ejercicios, preguntas, video)      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

#### Ejemplo Práctico Completo

Supongamos que queremos configurar el curso "Programación I" para la carrera de Ingeniería en Sistemas:

| Paso | Nivel | Datos a Ingresar |
|------|-------|------------------|
| 1 | Universidad | Nombre: "Universidad Tecnológica Nacional", Código: "UTN", País: "Argentina" |
| 2 | Facultad | Nombre: "Facultad Regional Buenos Aires", Código: "FRBA" |
| 3 | Carrera | Nombre: "Ingeniería en Sistemas de Información", Código: "ISI", Duración: 5 años |
| 4 | Materia | Nombre: "Programación I", Código: "PROG1", Semestre: 1 |
| 5 | Unidad 1 | "Introducción a la Programación y Algoritmos" |
| 6 | Unidad 2 | "Variables, Tipos de Datos y Operadores" |
| 7 | Unidad 3 | "Estructuras de Control: Condicionales" |
| 8 | Unidad 4 | "Estructuras de Control: Bucles" |
| 9 | Unidad 5 | "Funciones y Modularización" |
| 10 | Unidad 6 | "Estructuras de Datos: Listas y Arreglos" |

Una vez completada esta estructura, puede proceder a generar contenido para cada unidad.

---

### 6.4 Gestión de Materias

#### Listado de Materias

Acceda desde **Académico** → **Materias** o `/subjects`

**Características:**
- Búsqueda en tiempo real por nombre o código
- Filtrado por estado (Borrador, En Progreso, Completado, Publicado)
- Vista en tarjetas (cards) con información resumida
- Paginación para grandes cantidades

**Estados de una Materia:**

| Estado | Descripción | Color |
|--------|-------------|-------|
| Borrador | Recién creada, sin contenido | Gris |
| En Progreso | Generando contenido | Amarillo |
| Completado | Contenido listo | Verde |
| Publicado | Curso creado en Moodle | Azul |

#### Crear Nueva Materia

1. Haga clic en **"+ Nueva Materia"**
2. Complete el formulario:

| Campo | Descripción | Validación |
|-------|-------------|------------|
| **Nombre** | Nombre completo de la materia | Mínimo 3 caracteres |
| **Código** | Identificador único | Mínimo 2 caracteres, se convierte a mayúsculas |
| **Carrera** | Carrera a la que pertenece | Requerido |
| **Semestre** | Semestre del plan de estudios | 1-12 |
| **Créditos** | Créditos académicos | 1-20 |
| **Master Prompt** | Instrucciones para la IA | Opcional pero recomendado |

3. Haga clic en **"Crear Materia"**

#### Detalle de Materia

La pantalla de detalle muestra toda la información y permite gestionar unidades:

**Panel Izquierdo:**
- Información general (nombre, código, semestre, créditos)
- Botón "Editar" para modificar datos
- Lista de unidades con estado de cada una

**Panel Derecho:**
- **Acciones Rápidas**:
  - "Generar Todo el Contenido" - Genera teoría para todas las unidades
  - "Generar Todas las Preguntas" - Genera MCQ para todas las unidades
- **Master Prompt**: Muestra y permite editar el prompt maestro
- **Estadísticas**: Progreso de generación por tipo de contenido

#### Gestión de Unidades

**Crear Unidad:**
1. En el detalle de materia, haga clic en **"+ Agregar Unidad"**
2. Complete:
   - **Título**: Nombre de la unidad
   - **Descripción**: Resumen del contenido (opcional)
3. El número de orden se asigna automáticamente

**Editar Unidad:**
1. Haga clic en el menú (⋮) junto a la unidad
2. Seleccione **"Editar"**
3. Modifique título o descripción
4. Guarde los cambios

**Eliminar Unidad:**
1. Haga clic en el menú (⋮) junto a la unidad
2. Seleccione **"Eliminar"**
3. Confirme la eliminación

⚠️ **Advertencia**: Eliminar una unidad elimina también todo su contenido generado.

---

### 6.5 Generación de Contenido

Aula AI ofrece dos modos de generación:

#### Modo Manual (Generador)

Acceda desde **Generación** → **Generador** o `/generator`

**Paso 1: Seleccionar Materia**
1. Seleccione Universidad en el primer dropdown
2. Seleccione Facultad (se habilita al seleccionar universidad)
3. Seleccione Carrera (se habilita al seleccionar facultad)
4. Seleccione Materia (se habilita al seleccionar carrera)

**Paso 2: Revisar Información**
- Se muestra la información de la materia seleccionada
- Se lista el Master Prompt configurado
- Se muestran las unidades disponibles

**Paso 3: Generar por Unidad**

Para cada unidad, dispone de 3 botones:

| Botón | Función | Requisitos |
|-------|---------|------------|
| **Generar Tutorial** | Crea contenido teórico estructurado | Master Prompt configurado |
| **Generar Preguntas** | Crea banco de MCQ (10-30 preguntas) | Contenido teórico generado |
| **Generar Ejercicios** | Crea ejercicios de programación | Contenido teórico generado |

**Generación Masiva:**
- **"Todos los Tutoriales"**: Genera teoría para todas las unidades
- **"Todas las Preguntas"**: Genera MCQ para todas las unidades
- **"Todos los Ejercicios"**: Genera ejercicios para todas las unidades

#### Modo Asistente (Wizard)

Acceda desde **Generación** → **Asistente** o `/generator/wizard`

El asistente guía paso a paso con mayor control sobre los parámetros:

**Paso 1: Seleccionar Unidad**
- Navegación cascada igual que el modo manual
- Selección visual de la unidad específica
- Muestra resumen de la unidad seleccionada

**Paso 2: Perfil Pedagógico**

| Parámetro | Opciones | Descripción |
|-----------|----------|-------------|
| **Nivel de Explicación** | Básico / Intermedio / Avanzado | Complejidad del vocabulario |
| **Enfoque Pedagógico** | Paso a paso / Teórico / Prep. Examen | Estructura del contenido |
| **Tipo de Contenido** | Teórico / Programación / Mixto | Inclusión de código |
| **Lenguaje de Programación** | Python, Java, JS, C, C++, C#, Pseudocódigo | Si aplica |
| **Estilo de Teoría** | Formal / Didáctico / Ejemplos | Tono del contenido |
| **Extensión** | 5-30 páginas | Longitud aproximada |

**Paso 3: Productos a Generar**

Seleccione uno o más productos:
- ☑️ **Teoría/Tutorial**: Material teórico completo
- ☑️ **Ejercicios de Programación**: Problemas prácticos
- ☑️ **Preguntas Múltiple Opción**: Banco de MCQ
- ☑️ **Guion de Video**: Script para video educativo

**Paso 4: Ajustes Detallados**

*Para Ejercicios:*
| Parámetro | Rango | Descripción |
|-----------|-------|-------------|
| Cantidad | 5-50 | Número de ejercicios |
| Tipo | Conceptuales / Código / Mixto | Enfoque |
| Dificultad | 1-3 | Nivel de complejidad |
| Soluciones | Sí / Pistas / No | Incluir respuestas |

*Para Preguntas MCQ:*
| Parámetro | Opciones | Descripción |
|-----------|----------|-------------|
| Cantidad | 5-30 | Número de preguntas |
| Destino | Moodle / Google Forms / Papel | Formato de exportación |
| Justificación | Sí / No | Incluir explicación de respuesta correcta |

*Para Video:*
| Parámetro | Rango/Opciones | Descripción |
|-----------|----------------|-------------|
| Duración | 3-20 minutos | Largo del video |
| Tono | Formal / Cercano / Motivacional | Estilo de narración |
| Enfoque | Conceptual / Práctico / Repaso | Propósito del video |

**Paso 5: Vista Previa**
- Resumen completo de la configuración
- Botón **"Iniciar Generación"** para comenzar el proceso

**Paso 6: Resultados**
- Indicador de progreso durante la generación
- Una vez completado:
  - Botón **"Descargar Todo (ZIP)"** para obtener todos los archivos
  - Enlace para ver en el generador manual

#### Contenido Generado

**Tutorial/Teoría:**
- Formato: Markdown y PDF
- Estructura:
  - Objetivos de aprendizaje
  - Secciones temáticas
  - Ejemplos aplicados
  - Mini-actividades de autoevaluación
  - Preguntas de reflexión
  - Resumen

**Banco de Preguntas:**
- Formato: GIFT (importable a Moodle)
- Incluye:
  - Pregunta (stem)
  - 4 opciones de respuesta
  - Respuesta correcta marcada
  - Retroalimentación
  - Nivel de dificultad (básico/intermedio/avanzado)

**Ejercicios:**
- Formato: PDF
- Incluye:
  - Enunciado del problema
  - Ejemplos de entrada/salida
  - Hints/pistas
  - Solución completa (opcional)
  - Temas cubiertos

---

### 6.6 Gestión de Workflows

Los workflows representan tareas de generación asíncronas.

#### Ver Workflows

Acceda desde **Generación** → **Workflows** o `/workflows`

**Información mostrada:**
| Campo | Descripción |
|-------|-------------|
| Tipo | content_generation, question_generation, exercise_generation, moodle_build |
| Estado | Pendiente, En Cola, Procesando, Completado, Fallido, Cancelado |
| Materia | Materia asociada |
| Progreso | Barra de progreso 0-100% |
| Iniciado | Fecha y hora de inicio |
| Completado | Fecha y hora de finalización |

**Estados de Workflow:**

| Estado | Icono | Descripción |
|--------|-------|-------------|
| Pendiente | ⏳ | En espera de procesamiento |
| En Cola | 📋 | Enviado a la cola de Celery |
| Procesando | 🔄 | Ejecutándose actualmente |
| Completado | ✅ | Finalizado exitosamente |
| Fallido | ❌ | Error durante la ejecución |
| Cancelado | 🚫 | Cancelado por el usuario |

#### Reintentar Workflow Fallido

1. Localice el workflow con estado "Fallido"
2. Haga clic en el botón **"Reintentar"**
3. El workflow se reencola para nuevo procesamiento

---

## 7. Roles y Permisos

### Matriz de Permisos

| Funcionalidad | Admin | Engineer | Teacher |
|--------------|:-----:|:--------:|:-------:|
| **Dashboard** | ✅ | ✅ | ✅ |
| **Ver estructura académica** | ✅ | ✅ | ✅ |
| **Crear/editar universidades** | ✅ | ❌ | ❌ |
| **Crear/editar facultades** | ✅ | ✅ | ❌ |
| **Crear/editar carreras** | ✅ | ✅ | ❌ |
| **Ver materias** | ✅ | ✅ | ✅ |
| **Crear/editar materias** | ✅ | ✅ | ❌ |
| **Eliminar materias** | ✅ | ✅ | ❌ |
| **Generar contenido** | ✅ | ✅ | ❌ |
| **Ver contenido generado** | ✅ | ✅ | ✅ |
| **Editar contenido generado** | ✅ | ✅ | ❌ |
| **Gestionar usuarios** | ✅ | ❌ | ❌ |
| **Cambiar roles** | ✅ | ❌ | ❌ |
| **Configuración del sistema** | ✅ | ❌ | ❌ |
| **Construir curso Moodle** | ✅ | ✅ | ❌ |

### Descripción de Roles

**Administrador (admin)**
- Acceso completo a todas las funcionalidades
- Gestiona la estructura académica completa
- Administra usuarios y asigna roles
- Configura integraciones externas

**Ingeniero de Sistemas (engineer)**
- Crea y gestiona materias y unidades
- Configura prompts de generación
- Ejecuta generación de contenido
- Monitorea workflows
- No puede gestionar usuarios ni universidades

**Docente (teacher)**
- Acceso de solo lectura
- Visualiza materias asignadas
- Descarga contenido generado
- Puede revisar y comentar (futuro)

---

## 8. Integraciones Externas

### 8.1 Proveedores de LLM

Aula AI soporta múltiples proveedores de inteligencia artificial:

#### OpenAI (GPT-4)

**Configuración:**
```ini
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
```

**Modelos disponibles:**
- `gpt-4o` (recomendado)
- `gpt-4-turbo`
- `gpt-3.5-turbo`

**Características:**
- Excelente para contenido estructurado
- Buena calidad en español
- Soporte para JSON schema

#### Anthropic (Claude)

**Configuración:**
```ini
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

**Modelos disponibles:**
- `claude-3-5-sonnet-20241022` (recomendado)
- `claude-3-opus-20240229`
- `claude-3-haiku-20240307`

**Características:**
- Excelente seguimiento de instrucciones
- Muy bueno para contenido educativo
- Respuestas más largas y detalladas

#### Google Gemini

**Configuración:**
```ini
GEMINI_API_KEY=AIza...
GEMINI_MODEL=gemini-1.5-flash
```

**Modelos disponibles:**
- `gemini-1.5-flash` (rápido y económico)
- `gemini-1.5-pro` (más capaz)

**Características:**
- Buena relación costo/rendimiento
- Procesamiento rápido
- Ideal para generación masiva

### 8.2 Google Drive

**Propósito:** Almacenamiento de archivos generados (PDFs, GIFT, etc.)

**Configuración:**
1. Cree un proyecto en Google Cloud Console
2. Habilite la API de Google Drive
3. Cree una cuenta de servicio
4. Descargue el archivo de credenciales JSON
5. Configure las variables:

```ini
GOOGLE_SERVICE_ACCOUNT_FILE=/app/secrets/google-credentials.json
GOOGLE_DRIVE_ROOT_FOLDER_ID=id_de_carpeta
```

**Estructura de carpetas creada:**
```
Carpeta Raíz/
└── [Materia ID]/
    └── [Unidad ID]/
        ├── contenido.pdf
        ├── preguntas.gift
        └── ejercicios.pdf
```

### 8.3 Moodle LMS

**Propósito:** Creación automática de cursos

**Configuración:**
1. En Moodle, habilite Web Services
2. Cree un token de servicio web
3. Asigne permisos necesarios al token
4. Configure las variables:

```ini
MOODLE_BASE_URL=https://tu-moodle.edu
MOODLE_WS_TOKEN=token_generado
```

**Funciones utilizadas:**
- `core_course_create_courses` - Crear curso
- `core_course_update_courses` - Actualizar curso
- `local_wsmoodle_create_section` - Crear secciones
- `mod_page_add_page` - Agregar recursos
- `qtype_import_questions` - Importar preguntas

### 8.4 n8n (Workflows)

**Propósito:** Orquestación de workflows complejos

**Configuración:**
```ini
N8N_WEBHOOK_BASE_URL=https://n8n.tudominio.com/webhook
N8N_API_KEY=api_key
N8N_WEBHOOK_SECRET=secreto_para_firmas_hmac
```

**Workflows disponibles:**
- Generación de contenido con conversión a PDF
- Generación de preguntas con exportación GIFT
- Construcción de curso Moodle completo

---

## 9. API Reference

La API REST está documentada con OpenAPI/Swagger.

**Acceso a documentación interactiva:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Endpoints Principales

#### Autenticación
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Registrar usuario |
| POST | `/api/v1/auth/login` | Iniciar sesión |
| POST | `/api/v1/auth/refresh` | Refrescar token |
| POST | `/api/v1/auth/logout` | Cerrar sesión |
| GET | `/api/v1/auth/me` | Usuario actual |

#### Estructura Académica
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/universities` | Listar universidades |
| POST | `/api/v1/universities` | Crear universidad |
| GET | `/api/v1/universities/{id}/faculties` | Listar facultades |
| GET | `/api/v1/universities/{uid}/faculties/{fid}/careers` | Listar carreras |

#### Materias y Unidades
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/subjects` | Listar materias |
| POST | `/api/v1/subjects` | Crear materia |
| GET | `/api/v1/subjects/{id}` | Detalle de materia |
| PUT | `/api/v1/subjects/{id}` | Actualizar materia |
| DELETE | `/api/v1/subjects/{id}` | Eliminar materia |

#### Generación de Contenido
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/units/{id}/generate/theory` | Generar teoría |
| POST | `/api/v1/units/{id}/generate/exercises` | Generar ejercicios |
| POST | `/api/v1/units/{id}/generate/mcq` | Generar preguntas |
| POST | `/api/v1/units/{id}/generate/video-script` | Generar guion |
| GET | `/api/v1/units/{id}/artifacts` | Obtener artefactos |

#### Workflows
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/v1/workflows` | Listar workflows |
| GET | `/api/v1/workflows/{id}` | Detalle de workflow |
| POST | `/api/v1/workflows/{id}/retry` | Reintentar workflow |

---

## 10. Arquitectura del Sistema

### Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           FRONTEND (React + TypeScript)                       │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │Dashboard│ │Académico│ │Materias │ │Generador│ │Workflows│ │ Admin   │   │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘   │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │ REST API + JWT
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND (FastAPI + Python)                          │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                         API Layer (Endpoints)                         │    │
│  │  auth.py │ subjects.py │ units.py │ generation.py │ workflows.py    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      Domain Layer (Servicios)                         │    │
│  │  AuthService │ SubjectService │ ContentService │ WorkflowService    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                   Infrastructure (Adaptadores)                        │    │
│  │  Repositories │ LLM Clients │ Cache │ External APIs                  │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
└───────────────────────────────┬─────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│  PostgreSQL   │       │     Redis     │       │    Celery     │
│   (Datos)     │       │ (Cache/Queue) │       │   (Workers)   │
└───────────────┘       └───────────────┘       └───────┬───────┘
                                                        │
                    ┌───────────────────────────────────┼───────────────────┐
                    ▼                                   ▼                   ▼
            ┌───────────────┐               ┌───────────────┐       ┌───────────────┐
            │ LLM Providers │               │  Google Drive │       │    Moodle     │
            │ OpenAI/Claude │               │     API       │       │   Web Svc     │
            │    /Gemini    │               │               │       │               │
            └───────────────┘               └───────────────┘       └───────────────┘
```

### Stack Tecnológico

**Backend:**
| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| Python | 3.12+ | Lenguaje principal |
| FastAPI | 0.115+ | Framework API |
| SQLAlchemy | 2.0+ | ORM asíncrono |
| Pydantic | 2.0+ | Validación |
| Celery | 5.4+ | Tareas asíncronas |
| Redis | 7+ | Cache y broker |
| PostgreSQL | 16+ | Base de datos |

**Frontend:**
| Tecnología | Versión | Propósito |
|------------|---------|-----------|
| React | 18+ | Framework UI |
| TypeScript | 5+ | Tipado estático |
| Vite | 6+ | Build tool |
| TanStack Query | 5+ | Data fetching |
| Zustand | 4+ | Estado global |
| Tailwind CSS | 3+ | Estilos |

---

## 11. Solución de Problemas

### Problemas Comunes

#### El contenedor de la API no inicia

**Síntoma:** `docker compose up` falla o el contenedor reinicia constantemente.

**Soluciones:**
1. Verifique que las variables de entorno estén correctamente configuradas:
   ```bash
   docker compose exec api env | grep POSTGRES
   ```
2. Verifique que PostgreSQL esté accesible:
   ```bash
   docker compose exec api python -c "from app.infrastructure.database.session import engine; print('OK')"
   ```
3. Revise los logs:
   ```bash
   docker compose logs api
   ```

#### Error de conexión a la base de datos

**Síntoma:** "Connection refused" o "could not connect to server"

**Soluciones:**
1. Verifique que el contenedor de PostgreSQL esté corriendo:
   ```bash
   docker compose ps postgres
   ```
2. Verifique credenciales en `.env`
3. Espere a que PostgreSQL esté listo antes de iniciar la API

#### La generación de contenido falla

**Síntoma:** Workflow queda en "Fallido" o "Error"

**Soluciones:**
1. Verifique que la API key del LLM esté configurada:
   ```bash
   docker compose exec api env | grep API_KEY
   ```
2. Verifique que el proveedor LLM esté accesible
3. Revise los logs del worker de Celery:
   ```bash
   docker compose logs worker
   ```
4. Verifique que el Master Prompt esté configurado para la materia

#### El frontend no carga datos

**Síntoma:** Pantallas en blanco o errores de red

**Soluciones:**
1. Verifique que la API esté corriendo:
   ```bash
   curl http://localhost:8000/health
   ```
2. Verifique la configuración de CORS en el backend
3. Revise la consola del navegador (F12) para errores
4. Verifique que el proxy de Vite esté configurado

#### Error "Token expirado" constante

**Síntoma:** La aplicación pide iniciar sesión repetidamente

**Soluciones:**
1. Verifique que Redis esté corriendo:
   ```bash
   docker compose ps redis
   ```
2. Limpie cookies y localStorage del navegador
3. Verifique que `JWT_SECRET_KEY` sea consistente

### Comandos de Diagnóstico

```bash
# Ver estado de todos los servicios
docker compose ps

# Ver logs de un servicio específico
docker compose logs -f api
docker compose logs -f worker
docker compose logs -f postgres

# Acceder al shell del contenedor API
docker compose exec api bash

# Ejecutar migraciones pendientes
docker compose exec api alembic upgrade head

# Verificar conexión a Redis
docker compose exec api python -c "import redis; r=redis.from_url('redis://redis:6379/0'); print(r.ping())"

# Verificar tareas de Celery activas
docker compose exec worker celery -A app.infrastructure.celery.app inspect active

# Reiniciar un servicio específico
docker compose restart api
```

---

## 12. Contribución

### Cómo Contribuir

1. **Fork** del repositorio
2. Cree una rama para su feature:
   ```bash
   git checkout -b feature/nueva-funcionalidad
   ```
3. Realice sus cambios siguiendo las convenciones
4. Ejecute tests:
   ```bash
   docker compose exec api pytest
   ```
5. Commit con mensaje descriptivo:
   ```bash
   git commit -m "feat: agregar nueva funcionalidad X"
   ```
6. Push a su fork:
   ```bash
   git push origin feature/nueva-funcionalidad
   ```
7. Abra un **Pull Request**

### Convenciones de Código

**Commits:** Conventional Commits
- `feat:` Nueva funcionalidad
- `fix:` Corrección de bug
- `docs:` Documentación
- `refactor:` Refactorización
- `test:` Tests
- `chore:` Tareas de mantenimiento

**Python:**
- PEP 8
- Formatter: Black
- Linter: Ruff
- Type hints obligatorios

**TypeScript:**
- ESLint + Prettier
- Tipos explícitos
- Componentes funcionales

### Ejecutar Tests

```bash
# Todos los tests
docker compose exec api pytest

# Solo tests unitarios
docker compose exec api pytest tests/unit

# Con cobertura
docker compose exec api pytest --cov=app --cov-report=html

# Tests específicos
docker compose exec api pytest -k "test_nombre"
```

---

## 13. Licencia

Este proyecto está licenciado bajo la **Licencia MIT**.

```
MIT License

Copyright (c) 2024 Aula AI

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  <strong>Aula AI</strong> - Transformando la educación con inteligencia artificial
</p>

<p align="center">
  <a href="https://github.com/tu-organizacion/aula-ai/issues">Reportar Bug</a> •
  <a href="https://github.com/tu-organizacion/aula-ai/issues">Solicitar Feature</a> •
  <a href="https://github.com/tu-organizacion/aula-ai/discussions">Discusiones</a>
</p>