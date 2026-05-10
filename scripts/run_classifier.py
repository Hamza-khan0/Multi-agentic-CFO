import typer
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.normalizer import load_transactions_csv
from core.io import save_json
from agents.classifier_agent import run_classifier
from core.config import settings

app = typer.Typer()

@app.command()
def classify(
    input: str = typer.Option("data/mock_transactions.csv", "--input", "-i", help="Input CSV file"),
    output: str = typer.Option("data/classified_transactions.json", "--output", "-o", help="Output JSON file"),
    batch_size: int = typer.Option(settings.classifier_batch_size, "--batch-size", "-b", help="Batch size for OpenAI API calls"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Normalize data and print sample without calling OpenAI API")
):
    typer.echo(f"Loading transactions from {input}...")
    try:
        transactions = load_transactions_csv(input)
    except Exception as e:
        typer.echo(f"Error loading CSV: {e}")
        raise typer.Exit(code=1)
        
    typer.echo(f"Loaded {len(transactions)} transactions.")
    
    if dry_run:
        typer.echo("\n--- DRY RUN: First 5 Normalized Transactions ---")
        for txn in transactions[:5]:
            typer.echo(txn.model_dump_json(indent=2))
        typer.echo("\nDry run completed. Exiting.")
        raise typer.Exit()
        
    # Override batch size if provided
    settings.classifier_batch_size = batch_size
    
    typer.echo("Running classifier agent...")
    try:
        classified = run_classifier(transactions)
    except Exception as e:
        typer.echo(f"Error during classification: {e}")
        raise typer.Exit(code=1)
        
    # Save output
    save_data = {"transactions": [c.model_dump() for c in classified]}
    save_json(save_data, output)
    
    # Summary
    anomalies_count = sum(1 for c in classified if c.is_anomaly)
    recurring_count = sum(1 for c in classified if c.is_recurring)
    
    category_counts = {}
    for c in classified:
        cat = c.category.value
        category_counts[cat] = category_counts.get(cat, 0) + 1
        
    typer.echo("\n--- CLASSIFICATION SUMMARY ---")
    typer.echo(f"Total Transactions: {len(classified)}")
    typer.echo("By Category:")
    for cat, count in category_counts.items():
        typer.echo(f"  - {cat}: {count}")
    typer.echo(f"Anomalies Detected: {anomalies_count}")
    typer.echo(f"Recurring Subscriptions: {recurring_count}")
    typer.echo(f"Saved to: {output}")

if __name__ == "__main__":
    app()
