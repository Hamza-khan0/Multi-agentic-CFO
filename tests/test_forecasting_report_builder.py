from core.schemas import CashflowForecastReport, MonthlyForecastPoint, ForecastScenario, ForecastRiskLevel
from core.forecasting_report_builder import build_cashflow_forecast_markdown

def test_build_cashflow_forecast_markdown():
    report = CashflowForecastReport(
        forecast_id="1",
        currency="USD",
        forecast_generated_for_months=[3],
        base_monthly_income=1000.0,
        base_monthly_expenses=500.0,
        base_monthly_cashflow=500.0,
        recommended_monthly_expenses=400.0,
        recommended_monthly_savings=100.0,
        monthly_forecasts=[
            MonthlyForecastPoint(
                month_index=1,
                month_label="Month 1",
                scenario=ForecastScenario.baseline,
                projected_income=1000.0,
                projected_expenses=400.0,
                projected_net_cashflow=600.0,
                projected_cumulative_cashflow=600.0,
                projected_savings_contribution=100.0,
                risk_level=ForecastRiskLevel.low,
                notes=[]
            )
        ],
        scenario_summaries=[],
        risks=[],
        action_items=[],
        executive_summary="Test Executive Summary",
        assumptions=["Test Assumption"],
        generated_at="2026-04-26T00:00:00Z"
    )
    md = build_cashflow_forecast_markdown(report)
    assert "# Personal CFO Cashflow Forecast" in md
    assert "## Disclaimer" in md
    assert "Test Executive Summary" in md
    assert "Test Assumption" in md
    assert "1,000.00" in md
