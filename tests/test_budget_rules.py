from core.schemas import PolicyReport, BudgetHealthScore, BudgetRiskLevel, PrimaryCategory
from core.budget_rules import calculate_monthly_baseline, calculate_budget_health_score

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

def test_calculate_monthly_baseline():
    policy = create_mock_policy_report()
    baseline = calculate_monthly_baseline([], policy)
    assert baseline["monthly_income"] == 1000.0
    assert baseline["monthly_expenses"] == 500.0

def test_calculate_budget_health_score():
    policy = create_mock_policy_report()
    baseline = {
        "monthly_income": 1000.0,
        "monthly_cashflow": 500.0,
        "discretionary_spend": 100.0,
        "essential_spend": 300.0
    }
    health = calculate_budget_health_score(baseline, policy)
    assert health.score > 70
    assert health.risk_level in [BudgetRiskLevel.low, BudgetRiskLevel.medium]
