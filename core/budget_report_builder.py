from core.schemas import MonthlyBudgetPlan

def build_budget_plan_markdown(plan: MonthlyBudgetPlan) -> str:
    md = []
    
    md.append("# Personal CFO Monthly Budget Plan\n")
    md.append("## Disclaimer\n")
    md.append("This is an educational budgeting analysis aid and not legal, tax, investment, or financial advice. Review important financial decisions with a qualified professional.\n")
    
    md.append("## Executive Summary\n")
    md.append(f"{plan.executive_summary}\n")
    
    md.append("## Budget Health Score\n")
    md.append(f"- **Score**: {plan.budget_health_score.score} / 100")
    md.append(f"- **Risk Level**: {plan.budget_health_score.risk_level.value.upper()}\n")
    if plan.budget_health_score.positive_factors:
        md.append("**Positive Factors:**")
        for factor in plan.budget_health_score.positive_factors:
            md.append(f"- {factor}")
    if plan.budget_health_score.negative_factors:
        md.append("**Areas for Improvement:**")
        for factor in plan.budget_health_score.negative_factors:
            md.append(f"- {factor}")
    md.append(f"\n*{plan.budget_health_score.explanation}*\n")
    
    md.append("## Monthly Cashflow Snapshot\n")
    md.append(f"- **Current Monthly Income**: {plan.currency} {plan.current_monthly_income:,.2f}")
    md.append(f"- **Current Monthly Expenses**: {plan.currency} {plan.current_monthly_expenses:,.2f}")
    md.append(f"- **Current Monthly Cashflow**: {plan.currency} {plan.current_monthly_cashflow:,.2f}")
    md.append(f"- **Recommended Monthly Expenses**: {plan.currency} {plan.recommended_monthly_expenses:,.2f}")
    md.append(f"- **Recommended Monthly Savings**: {plan.currency} {plan.recommended_monthly_savings:,.2f}")
    md.append(f"- **Recommended Emergency Fund Contribution**: {plan.currency} {plan.recommended_emergency_fund_contribution:,.2f}\n")
    
    md.append("## Category Budget Plan\n")
    md.append("| Category | Current Spend | Recommended Limit | Difference | Priority | Reasoning |")
    md.append("|---|---|---|---|---|---|")
    for cat in plan.category_plans:
        md.append(f"| {cat.category} | {plan.currency} {cat.current_monthly_spend:,.2f} | {plan.currency} {cat.recommended_monthly_limit:,.2f} | {plan.currency} {cat.difference:,.2f} | {cat.priority.value} | {cat.reasoning} |")
    md.append("\n")
    
    if plan.savings_targets:
        md.append("## Savings Targets\n")
        for target in plan.savings_targets:
            md.append(f"### {target.title}")
            md.append(f"- **Priority**: {target.priority.value}")
            md.append(f"- **Monthly Target**: {plan.currency} {target.monthly_target:,.2f}")
            md.append(f"- **Annual Target**: {plan.currency} {target.annual_target:,.2f}")
            md.append(f"\n{target.reasoning}\n")
            if target.action_steps:
                md.append("**Action Steps:**")
                for step in target.action_steps:
                    md.append(f"- {step}")
            md.append("\n")
            
    if plan.action_items:
        md.append("## Action Items for Next 30 Days\n")
        for action in plan.action_items:
            md.append(f"### {action.title}")
            md.append(f"- **Type**: {action.action_type.value}")
            md.append(f"- **Priority**: {action.priority.value}")
            md.append(f"- **Risk Level**: {action.risk_level.value}")
            md.append(f"- **Estimated Monthly Impact**: {plan.currency} {action.estimated_monthly_impact:,.2f}")
            md.append(f"- **Estimated Annual Impact**: {plan.currency} {action.estimated_annual_impact:,.2f}")
            if action.related_transaction_ids:
                md.append(f"- **Related Transactions**: {', '.join(action.related_transaction_ids)}")
            md.append(f"\n{action.explanation}\n")
            if action.action_steps:
                md.append("**Action Steps:**")
                for step in action.action_steps:
                    md.append(f"- {step}")
            md.append(f"\n*{action.disclaimer}*\n")
            
    md.append("## Notes and Limitations\n")
    md.append("- Budget is based only on provided transaction data.")
    md.append("- More accurate results require more months of data.")
    md.append("- Regional tax files are review context only, not legal/tax advice.\n")
    
    md.append("## Next Step\n")
    md.append("Phase 4 can add the Cashflow Forecasting Agent to project this budget into the future.")
    
    return "\n".join(md)
