"""
ai.py — Funciones de generación de texto con Groq
"""

from groq import Groq

MODELO = "llama-3.3-70b-versatile"


def _llamar_groq(prompt: str, api_key: str, temperatura: float = 0.7) -> str:
    """Función base que llama a la API de Groq y devuelve el texto generado."""
    cliente = Groq(api_key=api_key)
    respuesta = cliente.chat.completions.create(
        model=MODELO,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperatura,
    )
    return respuesta.choices[0].message.content


def generar_resumen(texto: str, api_key: str) -> str:
    """Genera un resumen estructurado de los apuntes."""
    prompt = f"""Eres un asistente de estudio. Analiza estos apuntes y genera un resumen estructurado.

Incluye:
- Los temas principales tratados
- Los conceptos clave de cada tema
- Cualquier fórmula, dato o definición importante

Apuntes:
{texto[:4000]}

Responde en español con formato claro usando bullets y secciones."""
    return _llamar_groq(prompt, api_key, temperatura=0.5)


def responder_pregunta(pregunta: str, contexto: str, api_key: str) -> str:
    """Responde una pregunta basándose en el contexto extraído de los apuntes."""
    prompt = f"""Eres un asistente de estudio experto. Responde la siguiente pregunta
basándote ÚNICAMENTE en el contexto extraído de los apuntes del estudiante.

Si la información no está en los apuntes, dilo claramente y no inventes nada.
Responde de forma clara, estructurada y didáctica en español.

Contexto de los apuntes:
{contexto}

Pregunta del estudiante: {pregunta}"""
    return _llamar_groq(prompt, api_key, temperatura=0.6)


def generar_flashcards(texto: str, num_tarjetas: int, api_key: str) -> str:
    """Genera flashcards en formato JSON a partir de los apuntes."""
    prompt = f"""Analiza estos apuntes y crea exactamente {num_tarjetas} flashcards de estudio.

Reglas:
- El "frente" debe ser una pregunta o concepto corto y claro
- El "reverso" debe ser la respuesta o explicación completa pero concisa
- Cubre los temas más importantes

Responde ÚNICAMENTE con un JSON válido, sin texto adicional, con este formato exacto:
[
  {{"frente": "¿Qué es X?", "reverso": "X es..."}},
  {{"frente": "¿Cuál es la diferencia entre A y B?", "reverso": "A es... mientras que B es..."}}
]

Apuntes:
{texto[:5000]}"""
    return _llamar_groq(prompt, api_key, temperatura=0.7)


def generar_examen(texto: str, num_preguntas: int, api_key: str) -> str:
    """Genera un examen tipo test en formato JSON a partir de los apuntes."""
    prompt = f"""Crea un examen tipo test con exactamente {num_preguntas} preguntas sobre estos apuntes.

Reglas:
- Cada pregunta debe tener exactamente 4 opciones (A, B, C, D)
- Solo una opción es correcta
- Las preguntas deben cubrir diferentes partes del material
- Las preguntas deben ser claras y sin ambigüedad

Responde ÚNICAMENTE con un JSON válido, sin texto adicional, con este formato exacto:
[
  {{
    "pregunta": "¿Cuál de las siguientes afirmaciones es correcta sobre X?",
    "opciones": ["A. Primera opción", "B. Segunda opción", "C. Tercera opción", "D. Cuarta opción"],
    "correcta": "A",
    "explicacion": "La opción A es correcta porque..."
  }}
]

Apuntes:
{texto[:5000]}"""
    return _llamar_groq(prompt, api_key, temperatura=0.7)