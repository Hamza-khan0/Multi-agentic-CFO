from core.schemas import CashflowForecastReport, MonthlyForecastPoint, ForecastScenario, ForecastRiskLevel, SimulationParameters, SimulationFeasibility
from core.simulation_engine import run_simulation

def create_mock_forecast():
    return CashflowForecastReport(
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
                projected_expenses=500.0,
                projected_net_cashflow=500.0,
                projected_cumulative_cashflow=500.0,
                projected_savings_contribution=0.0,
                risk_level=ForecastRiskLevel.low,
                notes=[]
            ),
            MonthlyForecastPoint(
                month_index=2,
                month_label="Month 2",
                scenario=ForecastScenario.baseline,
                projected_income=1000.0,
                projected_expenses=500.0,
                projected_net_cashflow=500.0,
                projected_cumulative_cashflow=1000.0,
                projected_savings_contribution=0.0,
                risk_level=ForecastRiskLevel.low,
                notes=[]
            )
        ],
        scenario_summaries=[],
        risks=[],
        action_items=[],
        executive_summary="Test",
        assumptions=[],
        generated_at="2026-04-30T00:00:00Z"
    )

def test_run_simulation_feasible():
    forecast = create_mock_forecast()
    params = SimulationParameters(
        goal_description="Small expense",
        one_time_expense=200.0,
        one_time_expense_month=1
    )
    
    points, feasibility = run_simulation(forecast, params)
    
    assert feasibility == SimulationFeasibility.feasible
    assert points[0].simulated_cashflow == 300.0
    assert points[0].simulated_cumulative == 300.0
    assert points[1].simulated_cashflow == 500.0
    assert points[1].simulated_cumulative == 800.0

def test_run_simulation_impossible():
    forecast = create_mock_forecast()
    params = SimulationParameters(
        goal_description="Huge expense",
        one_time_expense=2000.0,
        one_time_expense_month=1
    )
    
    points, feasibility = run_simulation(forecast, params)
    
    assert feasibility == SimulationFeasibility.impossible
    assert points[0].simulated_cashflow == -1500.0
    assert points[0].is_negative == True
    assert points[1].simulated_cumulative == -1000.0
