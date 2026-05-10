from core.schemas import ClassifiedTransaction, PrimaryCategory, TaxEligibility, AnomalyType
from core.policy_rules import summarize_categories, find_subscription_leaks

def create_classified(id, amount, cat, is_recurring=False, anomaly_type="none", merchant="Netflix"):
    return ClassifiedTransaction(
        transaction_id=id,
        date="2026-01-01",
        description="Test",
        amount=amount,
        currency="USD",
        merchant=merchant,
        transaction_type="expense" if amount < 0 else "income",
        category=cat,
        subcategory="Sub",
        is_recurring=is_recurring,
        is_anomaly=anomaly_type != "none",
        anomaly_type=anomaly_type,
        tax_eligibility=TaxEligibility.not_deductible,
        confidence=0.9,
        reasoning_summary="Test"
    )

def test_summarize_categories():
    txns = [
        create_classified("1", -50.0, PrimaryCategory.Discretionary),
        create_classified("2", 100.0, PrimaryCategory.Income)
    ]
    sums = summarize_categories(txns)
    assert len(sums) == 2
    disc = next(s for s in sums if s.category == "Discretionary")
    assert disc.total_spent == 50.0
    assert disc.total_income == 0.0

def test_find_subscription_leaks():
    txns = [
        create_classified("1", -15.0, PrimaryCategory.Discretionary, is_recurring=True, merchant="Netflix")
    ]
    leaks = find_subscription_leaks(txns)
    assert len(leaks) == 1
    assert leaks[0].leak_type == "subscription_leak"
    assert leaks[0].estimated_monthly_impact == 15.0
