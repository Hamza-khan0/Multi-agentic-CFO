import json
import logging
from typing import List
from datetime import datetime
from pydantic import ValidationError

from core.api_clients import get_openai_client
from core.config import settings
from core.schemas import ClassifiedTransaction, PolicyReport, CategorySummary, MoneyLeak, TaxReviewItem, PolicyRecommendation
from core.policy_rules import (
    summarize_categories, find_subscription_leaks, find_duplicate_charge_leaks, 
    find_price_spike_leaks, find_possible_deductions, find_discretionary_overspend
)

logger = logging.getLogger(__name__)

from core.knowledge_base import knowledge_base

def generate_deterministic_fallback(
    transactions: List[ClassifiedTransaction], 
    summaries: List[CategorySummary],
    leaks: List[MoneyLeak],
    tax_items: List[TaxReviewItem]
) -> PolicyReport:
    total_income = sum(s.total_income for s in summaries)
    total_expenses = sum(s.total_spent for s in summaries)
    net_cashflow = total_income - total_expenses
    
    total_monthly_saving = sum(l.estimated_monthly_impact for l in leaks)
    total_annual_saving = sum(l.estimated_annual_impact for l in leaks)
    
    return PolicyReport(
        report_id=f"policy_fallback_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        period_start=min([t.date for t in transactions]) if transactions else None,
        period_end=max([t.date for t in transactions]) if transactions else None,
        currency=transactions[0].currency if transactions else "USD",
        total_income=round(total_income, 2),
        total_expenses=round(total_expenses, 2),
        net_cashflow=round(net_cashflow, 2),
        total_potential_monthly_savings=round(total_monthly_saving, 2),
        total_potential_annual_savings=round(total_annual_saving, 2),
        category_summaries=summaries,
        money_leaks=leaks,
        tax_review_items=tax_items,
        recommendations=[], # Fallback doesn't generate smart recommendations
        executive_summary="This is a deterministic fallback report generated because the LLM analysis failed or was bypassed. It contains basic summaries and deterministic anomaly checks.",
        generated_at=datetime.utcnow().isoformat() + "Z"
    )

def run_policy_expert(transactions: List[ClassifiedTransaction], use_llm: bool = True) -> PolicyReport:
    if not transactions:
        raise ValueError("No transactions provided to Policy Expert Agent.")
        
    # 1. Run Deterministic Policy Rules
    summaries = summarize_categories(transactions)
    leaks = []
    leaks.extend(find_subscription_leaks(transactions))
    leaks.extend(find_duplicate_charge_leaks(transactions))
    leaks.extend(find_price_spike_leaks(transactions))
    leaks.extend(find_discretionary_overspend(transactions))
    tax_items = find_possible_deductions(transactions)
    
    if not use_llm:
        return generate_deterministic_fallback(transactions, summaries, leaks, tax_items)
        
    # 2. Prepare Context for LLM
    context = {
        "transactions": [t.model_dump() for t in transactions],
        "deterministic_summaries": [s.model_dump() for s in summaries],
        "deterministic_leaks": [l.model_dump() for l in leaks],
        "deterministic_tax_items": [t.model_dump() for t in tax_items]
    }
    
    client = get_openai_client()
    
    persona = knowledge_base.get_system_persona()
    tax_rules = knowledge_base.get_tax_rules()
    dynamic_system_prompt = f"{persona}\n\n{tax_rules}"
    
    try:
        response = client.beta.chat.completions.parse(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": dynamic_system_prompt},
                {"role": "user", "content": f"Please generate the PolicyReport based on this data:\n{json.dumps(context)}"}
            ],
            response_format=PolicyReport,
        )
        
        report = response.choices[0].message.parsed
        if report:
            return report
        else:
            raise ValueError("Parsed output is None")
            
    except Exception as e:
        logger.warning(f"LLM Policy Expert failed: {e}. Falling back to deterministic report.")
        return generate_deterministic_fallback(transactions, summaries, leaks, tax_items)
