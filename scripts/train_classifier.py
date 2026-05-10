import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.io import load_json
from core.normalizer import load_transactions_csv
from core.ml_classifier import ml_classifier
from core.schemas import NormalizedTransaction

def bootstrap_labels(txns: list) -> list:
    labels = []
    for txn in txns:
        desc = txn.description.lower()
        if "salary" in desc or "freelance" in desc:
            cat, subcat, tax = "Income", "Salary", "needs_review"
        elif "refund" in desc:
            cat, subcat, tax = "Refund", "Refund", "not_deductible"
        elif any(x in desc for x in ["rent", "water", "electric", "comcast", "insurance", "wireless", "shell"]):
            cat, subcat, tax = "Essential", "Utilities/Housing", "not_deductible"
        elif any(x in desc for x in ["netflix", "spotify", "amc", "starbucks", "steam", "zara", "mcdonalds", "olive garden", "gucci", "uber"]):
            cat, subcat, tax = "Discretionary", "Entertainment/Dining", "not_deductible"
        elif any(x in desc for x in ["whole foods", "target", "cvs"]):
            cat, subcat, tax = "Essential", "Groceries", "not_deductible"
        elif any(x in desc for x in ["notion", "chatgpt", "github", "aws", "canva", "adobe", "namecheap", "staples", "apple"]):
            cat, subcat, tax = "Business", "Software/Hardware", "deductible"
        elif any(x in desc for x in ["vanguard", "savings", "coinbase"]):
            cat, subcat, tax = "Transfer", "Transfer", "not_deductible"
        else:
            cat, subcat, tax = "Unknown", "Unknown", "needs_review"
            
        labels.append({
            "transaction_id": txn.transaction_id,
            "category": cat,
            "subcategory": subcat,
            "tax_eligibility": tax
        })
    return labels

def run_training():
    print("Loading data for ML training...")
    
    try:
        raw_txns = load_transactions_csv("data/mock_transactions.csv")
    except Exception as e:
        print(f"Failed to load mock_transactions.csv: {e}")
        return

    print("Bootstrapping labels because LLM quota was exhausted...")
    labels = bootstrap_labels(raw_txns)

        
    # We will just map by transaction_id to be safe
    label_map = {lbl["transaction_id"]: lbl for lbl in labels}
    
    train_x = []
    train_y = []
    
    for txn in raw_txns:
        tid = txn.transaction_id
        if tid in label_map:
            train_x.append(txn.model_dump())
            train_y.append(label_map[tid])
            
    if not train_x:
        print("No matching data found to train on.")
        return
        
    print(f"Training on {len(train_x)} transactions...")
    ml_classifier.train(train_x, train_y)
    print("Training complete!")

if __name__ == "__main__":
    run_training()
