from .ratios import FinancialData, RatiosResult


WEIGHTS = {
    "liquidity": 20,
    "debt": 15,
    "profitability": 20,
    "coverage": 15,
    "leverage": 10,
    "credit_history": 10,
    "stability": 5,
    "industry": 5,
}

MAX_SCORE = 100


def score_liquidity(ratio: float | None) -> float:
    if ratio is None:
        return 0
    if ratio >= 2.0:
        return 20
    if ratio >= 1.5:
        return 15
    if ratio >= 1.0:
        return 10
    return 5


def score_debt(ratio: float | None) -> float:
    if ratio is None:
        return 0
    if ratio <= 0.3:
        return 15
    if ratio <= 0.5:
        return 12
    if ratio <= 0.7:
        return 8
    return 4


def score_profitability(ratio: float | None) -> float:
    if ratio is None:
        return 0
    if ratio >= 15:
        return 20
    if ratio >= 10:
        return 16
    if ratio >= 5:
        return 12
    if ratio > 0:
        return 8
    return 2


def score_coverage(ratio: float | None) -> float:
    if ratio is None:
        return 0
    if ratio >= 3.0:
        return 15
    if ratio >= 2.0:
        return 12
    if ratio >= 1.0:
        return 8
    return 3


def score_leverage(ratio: float | None) -> float:
    if ratio is None:
        return 0
    if ratio <= 0.5:
        return 10
    if ratio <= 1.0:
        return 8
    if ratio <= 2.0:
        return 5
    return 2


def score_credit_history(history_score: int, defaults: int) -> float:
    base = history_score
    penalty = defaults * 2
    return max(0, min(10, base - penalty))


def score_stability(years: int) -> float:
    if years >= 10:
        return 5
    if years >= 5:
        return 4
    if years >= 3:
        return 3
    if years >= 1:
        return 2
    return 0


def score_industry(industry_risk: str) -> float:
    mapping = {"bajo": 5, "medio": 3, "alto": 1}
    return mapping.get(industry_risk.lower(), 2)


def compute_score(data: FinancialData, ratios: RatiosResult) -> dict:
    scores = {
        "liquidity": score_liquidity(ratios.liquidity_ratio),
        "debt": score_debt(ratios.debt_ratio),
        "profitability": score_profitability(ratios.profitability_ratio),
        "coverage": score_coverage(ratios.coverage_ratio),
        "leverage": score_leverage(ratios.leverage_ratio),
        "credit_history": score_credit_history(data.credit_history_score, data.previous_defaults),
        "stability": score_stability(data.years_in_operation),
        "industry": score_industry(data.industry_risk),
    }

    total = sum(scores.values())
    total = min(total, MAX_SCORE)

    if total >= 70:
        decision = "APROBADO"
    elif total >= 45:
        decision = "REVISIÓN"
    else:
        decision = "RECHAZADO"

    return {
        "scores": scores,
        "total": total,
        "decision": decision,
        "max_score": MAX_SCORE,
    }
