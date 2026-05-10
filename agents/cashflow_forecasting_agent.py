import json
import logging
from typing import List

from core.api_clients import get_openai_client
from core.config import settings
from core.schemas import ClassifiedTransaction, PolicyReport, MonthlyBudgetPlan, CashflowForecastReport, ForecastScenario
from core.knowledge_base import knowledge_base
from core.forecasting_rules import (
    extract_forecast_baseline, classify_income_stability, 
    calculate_monthly_forecast_points, summarize_scenario, 
    identify_cashflow_risks, create_forecast_action_items, 
    build_deterministic_cashflow_forecast
)

logger = logging.getLogger(__name__)

def run_cashflow_forecaster(transactions: List[ClassifiedTransaction], policy_report: PolicyReport, budget_plan: MonthlyBudgetPlan, use_llm: bool = True) -> CashflowForecastReport:
    if not transactions:
        raise ValueError("No transactions provided to Cashflow Forecasting Agent.")
        
    heuristics = knowledge_base.get_budget_heuristics()
    baseline = extract_forecast_baseline(transactions, policy_report, budget_plan)
    stability = classify_income_stability(transactions)
    
    if not use_llm:
        return build_deterministic_cashflow_forecast(transactions, policy_report, budget_plan)
        
    horizons = heuristics.get("forecasting", {}).get("forecast_horizons_months", [3, 6, 12])
    max_h = max(horizons)
    
    all_points = []
    summaries = []
    
    for scenario in [ForecastScenario.conservative, ForecastScenario.baseline, ForecastScenario.optimistic]:
        points = calculate_monthly_forecast_points(baseline, heuristics, max_h, scenario)
        all_points.extend(points)
        for h in horizons:
            subset = points[:h]
            summaries.append(summarize_scenario(subset))
            
    base_points = [p for p in all_points if p.scenario == ForecastScenario.baseline]
    risks = identify_cashflow_risks(baseline, base_points, stability)
    actions = create_forecast_action_items(risks)
        
    context = {
        "forecast_baseline": baseline,
        "income_stability_classification": stability,
        "deterministic_scenario_summaries": [s.model_dump() for s in summaries],
        "cashflow_risks": [r.model_dump() for r in risks],
        "forecast_action_candidates": [a.model_dump() for a in actions],
        "budget_plan_summary": budget_plan.executive_summary if budget_plan else "No budget plan provided.",
        "policy_report_summary": policy_report.executive_summary,
        "forecasting_heuristics": heuristics.get("forecasting", {})
    }
    
    client = get_openai_client()
    persona = knowledge_base.get_forecasting_persona()
    
    try:
        response = client.beta.chat.completions.parse(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": persona},
                {"role": "user", "content": f"Please generate the CashflowForecastReport based on this data:\n{json.dumps(context)}"}
            ],
            response_format=CashflowForecastReport,
        )
        
        report = response.choices[0].message.parsed
        if report:
            return report
        else:
            raise ValueError("Parsed output is None")
            
    except Exception as e:
        logger.warning(f"LLM Cashflow Forecaster failed: {e}. Falling back to deterministic plan.")
        return build_deterministic_cashflow_forecast(transactions, policy_report, budget_plan)
