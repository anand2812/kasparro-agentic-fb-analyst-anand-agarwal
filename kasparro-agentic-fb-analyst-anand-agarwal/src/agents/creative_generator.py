
import random
import logging

logger = logging.getLogger(__name__)

def generate_creatives(df, low_ctr_campaigns, max_per_campaign=3):
    """Generate creative recommendations for low-CTR campaigns."""
    out = []
    
    try:
        for campaign in low_ctr_campaigns:
            cand = df[df['campaign_name']==campaign]['creative_message'].dropna().unique().tolist() if 'campaign_name' in df.columns else []
            samples = cand[:3] if cand else []
            variants = []
            for s in samples:
                variants.extend(make_variants(s))
            out.append({
                'campaign': campaign,
                'existing_samples': samples,
                'recommendations': variants[:max_per_campaign]
            })
        
        logger.info(f"Generated creatives for {len(out)} campaigns")
        return out
    
    except Exception as e:
        logger.error(f"Error in generate_creatives: {str(e)}", exc_info=True)
        return []

def make_variants(text):
    """Generate creative variants from a base message."""
    # simple templated variants: headline, hook, cta
    ctas = ['Shop now', 'Buy today', 'Limited stock — grab now', 'Tap to shop', 'See more']
    hooks = ['New arrival:', 'Trending now —', 'Customer favorite:', 'Back in stock:']
    variants = []
    for h in hooks:
        for c in ctas:
            variants.append({'headline': f"{h} {text}", 'cta': c})
    random.shuffle(variants)
    return variants
