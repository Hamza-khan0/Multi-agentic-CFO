from core.schemas import CashflowForecastReport

def build_cashflow_forecast_markdown(report: CashflowForecastReport) -> str:
    md = []
    
    md.append("# Personal CFO Cashflow Forecast\n")
    md.append("## Disclaimer\n")
    md.append("This is an educational cashflow forecasting aid and not legal, tax, investment, or financial advice. Forecasts are estimates only and should be reviewed before making important financial decisions.\n")
    
    md.append("## Executive Summary\n")
    md.append(f"{report.executive_summary}\n")
    
    if report.assumptions:
        md.append("## Forecast Assumptions\n")
        for a in report.assumptions:
            md.append(f"- {a}")
        md.append("\n")
        
    md.append("## Baseline Snapshot\n")
    md.append(f"- **Base Monthly Income**: {report.currency} {report.base_monthly_income:,.2f}")
    md.append(f"- **Base Monthly Expenses**: {report.currency} {report.base_monthly_expenses:,.2f}")
    md.append(f"- **Base Monthly Cashflow**: {report.currency} {report.base_monthly_cashflow:,.2f}")
    md.append(f"- **Recommended Monthly Expenses**: {report.currency} {report.recommended_monthly_expenses:,.2f}")
    md.append(f"- **Recommended Monthly Savings**: {report.currency} {report.recommended_monthly_savings:,.2f}\n")
    
    md.append("## Scenario Summaries\n")
    md.append("| Scenario | Horizon | Total Income | Total Expenses | Net Cashflow | Ending Cumulative Cashflow | Risk Level |")
    md.append("|---|---|---|---|---|---|---|")
    for s in report.scenario_summaries:
        md.append(f"| {s.scenario.value} | {s.horizon_months} mo | {report.currency} {s.total_projected_income:,.2f} | {report.currency} {s.total_projected_expenses:,.2f} | {report.currency} {s.total_projected_net_cashflow:,.2f} | {report.currency} {s.ending_cumulative_cashflow:,.2f} | {s.risk_level.value} |")
    md.append("\n")
    
    md.append("## Monthly Forecast (Baseline Scenario)\n")
    md.append("| Month | Scenario | Income | Expenses | Net Cashflow | Cumulative Cashflow | Savings Contribution | Risk |")
    md.append("|---|---|---|---|---|---|---|---|")
    base_points = [p for p in report.monthly_forecasts if p.scenario == "baseline"]
    # If LLM didn't return baseline correctly, just use the first scenario
    if not base_points and report.monthly_forecasts:
        base_points = [p for p in report.monthly_forecasts if p.scenario == report.monthly_forecasts[0].scenario]
        
    for p in base_points:
        md.append(f"| {p.month_label} | {p.scenario.value} | {report.currency} {p.projected_income:,.2f} | {report.currency} {p.projected_expenses:,.2f} | {report.currency} {p.projected_net_cashflow:,.2f} | {report.currency} {p.projected_cumulative_cashflow:,.2f} | {report.currency} {p.projected_savings_contribution:,.2f} | {p.risk_level.value} |")
    md.append("\n")
    
    if report.risks:
        md.append("## Cashflow Risks\n")
        for r in report.risks:
            md.append(f"### {r.title}")
            md.append(f"- **Risk Level**: {r.risk_level.value}")
            md.append(f"- **Estimated Impact**: {report.currency} {r.estimated_impact:,.2f}")
            if r.related_months:
                md.append(f"- **Related Months**: {', '.join(r.related_months)}")
            md.append(f"\n{r.description}\n")
            md.append(f"**Recommended Action**: {r.recommended_action}\n")
            
    if report.action_items:
        md.append("## Action Items\n")
        for a in report.action_items:
            md.append(f"### {a.title}")
            md.append(f"- **Priority**: {a.priority.value}")
            md.append(f"- **Estimated Monthly Impact**: {report.currency} {a.estimated_monthly_impact:,.2f}")
            md.append(f"- **Estimated Annual Impact**: {report.currency} {a.estimated_annual_impact:,.2f}")
            md.append(f"\n{a.explanation}\n")
            if a.action_steps:
                md.append("**Action Steps:**")
                for step in a.action_steps:
                    md.append(f"- {step}")
            md.append(f"\n*{a.disclaimer}*\n")
            
    md.append("## Notes and Limitations\n")
    md.append("- Forecast is based only on provided data.")
    md.append("- More accurate forecasts require more months of bank history.")
    md.append("- Regional tax files are review context only, not legal/tax advice.")
    md.append("- Forecasts are estimates, not guarantees.\n")
    
    md.append("## Next Step\n")
    md.append("Phase 5 can add the Goal Planner / What-If Simulation Agent.")
    
    return "\n".join(md)
