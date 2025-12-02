# Plan de Refactorizacion - Aula AI

## Basado en: criterios2

---

## 1. CAMBIOS EN EL MODELO DE DATOS

### 1.1 Nueva tabla: `unit_profiles` (Perfil IA de la Unidad)

```sql
CREATE TABLE unit_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL UNIQUE REFERENCES units(id) ON DELETE CASCADE,

    -- Configuracion pedagogica
    explanation_style VARCHAR(20) NOT NULL DEFAULT 'intermediate',  -- basic, intermediate, advanced
    pedagogical_approach VARCHAR(30) NOT NULL DEFAULT 'step_by_step',  -- step_by_step, theoretical, exam_prep
    programming_language VARCHAR(20),  -- python, java, javascript, etc (nullable si no aplica)
    content_type VARCHAR(20) NOT NULL DEFAULT 'mixed',  -- programming, theoretical, mixed

    -- Configuracion de generacion
    theory_depth VARCHAR(20) DEFAULT 'intermediate',  -- basic, intermediate, advanced
    theory_extension INTEGER DEFAULT 10,  -- paginas objetivo (5, 10, 15, 20)
    theory_style VARCHAR(30) DEFAULT 'didactic',  -- formal, didactic, examples_focused

    exercise_count INTEGER DEFAULT 20,
    exercise_types VARCHAR(20) DEFAULT 'mixed',  -- conceptual, coding, mixed
    exercise_difficulty INTEGER DEFAULT 2,  -- 1-3
    include_solutions VARCHAR(20) DEFAULT 'hints',  -- yes, no, hints

    mcq_count INTEGER DEFAULT 15,
    mcq_destination VARCHAR(20) DEFAULT 'moodle',  -- google_forms, moodle, paper
    mcq_include_justification BOOLEAN DEFAULT true,

    video_duration INTEGER DEFAULT 5,  -- minutos (3, 5, 10)
    video_tone VARCHAR(20) DEFAULT 'approachable',  -- formal, approachable, motivational
    video_focus VARCHAR(30) DEFAULT 'conceptual',  -- conceptual, practical, review

    -- Prompt personalizado (modo avanzado)
    custom_prompt_base TEXT,
    custom_instructions TEXT,

    -- Plantilla asociada (opcional)
    template_id UUID REFERENCES prompt_templates(id),

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### 1.2 Nueva tabla: `prompt_templates` (Plantillas reutilizables)

```sql
CREATE TABLE prompt_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(100) NOT NULL,
    description TEXT,

    -- Scope de la plantilla
    subject_id UUID REFERENCES subjects(id),  -- Si es especifica de una materia
    career_id UUID REFERENCES careers(id),    -- Si es de una carrera
    is_global BOOLEAN DEFAULT false,          -- Si es plantilla global del sistema

    -- Configuracion por defecto
    explanation_style VARCHAR(20) DEFAULT 'intermediate',
    pedagogical_approach VARCHAR(30) DEFAULT 'step_by_step',
    content_type VARCHAR(20) DEFAULT 'mixed',

    -- Prompts base por tipo de artefacto
    theory_prompt_base TEXT,
    exercises_prompt_base TEXT,
    mcq_prompt_base TEXT,
    video_script_prompt_base TEXT,

    -- Restricciones/instrucciones especiales
    special_instructions TEXT,  -- ej: "No uses analogias deportivas"

    created_by UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### 1.3 Nueva tabla: `generation_history` (Historial de versiones)

```sql
CREATE TABLE generation_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL REFERENCES units(id) ON DELETE CASCADE,

    artifact_type VARCHAR(20) NOT NULL,  -- theory, exercises, mcq, video_script
    version INTEGER NOT NULL DEFAULT 1,

    -- Contenido generado
    content_snapshot JSONB NOT NULL,  -- Copia del contenido en ese momento

    -- Trazabilidad
    llm_provider VARCHAR(20) NOT NULL,  -- openai, anthropic, google
    llm_model VARCHAR(50) NOT NULL,
    parameters_used JSONB NOT NULL,  -- Copia de los parametros usados
    prompt_used TEXT,  -- Prompt final enviado al LLM

    -- Estado
    is_official BOOLEAN DEFAULT false,  -- Marcada como version oficial/publicada

    generated_by UUID REFERENCES users(id),
    generated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_generation_history_unit_artifact ON generation_history(unit_id, artifact_type);
```

### 1.4 Nueva tabla: `video_scripts` (Guiones de video)

```sql
CREATE TABLE video_scripts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    unit_id UUID NOT NULL UNIQUE REFERENCES units(id) ON DELETE CASCADE,

    script_content TEXT NOT NULL,
    duration_minutes INTEGER NOT NULL,
    tone VARCHAR(20) NOT NULL,
    focus VARCHAR(30) NOT NULL,

    -- Metadata
    word_count INTEGER,
    estimated_duration_seconds INTEGER,
    llm_provider VARCHAR(20),
    llm_model VARCHAR(50),

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 2. CAMBIOS EN EL BACKEND

### 2.1 Nuevos Schemas Pydantic

```python
# schemas/unit_profile.py

class UnitProfileBase(BaseSchema):
    explanation_style: Literal['basic', 'intermediate', 'advanced'] = 'intermediate'
    pedagogical_approach: Literal['step_by_step', 'theoretical', 'exam_prep'] = 'step_by_step'
    programming_language: Optional[ProgrammingLanguage] = None
    content_type: Literal['programming', 'theoretical', 'mixed'] = 'mixed'

class UnitProfileCreate(UnitProfileBase):
    theory_depth: Literal['basic', 'intermediate', 'advanced'] = 'intermediate'
    theory_extension: int = Field(default=10, ge=5, le=30)
    theory_style: Literal['formal', 'didactic', 'examples_focused'] = 'didactic'

    exercise_count: int = Field(default=20, ge=5, le=50)
    exercise_types: Literal['conceptual', 'coding', 'mixed'] = 'mixed'
    exercise_difficulty: int = Field(default=2, ge=1, le=3)
    include_solutions: Literal['yes', 'no', 'hints'] = 'hints'

    mcq_count: int = Field(default=15, ge=5, le=30)
    mcq_destination: Literal['google_forms', 'moodle', 'paper'] = 'moodle'
    mcq_include_justification: bool = True

    video_duration: int = Field(default=5, ge=3, le=15)
    video_tone: Literal['formal', 'approachable', 'motivational'] = 'approachable'
    video_focus: Literal['conceptual', 'practical', 'review'] = 'conceptual'

    custom_prompt_base: Optional[str] = None
    custom_instructions: Optional[str] = None
    template_id: Optional[UUID] = None

class UnitProfileResponse(UnitProfileCreate):
    id: UUID
    unit_id: UUID
    created_at: datetime
    updated_at: datetime
```

### 2.2 Nuevos Endpoints

```python
# api/v1/unit_profiles.py

@router.post("/units/{unit_id}/profile")
async def create_or_update_profile(unit_id: UUID, profile: UnitProfileCreate)

@router.get("/units/{unit_id}/profile")
async def get_profile(unit_id: UUID) -> UnitProfileResponse

# api/v1/prompt_templates.py

@router.get("/templates")
async def list_templates(subject_id: Optional[UUID], career_id: Optional[UUID])

@router.post("/templates")
async def create_template(template: PromptTemplateCreate)

@router.get("/templates/{template_id}")
async def get_template(template_id: UUID)

@router.put("/templates/{template_id}")
async def update_template(template_id: UUID, template: PromptTemplateUpdate)

@router.delete("/templates/{template_id}")
async def delete_template(template_id: UUID)

# api/v1/video_scripts.py

@router.post("/units/{unit_id}/generate/video-script")
async def generate_video_script(unit_id: UUID, config: VideoScriptConfig)

@router.get("/units/{unit_id}/video-script")
async def get_video_script(unit_id: UUID) -> VideoScriptResponse

# api/v1/generation_history.py

@router.get("/units/{unit_id}/history")
async def get_generation_history(unit_id: UUID, artifact_type: Optional[str])

@router.post("/history/{history_id}/mark-official")
async def mark_as_official(history_id: UUID)

# api/v1/export.py

@router.get("/units/{unit_id}/export/zip")
async def export_unit_zip(unit_id: UUID)

@router.get("/units/{unit_id}/artifacts/{artifact_type}/export")
async def export_artifact(unit_id: UUID, artifact_type: str, format: str)
```

### 2.3 Servicio de Guardado en Disco

```python
# domain/services/file_storage_service.py

import unicodedata
import re
from pathlib import Path

CONTENT_ROOT = Path(os.getenv("CONTENT_ROOT", "/var/app/contenido"))

def slugify(text: str) -> str:
    """Normaliza texto para nombre de carpeta seguro."""
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')
    text = re.sub(r'[^a-zA-Z0-9\s_-]', '', text)
    text = re.sub(r'\s+', '_', text)
    return text.strip('_')

def get_unit_path(university: str, faculty: str, career: str,
                  subject: str, unit_order: int, unit_title: str) -> Path:
    """Genera path jerarquico para una unidad."""
    return (
        CONTENT_ROOT
        / slugify(university)
        / slugify(faculty)
        / slugify(career)
        / f"Materia_{slugify(subject)}"
        / f"Unidad_{unit_order:02d}_{slugify(unit_title)}"
    )

class FileStorageService:
    def save_theory(self, unit_path: Path, content: str) -> Path:
        unit_path.mkdir(parents=True, exist_ok=True)
        file_path = unit_path / "teoria.md"
        file_path.write_text(content, encoding="utf-8")
        return file_path

    def save_exercises(self, unit_path: Path, exercises: dict) -> Path:
        unit_path.mkdir(parents=True, exist_ok=True)
        file_path = unit_path / "ejercicios.json"
        file_path.write_text(json.dumps(exercises, indent=2, ensure_ascii=False), encoding="utf-8")
        return file_path

    def save_mcq_gift(self, unit_path: Path, gift_text: str) -> Path:
        unit_path.mkdir(parents=True, exist_ok=True)
        file_path = unit_path / "preguntas_mcq_gift.txt"
        file_path.write_text(gift_text, encoding="utf-8")
        return file_path

    def save_mcq_googleforms(self, unit_path: Path, gf_text: str) -> Path:
        unit_path.mkdir(parents=True, exist_ok=True)
        file_path = unit_path / "preguntas_mcq_googleforms.txt"
        file_path.write_text(gf_text, encoding="utf-8")
        return file_path

    def save_video_script(self, unit_path: Path, script: str) -> Path:
        unit_path.mkdir(parents=True, exist_ok=True)
        file_path = unit_path / "guion_video.md"
        file_path.write_text(script, encoding="utf-8")
        return file_path

    def save_metadata(self, unit_path: Path, metadata: dict) -> Path:
        unit_path.mkdir(parents=True, exist_ok=True)
        file_path = unit_path / "metadata.json"
        file_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
        return file_path

    def create_zip(self, unit_path: Path) -> bytes:
        """Crea ZIP de toda la carpeta de la unidad."""
        import zipfile
        import io

        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file in unit_path.rglob('*'):
                if file.is_file():
                    zf.write(file, file.relative_to(unit_path))
        buffer.seek(0)
        return buffer.read()
```

---

## 3. CAMBIOS EN EL FRONTEND

### 3.1 Nuevo Componente: Stepper/Wizard

```
frontend/src/components/wizard/
  ├── Stepper.tsx           # Componente visual del stepper
  ├── WizardContainer.tsx   # Container con navegacion
  ├── steps/
  │   ├── Step1UnitData.tsx      # Datos de la unidad
  │   ├── Step2TheoryConfig.tsx  # Config apunte teorico
  │   ├── Step3ExercisesConfig.tsx
  │   ├── Step4MCQConfig.tsx
  │   ├── Step5VideoConfig.tsx
  │   └── Step6Summary.tsx       # Resumen y exportacion
  └── index.ts
```

### 3.2 Nueva Pagina: GeneratorWizardPage

Reemplaza/complementa ContentGeneratorPage con flujo wizard:

```tsx
// pages/generator/GeneratorWizardPage.tsx

export function GeneratorWizardPage() {
  const [currentStep, setCurrentStep] = useState(1)
  const [wizardData, setWizardData] = useState<WizardData>({
    // Step 1: Unit selection
    universityId: null,
    facultyId: null,
    careerId: null,
    subjectId: null,
    unitId: null,

    // Unit profile (saved once)
    profile: {
      explanationStyle: 'intermediate',
      pedagogicalApproach: 'step_by_step',
      programmingLanguage: null,
      contentType: 'mixed',
    },

    // Artifacts to generate (checkboxes)
    generateTheory: true,
    generateExercises: true,
    generateMCQ: true,
    generateVideoScript: false,

    // Per-artifact config
    theoryConfig: { ... },
    exercisesConfig: { ... },
    mcqConfig: { ... },
    videoConfig: { ... },
  })

  const steps = [
    { number: 1, title: 'Datos de la Unidad', component: Step1UnitData },
    { number: 2, title: 'Apunte Teorico', component: Step2TheoryConfig },
    { number: 3, title: 'Ejercicios', component: Step3ExercisesConfig },
    { number: 4, title: 'Preguntas MC', component: Step4MCQConfig },
    { number: 5, title: 'Guion Video', component: Step5VideoConfig },
    { number: 6, title: 'Resumen', component: Step6Summary },
  ]

  return (
    <WizardContainer
      steps={steps}
      currentStep={currentStep}
      data={wizardData}
      onStepChange={setCurrentStep}
      onDataChange={setWizardData}
    />
  )
}
```

### 3.3 Nuevo Layout: Sidebar + Tabs (Vista por Unidad)

```
frontend/src/pages/generator/
  ├── GeneratorLayout.tsx       # Layout con sidebar + area central
  ├── UnitSidebar.tsx           # Sidebar: selector materia/unidad + estados
  ├── ArtifactTabs.tsx          # Tabs: Apunte | Ejercicios | MCQ | Video | Resumen
  ├── tabs/
  │   ├── TheoryTab.tsx         # Panel config + preview
  │   ├── ExercisesTab.tsx
  │   ├── MCQTab.tsx
  │   ├── VideoScriptTab.tsx
  │   └── SummaryTab.tsx
  └── components/
      ├── GenerationPanel.tsx   # Panel de parametros
      ├── PreviewPanel.tsx      # Vista previa del contenido
      ├── HistoryPanel.tsx      # Historial de versiones
      └── ProviderSelector.tsx  # Selector de LLM provider
```

### 3.4 Nuevos Hooks

```typescript
// hooks/useUnitProfile.ts
export function useUnitProfile(unitId?: string)
export function useUpdateUnitProfile()
export function useSaveUnitProfile()

// hooks/usePromptTemplates.ts
export function usePromptTemplates(filters?: TemplateFilters)
export function usePromptTemplate(templateId?: string)
export function useCreateTemplate()
export function useUpdateTemplate()
export function useDeleteTemplate()

// hooks/useVideoScript.ts
export function useVideoScript(unitId?: string)
export function useGenerateVideoScript()

// hooks/useGenerationHistory.ts
export function useGenerationHistory(unitId?: string, artifactType?: string)
export function useMarkAsOfficial()

// hooks/useExport.ts
export function useExportUnitZip()
export function useExportArtifact()
```

### 3.5 Nuevos Tipos

```typescript
// types/index.ts (agregar)

// Unit Profile
export interface UnitProfile {
  id: string
  unitId: string
  explanationStyle: 'basic' | 'intermediate' | 'advanced'
  pedagogicalApproach: 'step_by_step' | 'theoretical' | 'exam_prep'
  programmingLanguage?: ProgrammingLanguage
  contentType: 'programming' | 'theoretical' | 'mixed'

  theoryDepth: 'basic' | 'intermediate' | 'advanced'
  theoryExtension: number
  theoryStyle: 'formal' | 'didactic' | 'examples_focused'

  exerciseCount: number
  exerciseTypes: 'conceptual' | 'coding' | 'mixed'
  exerciseDifficulty: number
  includeSolutions: 'yes' | 'no' | 'hints'

  mcqCount: number
  mcqDestination: 'google_forms' | 'moodle' | 'paper'
  mcqIncludeJustification: boolean

  videoDuration: number
  videoTone: 'formal' | 'approachable' | 'motivational'
  videoFocus: 'conceptual' | 'practical' | 'review'

  customPromptBase?: string
  customInstructions?: string
  templateId?: string
}

// Prompt Template
export interface PromptTemplate {
  id: string
  name: string
  description?: string
  subjectId?: string
  careerId?: string
  isGlobal: boolean

  explanationStyle: string
  pedagogicalApproach: string
  contentType: string

  theoryPromptBase?: string
  exercisesPromptBase?: string
  mcqPromptBase?: string
  videoScriptPromptBase?: string

  specialInstructions?: string

  createdBy: string
  createdAt: string
  updatedAt: string
}

// Video Script
export interface VideoScript {
  id: string
  unitId: string
  scriptContent: string
  durationMinutes: number
  tone: string
  focus: string
  wordCount?: number
  estimatedDurationSeconds?: number
  llmProvider?: string
  llmModel?: string
  createdAt: string
  updatedAt: string
}

// Generation History
export interface GenerationHistoryEntry {
  id: string
  unitId: string
  artifactType: 'theory' | 'exercises' | 'mcq' | 'video_script'
  version: number
  contentSnapshot: Record<string, unknown>
  llmProvider: string
  llmModel: string
  parametersUsed: Record<string, unknown>
  promptUsed?: string
  isOfficial: boolean
  generatedBy: string
  generatedAt: string
}

// Wizard Data
export interface WizardData {
  // Selection
  universityId: string | null
  facultyId: string | null
  careerId: string | null
  subjectId: string | null
  unitId: string | null

  // Profile
  profile: Partial<UnitProfile>

  // What to generate
  generateTheory: boolean
  generateExercises: boolean
  generateMCQ: boolean
  generateVideoScript: boolean

  // Configs
  theoryConfig: ContentGenerationConfig
  exercisesConfig: ExerciseGenerationConfig
  mcqConfig: QuestionGenerationConfig
  videoConfig: VideoScriptConfig
}

export interface VideoScriptConfig {
  durationMinutes: number
  tone: 'formal' | 'approachable' | 'motivational'
  focus: 'conceptual' | 'practical' | 'review'
  customInstructions?: string
}
```

---

## 4. UX: MODO BASICO vs AVANZADO

### 4.1 Toggle Global

```tsx
// components/ModeToggle.tsx
export function ModeToggle() {
  const [isAdvancedMode, setIsAdvancedMode] = useLocalStorage('advancedMode', false)

  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-gray-600">Modo basico</span>
      <Switch checked={isAdvancedMode} onChange={setIsAdvancedMode} />
      <span className="text-sm text-gray-600">Avanzado</span>
    </div>
  )
}
```

### 4.2 Panel Avanzado (visible solo en modo avanzado)

```tsx
// components/AdvancedPromptPanel.tsx
export function AdvancedPromptPanel({
  promptBase,
  instructions,
  onPromptChange,
  onInstructionsChange
}) {
  return (
    <div className="border rounded-lg p-4 bg-gray-50">
      <h4 className="font-medium mb-2">Opciones avanzadas de IA</h4>

      <div className="space-y-4">
        <div>
          <label className="text-sm text-gray-600">Prompt base</label>
          <Textarea
            value={promptBase}
            onChange={(e) => onPromptChange(e.target.value)}
            rows={6}
            placeholder="Rol: Sos un docente universitario de..."
          />
        </div>

        <div>
          <label className="text-sm text-gray-600">Instrucciones especiales</label>
          <Textarea
            value={instructions}
            onChange={(e) => onInstructionsChange(e.target.value)}
            rows={3}
            placeholder="Usa ejemplos con Python, no uses analogias deportivas..."
          />
        </div>

        <div className="flex gap-2">
          <Button variant="outline" size="sm">
            Guardar como plantilla
          </Button>
          <Button variant="outline" size="sm">
            Cargar plantilla
          </Button>
        </div>
      </div>
    </div>
  )
}
```

---

## 5. ORDEN DE IMPLEMENTACION

### Fase 1: Backend (Modelos y Endpoints) - Prioridad ALTA
1. Crear migracion para `unit_profiles`
2. Crear migracion para `prompt_templates`
3. Crear migracion para `generation_history`
4. Crear migracion para `video_scripts`
5. Implementar schemas Pydantic
6. Implementar repositorios
7. Implementar endpoints CRUD
8. Implementar FileStorageService

### Fase 2: Frontend - Wizard (UX Principal) - Prioridad ALTA
1. Crear componente Stepper
2. Crear WizardContainer
3. Implementar Step1 (seleccion + perfil)
4. Implementar Step2-5 (configs por artefacto)
5. Implementar Step6 (resumen + acciones)

### Fase 3: Frontend - Vista por Unidad con Tabs - Prioridad MEDIA
1. Crear GeneratorLayout con sidebar
2. Implementar UnitSidebar
3. Implementar ArtifactTabs
4. Crear tabs individuales con preview
5. Agregar HistoryPanel

### Fase 4: Sistema de Plantillas - Prioridad MEDIA
1. Hooks de plantillas
2. UI de gestion de plantillas
3. Selector de plantilla en wizard/tabs

### Fase 5: Exportacion y Extras - Prioridad BAJA
1. Endpoint de ZIP
2. Formato Google Forms
3. Exportacion docx/pdf mejorada
4. Generacion de guion de video

---

## 6. MENSAJES DE CARGA AMIGABLES

```typescript
const loadingMessages = {
  theory: [
    "Analizando objetivos de la unidad...",
    "Estructurando indice del apunte...",
    "Redactando secciones teoricas...",
    "Agregando ejemplos practicos...",
    "Finalizando documento..."
  ],
  exercises: [
    "Analizando contenido teorico...",
    "Generando ejercicios de nivel basico...",
    "Creando ejercicios intermedios...",
    "Disenando desafios avanzados...",
    "Preparando soluciones..."
  ],
  mcq: [
    "Identificando conceptos clave...",
    "Redactando preguntas...",
    "Generando distractores...",
    "Verificando respuestas correctas...",
    "Formateando para exportacion..."
  ],
  video: [
    "Analizando estructura del tema...",
    "Redactando introduccion...",
    "Desarrollando explicacion principal...",
    "Creando cierre y resumen...",
    "Calculando duracion estimada..."
  ]
}
```

---

## 7. CONSIDERACIONES DE SEGURIDAD

- Los prompts personalizados deben sanitizarse para evitar inyeccion
- Las plantillas globales solo pueden ser creadas por admins
- El historial de generaciones es inmutable (solo se agrega, nunca se borra)
- Los archivos en disco tienen permisos restrictivos (640)

---

## 8. METRICAS DE EXITO

- Reduccion del tiempo promedio para generar una unidad completa
- Aumento en el uso de plantillas reutilizables
- Reduccion de errores/regeneraciones por configuracion incorrecta
- Feedback positivo de docentes sobre la experiencia de usuario