import uuid
from datetime import datetime, timezone
import logging
import json

from core.api_clients import get_openai_client
from core.config import settings
from core.schemas import CashflowForecastReport, SimulationParameters, SimulationReport, SimulationFeasibility
from core.simulation_engine import run_simulation

logger = logging.getLogger(__name__)

EXTRACTION_SYSTEM_PROMPT = """You are Agent 5 (Simulation Extraction) in a Multi-Agent Personal CFO system.
Your job is to read a user's prompt (e.g. "I want to buy a $30,000 car in month 6") and extract the exact numerical parameters into the SimulationParameters JSON schema.
Rules:
- one_time_expense is a positive float for a single purchase.
- one_time_expense_month is the 1-based index (e.g. 1 for next month).
- recurring_expense_delta is a positive float for increased monthly spending.
- recurring_income_delta is a positive float for increased monthly income.
- starting_month is when recurring changes start.
If a parameter is not mentioned, use 0.0 or 0.
"""

SYNTHESIS_SYSTEM_PROMPT = """You are Agent 5 (Simulation Synthesis) in a Multi-Agent Personal CFO system.
Your job is to review the results of a deterministic financial simulation and write a clear, educational report.
Do not provide financial, tax, or legal advice.
You will receive:
1. The user's original goal parameters
2. The mathematical feasibility score
3. The month-by-month cumulative cashflow points

Tasks:
1. Write a 2-3 sentence executive summary of what happens if they execute this goal.
2. Provide 2-3 practical recommendations to improve the outcome or mitigate risks.

Output must be strict JSON matching the required schema structure for executive_summary and recommendations.
"""

def extract_parameters(prompt: str, use_llm: bool = True) -> SimulationParameters:
    if not use_llm:
        # Fallback dummy logic
        return SimulationParameters(
            goal_description=prompt,
            one_time_expense=1000.0,
            one_time_expense_month=1,
            recurring_expense_delta=0.0,
            recurring_income_delta=0.0,
            starting_month=1
        )
        
    client = get_openai_client()
    
    try:
        response = client.beta.chat.completions.parse(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            response_format=SimulationParameters,
        )
        return response.choices[0].message.parsed
    except Exception as e:
        logger.error(f"Failed to extract simulation parameters: {e}")
        return SimulationParameters(
            goal_description=prompt,
            one_time_expense=0.0,
            one_time_expense_month=0,
            recurring_expense_delta=0.0,
            recurring_income_delta=0.0,
            starting_month=1
        )

def run_simulation_agent(forecast: CashflowForecastReport, prompt: str, use_llm: bool = True) -> SimulationReport:
    # Step 1: Extract
    params = extract_parameters(prompt, use_llm=use_llm)
    
    # Step 2: Deterministic Simulation
    simulated_points, feasibility = run_simulation(forecast, params)
    
    # Step 3: Synthesis
    executive_summary = "Deterministic calculation completed. No LLM synthesis available."
    recommendations = ["Review the monthly breakdown to ensure cumulative cashflow remains positive."]
    
    if use_llm:
        client = get_openai_client()
        data_to_review = {
            "parameters": params.model_dump(),
            "feasibility": feasibility.value,
            "simulated_points": [p.model_dump() for p in simulated_points]
        }
        
        # We need a small temporary schema for just the LLM output
        from pydantic import BaseModel
        class SynthesisOutput(BaseModel):
            executive_summary: str
            recommendations: list[str]
            
        try:
            response = client.beta.chat.completions.parse(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": SYNTHESIS_SYSTEM_PROMPT},
                    {"role": "user", "content": json.dumps(data_to_review)}
                ],
                response_format=SynthesisOutput,
            )
            parsed = response.choices[0].message.parsed
            executive_summary = parsed.executive_summary
            recommendations = parsed.recommendations
        except Exception as e:
            logger.error(f"Failed to synthesize simulation: {e}")
            executive_summary = f"Synthesis failed: {e}"
            
    return SimulationReport(
        simulation_id=str(uuid.uuid4()),
        currency=forecast.currency,
        parameters=params,
        feasibility=feasibility,
        simulated_points=simulated_points,
        executive_summary=executive_summary,
        recommendations=recommendations,
        generated_at=datetime.now(timezone.utc).isoformat()
    )
