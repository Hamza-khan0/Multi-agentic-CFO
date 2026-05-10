from typing import List, Tuple
from core.schemas import CashflowForecastReport, SimulationParameters, SimulatedForecastPoint, SimulationFeasibility, ForecastScenario

def run_simulation(forecast: CashflowForecastReport, params: SimulationParameters) -> Tuple[List[SimulatedForecastPoint], SimulationFeasibility]:
    """
    Applies the simulation parameters to the baseline scenario of the given forecast.
    Returns the simulated points and the overall feasibility.
    """
    baseline_points = [p for p in forecast.monthly_forecasts if p.scenario == ForecastScenario.baseline]
    
    # Sort by month_index to ensure chronological order
    baseline_points.sort(key=lambda x: x.month_index)
    
    simulated_points = []
    current_cumulative = 0.0
    
    is_ever_negative = False
    
    for point in baseline_points:
        month = point.month_index
        
        simulated_net_cashflow = point.projected_net_cashflow
        
        # Apply recurring deltas
        if month >= params.starting_month:
            simulated_net_cashflow += params.recurring_income_delta
            simulated_net_cashflow -= params.recurring_expense_delta
            
        # Apply one-time delta
        if month == params.one_time_expense_month:
            simulated_net_cashflow -= params.one_time_expense
            
        current_cumulative += simulated_net_cashflow
        
        is_negative = current_cumulative < 0
        if is_negative:
            is_ever_negative = True
            
        simulated_points.append(SimulatedForecastPoint(
            month_index=month,
            month_label=point.month_label,
            original_cashflow=point.projected_net_cashflow,
            simulated_cashflow=simulated_net_cashflow,
            original_cumulative=point.projected_cumulative_cashflow,
            simulated_cumulative=current_cumulative,
            is_negative=is_negative
        ))
        
    feasibility = SimulationFeasibility.feasible
    if is_ever_negative:
        # If the final cumulative is negative, it's impossible. If only temporary, high risk.
        if current_cumulative < 0:
            feasibility = SimulationFeasibility.impossible
        else:
            feasibility = SimulationFeasibility.high_risk
            
    return simulated_points, feasibility
