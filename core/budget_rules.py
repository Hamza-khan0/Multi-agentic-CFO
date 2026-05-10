import uuid
from typing import List, Dict, Any
from datetime import datetime
from .schemas import (
    ClassifiedTransaction, PolicyReport, MonthlyBudgetPlan, BudgetHealthScore, 
    BudgetRiskLevel, BudgetCategoryPlan, BudgetPriority, SavingsTarget, 
    BudgetActionItem, BudgetActionType, PrimaryCategory
)
from .knowledge_base import knowledge_base

def calculate_monthly_baseline(transactions: List[ClassifiedTransaction], policy_report: PolicyReport) -> Dict[str, Any]:
    # In a real app we'd calculate date difference, but we approximate to 1 month for the MVP unless dates span > 1 month.
    # For now, we take total income and expenses as the monthly baseline since mock data is usually ~1 month.
    income = policy_report.total_income
    expenses = policy_report.total_expenses
    cashflow = policy_report.net_cashflow
    
    cat_spend = {cat.category: cat.total_spent for cat in policy_report.category_summaries if cat.total_spent > 0}
    
    disc_spend = sum(cat.total_spent for cat in policy_report.category_summaries if cat.category == PrimaryCategory.Discretionary.value)
    ess_spend = sum(cat.total_spent for cat in policy_report.category_summaries if cat.category == PrimaryCategory.Essential.value)
    bus_spend = sum(cat.total_spent for cat in policy_report.category_summaries if cat.category == PrimaryCategory.Business.value)
    
    return {
        "monthly_income": income,
        "monthly_expenses": expenses,
        "monthly_cashflow": cashflow,
        "category_spend": cat_spend,
        "discretionary_spend": disc_spend,
        "essential_spend": ess_spend,
        "business_spend": bus_spend
    }

def calculate_budget_health_score(baseline: Dict[str, Any], policy_report: PolicyReport) -> BudgetHealthScore:
    score = 70
    positives = []
    negatives = []
    
    income = baseline["monthly_income"]
    cashflow = baseline["monthly_cashflow"]
    disc_spend = baseline["discretionary_spend"]
    ess_spend = baseline["essential_spend"]
    
    if cashflow > 0:
        score += 10
        positives.append("Positive monthly cashflow")
    else:
        score -= 15
        negatives.append("Negative monthly cashflow")
        
    if income > 0:
        if (disc_spend / income) < 0.30:
            score += 10
            positives.append("Manageable discretionary spending")
        elif (disc_spend / income) > 0.40:
            score -= 10
            negatives.append("High discretionary spending relative to income")
            
        if (ess_spend / income) > 0.60:
            score -= 5
            negatives.append("Essential spending takes up a large portion of income")
            
    if policy_report.money_leaks:
        score -= 10
        negatives.append(f"Identified {len(policy_report.money_leaks)} potential money leaks")
    else:
        score += 5
        positives.append("No obvious money leaks detected")
        
    score = max(0, min(100, score))
    
    if score >= 80:
        risk = BudgetRiskLevel.low
    elif score >= 60:
        risk = BudgetRiskLevel.medium
    elif score >= 40:
        risk = BudgetRiskLevel.high
    else:
        risk = BudgetRiskLevel.critical
        
    return BudgetHealthScore(
        score=score,
        risk_level=risk,
        positive_factors=positives,
        negative_factors=negatives,
        explanation=f"Based on your cashflow and spending ratios, your budget health is {'good' if score >= 70 else 'needs attention'}."
    )

def recommend_category_limits(baseline: Dict[str, Any], policy_report: PolicyReport, heuristics: dict) -> List[BudgetCategoryPlan]:
    plans = []
    
    for cat, spend in baseline["category_spend"].items():
        limit = spend
        priority = BudgetPriority.important
        reasoning = "Current spending level"
        
        if cat == PrimaryCategory.Essential.value:
            priority = BudgetPriority.essential
            reasoning = "Preserve essential spending unless structural changes are made."
        elif cat == PrimaryCategory.Discretionary.value:
            if baseline["monthly_cashflow"] < 0:
                cut_ratio = heuristics.get("discretionary_cut_when_cashflow_negative", 0.25)
                limit = spend * (1.0 - cut_ratio)
                priority = BudgetPriority.reduce
                reasoning = "Cashflow is negative. Reducing discretionary spend is critical."
            else:
                cut_ratio = heuristics.get("discretionary_cut_when_overspending", 0.15)
                limit = spend * (1.0 - cut_ratio)
                priority = BudgetPriority.reduce
                reasoning = "Reduce discretionary spending to increase savings."
        elif cat == PrimaryCategory.Business.value:
            priority = BudgetPriority.review
            reasoning = "Ensure these are legitimate business expenses and well-documented."
            
        diff = limit - spend
        
        plans.append(BudgetCategoryPlan(
            category=cat,
            current_monthly_spend=round(spend, 2),
            recommended_monthly_limit=round(limit, 2),
            difference=round(diff, 2),
            priority=priority,
            reasoning=reasoning
        ))
        
    return plans

def identify_budget_actions(transactions: List[ClassifiedTransaction], policy_report: PolicyReport, baseline: Dict[str, Any]) -> List[BudgetActionItem]:
    actions = []
    
    for leak in policy_report.money_leaks:
        actions.append(BudgetActionItem(
            action_id=f"act_{uuid.uuid4().hex[:6]}",
            action_type=BudgetActionType.review_subscription if "subscription" in leak.leak_type else BudgetActionType.investigate_anomaly,
            title=f"Resolve Leak: {leak.title}",
            explanation=leak.description,
            related_transaction_ids=leak.related_transaction_ids,
            estimated_monthly_impact=leak.estimated_monthly_impact,
            estimated_annual_impact=leak.estimated_annual_impact,
            priority=BudgetPriority.important,
            risk_level=BudgetRiskLevel.medium,
            action_steps=["Review transactions", "Cancel or negotiate service"],
            disclaimer="Verify with merchant before cancelling."
        ))
        
    if baseline["monthly_cashflow"] < 0:
        actions.append(BudgetActionItem(
            action_id=f"act_{uuid.uuid4().hex[:6]}",
            action_type=BudgetActionType.cut_expense,
            title="Repair Negative Cashflow",
            explanation="You are spending more than you earn. Immediate cuts to discretionary spending are required.",
            related_transaction_ids=[],
            estimated_monthly_impact=abs(baseline["monthly_cashflow"]),
            estimated_annual_impact=abs(baseline["monthly_cashflow"]) * 12,
            priority=BudgetPriority.essential,
            risk_level=BudgetRiskLevel.critical,
            action_steps=["Freeze non-essential spending", "Review all subscriptions"],
            disclaimer="This is an urgent recommendation based on data provided."
        ))
        
    return actions

def calculate_savings_targets(baseline: Dict[str, Any], policy_report: PolicyReport) -> List[SavingsTarget]:
    targets = []
    heuristics = knowledge_base.get_budget_heuristics()
    cashflow = baseline["monthly_cashflow"]
    
    if cashflow > 0:
        # Suggest Emergency Fund
        ef_ratio = heuristics.get("emergency_fund_default_ratio", 0.20)
        target = cashflow * ef_ratio
        
        targets.append(SavingsTarget(
            target_id=f"sav_{uuid.uuid4().hex[:6]}",
            title="Emergency Fund Contribution",
            monthly_target=round(target, 2),
            annual_target=round(target * 12, 2),
            priority=BudgetPriority.essential,
            reasoning="Building a safety net is the first step to financial security.",
            action_steps=["Set up automatic transfer on payday"]
        ))
        
    return targets

def build_deterministic_budget_plan(transactions: List[ClassifiedTransaction], policy_report: PolicyReport) -> MonthlyBudgetPlan:
    heuristics = knowledge_base.get_budget_heuristics()
    baseline = calculate_monthly_baseline(transactions, policy_report)
    health = calculate_budget_health_score(baseline, policy_report)
    cat_plans = recommend_category_limits(baseline, policy_report, heuristics)
    actions = identify_budget_actions(transactions, policy_report, baseline)
    targets = calculate_savings_targets(baseline, policy_report)
    
    rec_expenses = sum(p.recommended_monthly_limit for p in cat_plans)
    rec_savings = sum(t.monthly_target for t in targets)
    rec_ef = sum(t.monthly_target for t in targets if "Emergency" in t.title)
    
    return MonthlyBudgetPlan(
        plan_id=f"budget_fallback_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        period_start=policy_report.period_start,
        period_end=policy_report.period_end,
        currency=policy_report.currency,
        current_monthly_income=round(baseline["monthly_income"], 2),
        current_monthly_expenses=round(baseline["monthly_expenses"], 2),
        current_monthly_cashflow=round(baseline["monthly_cashflow"], 2),
        recommended_monthly_expenses=round(rec_expenses, 2),
        recommended_monthly_savings=round(rec_savings, 2),
        recommended_emergency_fund_contribution=round(rec_ef, 2),
        budget_health_score=health,
        category_plans=cat_plans,
        savings_targets=targets,
        action_items=actions,
        executive_summary="This is a deterministic fallback budget plan generated because the LLM analysis failed or was bypassed. It contains basic calculated limits and heuristics.",
        generated_at=datetime.utcnow().isoformat() + "Z"
    )
