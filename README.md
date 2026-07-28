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
