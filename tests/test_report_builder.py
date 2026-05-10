from core.schemas import PolicyReport
from core.report_builder import build_policy_report_markdown

def test_build_policy_report_markdown():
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
        executive_summary="Test Executive Summary",
        generated_at="2026-04-26T00:00:00Z"
    )
    md = build_policy_report_markdown(report)
    assert "# Personal CFO Policy Report" in md
    assert "## Disclaimer" in md
    assert "Test Executive Summary" in md
    assert "50.00" in md
