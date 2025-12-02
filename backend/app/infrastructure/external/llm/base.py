"""Base LLM Client Interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class LLMResponse:
    """Standard response from LLM providers."""

    content: str
    model: str
    provider: str
    usage: dict[str, int]
    finish_reason: str | None = None
    raw_response: dict[str, Any] | None = None

    @property
    def input_tokens(self) -> int:
        """Get input token count."""
        return self.usage.get("input_tokens", 0)

    @property
    def output_tokens(self) -> int:
        """Get output token count."""
        return self.usage.get("output_tokens", 0)

    @property
    def total_tokens(self) -> int:
        """Get total token count."""
        return self.input_tokens + self.output_tokens


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""

    provider: str = "base"

    def __init__(self, api_key: str, model: str | None = None):
        """
        Initialize LLM client.

        Args:
            api_key: API key for the provider
            model: Model name to use (optional, defaults to provider default)
        """
        self.api_key = api_key
        self.model = model

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs: Any,
    ) -> LLMResponse:
        """
        Generate text completion.

        Args:
            prompt: User prompt/message
            system_prompt: System prompt (optional)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific parameters

        Returns:
            LLMResponse with generated content
        """
        pass

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        schema: dict[str, Any],
        system_prompt: str | None = None,
        temperature: float = 0.3,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """
        Generate structured output matching a JSON schema.

        Args:
            prompt: User prompt/message
            schema: JSON schema for the expected output
            system_prompt: System prompt (optional)
            temperature: Sampling temperature (lower for structured)
            **kwargs: Additional parameters

        Returns:
            Parsed JSON matching the schema
        """
        pass

    async def generate_content(
        self,
        unit_title: str,
        master_prompt: str,
        additional_context: str | None = None,
    ) -> LLMResponse:
        """
        Generate educational content for a unit.

        Args:
            unit_title: Title of the unit
            master_prompt: Master prompt template
            additional_context: Additional context/instructions

        Returns:
            Generated content
        """
        system_prompt = """Eres un experto en creación de contenido educativo universitario.
Tu objetivo es generar contenido académico de alta calidad, bien estructurado y
pedagógicamente efectivo. El contenido debe ser:

- Claro y accesible para estudiantes universitarios
- Bien organizado con secciones y subsecciones claras
- Rico en ejemplos prácticos y aplicaciones
- Preciso y actualizado en su información técnica
- Formateado en Markdown para fácil conversión a HTML/PDF"""

        prompt = f"""# Contexto
{master_prompt}

# Unidad a desarrollar
**Título:** {unit_title}

{f'# Instrucciones adicionales{chr(10)}{additional_context}' if additional_context else ''}

# Tarea
Genera el contenido teórico completo para esta unidad. Incluye:
1. Introducción y objetivos de aprendizaje
2. Desarrollo del tema con subtemas claros
3. Ejemplos prácticos
4. Resumen de puntos clave
5. Preguntas de reflexión

Usa formato Markdown con encabezados, listas, código cuando sea relevante, y énfasis apropiado."""

        return await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=8000,
        )

    async def generate_structured_content(
        self,
        unit_title: str,
        unit_description: str | None,
        master_prompt: str,
        config: dict[str, Any] | None = None,
    ) -> LLMResponse:
        """
        Generate structured educational content for a unit following the tutorial format.

        Args:
            unit_title: Title of the unit
            unit_description: Optional description
            master_prompt: Master prompt template for the subject
            config: Generation configuration

        Returns:
            Structured content in JSON format
        """
        config = config or {}
        num_objectives = config.get("num_objectives", 5)
        num_examples = config.get("num_examples", 3)
        num_mini_activities = config.get("num_mini_activities", 3)
        num_reflection_questions = config.get("num_reflection_questions", 3)
        tone = config.get("tone", "academic")

        system_prompt = """Eres un experto en creación de contenido educativo universitario estructurado.
Tu objetivo es generar tutoriales de alta calidad siguiendo un formato específico.
IMPORTANTE: Responde ÚNICAMENTE con JSON válido, sin texto adicional antes o después.
El contenido debe ser claro, pedagógico y adecuado para estudiantes universitarios."""

        prompt = f"""# Contexto de la Materia
{master_prompt}

# Unidad a Desarrollar
**Título:** {unit_title}
{f'**Descripción:** {unit_description}' if unit_description else ''}

# Configuración
- Tono: {tone}
- Número de objetivos de aprendizaje: {num_objectives}
- Número de ejemplos aplicados: {num_examples}
- Número de mini actividades: {num_mini_activities}
- Número de preguntas de reflexión: {num_reflection_questions}

# Estructura Requerida (JSON)
Genera un objeto JSON con la siguiente estructura:

{{
  "learning_objectives": [
    "Objetivo 1 (verbos de acción: comprender, analizar, aplicar...)",
    "Objetivo 2",
    ...
  ],
  "sections": [
    {{
      "title": "Título de la sección",
      "content": "Contenido en Markdown con explicaciones claras...",
      "order": 1
    }},
    ...
  ],
  "examples": [
    {{
      "title": "Título del ejemplo",
      "context": "Contexto del problema o situación",
      "explanation": "Explicación detallada paso a paso",
      "code": "// Código si aplica (null si no)"
    }},
    ...
  ],
  "mini_activities": [
    {{
      "question": "Pregunta o actividad de autoevaluación",
      "type": "reflection|short_answer|fill_blank",
      "hint": "Pista opcional",
      "answer": "Respuesta o guía de respuesta"
    }},
    ...
  ],
  "summary": "Resumen conciso de los puntos clave de la unidad (2-3 párrafos)",
  "reflection_questions": [
    "Pregunta de reflexión 1 (para profundizar el aprendizaje)",
    "Pregunta de reflexión 2",
    ...
  ]
}}

# Instrucciones Adicionales
- Las secciones deben cubrir el tema de forma completa y progresiva
- Los ejemplos deben ser prácticos y relevantes
- Las mini actividades deben permitir autoevaluación
- Usa Markdown en el contenido de las secciones (headers, listas, código, énfasis)
- El resumen debe destacar los conceptos más importantes

Responde ÚNICAMENTE con el JSON, sin texto adicional."""

        return await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=12000,
        )

    async def generate_moodle_questions(
        self,
        unit_content: str,
        unit_title: str,
        config: dict[str, Any] | None = None,
    ) -> LLMResponse:
        """
        Generate Moodle multiple choice questions following the criterios format.

        Args:
            unit_content: The content to generate questions from
            unit_title: Title of the unit
            config: Generation configuration

        Returns:
            Questions in Moodle format as JSON
        """
        config = config or {}
        basic_count = config.get("basic_count", 6)
        intermediate_count = config.get("intermediate_count", 8)
        advanced_count = config.get("advanced_count", 6)
        total = basic_count + intermediate_count + advanced_count
        include_feedback = config.get("include_feedback", True)

        system_prompt = """Eres un experto en evaluación educativa y creación de preguntas para Moodle.
Tu objetivo es crear preguntas de opción múltiple de alta calidad que:

- Evalúen diferentes niveles cognitivos (conocimiento, comprensión, aplicación, análisis)
- Sean claras y sin ambigüedad
- Tengan 4 opciones con distractores plausibles
- Incluyan retroalimentación constructiva
- Estén correctamente categorizadas por dificultad

IMPORTANTE: Responde ÚNICAMENTE con JSON válido, sin texto adicional."""

        prompt = f"""# Contenido de la Unidad: {unit_title}
{unit_content[:12000]}

# Configuración de Preguntas
- Preguntas básicas: {basic_count}
- Preguntas intermedias: {intermediate_count}
- Preguntas avanzadas: {advanced_count}
- Total: {total} preguntas
- Incluir retroalimentación: {"Sí" if include_feedback else "No"}

# Formato Requerido (JSON Array)
Genera un array JSON con {total} preguntas, cada una con esta estructura:

[
  {{
    "stem": "Enunciado completo de la pregunta",
    "options": [
      "Opción A",
      "Opción B (distractor plausible)",
      "Opción C (distractor plausible)",
      "Opción D"
    ],
    "correct_option": 0,  // Índice de la respuesta correcta (0-3)
    "feedback_correct": "Retroalimentación para respuesta correcta",
    "feedback_incorrect": "Retroalimentación para respuesta incorrecta",
    "difficulty": "basic|intermediate|advanced",
    "topic": "Tema/concepto específico que evalúa"
  }},
  ...
]

# Criterios de Dificultad
- **básica**: Conocimiento y comprensión directa del contenido
- **intermedia**: Aplicación de conceptos y relaciones entre ideas
- **avanzada**: Análisis, síntesis y evaluación crítica

# Instrucciones
- Asegura que los distractores sean plausibles pero claramente incorrectos
- Varía la posición de la respuesta correcta
- Cubre diferentes aspectos del contenido
- La retroalimentación debe ser educativa y constructiva

Responde ÚNICAMENTE con el array JSON de preguntas."""

        return await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=10000,
        )

    async def generate_programming_exercises(
        self,
        unit_content: str,
        unit_title: str,
        config: dict[str, Any] | None = None,
    ) -> LLMResponse:
        """
        Generate programming exercises following the criterios format.

        Args:
            unit_content: The content to generate exercises from
            unit_title: Title of the unit
            config: Generation configuration

        Returns:
            Exercises in structured JSON format
        """
        config = config or {}
        language = config.get("programming_language", "python")
        basic_count = config.get("basic_count", 4)
        intermediate_count = config.get("intermediate_count", 4)
        advanced_count = config.get("advanced_count", 2)
        total = basic_count + intermediate_count + advanced_count
        include_hints = config.get("include_hints", True)
        include_solutions = config.get("include_solutions", True)

        language_names = {
            "python": "Python",
            "java": "Java",
            "javascript": "JavaScript",
            "c": "C",
            "cpp": "C++",
            "csharp": "C#",
            "pseudocode": "Pseudocódigo",
        }
        lang_name = language_names.get(language, language)

        system_prompt = f"""Eres un experto en programación y educación en ciencias de la computación.
Tu objetivo es crear ejercicios de programación de alta calidad en {lang_name} que:

- Sean progresivos en dificultad
- Refuercen los conceptos teóricos de la unidad
- Incluyan casos de entrada/salida claros
- Proporcionen pistas útiles para guiar al estudiante
- Tengan soluciones bien documentadas

IMPORTANTE: Responde ÚNICAMENTE con JSON válido, sin texto adicional."""

        prompt = f"""# Contenido de la Unidad: {unit_title}
{unit_content[:10000]}

# Configuración de Ejercicios
- Lenguaje: {lang_name}
- Ejercicios básicos: {basic_count}
- Ejercicios intermedios: {intermediate_count}
- Ejercicios avanzados: {advanced_count}
- Total: {total} ejercicios
- Incluir pistas: {"Sí" if include_hints else "No"}
- Incluir soluciones: {"Sí" if include_solutions else "No"}

# Formato Requerido (JSON Array)
Genera un array JSON con {total} ejercicios, cada uno con esta estructura:

[
  {{
    "id": "ej_01",
    "title": "Título descriptivo del ejercicio",
    "statement": "Enunciado completo del problema. Debe ser claro y específico sobre lo que se espera.",
    "language": "{language}",
    "level": "basic|intermediate|advanced",
    "input_example": "Ejemplo de entrada (si aplica)",
    "output_example": "Salida esperada para el ejemplo",
    "hints": [
      "Pista 1: sugerencia inicial",
      "Pista 2: más específica",
      "Pista 3: casi la solución"
    ],
    "solution": "// Código de la solución completa\\n...",
    "topics": ["tema1", "tema2"]
  }},
  ...
]

# Criterios de Dificultad
- **básico**: Un concepto principal, estructura simple, sin anidamiento complejo
- **intermedio**: Combina 2-3 conceptos, puede incluir estructuras anidadas
- **avanzado**: Requiere diseño, optimización o patrones de diseño

# Instrucciones
- Los enunciados deben ser claros y completos
- Los ejemplos de entrada/salida deben ser verificables
- Las pistas deben ser progresivas (de general a específica)
- Las soluciones deben estar bien comentadas
- Los topics deben reflejar los conceptos que practica el ejercicio

Responde ÚNICAMENTE con el array JSON de ejercicios."""

        return await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.6,
            max_tokens=12000,
        )

    async def generate_questions(
        self,
        unit_content: str,
        quantity: int = 20,
        question_types: list[str] | None = None,
        difficulty_distribution: dict[str, float] | None = None,
    ) -> LLMResponse:
        """
        Generate questions based on unit content (legacy method).

        Args:
            unit_content: The content to generate questions from
            quantity: Number of questions to generate
            question_types: Types of questions (multiple_choice, true_false, short_answer)
            difficulty_distribution: Distribution by difficulty level

        Returns:
            Generated questions in structured format
        """
        if question_types is None:
            question_types = ["multiple_choice", "true_false", "short_answer"]

        if difficulty_distribution is None:
            difficulty_distribution = {"easy": 0.3, "medium": 0.5, "hard": 0.2}

        system_prompt = """Eres un experto en evaluación educativa universitaria.
Tu objetivo es crear preguntas de evaluación de alta calidad que:

- Evalúen diferentes niveles de la taxonomía de Bloom
- Sean claras y sin ambigüedad
- Tengan distractores plausibles (para opción múltiple)
- Cubran los conceptos clave del contenido
- Estén balanceadas en dificultad"""

        types_str = ", ".join(question_types)
        dist_str = ", ".join([f"{k}: {int(v*100)}%" for k, v in difficulty_distribution.items()])

        prompt = f"""# Contenido de la unidad
{unit_content[:10000]}  # Truncate if too long

# Configuración de preguntas
- **Cantidad:** {quantity} preguntas
- **Tipos:** {types_str}
- **Distribución de dificultad:** {dist_str}

# Tarea
Genera {quantity} preguntas de evaluación en formato JSON. Cada pregunta debe tener:
- "text": Texto de la pregunta
- "type": Tipo (multiple_choice, true_false, short_answer)
- "options": Lista de opciones (solo para multiple_choice)
- "correct_answer": Índice de respuesta correcta (0-3) o texto
- "difficulty": Nivel (easy, medium, hard)
- "explanation": Breve explicación de la respuesta correcta

Responde SOLO con el array JSON de preguntas, sin texto adicional."""

        return await self.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=8000,
        )