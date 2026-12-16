# Multi-Agent Personal CFO

**Five small agents that turn a bank transaction CSV into a spending review, a monthly budget, a cashflow forecast and answers to "what if I buy this?" questions.**

![Python](https://img.shields.io/badge/Python-3776AB) ![OpenAI](https://img.shields.io/badge/OpenAI-structured%20output-412991) ![Pydantic](https://img.shields.io/badge/Pydantic-contracts-E92063) ![scikit-learn](https://img.shields.io/badge/scikit--learn-classifier-F7931E)

> Educational project. Its output is not financial, legal, investment or tax advice.

## Why this exists

A bank export shows what happened but not what it means: which charges repeat, what could be cut, and whether a large purchase is affordable later. Language models explain such things well but are unreliable at arithmetic. This project does the calculations in Python and uses a model for ambiguous classification and written explanation.

## What it does

- Normalises CSV exports with different column layouts.
- Categorises transactions with a local model, sending only low-confidence rows to OpenAI.
- Flags possible duplicates, price increases, unusual amounts and recurring charges.
- Reports possible money leaks and items to review for tax, using notes for the US or Pakistan.
- Builds a monthly budget, then forecasts 3, 6 and 12 months under three scenarios.
- Simulates a purchase or change described in plain language and labels it feasible, high risk or impossible.

## Architecture

```mermaid
flowchart LR
    CSV["Transaction CSV"] --> A1["1. Classifier"]
    A1 --> F1[("classified_transactions.json")]
    F1 --> A2["2. Policy Expert"]
    A2 --> F2[("policy_report.json")]
    F1 --> A3["3. Budget Strategist"]
    F2 --> A3
    A3 --> F3[("budget_plan.json")]
    F1 --> A4["4. Cashflow Forecasting"]
    F2 --> A4
    F3 --> A4
    A4 --> F4[("cashflow_forecast.json")]
    F4 --> A5["5. Goal Simulation"]
    Q["What-if question"] --> A5
    A5 --> F5[("simulation_report.json")]
```

## How the agents communicate

**The agents communicate through JSON files in `data/`.** Each one runs as a separate command, writes its result, and exits. The next command loads that file and validates it against a Pydantic model in [core/schemas.py](core/schemas.py). There is no orchestrator, queue or shared memory: the user runs the steps in order.

| Agent | Job | Receives | Produces | Hands off to |
|---|---|---|---|---|
| [Classifier](agents/classifier_agent.py) | Categorise transactions | CSV | `classified_transactions.json` (`ClassifiedBatch`) | Agents 2, 3 and 4 |
| [Policy Expert](agents/policy_expert_agent.py) | Find leaks and tax review items | Classified transactions | `policy_report.json` (`PolicyReport`) | Agents 3 and 4 |
| [Budget Strategist](agents/budget_strategist_agent.py) | Set category limits | Outputs of 1 and 2 | `budget_plan.json` (`MonthlyBudgetPlan`) | Agent 4 |
| [Cashflow Forecasting](agents/cashflow_forecasting_agent.py) | Project future months | Outputs of 1, 2 and 3 | `cashflow_forecast.json` (`CashflowForecastReport`) | Agent 5 |
| [Goal Simulation](agents/goal_simulation_agent.py) | Test a what-if question | Baseline forecast and a question | `simulation_report.json` (`SimulationReport`) | User |

Agents 2 to 5 also write a Markdown version for people to read.

```mermaid
sequenceDiagram
    actor U as User
    participant C as Classifier
    participant D as data/ (JSON files)
    participant P as Policy, Budget, Forecast
    participant S as Goal Simulation
    participant L as OpenAI
    U->>C: run_classifier.py with CSV
    C->>C: Normalise, detect anomalies, local model
    C->>L: Rows below 0.8 confidence
    L-->>C: ClassifiedBatch
    C->>D: classified_transactions.json
    loop Agents 2, 3 and 4, run in order
        U->>P: Run script
        P->>D: Load and validate earlier files
        P->>P: Calculate with Python rules
        P->>L: Calculated context
        L-->>P: Report in the required schema
        P->>D: Write JSON and Markdown
    end
    U->>S: run_simulator.py with a question
    S->>D: Load baseline forecast
    S->>L: Extract SimulationParameters
    S->>S: Run simulation in Python
    S->>L: Explain the result
    S->>D: simulation_report.json
```

**When a model call fails,** agents 2 to 4 return a report built from the Python rules alone. The classifier marks affected rows as `Unknown` with low confidence. Passing `--no-llm` to agents 2 to 5 skips the model entirely.

## Tech stack

| Layer | Technology | Used for |
|---|---|---|
| Command line | Typer | One script per agent |
| Contracts | Pydantic | Structured output and file validation |
| Language model | OpenAI, `gpt-4o-mini` by default | Uncertain categories, reports and what-if questions |
| Local model | scikit-learn (TF-IDF and Random Forest) | First-pass categorisation |
| Tests | pytest | Rules, schemas and report builders |

## Engineering decisions worth noting

- **Files as the handoff.** Every intermediate result can be opened, checked and rerun from that point. The trade-off is that steps must be run in order, and a stale file is not detected.
- **Calculate first, then explain.** Rules in [core](core) produce the figures given to the model, which also makes a model-free fallback possible.
- **Local model before API.** Confident rows stay on the machine, which reduces cost and the amount of data sent out.
- **Simulation in code.** The model turns a question into parameters, but [simulation_engine.py](core/simulation_engine.py) decides feasibility.

## Project structure

```text
agents/      The five agents
core/        Schemas, rules, normaliser, local model, report builders
knowledge/   Prompts, budget heuristics and tax notes
scripts/     Command-line entry points
data/        Synthetic input, trained model and sample outputs
tests/
```

## Getting started

**Prerequisites:** Python 3 and, for model-backed output, an OpenAI API key.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`.

Create a `.env` file in the repository root with your own key. Do not commit it.

| Variable | Purpose | Required |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI access | For model-backed output |
| `OPENAI_MODEL` | Default `gpt-4o-mini` | No |
| `REGION` | Tax notes to use, `us` or `pk` | No |
| `CLASSIFIER_BATCH_SIZE` | Rows per request, default 15 | No |

Run the agents in order. The defaults use the synthetic CSV in `data/`:

```bash
python scripts/run_classifier.py
python scripts/run_policy_expert.py
python scripts/run_budget_strategist.py
python scripts/run_cashflow_forecaster.py
python scripts/run_simulator.py "I want to buy a 30,000 dollar car in month 3"
```

Agents 1 to 4 accept `--dry-run` to preview without calling the API. To use your own export, pass `--input your_file.csv` to the classifier. To regenerate the sample data or retrain the local model:

```bash
python scripts/generate_mock_transactions.py
python scripts/train_classifier.py
```

## Testing

```bash
python -m pytest
```

The 33 tests passed locally without an API key when this README was written. They cover rules, schemas and report builders, not live model output.

## Status and limitations

- This is a command-line prototype, tested only with synthetic data.
- The local model is trained on 80 synthetic transactions with keyword-derived labels, so its accuracy on real statements is unknown.
- Known bug: rows categorised by the local model lose their anomaly type and recurring flag, so some duplicate, price-increase and subscription checks do not fire for them.
- The sample reports in `data/` are rule-based fallbacks from an earlier run, not examples of live model output.
- Figures in model-written reports are not checked again against the calculated values.
- Totals are treated as one month, refunds count as income, and forecasts start from zero because no opening balance is read.
- With `--no-llm`, the simulator uses a fixed 1,000 expense in month 1 instead of reading the question. If extraction fails in normal mode, it simulates no change.
- The trained model is a pickle file. Load only a copy you trust.
