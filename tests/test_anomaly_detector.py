from core.schemas import NormalizedTransaction
from core.anomaly_detector import detect_duplicate_charges, detect_recurring_transactions, detect_price_spikes, detect_unusual_amounts

def create_txn(id, date, amount, merchant, type="expense"):
    return NormalizedTransaction(
        transaction_id=id,
        date=date,
        description=merchant,
        amount=amount,
        currency="USD",
        merchant=merchant,
        transaction_type=type
    )

def test_duplicates():
    txns = [
        create_txn("1", "2026-01-01", -50.0, "Uber"),
        create_txn("2", "2026-01-01", -50.0, "Uber")
    ]
    anomalies = detect_duplicate_charges(txns)
    assert "1" in anomalies
    assert "2" in anomalies
    assert anomalies["1"]["anomaly_type"] == "duplicate_charge"

def test_recurring():
    txns = [
        create_txn("1", "2026-01-01", -15.99, "Netflix"),
        create_txn("2", "2026-02-01", -15.99, "Netflix")
    ]
    anomalies = detect_recurring_transactions(txns)
    assert "1" in anomalies
    assert "2" in anomalies
    assert anomalies["1"]["is_recurring"] is True

def test_price_spike():
    txns = [
        create_txn("1", "2026-01-01", -15.99, "Netflix"),
        create_txn("2", "2026-02-01", -20.99, "Netflix")
    ]
    anomalies = detect_price_spikes(txns)
    assert "2" in anomalies
    assert anomalies["2"]["anomaly_type"] == "price_spike"

def test_unusual_amount():
    txns = [
        create_txn("1", "2026-01-01", -800.0, "Gucci")
    ]
    anomalies = detect_unusual_amounts(txns)
    assert "1" in anomalies
    assert anomalies["1"]["anomaly_type"] == "unusual_amount"
