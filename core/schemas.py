from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional, List

class PrimaryCategory(str, Enum):
    Essential = "Essential"
    Discretionary = "Discretionary"
    Business = "Business"
    Investment = "Investment"
    Income = "Income"
    Transfer = "Transfer"
    Refund = "Refund"
    Unknown = "Unknown"

class TaxEligibility(str, Enum):
    deductible = "deductible"
    partially_deductible = "partially_deductible"
    not_deductible = "not_deductible"
    needs_review = "needs_review"

class AnomalyType(str, Enum):
    none = "none"
    duplicate_charge = "duplicate_charge"
    price_spike = "price_spike"
    unusual_amount = "unusual_amount"
    suspicious_merchant = "suspicious_merchant"
    recurring_subscription = "recurring_subscription"
    sudden_bill_increase = "sudden_bill_increase"
    possible_refund_mismatch = "possible_refund_mismatch"
    other = "other"

class TransactionInput(BaseModel):
    transaction_id: Optional[str] = None
    date: str
    description: str
    amount: float
    currency: str = "USD"
    account: Optional[str] = None
    merchant: Optional[str] = None
    transaction_type: str

class NormalizedTransaction(BaseModel):
    transaction_id: str
    date: str
    description: str
    amount: float
    currency: str
    account: Optional[str] = None
    merchant: Optional[str] = None
    transaction_type: str

class ClassifiedTransaction(BaseModel):
    transaction_id: str
    date: str
    description: str
    amount: float
    currency: str
    account: Optional[str] = None
    merchant: Optional[str] = None
    transaction_type: str
    category: PrimaryCategory
    subcategory: str
    is_recurring: bool
    is_anomaly: bool
    anomaly_type: AnomalyType
    tax_eligibility: TaxEligibility
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning_summary: str

class ClassifiedBatch(BaseModel):
    transactions: List[ClassifiedTransaction]

class RecommendationPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"

class RecommendationType(str, Enum):
    reduce_spending = "reduce_spending"
    review_subscription = "review_subscription"
    possible_deduction = "possible_deduction"
    investigate_anomaly = "investigate_anomaly"
    improve_cashflow = "improve_cashflow"
    savings_opportunity = "savings_opportunity"
    tax_review = "tax_review"
    business_expense_review = "business_expense_review"
    budget_reallocation = "budget_reallocation"
    other = "other"

class MoneyLeakType(str, Enum):
    subscription_leak = "subscription_leak"
    duplicate_charge = "duplicate_charge"
    price_spike = "price_spike"
    discretionary_overspend = "discretionary_overspend"
    unclear_business_expense = "unclear_business_expense"
    suspicious_transaction = "suspicious_transaction"
    recurring_low_value_spend = "recurring_low_value_spend"
    other = "other"

class CategorySummary(BaseModel):
    category: str
    total_spent: float
    total_income: float
    transaction_count: int
    average_transaction: float
    percentage_of_expenses: float

class MoneyLeak(BaseModel):
    leak_id: str
    leak_type: MoneyLeakType
    title: str
    description: str
    related_transaction_ids: List[str]
    estimated_monthly_impact: float
    estimated_annual_impact: float
    priority: RecommendationPriority

class PolicyRecommendation(BaseModel):
    recommendation_id: str
    recommendation_type: RecommendationType
    title: str
    explanation: str
    related_transaction_ids: List[str]
    estimated_monthly_saving: float
    estimated_annual_saving: float
    priority: RecommendationPriority
    action_steps: List[str]
    disclaimer: str

class TaxReviewItem(BaseModel):
    item_id: str
    transaction_id: str
    merchant: Optional[str] = None
    amount: float
    category: str
    tax_eligibility: str
    reason: str
    suggested_documentation: List[str]
    priority: RecommendationPriority

class PolicyReport(BaseModel):
    report_id: str
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    currency: str
    total_income: float
    total_expenses: float
    net_cashflow: float
    total_potential_monthly_savings: float
    total_potential_annual_savings: float
    category_summaries: List[CategorySummary]
    money_leaks: List[MoneyLeak]
    tax_review_items: List[TaxReviewItem]
    recommendations: List[PolicyRecommendation]
    executive_summary: str
    generated_at: str

class BudgetPriority(str, Enum):
    essential = "essential"
    important = "important"
    flexible = "flexible"
    reduce = "reduce"
    pause = "pause"
    review = "review"

class BudgetRiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class BudgetActionType(str, Enum):
    cut_expense = "cut_expense"
    reduce_expense = "reduce_expense"
    preserve_expense = "preserve_expense"
    increase_savings = "increase_savings"
    build_emergency_fund = "build_emergency_fund"
    review_subscription = "review_subscription"
    investigate_anomaly = "investigate_anomaly"
    document_business_expense = "document_business_expense"
    reallocate_budget = "reallocate_budget"
    monitor_spending = "monitor_spending"
    other = "other"

class BudgetCategoryPlan(BaseModel):
    category: str
    current_monthly_spend: float
    recommended_monthly_limit: float
    difference: float
    priority: BudgetPriority
    reasoning: str

class SavingsTarget(BaseModel):
    target_id: str
    title: str
    monthly_target: float
    annual_target: float
    priority: BudgetPriority
    reasoning: str
    action_steps: List[str]

class BudgetActionItem(BaseModel):
    action_id: str
    action_type: BudgetActionType
    title: str
    explanation: str
    related_transaction_ids: List[str]
    estimated_monthly_impact: float
    estimated_annual_impact: float
    priority: BudgetPriority
    risk_level: BudgetRiskLevel
    action_steps: List[str]
    disclaimer: str

class BudgetHealthScore(BaseModel):
    score: int = Field(ge=0, le=100)
    risk_level: BudgetRiskLevel
    positive_factors: List[str]
    negative_factors: List[str]
    explanation: str

class MonthlyBudgetPlan(BaseModel):
    plan_id: str
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    currency: str
    current_monthly_income: float
    current_monthly_expenses: float
    current_monthly_cashflow: float
    recommended_monthly_expenses: float
    recommended_monthly_savings: float
    recommended_emergency_fund_contribution: float
    budget_health_score: BudgetHealthScore
    category_plans: List[BudgetCategoryPlan]
    savings_targets: List[SavingsTarget]
    action_items: List[BudgetActionItem]
    executive_summary: str
    generated_at: str

class ForecastScenario(str, Enum):
    conservative = "conservative"
    baseline = "baseline"
    optimistic = "optimistic"

class ForecastRiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class ForecastActionType(str, Enum):
    reduce_discretionary_spend = "reduce_discretionary_spend"
    increase_income = "increase_income"
    investigate_anomaly = "investigate_anomaly"
    cancel_subscription = "cancel_subscription"
    build_cash_buffer = "build_cash_buffer"
    delay_nonessential_purchase = "delay_nonessential_purchase"
    document_business_expense = "document_business_expense"
    monitor_recurring_bill = "monitor_recurring_bill"
    review_budget_plan = "review_budget_plan"
    other = "other"

class MonthlyForecastPoint(BaseModel):
    month_index: int
    month_label: str
    scenario: ForecastScenario
    projected_income: float
    projected_expenses: float
    projected_net_cashflow: float
    projected_cumulative_cashflow: float
    projected_savings_contribution: float
    risk_level: ForecastRiskLevel
    notes: List[str]

class ForecastScenarioSummary(BaseModel):
    scenario: ForecastScenario
    horizon_months: int
    total_projected_income: float
    total_projected_expenses: float
    total_projected_net_cashflow: float
    ending_cumulative_cashflow: float
    shortfall_months: List[str]
    surplus_months: List[str]
    risk_level: ForecastRiskLevel
    summary: str

class CashflowRisk(BaseModel):
    risk_id: str
    title: str
    description: str
    risk_level: ForecastRiskLevel
    related_months: List[str]
    related_transaction_ids: List[str]
    estimated_impact: float
    recommended_action: str

class ForecastActionItem(BaseModel):
    action_id: str
    action_type: ForecastActionType
    title: str
    explanation: str
    estimated_monthly_impact: float
    estimated_annual_impact: float
    priority: ForecastRiskLevel
    action_steps: List[str]
    disclaimer: str

class CashflowForecastReport(BaseModel):
    forecast_id: str
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    currency: str
    forecast_generated_for_months: List[int]
    base_monthly_income: float
    base_monthly_expenses: float
    base_monthly_cashflow: float
    recommended_monthly_expenses: float
    recommended_monthly_savings: float
    monthly_forecasts: List[MonthlyForecastPoint]
    scenario_summaries: List[ForecastScenarioSummary]
    risks: List[CashflowRisk]
    action_items: List[ForecastActionItem]
    executive_summary: str
    assumptions: List[str]
    generated_at: str

class SimulationFeasibility(str, Enum):
    feasible = "feasible"
    high_risk = "high_risk"
    impossible = "impossible"

class SimulationParameters(BaseModel):
    goal_description: str = Field(..., description="A short summary of the user's goal")
    one_time_expense: float = Field(0.0, description="Amount of a one-time expense")
    one_time_expense_month: int = Field(0, description="Month index (1-based) where the one-time expense occurs")
    recurring_expense_delta: float = Field(0.0, description="Monthly change in expenses (positive means spending more)")
    recurring_income_delta: float = Field(0.0, description="Monthly change in income (positive means earning more)")
    starting_month: int = Field(1, description="Month index (1-based) where recurring changes begin")

class SimulatedForecastPoint(BaseModel):
    month_index: int
    month_label: str
    original_cashflow: float
    simulated_cashflow: float
    original_cumulative: float
    simulated_cumulative: float
    is_negative: bool

class SimulationReport(BaseModel):
    simulation_id: str
    currency: str
    parameters: SimulationParameters
    feasibility: SimulationFeasibility
    simulated_points: List[SimulatedForecastPoint]
    executive_summary: str
    recommendations: List[str]
    generated_at: str
