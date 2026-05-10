import pytest
from pydantic import ValidationError
from core.schemas import SimulationParameters, SimulationReport, SimulationFeasibility, SimulatedForecastPoint

def test_valid_simulation_parameters():
    params = SimulationParameters(
        goal_description="Buy a car",
        one_time_expense=10000.0,
        one_time_expense_month=3,
        recurring_expense_delta=500.0,
        recurring_income_delta=0.0,
        starting_month=4
    )
    assert params.one_time_expense == 10000.0

def test_valid_simulation_report():
    report = SimulationReport(
        simulation_id="1",
        currency="USD",
        parameters=SimulationParameters(goal_description="Test"),
        feasibility=SimulationFeasibility.feasible,
        simulated_points=[],
        executive_summary="Test",
        recommendations=[],
        generated_at="2026-04-30T00:00:00Z"
    )
    assert report.simulation_id == "1"
