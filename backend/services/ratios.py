from pydantic import BaseModel


class FinancialData(BaseModel):
    company_name: str
    rfc: str
    industry: str
    years_in_operation: int
    revenue: float
    cost_of_goods_sold: float
    operating_expenses: float
    net_profit: float
    current_assets: float
    non_current_assets: float
    total_assets: float
    current_liabilities: float
    non_current_liabilities: float
    total_liabilities: float
    equity: float
    operating_income: float
    interest_expenses: float
    credit_history_score: int
    previous_defaults: int
    loan_amount: float
    loan_term_months: int
    industry_risk: str
    economic_outlook: str


class RatiosResult(BaseModel):
    liquidity_ratio: float | None = None
    debt_ratio: float | None = None
    profitability_ratio: float | None = None
    coverage_ratio: float | None = None
    leverage_ratio: float | None = None
    roa: float | None = None
    efficiency_ratio: float | None = None


def calculate_ratios(data: FinancialData) -> RatiosResult:
    ratios = RatiosResult()

    if data.current_liabilities > 0:
        ratios.liquidity_ratio = round(data.current_assets / data.current_liabilities, 2)

    if data.total_assets > 0:
        ratios.debt_ratio = round(data.total_liabilities / data.total_assets, 2)
        ratios.roa = round(data.net_profit / data.total_assets * 100, 2)

    if data.revenue > 0:
        ratios.profitability_ratio = round(data.net_profit / data.revenue * 100, 2)
        ratios.efficiency_ratio = round(
            (data.cost_of_goods_sold + data.operating_expenses) / data.revenue, 2
        )

    if data.interest_expenses > 0:
        ratios.coverage_ratio = round(data.operating_income / data.interest_expenses, 2)

    if data.equity > 0:
        ratios.leverage_ratio = round(data.total_liabilities / data.equity, 2)

    return ratios
