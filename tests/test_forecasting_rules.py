from core.schemas import PolicyReport, MonthlyBudgetPlan, ForecastScenario, BudgetHealthScore, BudgetRiskLevel
from core.forecasting_rules import extract_forecast_baseline, calculate_monthly_forecast_points, summarize_scenario

def create_mock_policy_report():
    return PolicyReport(
        report_id="1",
        currency="USD",
        total_income=1000.0,
        total_expenses=500.0,
        net_cashflow=500.0,
        total_potential_monthly_savings=0.0,
        total_potential_annual_savings=0.0,
        category_summaries=[],
        money_leaks=[],
        tax_review_items=[],
        recommendations=[],
        executive_summary="Test",
        generated_at="2026-04-26T00:00:00Z"
    )

def create_mock_budget_plan():
    return MonthlyBudgetPlan(
        plan_id="1",
        currency="USD",
        current_monthly_income=1000.0,
        current_monthly_expenses=500.0,
        current_monthly_cashflow=500.0,
        recommended_monthly_expenses=400.0,
        recommended_monthly_savings=100.0,
        recommended_emergency_fund_contribution=50.0,
        budget_health_score=BudgetHealthScore(
            score=85,
            risk_level=BudgetRiskLevel.low,
            positive_factors=[],
            negative_factors=[],
            explanation="Test"
        ),
        category_plans=[],
        savings_targets=[],
        action_items=[],
        executive_summary="Test",
        generated_at="2026-04-26T00:00:00Z"
    )

def test_extract_forecast_baseline():
    policy = create_mock_policy_report()
    budget = create_mock_budget_plan()
    baseline = extract_forecast_baseline([], policy, budget)
    assert baseline["base_monthly_income"] == 1000.0
    assert baseline["recommended_monthly_expenses"] == 400.0

def test_calculate_monthly_forecast_points():
    policy = create_mock_policy_report()
    budget = create_mock_budget_plan()
    baseline = extract_forecast_baseline([], policy, budget)
    
    heuristics = {
        "forecasting": {
            "baseline_income_multiplier": 1.0,
            "baseline_expense_multiplier": 1.0,
            "default_inflation_monthly_rate": 0.0
        }
    }
    
    points = calculate_monthly_forecast_points(baseline, heuristics, 3, ForecastScenario.baseline)
    assert len(points) == 3
    assert points[0].projected_income == 1000.0
    assert points[0].projected_expenses == 400.0

def test_summarize_scenario():
    policy = create_mock_policy_report()
    budget = create_mock_budget_plan()
    baseline = extract_forecast_baseline([], policy, budget)
    heuristics = {"forecasting": {"baseline_income_multiplier": 1.0, "baseline_expense_multiplier": 1.0, "default_inflation_monthly_rate": 0.0}}
    points = calculate_monthly_forecast_points(baseline, heuristics, 3, ForecastScenario.baseline)
    summary = summarize_scenario(points)
    assert summary.horizon_months == 3
    assert summary.total_projected_income == 3000.0
