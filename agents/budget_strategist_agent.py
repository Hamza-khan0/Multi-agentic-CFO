import json
import logging
from typing import List

from core.api_clients import get_openai_client
from core.config import settings
from core.schemas import ClassifiedTransaction, PolicyReport, MonthlyBudgetPlan
from core.knowledge_base import knowledge_base
from core.budget_rules import (
    calculate_monthly_baseline, calculate_budget_health_score, 
    recommend_category_limits, identify_budget_actions, 
    calculate_savings_targets, build_deterministic_budget_plan
)

logger = logging.getLogger(__name__)

def run_budget_strategist(transactions: List[ClassifiedTransaction], policy_report: PolicyReport, use_llm: bool = True) -> MonthlyBudgetPlan:
    if not transactions:
        raise ValueError("No transactions provided to Budget Strategist Agent.")
        
    heuristics = knowledge_base.get_budget_heuristics()
    baseline = calculate_monthly_baseline(transactions, policy_report)
    health = calculate_budget_health_score(baseline, policy_report)
    cat_plans = recommend_category_limits(baseline, policy_report, heuristics)
    actions = identify_budget_actions(transactions, policy_report, baseline)
    targets = calculate_savings_targets(baseline, policy_report)
    
    if not use_llm:
        return build_deterministic_budget_plan(transactions, policy_report)
        
    context = {
        "monthly_baseline": baseline,
        "budget_health_score": health.model_dump(),
        "recommended_category_limits": [p.model_dump() for p in cat_plans],
        "policy_report_summary": policy_report.executive_summary,
        "money_leaks": [l.model_dump() for l in policy_report.money_leaks],
        "recommendations_from_policy_expert": [r.model_dump() for r in policy_report.recommendations],
        "budget_action_candidates": [a.model_dump() for a in actions],
        "savings_target_candidates": [t.model_dump() for t in targets],
        "budget_heuristics": heuristics
    }
    
    client = get_openai_client()
    persona = knowledge_base.get_budget_persona()
    
    try:
        response = client.beta.chat.completions.parse(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": persona},
                {"role": "user", "content": f"Please generate the MonthlyBudgetPlan based on this data:\n{json.dumps(context)}"}
            ],
            response_format=MonthlyBudgetPlan,
        )
        
        plan = response.choices[0].message.parsed
        if plan:
            return plan
        else:
            raise ValueError("Parsed output is None")
            
    except Exception as e:
        logger.warning(f"LLM Budget Strategist failed: {e}. Falling back to deterministic plan.")
        return build_deterministic_budget_plan(transactions, policy_report)
