import typer
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.io import load_json, save_json
from core.schemas import CashflowForecastReport
from core.simulation_report_builder import build_simulation_report_markdown
from agents.goal_simulation_agent import run_simulation_agent

app = typer.Typer()

@app.command()
def simulate(
    prompt: str = typer.Argument(..., help="The natural language scenario/goal (e.g. 'I want to buy a $30,000 car in 6 months')"),
    forecast: str = typer.Option("data/cashflow_forecast.json", "--forecast", "-f", help="Input JSON file with baseline forecast"),
    output_json: str = typer.Option("data/simulation_report.json", "--output-json", help="Output JSON file for Simulation"),
    output_md: str = typer.Option("data/simulation_report.md", "--output-md", help="Output Markdown file for Simulation"),
    no_llm: bool = typer.Option(False, "--no-llm", help="Run with fallback parameters without calling LLM")
):
    typer.echo(f"Loading baseline forecast from {forecast}...")
    try:
        f_data = load_json(forecast)
        base_forecast = CashflowForecastReport(**f_data)
    except Exception as e:
        typer.echo(f"Error loading forecast JSON: {e}")
        raise typer.Exit(code=1)
        
    typer.echo(f"Running Goal Simulator with prompt: '{prompt}'...")
    try:
        report = run_simulation_agent(base_forecast, prompt, use_llm=not no_llm)
    except Exception as e:
        typer.echo(f"Error running simulation: {e}")
        raise typer.Exit(code=1)
        
    # Save JSON
    save_json(report.model_dump(), output_json)
    
    # Save Markdown
    md_content = build_simulation_report_markdown(report)
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    # Print Summary
    typer.echo("\n--- SIMULATION SUMMARY ---")
    typer.echo(f"Feasibility: {report.feasibility.value.upper()}")
    typer.echo(f"One-Time Expense: {report.currency} {report.parameters.one_time_expense:,.2f} in Month {report.parameters.one_time_expense_month}")
    typer.echo(f"Recurring Delta: {report.currency} {report.parameters.recurring_expense_delta:,.2f}/mo starting Month {report.parameters.starting_month}")
    typer.echo(f"Months Simulated: {len(report.simulated_points)}")
    typer.echo(f"\nSaved JSON to: {output_json}")
    typer.echo(f"Saved Markdown to: {output_md}")

if __name__ == "__main__":
    app()
