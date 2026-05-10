import typer
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.io import load_json, save_json
from core.schemas import ClassifiedBatch, ClassifiedTransaction, PolicyReport, MonthlyBudgetPlan
from core.forecasting_report_builder import build_cashflow_forecast_markdown
from agents.cashflow_forecasting_agent import run_cashflow_forecaster, build_deterministic_cashflow_forecast

app = typer.Typer()

@app.command()
def generate_forecast(
    transactions: str = typer.Option("data/classified_transactions.json", "--transactions", "-t", help="Input JSON file with classified transactions"),
    policy_report: str = typer.Option("data/policy_report.json", "--policy-report", "-p", help="Input JSON file with policy report"),
    budget_plan: str = typer.Option("data/budget_plan.json", "--budget-plan", "-b", help="Input JSON file with budget plan"),
    output_json: str = typer.Option("data/cashflow_forecast.json", "--output-json", help="Output JSON file for Forecast"),
    output_md: str = typer.Option("data/cashflow_forecast.md", "--output-md", help="Output Markdown file for Forecast"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run deterministic rules and print sample without LLM call"),
    no_llm: bool = typer.Option(False, "--no-llm", help="Generate deterministic fallback forecast without LLM call")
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
        
    typer.echo(f"Loading budget plan from {budget_plan}...")
    try:
        b_data = load_json(budget_plan)
        budget = MonthlyBudgetPlan(**b_data)
    except Exception as e:
        typer.echo(f"Error loading budget plan JSON: {e}")
        raise typer.Exit(code=1)
        
    if dry_run:
        typer.echo("\n--- DRY RUN: Forecasting Rules ---")
        from core.forecasting_rules import extract_forecast_baseline, classify_income_stability, calculate_monthly_forecast_points, summarize_scenario, identify_cashflow_risks
        from core.schemas import ForecastScenario
        from core.knowledge_base import knowledge_base
        
        heuristics = knowledge_base.get_budget_heuristics()
        baseline = extract_forecast_baseline(txns, policy, budget)
        stability = classify_income_stability(txns)
        
        typer.echo("\nForecast Baseline:")
        typer.echo(f"  Base Income: {baseline['base_monthly_income']}")
        typer.echo(f"  Base Expenses: {baseline['base_monthly_expenses']}")
        typer.echo(f"  Income Stability: {stability}")
        
        points = calculate_monthly_forecast_points(baseline, heuristics, 3, ForecastScenario.baseline)
        summary = summarize_scenario(points)
        
        typer.echo("\n3-Month Baseline Scenario Summary:")
        typer.echo(f"  Total Net Cashflow: {summary.total_projected_net_cashflow}")
        typer.echo(f"  Risk Level: {summary.risk_level.value}")
        
        risks = identify_cashflow_risks(baseline, points, stability)
        typer.echo(f"\nFound {len(risks)} early cashflow risks.")
        
        typer.echo("\nDry run completed. Exiting.")
        raise typer.Exit()
        
    typer.echo("Running Cashflow Forecasting Agent...")
    try:
        forecast = run_cashflow_forecaster(txns, policy, budget, use_llm=not no_llm)
    except Exception as e:
        typer.echo(f"Error generating forecast: {e}")
        raise typer.Exit(code=1)
        
    # Save JSON
    save_json(forecast.model_dump(), output_json)
    
    # Save Markdown
    md_content = build_cashflow_forecast_markdown(forecast)
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    # Print Summary
    typer.echo("\n--- CASHFLOW FORECAST SUMMARY ---")
    typer.echo(f"Base Monthly Income: {forecast.currency} {forecast.base_monthly_income:,.2f}")
    typer.echo(f"Base Monthly Expenses: {forecast.currency} {forecast.base_monthly_expenses:,.2f}")
    typer.echo(f"Base Monthly Cashflow: {forecast.currency} {forecast.base_monthly_cashflow:,.2f}")
    typer.echo(f"Forecast Horizons: {', '.join(map(str, forecast.forecast_generated_for_months))} months")
    typer.echo(f"Scenario Summaries Generated: {len(forecast.scenario_summaries)}")
    typer.echo(f"Cashflow Risks Identified: {len(forecast.risks)}")
    typer.echo(f"Action Items: {len(forecast.action_items)}")
    typer.echo(f"\nSaved JSON to: {output_json}")
    typer.echo(f"Saved Markdown to: {output_md}")

if __name__ == "__main__":
    app()
