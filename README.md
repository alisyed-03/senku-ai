# Senku — Agentic AI Data Analyst

Senku is an Azure-powered sales intelligence application that turns natural-language business questions into SQL-backed insights, interactive charts, and conversational analysis.

Instead of relying on a language model to invent numerical answers, Senku lets GPT-4.1-mini select from a set of approved analytics functions. Python executes the functions against a SQLite sales database and returns the calculated results to the model for interpretation.

**Project status:** Working locally with Azure-hosted model inference and Azure Blob Storage integration. Azure App Service deployment configuration is included, but a working public website is not currently verified.

## Key features

- **Agentic tool calling:** Azure GPT-4.1-mini autonomously selects one or more approved Python analysis functions, receives their results, and synthesizes an answer.
- **Data-backed analytics:** SQL aggregations calculate revenue, units sold, transaction counts, average order revenue, and month-to-month comparisons.
- **Cloud data pipeline:** Download a shared CSV dataset from Azure Blob Storage, replace the local CSV after a completed download, and rebuild an indexed SQLite database using Pandas.
- **Interactive dashboard:** Streamlit provides a KPI overview, natural-language chat, suggested questions, Plotly bar charts, and expandable result tables and tool traces.
- **Conversational memory:** Session-based chat history supports follow-up questions. Up to ten previous messages are provided to the model for context.
- **Controlled execution:** The model can request only three registered tools. Grouping columns are allowlisted, month parameters are validated and parameterized, and the agent is limited to five model-request rounds per question.

## Architecture

```mermaid
flowchart TD
    U["User · Natural-language question"] --> UI["Streamlit dashboard"]
    UI --> A["Python agent · agent.py"]
    A <-->|"Chat completions and tool requests"| LLM["Azure OpenAI · GPT-4.1-mini"]
    A -->|"Validated tool call"| T["Analytics functions · tools/analytics.py"]
    T <-->|"SQL queries and results"| DB[("SQLite · sales.db")]
    T -->|"Structured records"| A
    A -->|"Answer and tool trace"| UI
    UI --> V["Plotly charts and Pandas tables"]
    B[("Azure Blob Storage · sales.csv")] -->|"Authenticated download"| S["cloud_storage.py"]
    S --> I["Pandas ingestion · database.py"]
    I --> DB
    G["Synthetic data generator"] -.->|"Alternative local source"| I
```

### Agent workflow

1. The user submits a business question through the dashboard.
2. The Python agent sends the question, recent conversation context, and tool schemas to the Azure-hosted model.
3. GPT-4.1-mini determines which registered analytics function to request and supplies arguments.
4. Python validates the request, executes the approved SQL-backed function, and returns structured results to the model.
5. The model may request additional tools within the execution limit before producing its explanation.
6. Streamlit displays the answer, actual query results, charts, and execution trace.

### Available tools

| Function | Purpose |
| --- | --- |
| `analyze_revenue(group_by)` | Rank products or regions by total revenue, units sold, and transaction count. |
| `compare_months(month1, month2)` | Compare revenue and transaction counts for two months in `YYYY-MM` format. |
| `get_sales_summary()` | Calculate total revenue, transactions, units sold, average order revenue, and date range. |

## Technology stack

| Layer | Technologies |
| --- | --- |
| Language and analytics | Python, Pandas, NumPy, SQL |
| Agent orchestration | OpenAI Python SDK, Azure OpenAI Chat Completions, GPT-4.1-mini, function calling |
| Data storage | SQLite, Azure Blob Storage |
| Interface | Streamlit, Plotly |
| Authentication | Azure Identity SDK, DefaultAzureCredential, Azure RBAC |
| Infrastructure and CI/CD | Azure App Service configuration, GitHub Actions, OpenID Connect (OIDC) |

## Dataset

The project uses **10,000 synthetic retail transactions** generated with a fixed NumPy random seed (42). The generator covers January 2025 through October 2026, five products (Laptop, Monitor, Keyboard, Mouse, Headset), and four regions (West, East, North, South).

| Column | Description |
| --- | --- |
| `order_id` | Unique synthetic transaction identifier |
| `order_date` | Transaction date |
| `product` | Product purchased |
| `region` | Sales region |
| `quantity` | Units purchased |
| `revenue` | Unit price multiplied by quantity |

The dataset is synthetic, not customer or employer data. Revenue is calculated from generated product prices and quantities.

### Example questions

- How many transactions are in the database?
- Which product generated the most revenue?
- Compare total revenue across regions.
- Compare September and October 2026 sales.
- Give me a summary of overall sales performance.
- How does that product compare to the others? (follow-up question)

Results are generated from the dataset at runtime; the examples are prompts, not hardcoded answers.

## Local setup

### Prerequisites

- Python 3.12
- Git
- An Azure OpenAI-compatible model deployment that supports function calling (GPT-4.1-mini is used in this project)
- Azure CLI and an accessible Azure Blob Storage container for optional cloud data synchronization

Azure inference, storage, and hosting may incur charges. A local dashboard does not mean the AI model runs locally.

### 1. Clone and install

```powershell
git clone https://github.com/alisyed-03/senku-ai.git
cd senku-ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate with `source .venv/bin/activate`. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` without changing the execution policy.

### 2. Configure environment variables

Copy `.env.example` to a local `.env` file and populate all five variables:

```dotenv
AZURE_OPENAI_BASE_URL=https://YOUR-RESOURCE.openai.azure.com/openai/v1/
AZURE_OPENAI_API_KEY=YOUR_API_KEY
AZURE_OPENAI_DEPLOYMENT=gpt-4.1-mini
AZURE_STORAGE_ACCOUNT_NAME=YOUR_STORAGE_ACCOUNT
AZURE_STORAGE_CONTAINER=senku-data
```

Use the Azure OpenAI-compatible v1 endpoint and exact deployment name supplied by your Azure resource. The storage variables are required by the current application imports even when using an existing local SQLite database. Never commit real credentials.

Verify Azure model access:

```powershell
python test_connection.py
```

### 3. Initialize the database

Choose one data source.

**Option A — Use synthetic data locally**

```powershell
python generate_data.py
python database.py
```

This generates `data/sales.csv` and creates `data/sales.db`. No storage download is required when that database already exists.

**Option B — Synchronize data from Azure Blob Storage**

Create a private blob container, upload `sales.csv`, and grant your signed-in identity Storage Blob Data Reader access to the appropriate scope. Use Storage Blob Data Contributor only if you also need to upload data.

```powershell
az login
python cloud_storage.py
```

The sync script uses DefaultAzureCredential, downloads the CSV, and rebuilds the SQLite database. It can also be run again to refresh the data. The app automatically initializes from Blob Storage at startup if the local database is missing.

The `upload_sales()` function in `cloud_storage.py` can upload the local CSV, but overwrites the existing cloud object, so use it only intentionally.

### 4. Run Senku

```powershell
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser. Ask a question and expand its analysis results to inspect the data and tool calls.

### 5. Verify the implementation

```powershell
python test_tools.py
python test_agent.py
```

These are executable smoke-test scripts. The first prints independent SQL results; the second exercises the Azure model and prints responses and selected tools. Model-backed tests consume API usage. They are not a comprehensive automated accuracy benchmark.

## Repository structure

```text
senku-ai/
├── app.py                 # Streamlit dashboard and session state
├── agent.py               # Azure model integration and agent loop
├── cloud_storage.py       # Authenticated blob upload/download
├── database.py            # CSV ingestion and SQLite initialization
├── generate_data.py       # Reproducible synthetic retail dataset
├── tools/
│   ├── __init__.py
│   └── analytics.py       # Validated SQL-backed tools
├── data/
│   └── sales.csv          # Synthetic source data; sales.db is generated
├── test_connection.py     # Azure model connectivity smoke test
├── test_tools.py          # SQL analytics smoke test
├── test_agent.py          # End-to-end agent smoke test
├── test_sales.csv         # Downloaded dataset verification copy
├── .streamlit/config.toml # Dashboard theme
├── .github/workflows/     # Azure App Service deployment workflow
├── startup.sh             # Linux Streamlit startup script
├── requirements.txt
├── .env.example
└── .gitignore
```

## Cloud infrastructure and security

- Azure Blob Storage integration supports passwordless authentication through DefaultAzureCredential (Azure CLI locally or managed identity in a configured Azure environment).
- A GitHub Actions workflow builds the Python application and is configured to deploy to Azure App Service using federated OIDC authentication and repository secret references.
- Model credentials are read from environment variables rather than embedded in source code; local `.env` and Streamlit secrets files are excluded by `.gitignore`.
- The model cannot submit arbitrary SQL or execute arbitrary Python through the current registered tools. The tool queries are SELECT statements; the underlying SQLite connection is not opened in enforced read-only mode.

The deployment files are included for future hosting. Public availability, access control, runtime stability, and production readiness are not asserted. Before exposing a hosted instance, configure authentication, least-privilege identities, secret management, and cost/rate controls.

## Limitations and next steps

- Analysis is restricted to the three implemented tools and the synthetic dataset schema.
- Conversation context is session-based, not persistent across sessions.
- Cloud data synchronization is on demand or at initialization, not real-time streaming.
- Future improvements include date-filtered product/region analysis, automated evaluation against independently computed SQL answers, enforced read-only database connections, stronger error handling and observability, and verified cloud hosting.

