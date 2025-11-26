
import numpy as np
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def evaluate_hypotheses(hypotheses, summary, df):
    """Evaluate each hypothesis against the data."""
    results = []
    
    try:
        portfolio_ctr = df['ctr'].mean() if 'ctr' in df.columns else 0
        
        for h in hypotheses:
            score = 0.5
            notes = []
            
            if 'ROAS has dropped' in h['hypothesis']:
                recent_roas = summary.get('recent',{}).get('roas',0)
                prior_roas = summary.get('prior',{}).get('roas',0)
                if prior_roas > 0:
                    change = (recent_roas - prior_roas) / prior_roas
                    notes.append(f'ROAS change: {change*100:.1f}%')
                    if change < -0.1:
                        score = min(1.0, 0.7 + (-change))
                    else:
                        score = 0.3
                    logger.info(f"ROAS hypothesis - change: {change*100:.1f}%, score: {score}")
            
            if 'lower CTR' in h['hypothesis']:
                # find campaigns with ctr < mean - 0.5*std
                mean = df['ctr'].mean() if 'ctr' in df.columns else 0
                std = df['ctr'].std() if 'ctr' in df.columns and df['ctr'].std() else 0
                threshold = mean - 0.5*std
                low = df.groupby('campaign_name').agg({'ctr':'mean'}).reset_index() if 'campaign_name' in df.columns else pd.DataFrame()
                low_campaigns = low[low['ctr'] < threshold]['campaign_name'].tolist() if len(low) > 0 else []
                notes.append(f'Portfolio mean CTR: {mean:.4f}, threshold: {threshold:.4f}')
                if low_campaigns:
                    score = 0.75
                    logger.info(f"Low CTR campaigns found: {len(low_campaigns)}")
                else:
                    score = 0.25
                h['evidence_campaigns'] = low_campaigns
            
            results.append({'hypothesis':h['hypothesis'],'score':round(score,2),'notes':notes,'details':h})
        
        logger.info(f"Evaluated {len(results)} hypotheses")
        return results
    
    except Exception as e:
        logger.error(f"Error in evaluate_hypotheses: {str(e)}", exc_info=True)
        raise
