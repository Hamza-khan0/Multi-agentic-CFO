import pandas as pd
import re
import uuid
from typing import List, Optional
from datetime import datetime
from .schemas import NormalizedTransaction

def derive_merchant(description: str) -> str:
    if not description:
        return "Unknown"
    
    # Strip numbers
    desc = re.sub(r'\d+', '', description)
    # Remove common payment words
    stop_words = ["POS", "CARD", "PAYMENT", "TRANSFER", "REFUND", "REVERSAL", "PURCHASE", "WEB", "ONLINE"]
    
    words = desc.replace('-', ' ').replace('*', ' ').split()
    cleaned_words = [w for w in words if w.upper() not in stop_words]
    
    merchant = " ".join(cleaned_words).strip()
    return merchant.title() if merchant else "Unknown"

def generate_transaction_id(row: pd.Series, index: int) -> str:
    if "transaction_id" in row and pd.notna(row["transaction_id"]):
        return str(row["transaction_id"])
    return f"txn_{uuid.uuid4().hex[:8]}_{index}"

def parse_date(date_val) -> str:
    try:
        return pd.to_datetime(date_val).strftime("%Y-%m-%d")
    except Exception:
        return "1970-01-01"

def determine_transaction_type(amount: float, description: str, type_hint: str) -> str:
    desc_upper = str(description).upper() if pd.notna(description) else ""
    type_hint_upper = str(type_hint).upper() if pd.notna(type_hint) else ""
    
    if "TRANSFER" in type_hint_upper or "TRANSFER" in desc_upper or "CARD PAYMENT" in desc_upper or "INTERNAL" in desc_upper:
        return "transfer"
    
    if amount > 0:
        if any(w in desc_upper for w in ["SALARY", "FREELANCE", "PAYMENT RECEIVED"]):
            return "income"
        if any(w in desc_upper for w in ["REFUND", "REVERSAL"]):
            return "refund"
        # default for positive without clear hint
        return "income"
    else:
        return "expense"

def normalize_dataframe(df: pd.DataFrame) -> List[NormalizedTransaction]:
    normalized = []
    
    # Normalize column names for easier matching
    cols = {c.strip().lower() for c in df.columns}
    
    has_debit_credit = "debit" in cols and "credit" in cols
    has_money_in_out = "money out" in cols and "money in" in cols
    
    for i, row in df.iterrows():
        # Get Description
        desc_col = next((c for c in df.columns if c.lower() in ['description', 'details', 'memo']), None)
        description = str(row[desc_col]) if desc_col and pd.notna(row[desc_col]) else "Unknown"
        
        # Get Date
        date_col = next((c for c in df.columns if c.lower() in ['date', 'transaction date', 'posted_date']), None)
        date_val = row[date_col] if date_col else None
        iso_date = parse_date(date_val)
        
        # Get Amount
        if has_debit_credit:
            debit = row.get("Debit", row.get("debit", 0))
            credit = row.get("Credit", row.get("credit", 0))
            
            debit_val = float(debit) if pd.notna(debit) and str(debit).strip() != "" else 0.0
            credit_val = float(credit) if pd.notna(credit) and str(credit).strip() != "" else 0.0
            amount = credit_val - debit_val
            
        elif has_money_in_out:
            money_out = row.get("Money Out", row.get("money out", 0))
            money_in = row.get("Money In", row.get("money in", 0))
            
            out_val = float(money_out) if pd.notna(money_out) and str(money_out).strip() != "" else 0.0
            in_val = float(money_in) if pd.notna(money_in) and str(money_in).strip() != "" else 0.0
            amount = in_val - out_val
        else:
            amount_col = next((c for c in df.columns if c.lower() in ['amount', 'transaction_amount']), None)
            amount_val = row[amount_col] if amount_col else 0
            if pd.isna(amount_val) or str(amount_val).strip() == "":
                amount = 0.0
            else:
                amt_str = str(amount_val).replace(',', '').replace('$', '').replace('€', '').replace('£', '')
                try:
                    amount = float(amt_str)
                except ValueError:
                    amount = 0.0
                    
        # Get Currency
        currency_col = next((c for c in df.columns if c.lower() == 'currency'), None)
        currency = str(row[currency_col]) if currency_col and pd.notna(row[currency_col]) else "USD"
        
        # Get Account
        account_col = next((c for c in df.columns if c.lower() == 'account'), None)
        account = str(row[account_col]) if account_col and pd.notna(row[account_col]) else None
        
        # Get Merchant
        merchant_col = next((c for c in df.columns if c.lower() == 'merchant'), None)
        if merchant_col and pd.notna(row[merchant_col]):
            merchant = str(row[merchant_col])
        else:
            merchant = derive_merchant(description)
            
        # Get Transaction Type
        type_col = next((c for c in df.columns if c.lower() == 'transaction_type'), None)
        type_hint = str(row[type_col]) if type_col and pd.notna(row[type_col]) else ""
        txn_type = determine_transaction_type(amount, description, type_hint)
        
        txn = NormalizedTransaction(
            transaction_id=generate_transaction_id(row, i),
            date=iso_date,
            description=description,
            amount=amount,
            currency=currency,
            account=account,
            merchant=merchant,
            transaction_type=txn_type
        )
        normalized.append(txn)
        
    return normalized

def load_transactions_csv(path: str) -> List[NormalizedTransaction]:
    df = pd.read_csv(path)
    return normalize_dataframe(df)
