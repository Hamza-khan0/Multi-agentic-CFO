import pytest
from pydantic import ValidationError
from core.schemas import CashflowForecastReport, MonthlyForecastPoint, ForecastScenario, ForecastRiskLevel

def test_valid_cashflow_forecast_report():
    report = CashflowForecastReport(
        forecast_id="1",
        currency="USD",
        forecast_generated_for_months=[3, 6],
        base_monthly_income=100.0,
        base_monthly_expenses=50.0,
        base_monthly_cashflow=50.0,
        recommended_monthly_expenses=40.0,
        recommended_monthly_savings=10.0,
        monthly_forecasts=[],
        scenario_summaries=[],
        risks=[],
        action_items=[],
        executive_summary="Test",
        assumptions=[],
        generated_at="2026-04-26T00:00:00Z"
    )
    assert report.forecast_id == "1"

def test_valid_monthly_forecast_point():
    point = MonthlyForecastPoint(
        month_index=1,
        month_label="Month 1",
        scenario=ForecastScenario.baseline,
        projected_income=100.0,
        projected_expenses=50.0,
        projected_net_cashflow=50.0,
        projected_cumulative_cashflow=50.0,
        projected_savings_contribution=10.0,
        risk_level=ForecastRiskLevel.low,
        notes=[]
    )
    assert point.month_index == 1

def test_invalid_forecast_scenario():
    with pytest.raises(ValidationError):
        MonthlyForecastPoint(
            month_index=1,
            month_label="Month 1",
            scenario="invalid", # Error
            projected_income=100.0,
            projected_expenses=50.0,
            projected_net_cashflow=50.0,
            projected_cumulative_cashflow=50.0,
            projected_savings_contribution=10.0,
            risk_level=ForecastRiskLevel.low,
            notes=[]
        )
