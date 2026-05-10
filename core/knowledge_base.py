import json
import os
from pathlib import Path
from .config import settings

class KnowledgeBase:
    def __init__(self):
        # We assume the project root is the parent of 'core'
        self.project_root = Path(__file__).parent.parent
        self.knowledge_dir = self.project_root / settings.knowledge_dir
        
    def get_system_persona(self) -> str:
        path = self.knowledge_dir / "system_persona.md"
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")
        
    def get_budget_persona(self) -> str:
        path = self.knowledge_dir / "budget_persona.md"
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")
        
    def get_forecasting_persona(self) -> str:
        path = self.knowledge_dir / "forecasting_persona.md"
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")
        
    def get_budget_heuristics(self) -> dict:
        path = self.knowledge_dir / "budget_heuristics.json"
        if not path.exists():
            # Safe defaults
            return {
                "discretionary_overspend_threshold": 500.0,
                "conservative_savings_percentage": 0.15,
                "price_spike_multiplier": 1.20,
                "discretionary_income_ratio_warning": 0.40,
                "essential_income_ratio_warning": 0.60,
                "emergency_fund_default_ratio": 0.20,
                "savings_from_positive_cashflow_low_risk": 0.50,
                "savings_from_positive_cashflow_medium_risk": 0.30,
                "savings_from_positive_cashflow_high_risk": 0.10,
                "discretionary_cut_when_cashflow_negative": 0.25,
                "discretionary_cut_when_overspending": 0.15,
                "subscription_review_threshold": 50.0,
                "forecasting": {
                    "forecast_horizons_months": [3, 6, 12],
                    "conservative_income_multiplier": 0.90,
                    "baseline_income_multiplier": 1.00,
                    "optimistic_income_multiplier": 1.05,
                    "conservative_expense_multiplier": 1.10,
                    "baseline_expense_multiplier": 1.00,
                    "optimistic_expense_multiplier": 0.95,
                    "default_inflation_monthly_rate": 0.003,
                    "discretionary_volatility_buffer": 0.10,
                    "essential_volatility_buffer": 0.04,
                    "business_expense_volatility_buffer": 0.08,
                    "emergency_cash_min_months": 1,
                    "cashflow_warning_threshold": 0,
                    "low_surplus_warning_ratio": 0.05
                }
            }
        
        data = json.loads(path.read_text(encoding="utf-8"))
        if "forecasting" not in data:
            data["forecasting"] = {
                "forecast_horizons_months": [3, 6, 12],
                "conservative_income_multiplier": 0.90,
                "baseline_income_multiplier": 1.00,
                "optimistic_income_multiplier": 1.05,
                "conservative_expense_multiplier": 1.10,
                "baseline_expense_multiplier": 1.00,
                "optimistic_expense_multiplier": 0.95,
                "default_inflation_monthly_rate": 0.003,
                "discretionary_volatility_buffer": 0.10,
                "essential_volatility_buffer": 0.04,
                "business_expense_volatility_buffer": 0.08,
                "emergency_cash_min_months": 1,
                "cashflow_warning_threshold": 0,
                "low_surplus_warning_ratio": 0.05
            }
        return data
        
    def get_tax_rules(self) -> str:
        region = settings.region.lower()
        path = self.knowledge_dir / "tax" / f"{region}.md"
        
        if not path.exists():
            # Fallback if region not found
            fallback = self.knowledge_dir / "tax" / "us.md"
            if fallback.exists():
                return fallback.read_text(encoding="utf-8")
            return "Tax rules not found."
            
        return path.read_text(encoding="utf-8")

knowledge_base = KnowledgeBase()
