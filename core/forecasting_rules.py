import uuid
from typing import List, Dict, Any
from datetime import datetime, timedelta
from .schemas import (
    ClassifiedTransaction, PolicyReport, MonthlyBudgetPlan,
    ForecastScenario, ForecastRiskLevel, ForecastActionType,
    MonthlyForecastPoint, ForecastScenarioSummary, CashflowRisk,
    ForecastActionItem, CashflowForecastReport, PrimaryCategory
)
from .knowledge_base import knowledge_base

def extract_forecast_baseline(transactions: List[ClassifiedTransaction], policy_report: PolicyReport, budget_plan: MonthlyBudgetPlan) -> Dict[str, Any]:
    return {
        "base_monthly_income": budget_plan.current_monthly_income if budget_plan else policy_report.total_income,
        "base_monthly_expenses": budget_plan.current_monthly_expenses if budget_plan else policy_report.total_expenses,
        "base_monthly_cashflow": budget_plan.current_monthly_cashflow if budget_plan else policy_report.net_cashflow,
        "recommended_monthly_expenses": budget_plan.recommended_monthly_expenses if budget_plan else policy_report.total_expenses,
        "recommended_monthly_savings": budget_plan.recommended_monthly_savings if budget_plan else 0.0,
        "anomaly_count": sum(1 for t in transactions if t.is_anomaly),
        "money_leak_count": len(policy_report.money_leaks),
        "budget_health_score": budget_plan.budget_health_score.score if budget_plan else 50
    }

def classify_income_stability(transactions: List[ClassifiedTransaction]) -> str:
    income_txns = [t for t in transactions if t.transaction_type == "income" and t.amount > 0]
    if not income_txns:
        return "unknown"
        
    recurring_income = [t for t in income_txns if t.is_recurring]
    
    if len(recurring_income) == len(income_txns):
        return "stable"
    elif len(recurring_income) > 0:
        return "moderate"
    else:
        return "unstable"

def calculate_monthly_forecast_points(baseline: Dict[str, Any], heuristics: dict, horizon_months: int, scenario: ForecastScenario) -> List[MonthlyForecastPoint]:
    f_heuristics = heuristics.get("forecasting", {})
    points = []
    
    income_mult = f_heuristics.get(f"{scenario.value}_income_multiplier", 1.0)
    expense_mult = f_heuristics.get(f"{scenario.value}_expense_multiplier", 1.0)
    inflation_rate = f_heuristics.get("default_inflation_monthly_rate", 0.003)
    
    cumulative_cashflow = 0.0
    
    for i in range(1, horizon_months + 1):
        # Compound inflation on expenses
        compound_inflation = (1 + inflation_rate) ** i
        
        proj_income = baseline["base_monthly_income"] * income_mult
        proj_expenses = baseline["recommended_monthly_expenses"] * expense_mult * compound_inflation
        
        if baseline["budget_health_score"] < 60:
            # If budget health is poor, savings contributions are less likely to happen fully
            proj_savings = baseline["recommended_monthly_savings"] * 0.5
        else:
            proj_savings = baseline["recommended_monthly_savings"]
            
        proj_net = proj_income - proj_expenses
        cumulative_cashflow += proj_net
        
        if proj_net < 0:
            risk = ForecastRiskLevel.high
            notes = ["Projected monthly shortfall."]
        elif proj_net < baseline["base_monthly_income"] * f_heuristics.get("low_surplus_warning_ratio", 0.05):
            risk = ForecastRiskLevel.medium
            notes = ["Low surplus. Minor unexpected expense could cause shortfall."]
        else:
            risk = ForecastRiskLevel.low
            notes = ["Healthy projected cashflow."]
            
        points.append(MonthlyForecastPoint(
            month_index=i,
            month_label=f"Month {i}",
            scenario=scenario,
            projected_income=round(proj_income, 2),
            projected_expenses=round(proj_expenses, 2),
            projected_net_cashflow=round(proj_net, 2),
            projected_cumulative_cashflow=round(cumulative_cashflow, 2),
            projected_savings_contribution=round(proj_savings, 2),
            risk_level=risk,
            notes=notes
        ))
        
    return points

def summarize_scenario(monthly_points: List[MonthlyForecastPoint]) -> ForecastScenarioSummary:
    if not monthly_points:
        raise ValueError("No points provided to summarize")
        
    scenario = monthly_points[0].scenario
    horizon = len(monthly_points)
    
    total_income = sum(p.projected_income for p in monthly_points)
    total_expenses = sum(p.projected_expenses for p in monthly_points)
    total_net = sum(p.projected_net_cashflow for p in monthly_points)
    cumulative = monthly_points[-1].projected_cumulative_cashflow
    
    shortfalls = [p.month_label for p in monthly_points if p.projected_net_cashflow < 0]
    surpluses = [p.month_label for p in monthly_points if p.projected_net_cashflow > 0]
    
    if len(shortfalls) > horizon / 2:
        risk = ForecastRiskLevel.critical
        summary = "Critical structural cashflow deficit."
    elif shortfalls:
        risk = ForecastRiskLevel.high
        summary = "Intermittent cashflow shortfalls."
    elif total_net < total_income * 0.05:
        risk = ForecastRiskLevel.medium
        summary = "Tight margins, vulnerable to shocks."
    else:
        risk = ForecastRiskLevel.low
        summary = "Healthy, sustainable cashflow trajectory."
        
    return ForecastScenarioSummary(
        scenario=scenario,
        horizon_months=horizon,
        total_projected_income=round(total_income, 2),
        total_projected_expenses=round(total_expenses, 2),
        total_projected_net_cashflow=round(total_net, 2),
        ending_cumulative_cashflow=round(cumulative, 2),
        shortfall_months=shortfalls,
        surplus_months=surpluses,
        risk_level=risk,
        summary=summary
    )

def identify_cashflow_risks(baseline: Dict[str, Any], points: List[MonthlyForecastPoint], stability: str) -> List[CashflowRisk]:
    risks = []
    shortfalls = [p.month_label for p in points if p.projected_net_cashflow < 0]
    
    if shortfalls:
        risks.append(CashflowRisk(
            risk_id=f"risk_{uuid.uuid4().hex[:6]}",
            title="Projected Cashflow Shortfall",
            description=f"Negative net cashflow projected in {len(shortfalls)} months.",
            risk_level=ForecastRiskLevel.critical if len(shortfalls) > 2 else ForecastRiskLevel.high,
            related_months=shortfalls,
            related_transaction_ids=[],
            estimated_impact=sum(abs(p.projected_net_cashflow) for p in points if p.projected_net_cashflow < 0),
            recommended_action="Immediately reduce discretionary spending and delay non-essential purchases."
        ))
        
    if stability == "unstable":
        risks.append(CashflowRisk(
            risk_id=f"risk_{uuid.uuid4().hex[:6]}",
            title="High Income Volatility",
            description="Income history lacks stable recurring patterns, making projections highly uncertain.",
            risk_level=ForecastRiskLevel.high,
            related_months=[p.month_label for p in points],
            related_transaction_ids=[],
            estimated_impact=0.0,
            recommended_action="Build an extended emergency cash buffer."
        ))
        
    if baseline["budget_health_score"] < 60:
        risks.append(CashflowRisk(
            risk_id=f"risk_{uuid.uuid4().hex[:6]}",
            title="Weak Starting Budget Health",
            description="The starting budget is structurally weak, making long-term compounding dangerous.",
            risk_level=ForecastRiskLevel.medium,
            related_months=[],
            related_transaction_ids=[],
            estimated_impact=0.0,
            recommended_action="Implement the recommended Phase 3 Budget cuts immediately."
        ))
        
    return risks

def create_forecast_action_items(risks: List[CashflowRisk]) -> List[ForecastActionItem]:
    actions = []
    
    for r in risks:
        action_type = ForecastActionType.other
        if "Shortfall" in r.title:
            action_type = ForecastActionType.reduce_discretionary_spend
        elif "Volatility" in r.title:
            action_type = ForecastActionType.build_cash_buffer
            
        actions.append(ForecastActionItem(
            action_id=f"fact_{uuid.uuid4().hex[:6]}",
            action_type=action_type,
            title=f"Mitigate: {r.title}",
            explanation=r.description,
            estimated_monthly_impact=round(r.estimated_impact / 12, 2),
            estimated_annual_impact=round(r.estimated_impact, 2),
            priority=r.risk_level,
            action_steps=[r.recommended_action],
            disclaimer="Action based on deterministic projection models."
        ))
        
    return actions

def build_deterministic_cashflow_forecast(transactions: List[ClassifiedTransaction], policy_report: PolicyReport, budget_plan: MonthlyBudgetPlan) -> CashflowForecastReport:
    heuristics = knowledge_base.get_budget_heuristics()
    baseline = extract_forecast_baseline(transactions, policy_report, budget_plan)
    stability = classify_income_stability(transactions)
    
    horizons = heuristics.get("forecasting", {}).get("forecast_horizons_months", [3, 6, 12])
    
    all_points = []
    summaries = []
    
    # We generate points for max horizon, then slice
    max_h = max(horizons)
    for scenario in [ForecastScenario.conservative, ForecastScenario.baseline, ForecastScenario.optimistic]:
        points = calculate_monthly_forecast_points(baseline, heuristics, max_h, scenario)
        all_points.extend(points)
        
        for h in horizons:
            subset = points[:h]
            summaries.append(summarize_scenario(subset))
            
    # Derive risks from baseline scenario out to max horizon
    base_points = [p for p in all_points if p.scenario == ForecastScenario.baseline]
    risks = identify_cashflow_risks(baseline, base_points, stability)
    actions = create_forecast_action_items(risks)
    
    return CashflowForecastReport(
        forecast_id=f"forecast_fallback_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        period_start=policy_report.period_start,
        period_end=policy_report.period_end,
        currency=policy_report.currency,
        forecast_generated_for_months=horizons,
        base_monthly_income=round(baseline["base_monthly_income"], 2),
        base_monthly_expenses=round(baseline["base_monthly_expenses"], 2),
        base_monthly_cashflow=round(baseline["base_monthly_cashflow"], 2),
        recommended_monthly_expenses=round(baseline["recommended_monthly_expenses"], 2),
        recommended_monthly_savings=round(baseline["recommended_monthly_savings"], 2),
        monthly_forecasts=all_points,
        scenario_summaries=summaries,
        risks=risks,
        action_items=actions,
        executive_summary="This is a deterministic fallback Cashflow Forecast generated because the LLM analysis failed or was bypassed. It contains pre-calculated compound projections.",
        assumptions=[
            "Forecasts are estimates based purely on recent historical data.",
            "Inflation is compounded monthly on expenses.",
            "Savings contributions are reduced if baseline budget health is poor."
        ],
        generated_at=datetime.utcnow().isoformat() + "Z"
    )
