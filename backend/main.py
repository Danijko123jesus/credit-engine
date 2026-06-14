from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from services.ratios import FinancialData, calculate_ratios
from services.scoring import compute_score
from services.llm import generate_explanation
from services.pdf_report import generate_pdf

app = FastAPI(title="Motor de Decisión Crediticia PYME")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EvaluateResponse(BaseModel):
    decision: str
    total: int
    max_score: int
    scores: dict
    ratios: dict
    explanation: str


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/evaluate", response_model=EvaluateResponse)
async def evaluate(data: FinancialData):
    try:
        ratios = calculate_ratios(data)
        scoring = compute_score(data, ratios)

        details = {
            "scores": scoring["scores"],
            "ratios": ratios.model_dump(),
            "data": data.model_dump(),
        }

        explanation = await generate_explanation(
            scoring["decision"],
            scoring["total"],
            scoring["max_score"],
            details,
        )

        return EvaluateResponse(
            decision=scoring["decision"],
            total=scoring["total"],
            max_score=scoring["max_score"],
            scores=scoring["scores"],
            ratios=ratios.model_dump(),
            explanation=explanation,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/report")
async def download_report(data: FinancialData):
    try:
        ratios = calculate_ratios(data)
        scoring = compute_score(data, ratios)

        details = {
            "scores": scoring["scores"],
            "ratios": ratios.model_dump(),
            "data": data.model_dump(),
        }

        explanation = await generate_explanation(
            scoring["decision"],
            scoring["total"],
            scoring["max_score"],
            details,
        )

        decision_data = {
            "decision": scoring["decision"],
            "total": scoring["total"],
            "max_score": scoring["max_score"],
            "scores": scoring["scores"],
            "ratios": ratios.model_dump(),
            "data": data.model_dump(),
            "explanation": explanation,
        }

        pdf_bytes = generate_pdf(decision_data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=reporte_credito_{data.company_name.replace(' ', '_')}.pdf"
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
