
import math
import logging

logger = logging.getLogger(__name__)

def generate_hypotheses(summary):
    """Generate analysis hypotheses from data summary."""
    hypotheses = []
    recent = summary.get('recent',{})
    prior = summary.get('prior',{})
    
    try:
        # simple ROAS change detection
        if recent and prior:
            roas_recent = recent.get('roas',0)
            roas_prior = prior.get('roas',0)
            if roas_prior > 0 and roas_recent < roas_prior * 0.9:
                hypotheses.append({
                    'hypothesis': 'ROAS has dropped in recent window compared to prior window',
                    'reasoning': f'ROAS dropped from {roas_prior:.2f} to {roas_recent:.2f}',
                    'expected_signals': ['drop in conversion rate','unchanged spend','increase in CPC']
                })
                logger.info(f"ROAS drop detected: {roas_prior:.2f} -> {roas_recent:.2f}")
        
        # audience fatigue / creative underperformance heuristics
        hypotheses.append({
            'hypothesis': 'Certain campaigns show lower CTR vs portfolio mean (possible creative underperformance)',
            'reasoning': 'If campaign CTR is significantly below portfolio average, creatives or targeting may underperform',
            'expected_signals': ['campaign ctr << portfolio ctr']
        })
        
        logger.info(f"Generated {len(hypotheses)} hypotheses")
        return hypotheses
    
    except Exception as e:
        logger.error(f"Error in generate_hypotheses: {str(e)}", exc_info=True)
        raise
