from core.schemas import PolicyReport

def build_policy_report_markdown(report: PolicyReport) -> str:
    md = []
    
    md.append("# Personal CFO Policy Report\n")
    md.append("## Disclaimer\n")
    md.append("This is an educational analysis aid and not legal, tax, investment, or financial advice. Review important decisions with a qualified professional.\n")
    
    md.append("## Executive Summary\n")
    md.append(f"{report.executive_summary}\n")
    
    md.append("## Cashflow Snapshot\n")
    md.append(f"- **Total Income**: {report.currency} {report.total_income:,.2f}")
    md.append(f"- **Total Expenses**: {report.currency} {report.total_expenses:,.2f}")
    md.append(f"- **Net Cashflow**: {report.currency} {report.net_cashflow:,.2f}")
    md.append(f"- **Potential Monthly Savings**: {report.currency} {report.total_potential_monthly_savings:,.2f}")
    md.append(f"- **Potential Annual Savings**: {report.currency} {report.total_potential_annual_savings:,.2f}\n")
    
    md.append("## Category Summary\n")
    md.append("| Category | Total Spent | Total Income | Count | Average | % of Expenses |")
    md.append("|---|---|---|---|---|---|")
    for cat in report.category_summaries:
        md.append(f"| {cat.category} | {report.currency} {cat.total_spent:,.2f} | {report.currency} {cat.total_income:,.2f} | {cat.transaction_count} | {report.currency} {cat.average_transaction:,.2f} | {cat.percentage_of_expenses:,.2f}% |")
    md.append("\n")
    
    if report.money_leaks:
        md.append("## Money Leaks\n")
        for leak in report.money_leaks:
            md.append(f"### {leak.title}")
            md.append(f"- **Type**: {leak.leak_type.value}")
            md.append(f"- **Priority**: {leak.priority.value}")
            md.append(f"- **Estimated Monthly Impact**: {report.currency} {leak.estimated_monthly_impact:,.2f}")
            md.append(f"- **Estimated Annual Impact**: {report.currency} {leak.estimated_annual_impact:,.2f}")
            md.append(f"- **Related Transactions**: {', '.join(leak.related_transaction_ids)}")
            md.append(f"\n{leak.description}\n")
            
    if report.tax_review_items:
        md.append("## Tax and Business Expense Review\n")
        for tax in report.tax_review_items:
            md.append(f"### {tax.merchant or 'Unknown Merchant'} ({report.currency} {tax.amount:,.2f})")
            md.append(f"- **Category**: {tax.category}")
            md.append(f"- **Eligibility**: {tax.tax_eligibility}")
            md.append(f"- **Reason**: {tax.reason}")
            md.append(f"- **Suggested Documentation**: {', '.join(tax.suggested_documentation)}")
            md.append(f"- **Transaction ID**: {tax.transaction_id}\n")
            
    if report.recommendations:
        md.append("## Recommendations\n")
        for rec in report.recommendations:
            md.append(f"### {rec.title}")
            md.append(f"- **Priority**: {rec.priority.value}")
            md.append(f"- **Estimated Monthly Saving**: {report.currency} {rec.estimated_monthly_saving:,.2f}")
            md.append(f"- **Estimated Annual Saving**: {report.currency} {rec.estimated_annual_saving:,.2f}")
            md.append(f"\n{rec.explanation}\n")
            if rec.action_steps:
                md.append("**Action Steps:**")
                for step in rec.action_steps:
                    md.append(f"- {step}")
            md.append(f"\n*{rec.disclaimer}*\n")
            
    md.append("## Next Step\n")
    md.append("Phase 3 can add the Budget Strategist Agent to create proactive budget targets based on this analysis.")
    
    return "\n".join(md)
