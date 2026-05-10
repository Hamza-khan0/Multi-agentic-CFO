from core.schemas import SimulationReport

def build_simulation_report_markdown(report: SimulationReport) -> str:
    md = []
    md.append("# Personal CFO What-If Simulation Report\n")
    
    md.append(f"**Goal/Scenario:** {report.parameters.goal_description}")
    md.append(f"**Feasibility Score:** {report.feasibility.value.upper()}\n")
    
    md.append("## Executive Summary")
    md.append(f"{report.executive_summary}\n")
    
    md.append("## Simulation Parameters")
    md.append(f"- **One-Time Expense:** {report.currency} {report.parameters.one_time_expense:,.2f} (Month {report.parameters.one_time_expense_month})")
    md.append(f"- **Recurring Expense Change:** {report.currency} {report.parameters.recurring_expense_delta:,.2f}/mo (Starts Month {report.parameters.starting_month})")
    md.append(f"- **Recurring Income Change:** {report.currency} {report.parameters.recurring_income_delta:,.2f}/mo (Starts Month {report.parameters.starting_month})\n")
    
    md.append("## Month-by-Month Projection")
    md.append("| Month | Original Cumulative | Simulated Cumulative | Diff | Negative? |")
    md.append("|---|---|---|---|---|")
    
    for pt in report.simulated_points:
        diff = pt.simulated_cumulative - pt.original_cumulative
        neg_flag = "⚠️ YES" if pt.is_negative else "No"
        md.append(f"| {pt.month_label} | {report.currency} {pt.original_cumulative:,.2f} | {report.currency} {pt.simulated_cumulative:,.2f} | {report.currency} {diff:,.2f} | {neg_flag} |")
    md.append("\n")
    
    if report.recommendations:
        md.append("## Recommendations")
        for rec in report.recommendations:
            md.append(f"- {rec}")
            
    return "\n".join(md)
