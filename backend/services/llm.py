import os
import httpx


GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama3-8b-8192")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"


SYSTEM_PROMPT = """Eres un analista de crédito PYME experto. Tu tarea es generar una explicación 
clara y transparente de por qué se tomó una decisión crediticia. Debes mencionar los ratios 
financieros clave, el score obtenido y los factores que más influyeron en la decisión.

Sé específico con los números y proporciona recomendaciones accionables para el solicitante.

Formato de respuesta (máximo 3 párrafos):
1. Decisión y score general
2. Análisis de los factores clave (fortalezas y debilidades)
3. Recomendación / pasos a seguir"""


def build_prompt(decision: str, total_score: int, max_score: int, details: dict) -> str:
    scores = details.get("scores", {})
    ratios = details.get("ratios", {})
    data = details.get("data", {})

    prompt = f"""
## Datos del solicitante
- Empresa: {data.get('company_name', 'N/A')}
- Industria: {data.get('industry', 'N/A')}
- Años operando: {data.get('years_in_operation', 'N/A')}
- Monto solicitado: ${data.get('loan_amount', 0):,.2f}
- Plazo: {data.get('loan_term_months', 'N/A')} meses

## Ratios financieros
- Liquidez: {ratios.get('liquidity_ratio', 'N/A')}
- Endeudamiento: {ratios.get('debt_ratio', 'N/A')}
- Rentabilidad: {ratios.get('profitability_ratio', 'N/A')}%
- Cobertura: {ratios.get('coverage_ratio', 'N/A')}
- Apalancamiento: {ratios.get('leverage_ratio', 'N/A')}

## Scoring por componente
"""
    for key, val in scores.items():
        prompt += f"- {key}: {val}/{WEIGHTS_TEXT.get(key, '?')}\n"

    prompt += f"""
## Decisión final: {decision}
## Score total: {total_score}/{max_score}

Genera una explicación detallada en español de esta decisión crediticia.
"""
    return prompt


WEIGHTS_TEXT = {
    "liquidity": 20,
    "debt": 15,
    "profitability": 20,
    "coverage": 15,
    "leverage": 10,
    "credit_history": 10,
    "stability": 5,
    "industry": 5,
}


async def generate_explanation(
    decision: str, total_score: int, max_score: int, details: dict
) -> str:
    if not GROQ_API_KEY:
        return _fallback_explanation(decision, total_score, max_score, details)

    prompt = build_prompt(decision, total_score, max_score, details)

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                GROQ_URL,
                headers={
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": GROQ_MODEL,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.3,
                    "max_tokens": 500,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
    except Exception:
        return _fallback_explanation(decision, total_score, max_score, details)


def _fallback_explanation(
    decision: str, total_score: int, max_score: int, details: dict
) -> str:
    scores = details.get("scores", {})
    ratios = details.get("ratios", {})

    strengths = []
    weaknesses = []

    if scores.get("liquidity", 0) >= 15:
        strengths.append("buena liquidez")
    elif scores.get("liquidity", 0) < 10:
        weaknesses.append("liquidez insuficiente")

    if scores.get("debt", 0) >= 12:
        strengths.append("bajo nivel de endeudamiento")
    elif scores.get("debt", 0) < 8:
        weaknesses.append("alto nivel de endeudamiento")

    if scores.get("profitability", 0) >= 12:
        strengths.append("buena rentabilidad")
    elif scores.get("profitability", 0) < 8:
        weaknesses.append("rentabilidad baja")

    if scores.get("coverage", 0) >= 12:
        strengths.append("sólida capacidad de pago")
    elif scores.get("coverage", 0) < 8:
        weaknesses.append("capacidad de pago limitada")

    emoji = {"APROBADO": "✅", "REVISIÓN": "⚠️", "RECHAZADO": "❌"}.get(decision, "📋")

    lines = [
        f"{emoji} **Decisión: {decision}** — Score: {total_score}/{max_score}",
        "",
    ]

    if strengths:
        lines.append(f"Fortalezas: {', '.join(strengths)}.")
    if weaknesses:
        lines.append(f"Debilidades: {', '.join(weaknesses)}.")
    if not strengths and not weaknesses:
        lines.append("Perfil financiero equilibrado.")

    if decision == "APROBADO":
        lines.append("El solicitante cumple con los criterios de crédito. Se recomienda aprobar la operación.")
    elif decision == "REVISIÓN":
        lines.append("Se requiere documentación adicional o garantías complementarias antes de aprobar.")
    else:
        lines.append("El solicitante no cumple con los criterios mínimos. Se recomienda no aprobar en este momento.")

    return "\n".join(lines)
