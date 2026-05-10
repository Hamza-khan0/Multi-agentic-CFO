import pytest
from pydantic import ValidationError
from core.schemas import ClassifiedTransaction, PrimaryCategory, TaxEligibility, AnomalyType, ClassifiedBatch

def test_valid_classified_transaction():
    txn = ClassifiedTransaction(
        transaction_id="1",
        date="2026-01-01",
        description="Netflix",
        amount=-15.99,
        currency="USD",
        merchant="Netflix",
        transaction_type="expense",
        category=PrimaryCategory.Discretionary,
        subcategory="Streaming",
        is_recurring=True,
        is_anomaly=False,
        anomaly_type=AnomalyType.none,
        tax_eligibility=TaxEligibility.not_deductible,
        confidence=0.95,
        reasoning_summary="Personal streaming."
    )
    assert txn.transaction_id == "1"

def test_invalid_enum():
    with pytest.raises(ValidationError):
        ClassifiedTransaction(
            transaction_id="1",
            date="2026-01-01",
            description="Netflix",
            amount=-15.99,
            currency="USD",
            merchant="Netflix",
            transaction_type="expense",
            category="InvalidCategory", # Should fail
            subcategory="Streaming",
            is_recurring=True,
            is_anomaly=False,
            anomaly_type=AnomalyType.none,
            tax_eligibility=TaxEligibility.not_deductible,
            confidence=0.95,
            reasoning_summary="Personal streaming."
        )

def test_invalid_confidence():
    with pytest.raises(ValidationError):
        ClassifiedTransaction(
            transaction_id="1",
            date="2026-01-01",
            description="Netflix",
            amount=-15.99,
            currency="USD",
            merchant="Netflix",
            transaction_type="expense",
            category=PrimaryCategory.Discretionary,
            subcategory="Streaming",
            is_recurring=True,
            is_anomaly=False,
            anomaly_type=AnomalyType.none,
            tax_eligibility=TaxEligibility.not_deductible,
            confidence=1.5, # Should fail (must be <= 1.0)
            reasoning_summary="Personal streaming."
        )
