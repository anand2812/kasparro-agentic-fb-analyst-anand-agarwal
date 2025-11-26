
# Kasparro — Agentic Facebook Performance Analyst (Sample)
Repo: kasparro-agentic-fb-analyst-anand-agarwal

## Quick start
```bash
python -V  # should be >= 3.10
python -m venv .venv && source .venv/bin/activate  # win: .venv\Scripts\activate
pip install -r requirements.txt
python src/run.py "Analyze ROAS drop in last 14 days"
```

## Data
Place your CSV at: `config/config.yaml` -> `data_csv` (default points to `data/sample_fb_ads.csv`)

## Outputs
- `reports/report.md`
- `reports/insights.json`
- `reports/creatives.json`
- `logs/run_log.json`

## Structure
- `src/agents/` — planner.py, data_agent.py, insight_agent.py, evaluator.py, creative_generator.py
- `prompts/` — prompt templates (md)
- `reports/` — report.md, insights.json, creatives.json
