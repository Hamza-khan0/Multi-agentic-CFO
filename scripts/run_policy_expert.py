import typer
import sys
from pathlib import Path
import json

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.io import load_json, save_json
from core.schemas import ClassifiedBatch, ClassifiedTransaction
from core.report_builder import build_policy_report_markdown
from agents.policy_expert_agent import run_policy_expert, generate_deterministic_fallback

app = typer.Typer()

@app.command()
def generate_report(
    input: str = typer.Option("data/classified_transactions.json", "--input", "-i", help="Input JSON file with classified transactions"),
    output_json: str = typer.Option("data/policy_report.json", "--output-json", help="Output JSON file for Policy Report"),
    output_md: str = typer.Option("data/policy_report.md", "--output-md", help="Output Markdown file for Policy Report"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run deterministic rules and print sample without LLM call"),
    no_llm: bool = typer.Option(False, "--no-llm", help="Generate deterministic fallback report without LLM call")
):
    typer.echo(f"Loading classified transactions from {input}...")
    try:
        data = load_json(input)
        if "transactions" in data:
            batch = ClassifiedBatch(**data)
            transactions = batch.transactions
        else:
            transactions = [ClassifiedTransaction(**t) for t in data]
    except Exception as e:
        typer.echo(f"Error loading JSON: {e}")
        raise typer.Exit(code=1)
        
    typer.echo(f"Loaded {len(transactions)} classified transactions.")
    
    if dry_run:
        typer.echo("\n--- DRY RUN: Policy Rules ---")
        from core.policy_rules import summarize_categories, find_subscription_leaks
        sums = summarize_categories(transactions)
        leaks = find_subscription_leaks(transactions)
        
        typer.echo("\nCategory Summaries (First 3):")
        for s in sums[:3]:
            typer.echo(f"  {s.category}: Spent {s.total_spent}, Income {s.total_income}")
            
        typer.echo(f"\nFound {len(leaks)} potential subscription leaks.")
        if leaks:
            typer.echo("First Leak:")
            typer.echo(leaks[0].model_dump_json(indent=2))
            
        typer.echo("\nDry run completed. Exiting.")
        raise typer.Exit()
        
    typer.echo("Running Policy Expert Agent...")
    
    try:
        report = run_policy_expert(transactions, use_llm=not no_llm)
    except Exception as e:
        typer.echo(f"Error generating policy report: {e}")
        raise typer.Exit(code=1)
        
    # Save JSON
    save_json(report.model_dump(), output_json)
    
    # Save Markdown
    md_content = build_policy_report_markdown(report)
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)
        
    # Print Summary
    typer.echo("\n--- POLICY REPORT SUMMARY ---")
    typer.echo(f"Total Income: {report.currency} {report.total_income:,.2f}")
    typer.echo(f"Total Expenses: {report.currency} {report.total_expenses:,.2f}")
    typer.echo(f"Net Cashflow: {report.currency} {report.net_cashflow:,.2f}")
    typer.echo(f"Money Leaks Identified: {len(report.money_leaks)}")
    typer.echo(f"Tax Review Items: {len(report.tax_review_items)}")
    typer.echo(f"Recommendations: {len(report.recommendations)}")
    typer.echo(f"\nSaved JSON to: {output_json}")
    typer.echo(f"Saved Markdown to: {output_md}")

if __name__ == "__main__":
    app()
