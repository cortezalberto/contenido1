// Auth Types
export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  role: UserRole
  is_active: boolean
  is_verified: boolean
  university_id?: string
  created_at: string
  updated_at: string
}

export type UserRole = 'admin' | 'engineer' | 'teacher'

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
  confirm_password: string
  first_name: string
  last_name: string
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface AuthResponse extends AuthTokens {
  user: User
}

// Academic Structure Types
export interface University {
  id: string
  name: string
  code: string
  is_active: boolean
  created_at: string
}

export interface Faculty {
  id: string
  name: string
  code: string
  university_id: string
  is_active: boolean
  created_at: string
}

export interface Career {
  id: string
  name: string
  code: string
  faculty_id: string
  faculty_name?: string
  university_name?: string
  duration_years: number
  description?: string
  subjects_count: number
  created_at: string
  updated_at?: string
}

export interface Subject {
  id: string
  name: string
  code: string
  career_id: string
  career_name?: string
  faculty_name?: string
  university_name?: string
  num_units: number
  num_partials?: number
  num_globals?: number
  year?: number
  semester?: number
  responsible?: string
  description?: string
  master_prompt?: string
  status: SubjectStatus
  moodle_course_id?: number
  moodle_course_url?: string
  units_completed?: number
  created_by?: string
  created_at: string
  updated_at: string
  units?: Unit[]
}

export type SubjectStatus = 'draft' | 'in_progress' | 'completed' | 'published'

export interface Unit {
  id: string
  subject_id: string
  number: number
  title?: string
  description?: string
  learning_context?: string
  status: UnitStatus
  revision: string
  revision_date?: string
  has_content?: boolean
  has_questions?: boolean
  has_exercises?: boolean
  has_video?: boolean
  has_infographic?: boolean
  has_presentation?: boolean
  created_at: string
  updated_at: string
  content?: Content
  // Alias for backwards compatibility - maps to 'number'
  order?: number
}

export type UnitStatus = 'empty' | 'generating' | 'content_ready' | 'questions_ready' | 'resources_pending' | 'complete' | 'failed'

// Content Types - Structured Tutorial Format
export interface ContentSection {
  title: string
  content: string
  order: number
}

export interface ContentExample {
  title: string
  context: string
  explanation: string
  code?: string | null
}

export interface MiniActivity {
  question: string
  type: 'reflection' | 'short_answer' | 'fill_blank'
  hint?: string | null
  answer?: string | null
}

export interface Content {
  id: string
  unit_id: string
  // Structured content
  learning_objectives?: string[]
  sections?: ContentSection[]
  examples?: ContentExample[]
  mini_activities?: MiniActivity[]
  reflection_questions?: string[]
  summary?: string
  // Legacy content
  html_content?: string
  markdown_content?: string
  // Files
  pdf_url?: string
  drive_file_id?: string
  // Metadata
  word_count?: number
  num_sections?: number
  num_examples?: number
  num_objectives?: number
  generated_at?: string
  llm_provider?: string
  llm_model?: string
  generation_time_seconds?: number
  created_at: string
  updated_at: string
}

export interface ContentGenerationConfig {
  include_objectives?: boolean
  num_objectives?: number
  include_examples?: boolean
  num_examples?: number
  include_mini_activities?: boolean
  num_mini_activities?: number
  include_reflection_questions?: boolean
  num_reflection_questions?: number
  include_summary?: boolean
  tone?: 'academic' | 'friendly' | 'technical'
  custom_instructions?: string
}

// Question Types - Moodle Format
export interface MoodleQuestion {
  stem: string
  options: string[]
  correct_option: number
  feedback_correct?: string | null
  feedback_incorrect?: string | null
  difficulty: 'basic' | 'intermediate' | 'advanced'
  topic: string
}

export interface QuestionBank {
  id: string
  unit_id: string
  questions: MoodleQuestion[]
  total_questions: number
  basic_count: number
  intermediate_count: number
  advanced_count: number
  gift_content?: string | null
  xml_content?: string | null
  gift_url?: string | null
  xml_url?: string | null
  generated_at?: string | null
  llm_provider?: string | null
  llm_model?: string | null
  created_at: string
  updated_at: string
}

export interface QuestionGenerationConfig {
  quantity?: number
  basic_count?: number
  intermediate_count?: number
  advanced_count?: number
  include_feedback?: boolean
  export_format?: 'gift' | 'xml'
  custom_instructions?: string
}

// Exercise Types - Programming Exercises
export interface Exercise {
  id?: string
  title: string
  statement: string
  language: string
  level: 'basic' | 'intermediate' | 'advanced'
  input_example?: string | null
  output_example?: string | null
  hints: string[]
  solution?: string | null
  topics: string[]
}

export interface ExerciseBank {
  id: string
  unit_id: string
  exercises: Exercise[]
  programming_language: string
  total_exercises: number
  basic_count: number
  intermediate_count: number
  advanced_count: number
  pdf_url?: string | null
  generated_at?: string | null
  llm_provider?: string | null
  llm_model?: string | null
  created_at: string
  updated_at: string
}

export interface ExerciseGenerationConfig {
  programming_language?: ProgrammingLanguage
  total_exercises?: number
  basic_count?: number
  intermediate_count?: number
  advanced_count?: number
  include_hints?: boolean
  include_solutions?: boolean
  custom_instructions?: string
}

export type ProgrammingLanguage = 'python' | 'java' | 'javascript' | 'c' | 'cpp' | 'csharp' | 'pseudocode'

// Workflow Types
export interface Workflow {
  id: string
  type: WorkflowType
  status: WorkflowStatus
  subject_id?: string
  unit_id?: string
  triggered_by_id: string
  n8n_execution_id?: string
  workflow_metadata?: Record<string, unknown>
  error_message?: string
  started_at: string
  completed_at?: string
}

export type WorkflowType = 'content_generation' | 'question_generation' | 'exercise_generation' | 'moodle_build'
export type WorkflowStatus = 'pending' | 'running' | 'completed' | 'failed'

// API Response Types
export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  pages: number
  size: number
}

export interface MessageResponse {
  message: string
}

export interface ErrorResponse {
  detail: string
}

// ============================================================================
// Generation Response Types
// ============================================================================

/**
 * Response from n8n workflow-based generation endpoints.
 * Used by: contentService.generateContent, generateQuestions, generateExercises
 */
export interface WorkflowGenerationResponse {
  workflow_id: string
  message: string
  estimated_time_minutes?: number
}

/**
 * Response from bulk n8n workflow generation endpoints.
 * Used by: contentService.generateAllContent, generateAllQuestions, generateAllExercises
 */
export interface BulkWorkflowGenerationResponse {
  subject_id: string
  workflows: Array<{ unit_id: string; unit_number: number; workflow_id: string }>
  total_units: number
  message: string
}

/**
 * Response from direct LLM generation endpoints (criterios2).
 * Used by: generatorService.contentGeneration.generateTheory, generateMCQ, etc.
 */
export interface LLMGenerationResponse {
  status: string
  artifact_type: ArtifactType
  content: Record<string, unknown> | string | null
  file_path: string | null
  provider: string
  model: string
  tokens_used: number
  generated_at: string
  version: number
}

// Form Types
export interface SubjectFormData {
  name: string
  code: string
  career_id: string
  semester?: number
  num_units?: number
  master_prompt?: string
}

export interface UnitFormData {
  title: string
  number?: number  // Unit number (read from backend, not sent on update)
  description?: string
  learning_context?: string
  learning_objectives?: string[]
}

// ============================================================================
// Unit Profile Types (criterios2)
// ============================================================================

export type ExplanationStyle = 'basic' | 'intermediate' | 'advanced'
export type TheoryDepth = ExplanationStyle
export type PedagogicalApproach = 'step_by_step' | 'theoretical' | 'exam_prep'
export type ContentType = 'programming' | 'theoretical' | 'mixed'
export type TheoryStyle = 'formal' | 'didactic' | 'examples_focused'
export type ExerciseType = 'conceptual' | 'coding' | 'mixed'
export type SolutionInclude = 'yes' | 'no' | 'hints'
export type MCQDestination = 'google_forms' | 'moodle' | 'paper'
export type VideoTone = 'formal' | 'approachable' | 'motivational'
export type VideoFocus = 'conceptual' | 'practical' | 'review'
export type ArtifactType = 'theory' | 'exercises' | 'mcq' | 'video_script'

export interface UnitProfile {
  id: string
  unit_id: string

  // Pedagogical configuration
  explanation_style: ExplanationStyle
  pedagogical_approach: PedagogicalApproach
  programming_language?: ProgrammingLanguage
  content_type: ContentType

  // Theory configuration
  theory_depth: ExplanationStyle
  theory_extension: number
  theory_style: TheoryStyle

  // Exercises configuration
  exercise_count: number
  exercise_types: ExerciseType
  exercise_difficulty: number
  include_solutions: SolutionInclude

  // MCQ configuration
  mcq_count: number
  mcq_destination: MCQDestination
  mcq_include_justification: boolean

  // Video script configuration
  video_duration: number
  video_tone: VideoTone
  video_focus: VideoFocus

  // Custom prompt (advanced mode)
  custom_prompt_base?: string
  custom_instructions?: string
  template_id?: string

  created_at: string
  updated_at: string
}

export interface UnitProfileFormData {
  explanation_style?: ExplanationStyle
  pedagogical_approach?: PedagogicalApproach
  programming_language?: ProgrammingLanguage
  content_type?: ContentType

  theory_depth?: ExplanationStyle
  theory_extension?: number
  theory_style?: TheoryStyle

  exercise_count?: number
  exercise_types?: ExerciseType
  exercise_difficulty?: number
  include_solutions?: SolutionInclude

  mcq_count?: number
  mcq_destination?: MCQDestination
  mcq_include_justification?: boolean

  video_duration?: number
  video_tone?: VideoTone
  video_focus?: VideoFocus

  custom_prompt_base?: string
  custom_instructions?: string
  template_id?: string
}

// ============================================================================
// Prompt Template Types
// ============================================================================

export interface PromptTemplate {
  id: string
  name: string
  description?: string

  // Scope
  subject_id?: string
  career_id?: string
  is_global: boolean

  // Default configuration
  explanation_style: ExplanationStyle
  pedagogical_approach: PedagogicalApproach
  content_type: ContentType

  // Base prompts by artifact type
  theory_prompt_base?: string
  exercises_prompt_base?: string
  mcq_prompt_base?: string
  video_script_prompt_base?: string

  // Special instructions
  special_instructions?: string

  created_by?: string
  created_at: string
  updated_at: string
}

export interface PromptTemplateFormData {
  name: string
  description?: string
  subject_id?: string
  career_id?: string
  is_global?: boolean
  explanation_style?: ExplanationStyle
  pedagogical_approach?: PedagogicalApproach
  content_type?: ContentType
  theory_prompt_base?: string
  exercises_prompt_base?: string
  mcq_prompt_base?: string
  video_script_prompt_base?: string
  special_instructions?: string
}

// ============================================================================
// Video Script Types
// ============================================================================

export interface VideoScript {
  id: string
  unit_id: string
  script_content: string
  duration_minutes: number
  tone: VideoTone
  focus: VideoFocus
  word_count?: number
  estimated_duration_seconds?: number
  llm_provider?: string
  llm_model?: string
  created_at: string
  updated_at: string
}

export interface VideoScriptConfig {
  duration_minutes?: number
  tone?: VideoTone
  focus?: VideoFocus
  custom_instructions?: string
}

// ============================================================================
// Generation History Types
// ============================================================================

export interface GenerationHistoryEntry {
  id: string
  unit_id: string
  artifact_type: ArtifactType
  version: number
  content_snapshot: Record<string, unknown>
  llm_provider: string
  llm_model: string
  parameters_used: Record<string, unknown>
  prompt_used?: string
  is_official: boolean
  generated_by?: string
  generated_at: string
}

// ============================================================================
// Artifact Info Type (for generation responses)
// ============================================================================

export interface ArtifactInfo {
  version: number
  generated_at: string
  provider: string
  model: string
  is_official: boolean
  content: Record<string, unknown>
}

// ============================================================================
// Wizard Types
// ============================================================================

export interface WizardData {
  // Selection
  university_id: string | null
  faculty_id: string | null
  career_id: string | null
  subject_id: string | null
  unit_id: string | null

  // Profile configuration
  profile: UnitProfileFormData

  // What to generate
  generate_theory: boolean
  generate_exercises: boolean
  generate_mcq: boolean
  generate_video_script: boolean

  // Per-artifact configurations
  theory_config: ContentGenerationConfig
  exercises_config: ExerciseGenerationConfig
  mcq_config: QuestionGenerationConfig
  video_config: VideoScriptConfig
}

// ============================================================================
// Generation Request Types
// ============================================================================

/**
 * Request payload for theory generation
 */
export interface TheoryGenerationRequest {
  depth?: TheoryDepth
  extension_pages?: number
  style?: TheoryStyle
  subtopics?: string[]
  bibliography?: string[]
  provider?: string
  api_key?: string
}

/**
 * Request payload for exercises generation
 */
export interface ExercisesGenerationRequest {
  count?: number
  types?: ExerciseType
  difficulty?: number
  include_solutions?: SolutionInclude
  programming_language?: string
  provider?: string
  api_key?: string
}

/**
 * Request payload for MCQ generation
 */
export interface MCQGenerationRequest {
  count?: number
  destination?: MCQDestination
  include_justification?: boolean
  difficulty_distribution?: { basic: number; intermediate: number; advanced: number }
  provider?: string
  api_key?: string
}

/**
 * Request payload for video script generation
 */
export interface VideoScriptGenerationRequest {
  duration_minutes?: number
  tone?: VideoTone
  focus?: VideoFocus
  provider?: string
  api_key?: string
}

/**
 * Combined artifacts for a unit
 */
export interface UnitArtifacts {
  unit_id: string
  artifacts: {
    theory: ArtifactInfo | null
    exercises: ArtifactInfo | null
    mcq: ArtifactInfo | null
    video_script: ArtifactInfo | null
    video_script_record?: {
      id: string
      script_content: string
      duration_minutes: number
      tone: string
      focus: string
      word_count: number | null
      estimated_duration_seconds: number | null
    }
  }
}