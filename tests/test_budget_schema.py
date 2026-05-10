import pytest
from pydantic import ValidationError
from core.schemas import MonthlyBudgetPlan

def test_valid_monthly_budget_plan():
    plan = MonthlyBudgetPlan(
        plan_id="1",
        currency="USD",
        current_monthly_income=100.0,
        current_monthly_expenses=50.0,
        current_monthly_cashflow=50.0,
        recommended_monthly_expenses=40.0,
        recommended_monthly_savings=10.0,
        recommended_emergency_fund_contribution=5.0,
        budget_health_score={
            "score": 85,
            "risk_level": "low",
            "positive_factors": [],
            "negative_factors": [],
            "explanation": "Test"
        },
        category_plans=[],
        savings_targets=[],
        action_items=[],
        executive_summary="Test",
        generated_at="2026-04-26T00:00:00Z"
    )
    assert plan.plan_id == "1"
    assert plan.budget_health_score.score == 85

def test_invalid_health_score():
    with pytest.raises(ValidationError):
        MonthlyBudgetPlan(
            plan_id="1",
            currency="USD",
            current_monthly_income=100.0,
            current_monthly_expenses=50.0,
            current_monthly_cashflow=50.0,
            recommended_monthly_expenses=40.0,
            recommended_monthly_savings=10.0,
            recommended_emergency_fund_contribution=5.0,
            budget_health_score={
                "score": 105, # invalid
                "risk_level": "low",
                "positive_factors": [],
                "negative_factors": [],
                "explanation": "Test"
            },
            category_plans=[],
            savings_targets=[],
            action_items=[],
            executive_summary="Test",
            generated_at="2026-04-26T00:00:00Z"
        )
