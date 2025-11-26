
from ..agents.data_agent import load_and_summarize
from ..agents.insight_agent import generate_hypotheses
from ..agents.evaluator import evaluate_hypotheses
from ..agents.creative_generator import generate_creatives
from pathlib import Path
from ..utils.io import save_json, save_text
import pandas as pd, json
import logging

logger = logging.getLogger(__name__)

def run_pipeline(csv_path, out_dir, days_window=14):
    try:
        logger.info(f"Loading and summarizing data from {csv_path}")
        summary, df = load_and_summarize(csv_path, days_window=days_window)
        logger.info(f"Data loaded: {len(df)} rows processed")
        
        logger.info("Generating hypotheses")
        hypotheses = generate_hypotheses(summary)
        logger.info(f"Generated {len(hypotheses)} hypotheses")
        
        logger.info("Evaluating hypotheses")
        evals = evaluate_hypotheses(hypotheses, summary, df)
        logger.info(f"Evaluated {len(evals)} hypotheses")
        
        # collect low ctr campaigns from evals
        low_campaigns = []
        for e in evals:
            if 'evidence_campaigns' in e.get('details',{}):
                low_campaigns += e['details'].get('evidence_campaigns',[])
        low_campaigns = list(set(low_campaigns))
        logger.info(f"Found {len(low_campaigns)} low-CTR campaigns")
        
        logger.info("Generating creatives")
        creatives = generate_creatives(df, low_campaigns)
        logger.info(f"Generated creatives for {len(creatives)} campaigns")
        
        # outputs
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        save_json({'summary':summary,'hypotheses':hypotheses,'evaluations':evals}, f"{out_dir}/insights.json")
        save_json({'creatives':creatives}, f"{out_dir}/creatives.json")
        logger.info("Saved JSON outputs")
        
        # simple report.md
        report_lines = []
        report_lines.append('# Report: FB Ads Diagnosis\n')
        report_lines.append('## Executive summary\n')
        report_lines.append(f"Found {len(evals)} hypotheses. Low-CTR campaigns: {', '.join(low_campaigns) if low_campaigns else 'None'}\n\n")
        report_lines.append('## Hypotheses and Evaluation\n')
        for e in evals:
            report_lines.append(f"- **{e['hypothesis']}** — score: {e['score']}\n  - notes: {'; '.join(e['notes'])}\n")
        report_lines.append('\n## Creative Recommendations\n')
        if creatives:
            for c in creatives:
                report_lines.append(f"### Campaign: {c['campaign']}\n- Existing: {c['existing_samples']}\n- Recommendations:\n")
                for r in c['recommendations']:
                    report_lines.append(f"  - {r['headline']} — CTA: {r['cta']}\n")
        else:
            report_lines.append('No creative recommendations generated.\n')
        save_text('\n'.join(report_lines), f"{out_dir}/report.md")
        logger.info("Saved report.md")
        
        return {'insights':f"{out_dir}/insights.json", 'creatives':f"{out_dir}/creatives.json", 'report':f"{out_dir}/report.md"}
    
    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        raise
