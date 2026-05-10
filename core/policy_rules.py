import uuid
from typing import List, Dict, Any
from .schemas import ClassifiedTransaction, CategorySummary, MoneyLeak, TaxReviewItem, MoneyLeakType, RecommendationPriority, TaxEligibility, PrimaryCategory
from .knowledge_base import knowledge_base

def summarize_categories(transactions: List[ClassifiedTransaction]) -> List[CategorySummary]:
    cat_data = {}
    total_expenses = 0.0
    
    for txn in transactions:
        cat = txn.category.value
        if cat not in cat_data:
            cat_data[cat] = {"spent": 0.0, "income": 0.0, "count": 0}
            
        cat_data[cat]["count"] += 1
        if txn.amount > 0:
            cat_data[cat]["income"] += txn.amount
        else:
            amt = abs(txn.amount)
            cat_data[cat]["spent"] += amt
            total_expenses += amt
            
    summaries = []
    for cat, data in cat_data.items():
        avg = data["spent"] / data["count"] if data["count"] > 0 else 0.0
        pct = (data["spent"] / total_expenses * 100.0) if total_expenses > 0 else 0.0
        
        summaries.append(CategorySummary(
            category=cat,
            total_spent=round(data["spent"], 2),
            total_income=round(data["income"], 2),
            transaction_count=data["count"],
            average_transaction=round(avg, 2),
            percentage_of_expenses=round(pct, 2)
        ))
        
    return summaries

def estimate_savings(leak_type: MoneyLeakType, amounts: List[float]) -> tuple[float, float]:
    heuristics = knowledge_base.get_budget_heuristics()
    conservative_pct = heuristics.get("conservative_savings_percentage", 0.15)
    if not amounts:
        return 0.0, 0.0
        
    monthly = 0.0
    annual = 0.0
    
    if leak_type == MoneyLeakType.duplicate_charge:
        monthly = amounts[0]
        annual = amounts[0] # one time
    elif leak_type == MoneyLeakType.subscription_leak:
        monthly = sum(amounts) / len(amounts)
        annual = monthly * 12
    elif leak_type == MoneyLeakType.price_spike:
        # Diff between max and min
        diff = max(amounts) - min(amounts)
        monthly = diff
        annual = monthly * 12
    elif leak_type == MoneyLeakType.discretionary_overspend:
        monthly = sum(amounts) * conservative_pct
        annual = monthly * 12
        
    return round(monthly, 2), round(annual, 2)

def find_subscription_leaks(transactions: List[ClassifiedTransaction]) -> List[MoneyLeak]:
    leaks = []
    
    # Group recurring by merchant
    merchants = {}
    for txn in transactions:
        if txn.is_recurring and txn.amount < 0:
            merchants.setdefault(txn.merchant, []).append(txn)
            
    for m, txns in merchants.items():
        # Heuristics: if it's Discretionary and recurring
        if txns[0].category == PrimaryCategory.Discretionary:
            amts = [abs(t.amount) for t in txns]
            monthly, annual = estimate_savings(MoneyLeakType.subscription_leak, amts)
            leaks.append(MoneyLeak(
                leak_id=f"leak_sub_{uuid.uuid4().hex[:6]}",
                leak_type=MoneyLeakType.subscription_leak,
                title=f"Review Subscription: {m}",
                description=f"You have a recurring discretionary subscription for {m}.",
                related_transaction_ids=[t.transaction_id for t in txns],
                estimated_monthly_impact=monthly,
                estimated_annual_impact=annual,
                priority=RecommendationPriority.medium
            ))
            
    return leaks

def find_duplicate_charge_leaks(transactions: List[ClassifiedTransaction]) -> List[MoneyLeak]:
    leaks = []
    
    # Group by merchant and date and amount to isolate duplicates
    duplicates = {}
    for txn in transactions:
        if txn.is_anomaly and txn.anomaly_type.value == "duplicate_charge":
            key = (txn.merchant, txn.date, abs(txn.amount))
            duplicates.setdefault(key, []).append(txn)
            
    for key, txns in duplicates.items():
        if len(txns) > 1: # Found actual duplicates
            amts = [abs(t.amount) for t in txns]
            monthly, annual = estimate_savings(MoneyLeakType.duplicate_charge, [amts[0]])
            leaks.append(MoneyLeak(
                leak_id=f"leak_dup_{uuid.uuid4().hex[:6]}",
                leak_type=MoneyLeakType.duplicate_charge,
                title=f"Possible Duplicate Charge: {key[0]}",
                description=f"We detected multiple identical charges on {key[1]}.",
                related_transaction_ids=[t.transaction_id for t in txns],
                estimated_monthly_impact=monthly,
                estimated_annual_impact=annual,
                priority=RecommendationPriority.urgent
            ))
            
    return leaks

def find_price_spike_leaks(transactions: List[ClassifiedTransaction]) -> List[MoneyLeak]:
    leaks = []
    spikes = {}
    for txn in transactions:
        if txn.is_anomaly and txn.anomaly_type.value in ["price_spike", "sudden_bill_increase"]:
            spikes.setdefault(txn.merchant, []).append(txn)
            
    # Also find previous non-spike to calculate diff if possible
    # We do a simplified version: just look at the spike amounts and estimate
    for m, txns in spikes.items():
        all_m_txns = [t for t in transactions if t.merchant == m and t.amount < 0]
        amts = [abs(t.amount) for t in all_m_txns]
        if not amts: continue
        monthly, annual = estimate_savings(MoneyLeakType.price_spike, amts)
        
        leaks.append(MoneyLeak(
            leak_id=f"leak_spike_{uuid.uuid4().hex[:6]}",
            leak_type=MoneyLeakType.price_spike,
            title=f"Price Spike Detected: {m}",
            description=f"Your bill for {m} recently increased.",
            related_transaction_ids=[t.transaction_id for t in txns],
            estimated_monthly_impact=monthly,
            estimated_annual_impact=annual,
            priority=RecommendationPriority.high
        ))
        
    return leaks

def find_possible_deductions(transactions: List[ClassifiedTransaction]) -> List[TaxReviewItem]:
    items = []
    for txn in transactions:
        if txn.tax_eligibility in [TaxEligibility.deductible, TaxEligibility.partially_deductible] or \
           (txn.tax_eligibility == TaxEligibility.needs_review and txn.category == PrimaryCategory.Business):
            
            pri = RecommendationPriority.high if txn.tax_eligibility == TaxEligibility.deductible else RecommendationPriority.medium
            
            items.append(TaxReviewItem(
                item_id=f"tax_{uuid.uuid4().hex[:6]}",
                transaction_id=txn.transaction_id,
                merchant=txn.merchant,
                amount=abs(txn.amount),
                category=txn.category.value,
                tax_eligibility=txn.tax_eligibility.value,
                reason=txn.reasoning_summary,
                suggested_documentation=["Receipt", "Invoice", "Business Purpose Note"],
                priority=pri
            ))
            
    return items

def find_discretionary_overspend(transactions: List[ClassifiedTransaction]) -> List[MoneyLeak]:
    leaks = []
    discretionary_txns = [t for t in transactions if t.category == PrimaryCategory.Discretionary and t.amount < 0]
    
    if not discretionary_txns:
        return leaks
        
    total_disc = sum(abs(t.amount) for t in discretionary_txns)
    
    heuristics = knowledge_base.get_budget_heuristics()
    threshold = heuristics.get("discretionary_overspend_threshold", 500.0)
    
    if total_disc > threshold: # threshold heuristic
        amts = [abs(t.amount) for t in discretionary_txns]
        monthly, annual = estimate_savings(MoneyLeakType.discretionary_overspend, amts)
        
        leaks.append(MoneyLeak(
            leak_id=f"leak_disc_{uuid.uuid4().hex[:6]}",
            leak_type=MoneyLeakType.discretionary_overspend,
            title="High Discretionary Spending",
            description="Your discretionary spending is elevated. Consider setting a stricter budget.",
            related_transaction_ids=[t.transaction_id for t in discretionary_txns if abs(t.amount) > 50],
            estimated_monthly_impact=monthly,
            estimated_annual_impact=annual,
            priority=RecommendationPriority.medium
        ))
        
    return leaks
