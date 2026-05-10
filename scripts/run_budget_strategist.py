import typer
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.io import load_json, save_json
from core.schemas import ClassifiedBatch, ClassifiedTransaction, PolicyReport
from core.budget_report_builder import build_budget_plan_markdown
from agents.budget_strategist_agent import run_budget_strategist, build_deterministic_budget_plan

app = typer.Typer()

@app.command()
def generate_budget(
    transactions: str = typer.Option("data/classified_transactions.json", "--transactions", "-t", help="Input JSON file with classified transactions"),
    policy_report: str = typer.Option("data/policy_report.json", "--policy-report", "-p", help="Input JSON file with policy report"),
    output_json: str = typer.Option("data/budget_plan.json", "--output-json", help="Output JSON file for Budget Plan"),
    output_md: str = typer.Option("data/budget_plan.md", "--output-md", help="Output Markdown file for Budget Plan"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run deterministic rules and print sample without LLM call"),
    no_llm: bool = typer.Option(False, "--no-llm", help="Generate deterministic fallback budget plan without LLM call")
):
    typer.echo(f"Loading classified transactions from {transactions}...")
    try:
        t_data = load_json(transactions)
        if "transactions" in t_data:
            batch = ClassifiedBatch(**t_data)
            txns = batch.transactions
        else:
            txns = [ClassifiedTransaction(**t) for t in t_data]
    except Exception as e:
        typer.echo(f"Error loading transactions JSON: {e}")
        raise typer.Exit(code=1)
        
    typer.echo(f"Loading policy report from {policy_report}...")
    try:
        p_data = load_json(policy_report)
        policy = PolicyReport(**p_data)
    except Exception as e:
        typer.echo(f"Error loading policy report JSON: {e}")
        raise typer.Exit(code=1)
        
    if dry_run:
        typer.echo("\n--- DRY RUN: Budget Rules ---")
        from core.budget_rules import calculate_monthly_baseline, calculate_budget_health_score, recommend_category_limits, identify_budget_actions
        from core.knowledge_base import knowledge_base
        
        heuristics = knowledge_base.get_budget_heuristics()
        baseline = calculate_monthly_baseline(txns, policy)
        health = calculate_budget_health_score(baseline, policy)
        cat_plans = recommend_category_limits(baseline, policy, heuristics)
        actions = identify_budget_actions(txns, policy, baseline)
        
        typer.echo("\nMonthly Baseline:")
        typer.echo(f"  Income: {baseline['monthly_income']}")
        typer.echo(f"  Expenses: {baseline['monthly_expenses']}")
        typer.echo(f"  Cashflow: {baseline['monthly_cashflow']}")
        
        typer.echo(f"\nBudget Health Score: {health.score}/100 ({health.risk_level.value})")
        
        typer.echo("\nCategory Plans (First 3):")
        for cp in cat_plans[:3]:
            typer.echo(f"  {cp.category}: Current {cp.current_monthly_spend}, Limit {cp.recommended_monthly_limit}")
            
        typer.echo(f"\nFound {len(actions)} action candidates.")
        
        typer.echo("\nDry run completed. Exiting.")
        raise typer.Exit()
        
    typer.echo("Running Budget Strategist Agent...")
    try:
        plan = run_budget_strategist(txns, policy, use_llm=not no_llm)
    except Exception as e:
        typer.echo(f"Error generating budget plan: {e}")
        raise typer.Exit(code=1)
        
    # Save JSON
    save_json(plan.model_dump(), output_json)
    
    # Save Markdown
    md_content = build_budget_plan_markdown(plan)
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    # Print Summary
    typer.echo("\n--- BUDGET PLAN SUMMARY ---")
    typer.echo(f"Current Monthly Income: {plan.currency} {plan.current_monthly_income:,.2f}")
    typer.echo(f"Current Monthly Expenses: {plan.currency} {plan.current_monthly_expenses:,.2f}")
    typer.echo(f"Current Monthly Cashflow: {plan.currency} {plan.current_monthly_cashflow:,.2f}")
    typer.echo(f"Recommended Monthly Expenses: {plan.currency} {plan.recommended_monthly_expenses:,.2f}")
    typer.echo(f"Recommended Monthly Savings: {plan.currency} {plan.recommended_monthly_savings:,.2f}")
    typer.echo(f"Budget Health Score: {plan.budget_health_score.score} / 100")
    typer.echo(f"Action Items: {len(plan.action_items)}")
    typer.echo(f"\nSaved JSON to: {output_json}")
    typer.echo(f"Saved Markdown to: {output_md}")

if __name__ == "__main__":
    app()
