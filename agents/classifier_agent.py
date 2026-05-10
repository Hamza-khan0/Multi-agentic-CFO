import json
import logging
from typing import List
from core.api_clients import get_openai_client
from pydantic import ValidationError

from core.config import settings
from core.schemas import NormalizedTransaction, ClassifiedTransaction, ClassifiedBatch, PrimaryCategory, TaxEligibility, AnomalyType
from core.anomaly_detector import run_anomaly_detection
from core.ml_classifier import ml_classifier

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are Agent 1 in a Multi-Agent Personal CFO system.
Your role is to classify bank transactions for personal finance analysis.
You are not giving legal, tax, investment, or financial advice.
You must classify transactions into structured JSON only.
You must use the allowed enum values exactly.
You must consider deterministic anomaly hints provided by the system.
You must not invent transactions.
You must return one output object for every input transaction.
You must keep reasoning_summary short and practical.
Do not include chain-of-thought.
Only provide concise business reasoning.

Classification rules:
PrimaryCategory:
- Essential: rent, utilities, insurance, groceries, phone, internet, necessary transport
- Discretionary: entertainment, restaurants, coffee, gaming, clothing, streaming, non-essential shopping
- Business: software subscriptions, cloud hosting, office supplies, hardware used for work, professional tools
- Investment: brokerage deposits, savings/investment account deposits, investment platform transfers
- Income: salary, freelance income, reimbursements received
- Transfer: movement between accounts, card payments, internal transfers
- Refund: merchant refunds, charge reversals
- Unknown: unclear transaction

TaxEligibility:
- deductible: clearly business related
- partially_deductible: may be partly business and partly personal
- not_deductible: personal spending
- needs_review: unclear or needs human review

Anomaly rules:
- duplicate_charge: same merchant, same date, same amount repeated
- price_spike: recurring merchant with a meaningful increase
- unusual_amount: unusually high compared to typical spending
- suspicious_merchant: unclear or suspicious merchant name
- recurring_subscription: repeated subscription-like charge
- sudden_bill_increase: essential bill increased meaningfully
- possible_refund_mismatch: refund does not clearly match prior charge
- none: no anomaly

Important:
- If deterministic hints say a transaction is duplicate or price spike, preserve that anomaly unless there is a clear contradiction.
- For recurring normal subscriptions, set is_recurring true and anomaly_type recurring_subscription only if you want it visible as a flag. If recurring but normal, is_anomaly may be false and anomaly_type may be none.
- Confidence should reflect clarity of classification.
- Use Unknown and needs_review where uncertain.
"""

def create_fallback_classification(txn: NormalizedTransaction, reason: str) -> ClassifiedTransaction:
    return ClassifiedTransaction(
        transaction_id=txn.transaction_id,
        date=txn.date,
        description=txn.description,
        amount=txn.amount,
        currency=txn.currency,
        account=txn.account,
        merchant=txn.merchant,
        transaction_type=txn.transaction_type,
        category=PrimaryCategory.Unknown,
        subcategory="Unknown",
        is_recurring=False,
        is_anomaly=False,
        anomaly_type=AnomalyType.none,
        tax_eligibility=TaxEligibility.needs_review,
        confidence=0.3,
        reasoning_summary=f"Validation failed. Safe fallback used. {reason}"
    )

def run_classifier(transactions: List[NormalizedTransaction]) -> List[ClassifiedTransaction]:
    if not transactions:
        return []

    # Run anomaly detection
    hints = run_anomaly_detection(transactions)
    
    classified_results = []
    transactions_for_llm = []
    
    # 1. Try ML Classifier
    ml_available = ml_classifier.load()
    if ml_available:
        try:
            ml_preds = ml_classifier.predict(transactions)
            for i, txn in enumerate(transactions):
                pred = ml_preds[i]
                if pred["confidence"] >= 0.8:
                    # High confidence, use ML
                    cat_val = pred["category"]
                    tax_val = pred["tax_eligibility"]
                    
                    cat = PrimaryCategory(cat_val) if cat_val in [e.value for e in PrimaryCategory] else PrimaryCategory.Unknown
                    tax = TaxEligibility(tax_val) if tax_val in [e.value for e in TaxEligibility] else TaxEligibility.needs_review
                    
                    hint = hints.get(txn.transaction_id, {})
                    is_anomaly = hint.get("is_anomaly", False)
                    anomaly_type = hint.get("type", AnomalyType.none)
                    is_recurring = hint.get("type") == AnomalyType.recurring_subscription
                    
                    classified_results.append(ClassifiedTransaction(
                        transaction_id=txn.transaction_id,
                        date=txn.date,
                        description=txn.description,
                        amount=txn.amount,
                        currency=txn.currency,
                        account=txn.account,
                        merchant=txn.merchant,
                        transaction_type=txn.transaction_type,
                        category=cat,
                        subcategory=pred["subcategory"],
                        is_recurring=is_recurring,
                        is_anomaly=is_anomaly,
                        anomaly_type=anomaly_type,
                        tax_eligibility=tax,
                        confidence=pred["confidence"],
                        reasoning_summary="Classified via local ML model."
                    ))
                else:
                    transactions_for_llm.append(txn)
        except Exception as e:
            logger.error(f"ML Classifier failed: {e}")
            transactions_for_llm = transactions
    else:
        transactions_for_llm = transactions

    # 2. LLM Fallback for low confidence or ML missing
    if transactions_for_llm:
        client = get_openai_client()
        batch_size = settings.classifier_batch_size
        for i in range(0, len(transactions_for_llm), batch_size):
            batch = transactions_for_llm[i:i + batch_size]
            
            batch_data = []
            for txn in batch:
                txn_dict = txn.model_dump()
                txn_hint = hints.get(txn.transaction_id, {})
                batch_data.append({
                    "transaction": txn_dict,
                    "hint": txn_hint
                })
                
            try:
                response = client.beta.chat.completions.parse(
                    model=settings.openai_model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"Batch of transactions:\n{json.dumps(batch_data)}"}
                    ],
                    response_format=ClassifiedBatch,
                )
                
                parsed_batch = response.choices[0].message.parsed
                if parsed_batch:
                    classified_results.extend(parsed_batch.transactions)
                else:
                    raise ValueError("Parsed output is None")
                    
            except Exception as e:
                logger.warning(f"Batch failed, using fallback: {e}")
                for txn in batch:
                    classified_results.append(create_fallback_classification(txn, str(e)))
                    
    # Ensure output is in original order
    results_map = {c.transaction_id: c for c in classified_results}
    return [results_map[t.transaction_id] for t in transactions]
