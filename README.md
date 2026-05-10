# Multi-Agent Personal CFO

## Phase 1: Classifier Agent

Agent 1 is the Transaction Classifier Agent. It reads normalized bank transactions, applies deterministic anomaly detection (duplicates, price spikes, unusual amounts, recurring charges), and then batches them to an OpenAI LLM (gpt-4o-mini) to extract structured classifications using Pydantic schemas.

### Input CSV Format
The normalizer handles various CSV patterns such as:
- `date,description,amount,currency,account,merchant,transaction_type`
- `Transaction Date,Details,Debit,Credit`
- `Date,Description,Money Out,Money In`

### Output JSON Format
The output is an array of `ClassifiedTransaction` objects in `data/classified_transactions.json`, each containing:
- `transaction_id`, `date`, `amount`, `merchant`, etc.
- `category` (PrimaryCategory)
- `subcategory`
- `is_recurring`, `is_anomaly`, `anomaly_type`
- `tax_eligibility`
- `confidence`
- `reasoning_summary`

### Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Key:**
   ```bash
   copy .env.example .env
   ```
   Open `.env` and set `OPENAI_API_KEY=your-real-key-here`. Never commit this file.

### Usage

1. **Generate Mock Data:**
   ```bash
   python scripts/generate_mock_transactions.py
   ```
   *Generates `data/mock_transactions.csv`.*

2. **Run Classifier (Dry Run):**
   *Will normalize data and print a sample without hitting the OpenAI API.*
   ```bash
   python scripts/run_classifier.py --input data/mock_transactions.csv --dry-run
   ```

3. **Run Classifier (Live):**
   ```bash
   python scripts/run_classifier.py --input data/mock_transactions.csv --output data/classified_transactions.json
   ```

### Tests

Run unit tests via `pytest`:
```bash
pytest
```

**Disclaimer:** This is not financial, legal, investment, or tax advice. It is a classification and analysis aid.

## Phase 2: Policy Expert Agent

Agent 2 (The Policy Expert Agent) reads the enriched JSON output from Agent 1, applies deterministic anomaly logic to flag potential money leaks and business deductions, and then utilizes GPT-4o-mini to produce a structured Policy Report.

### Input File
`data/classified_transactions.json`

### Output Files
- `data/policy_report.json` (Structured JSON representation)
- `data/policy_report.md` (Human-readable Markdown report)

### Usage

1. **Run Policy Expert (Dry Run):**
   *Will load the classified transactions, run deterministic rules, and print sample outputs without hitting the OpenAI API.*
   ```bash
   python scripts/run_policy_expert.py --input data/classified_transactions.json --dry-run
   ```

2. **Run Policy Expert (Deterministic No-LLM mode):**
   *Will generate a fallback Policy Report using only deterministic logic, completely bypassing the LLM.*
   ```bash
   python scripts/run_policy_expert.py --input data/classified_transactions.json --no-llm
   ```

3. **Run Policy Expert (Live GPT-4o-mini mode):**
   ```bash
   python scripts/run_policy_expert.py --input data/classified_transactions.json --output-json data/policy_report.json --output-md data/policy_report.md
   ```

**Disclaimer:** Agent 2 does not provide legal, tax, investment, or financial advice. It only organizes and highlights transactions for review.

## Phase 3: Budget Strategist Agent

Agent 3 (The Budget Strategist Agent) reads the outputs from Agent 1 and Agent 2, loads mathematical thresholds from the Knowledge Layer, and produces a forward-looking monthly budget strategy.

### Inputs
- `data/classified_transactions.json`
- `data/policy_report.json`
- `knowledge/budget_heuristics.json`

### Output Files
- `data/budget_plan.json` (Structured JSON representation)
- `data/budget_plan.md` (Human-readable Markdown report)

### Usage

1. **Run Budget Strategist (Dry Run):**
   *Will load all context, run deterministic budget math, and print limits/scores without hitting OpenAI.*
   ```bash
   python scripts/run_budget_strategist.py --transactions data/classified_transactions.json --policy-report data/policy_report.json --dry-run
   ```

2. **Run Budget Strategist (Deterministic No-LLM mode):**
   *Will generate a fallback Budget Plan using only deterministic logic, bypassing the LLM.*
   ```bash
   python scripts/run_budget_strategist.py --transactions data/classified_transactions.json --policy-report data/policy_report.json --no-llm
   ```

3. **Run Budget Strategist (Live GPT-4o-mini mode):**
   ```bash
   python scripts/run_budget_strategist.py --transactions data/classified_transactions.json --policy-report data/policy_report.json --output-json data/budget_plan.json --output-md data/budget_plan.md
   ```

**Disclaimer:** Agent 3 does not provide legal, tax, investment, or financial advice. It only creates an educational budgeting analysis based on available transaction data.

## Phase 4: Cashflow Forecasting Agent

Agent 4 (The Cashflow Forecasting Agent) reads the combined outputs of the Classifier, Policy Expert, and Budget Strategist. It loads deterministic compounding heuristics to predict your financial trajectory across 3, 6, and 12-month horizons under conservative, baseline, and optimistic scenarios.

### Inputs
- `data/classified_transactions.json`
- `data/policy_report.json`
- `data/budget_plan.json`
- `knowledge/budget_heuristics.json`

### Output Files
- `data/cashflow_forecast.json` (Structured JSON representation)
- `data/cashflow_forecast.md` (Human-readable Markdown report)

### Usage

1. **Run Forecaster (Dry Run):**
   *Runs the compounding rules engine and prints the deterministic baseline arrays without hitting OpenAI.*
   ```bash
   python scripts/run_cashflow_forecaster.py --transactions data/classified_transactions.json --policy-report data/policy_report.json --budget-plan data/budget_plan.json --dry-run
   ```

2. **Run Forecaster (Deterministic No-LLM mode):**
   *Will generate a fallback Forecast Report using only the deterministic math engine, bypassing the LLM.*
   ```bash
   python scripts/run_cashflow_forecaster.py --transactions data/classified_transactions.json --policy-report data/policy_report.json --budget-plan data/budget_plan.json --no-llm
   ```

3. **Run Forecaster (Live GPT-4o-mini mode):**
   ```bash
   python scripts/run_cashflow_forecaster.py --transactions data/classified_transactions.json --policy-report data/policy_report.json --budget-plan data/budget_plan.json --output-json data/cashflow_forecast.json --output-md data/cashflow_forecast.md
   ```

**Disclaimer:** Agent 4 does not provide legal, tax, investment, or financial advice. It only creates educational scenario-based cashflow forecasts based on available transaction and budget data.

## Phase 5: ML-based Transaction Classifier

Replaced the LLM in Agent 1 with a highly optimized, local Random Forest Classifier. It uses a TF-IDF vectorizer to categorize transactions instantly and falls back to the LLM only when confidence is < 80%.

### Usage
To re-train the model on new data:
```bash
python scripts/train_classifier.py
```

## Phase 6: Goal Planner / What-If Simulation Agent

Agent 5 allows you to ask natural-language "What-If" questions about your future cashflow (e.g., "What if I buy a $30,000 car next month?"). It extracts the mathematical parameters, runs a deterministic simulation against your Baseline Cashflow Forecast, and evaluates feasibility.

### Usage
```bash
python scripts/run_simulator.py "I want to buy a $30,000 car in month 3" --forecast data/cashflow_forecast.json
```
*(Append `--no-llm` to run the simulation with hardcoded fallback parameters if OpenAI quota is exhausted).*

