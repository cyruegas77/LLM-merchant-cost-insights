# Merchant Cost Insights Agent

## Evaluation and CI

The project uses two GitHub Actions workflows:

- **Offline tests** run automatically on pull requests and pushes to `main`.
  They do not call OpenAI, LangSmith, or Snowflake.
- **Agent regression gate** is started manually before a release or after a
  model, prompt, tool, KPI, or guardrail change. It runs the synthetic
  LangSmith dataset and makes paid OpenAI API calls. It does not query
  Snowflake.

Before running the paid workflow, add these encrypted repository secrets under
**Settings → Secrets and variables → Actions**:

- `OPENAI_API_KEY`
- `LANGSMITH_API_KEY`

Then open **Actions → Agent regression gate → Run workflow**. The job passes
only when all expected cases run without errors and every routing, guardrail,
and answer-correctness score is perfect.

The same gate can be run locally:

```powershell
$env:PYTHONPATH="src"
.\.venv\Scripts\python.exe scripts\check_agent_regression.py
```

## Streamlit interface

Run the local chat interface from the repository root:

```powershell
$env:PYTHONPATH="src"
.\.venv\Scripts\python.exe -m streamlit run `
  src/merchant_cost_insights/app/streamlit_app.py
```

The interface stores visible chat history only in the current browser session.
It delegates analysis to the existing guarded LangChain agent and does not
contain SQL or KPI calculation logic.

## RAG knowledge index

Build the local vector index after changing KPI definitions, the schema
dictionary, or agent guardrails:

```powershell
$env:PYTHONPATH="src"
.\.venv\Scripts\python.exe scripts\build_knowledge_index.py
```

Only these approved sources are embedded:

- `docs/kpi_definitions.md`
- `docs/schema_dictionary.md`
- `docs/agent_guardrails.md`

The generated Chroma database is stored under `data/vector_store/` and is not
committed to Git. Snowflake remains the source of truth for calculated KPIs;
the vector index is for definition, schema, and policy retrieval.
