from typing import List, Dict, Any
from .schemas import NormalizedTransaction
from .knowledge_base import knowledge_base

def detect_duplicate_charges(transactions: List[NormalizedTransaction]) -> Dict[str, Dict[str, Any]]:
    anomalies = {}
    seen = {}
    
    for txn in transactions:
        if txn.amount >= 0:
            continue
            
        key = (txn.date, txn.merchant, abs(txn.amount))
        if key in seen:
            anomalies[txn.transaction_id] = {
                "is_recurring": False,
                "is_anomaly": True,
                "anomaly_type": "duplicate_charge"
            }
            # also mark the first one seen
            first_id = seen[key]
            anomalies[first_id] = {
                "is_recurring": False,
                "is_anomaly": True,
                "anomaly_type": "duplicate_charge"
            }
        else:
            seen[key] = txn.transaction_id
            
    return anomalies

def detect_recurring_transactions(transactions: List[NormalizedTransaction]) -> Dict[str, Dict[str, Any]]:
    anomalies = {}
    merchant_amounts = {}
    
    for txn in transactions:
        if txn.amount >= 0 or not txn.merchant or txn.merchant == "Unknown":
            continue
            
        if txn.merchant not in merchant_amounts:
            merchant_amounts[txn.merchant] = []
        merchant_amounts[txn.merchant].append(txn)
        
    for merchant, txns in merchant_amounts.items():
        if len(txns) >= 2:
            # Check if amounts are similar (e.g. within 10%)
            # For simplicity, if we see them 2+ times, we flag as recurring.
            for txn in txns:
                anomalies[txn.transaction_id] = {
                    "is_recurring": True,
                    "is_anomaly": False,
                    "anomaly_type": "none"  # Default, can be overridden by price spike
                }
                
    return anomalies

def detect_price_spikes(transactions: List[NormalizedTransaction]) -> Dict[str, Dict[str, Any]]:
    heuristics = knowledge_base.get_budget_heuristics()
    multiplier = heuristics.get("price_spike_multiplier", 1.20)
    anomalies = {}
    merchant_txns = {}
    
    for txn in transactions:
        if txn.amount >= 0 or not txn.merchant or txn.merchant == "Unknown":
            continue
        
        if txn.merchant not in merchant_txns:
            merchant_txns[txn.merchant] = []
        merchant_txns[txn.merchant].append(txn)
        
    for merchant, txns in merchant_txns.items():
        if len(txns) < 2:
            continue
            
        # Sort by date
        sorted_txns = sorted(txns, key=lambda x: x.date)
        for i in range(1, len(sorted_txns)):
            prev = abs(sorted_txns[i-1].amount)
            curr = abs(sorted_txns[i].amount)
            
            if prev > 0 and curr > prev * multiplier:
                anomalies[sorted_txns[i].transaction_id] = {
                    "is_recurring": True,
                    "is_anomaly": True,
                    "anomaly_type": "price_spike"
                }
                
    return anomalies

def detect_unusual_amounts(transactions: List[NormalizedTransaction]) -> Dict[str, Dict[str, Any]]:
    heuristics = knowledge_base.get_budget_heuristics()
    threshold = heuristics.get("discretionary_overspend_threshold", 500.0)
    anomalies = {}
    
    for txn in transactions:
        if txn.amount >= 0:
            continue
            
        # For MVP, if discretionary-looking expense over threshold
        # "discretionary-looking" is hard without classification, so we just flag expenses > threshold
        if abs(txn.amount) > threshold:
            anomalies[txn.transaction_id] = {
                "is_recurring": False,
                "is_anomaly": True,
                "anomaly_type": "unusual_amount"
            }
            
    return anomalies

def run_anomaly_detection(transactions: List[NormalizedTransaction]) -> Dict[str, Dict[str, Any]]:
    final_hints = {}
    
    def merge_hints(new_hints):
        for t_id, hint in new_hints.items():
            if t_id not in final_hints:
                final_hints[t_id] = hint
            else:
                # Merge logic: prioritize anomalies over non-anomalies
                if hint["is_anomaly"]:
                    final_hints[t_id]["is_anomaly"] = True
                    final_hints[t_id]["anomaly_type"] = hint["anomaly_type"]
                if hint["is_recurring"]:
                    final_hints[t_id]["is_recurring"] = True
                    
    merge_hints(detect_recurring_transactions(transactions))
    merge_hints(detect_price_spikes(transactions))
    merge_hints(detect_duplicate_charges(transactions))
    merge_hints(detect_unusual_amounts(transactions))
    
    return final_hints
