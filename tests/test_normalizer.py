import pandas as pd
from core.normalizer import normalize_dataframe, derive_merchant

def test_derive_merchant():
    assert derive_merchant("POS PUR CHASE WALMART 1234") == "Pur Chase Walmart"
    assert derive_merchant("ONLINE PAYMENT NETFLIX.COM") == "Netflix.Com"

def test_pattern_a():
    df = pd.DataFrame([{
        "date": "2026-01-01",
        "description": "Salary",
        "amount": 1000.0,
        "currency": "USD",
        "account": "Checking",
        "merchant": "ACME Corp",
        "transaction_type": "income"
    }])
    normalized = normalize_dataframe(df)
    assert len(normalized) == 1
    assert normalized[0].amount == 1000.0
    assert normalized[0].transaction_type == "income"
    assert normalized[0].merchant == "ACME Corp"

def test_debit_credit():
    df = pd.DataFrame([{
        "Transaction Date": "2026-01-02",
        "Details": "Rent",
        "Debit": 500.0,
        "Credit": ""
    }])
    normalized = normalize_dataframe(df)
    assert len(normalized) == 1
    assert normalized[0].amount == -500.0
    assert normalized[0].transaction_type == "expense"

def test_money_in_out():
    df = pd.DataFrame([{
        "Date": "2026-01-03",
        "Description": "Refund",
        "Money Out": "",
        "Money In": 50.0
    }])
    normalized = normalize_dataframe(df)
    assert len(normalized) == 1
    assert normalized[0].amount == 50.0
    assert normalized[0].transaction_type == "refund"
