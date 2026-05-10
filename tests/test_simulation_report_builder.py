from core.schemas import SimulationReport, SimulationParameters, SimulationFeasibility, SimulatedForecastPoint
from core.simulation_report_builder import build_simulation_report_markdown

def test_build_simulation_report_markdown():
    report = SimulationReport(
        simulation_id="1",
        currency="USD",
        parameters=SimulationParameters(
            goal_description="Buy a car",
            one_time_expense=10000.0,
            one_time_expense_month=1
        ),
        feasibility=SimulationFeasibility.high_risk,
        simulated_points=[
            SimulatedForecastPoint(
                month_index=1,
                month_label="Month 1",
                original_cashflow=1000.0,
                simulated_cashflow=-9000.0,
                original_cumulative=1000.0,
                simulated_cumulative=-9000.0,
                is_negative=True
            )
        ],
        executive_summary="This is risky.",
        recommendations=["Save more."],
        generated_at="2026-04-30T00:00:00Z"
    )
    
    md = build_simulation_report_markdown(report)
    assert "Buy a car" in md
    assert "HIGH_RISK" in md
    assert "This is risky." in md
    assert "Save more." in md
    assert "YES" in md
