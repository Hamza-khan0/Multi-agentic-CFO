import pytest
from pydantic import ValidationError
from core.schemas import PolicyReport, RecommendationPriority

def test_valid_policy_report():
    report = PolicyReport(
        report_id="1",
        currency="USD",
        total_income=100.0,
        total_expenses=50.0,
        net_cashflow=50.0,
        total_potential_monthly_savings=10.0,
        total_potential_annual_savings=120.0,
        category_summaries=[],
        money_leaks=[],
        tax_review_items=[],
        recommendations=[],
        executive_summary="Test",
        generated_at="2026-04-26T00:00:00Z"
    )
    assert report.report_id == "1"

def test_invalid_priority():
    with pytest.raises(ValidationError):
        PolicyReport(
            report_id="1",
            currency="USD",
            total_income=100.0,
            total_expenses=50.0,
            net_cashflow=50.0,
            total_potential_monthly_savings=10.0,
            total_potential_annual_savings=120.0,
            category_summaries=[],
            money_leaks=[{
                "leak_id": "L1",
                "leak_type": "subscription_leak",
                "title": "Netflix",
                "description": "Test",
                "related_transaction_ids": ["1"],
                "estimated_monthly_impact": 10.0,
                "estimated_annual_impact": 120.0,
                "priority": "invalid_priority" # Invalid priority enum
            }],
            tax_review_items=[],
            recommendations=[],
            executive_summary="Test",
            generated_at="2026-04-26T00:00:00Z"
        )
