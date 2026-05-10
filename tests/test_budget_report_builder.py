from core.schemas import MonthlyBudgetPlan
from core.budget_report_builder import build_budget_plan_markdown

def test_build_budget_plan_markdown():
    plan = MonthlyBudgetPlan(
        plan_id="1",
        currency="USD",
        current_monthly_income=1000.0,
        current_monthly_expenses=500.0,
        current_monthly_cashflow=500.0,
        recommended_monthly_expenses=400.0,
        recommended_monthly_savings=100.0,
        recommended_emergency_fund_contribution=50.0,
        budget_health_score={
            "score": 85,
            "risk_level": "low",
            "positive_factors": ["Test"],
            "negative_factors": [],
            "explanation": "Test"
        },
        category_plans=[],
        savings_targets=[],
        action_items=[],
        executive_summary="Test Executive Summary",
        generated_at="2026-04-26T00:00:00Z"
    )
    md = build_budget_plan_markdown(plan)
    assert "# Personal CFO Monthly Budget Plan" in md
    assert "## Disclaimer" in md
    assert "Test Executive Summary" in md
    assert "1,000.00" in md
