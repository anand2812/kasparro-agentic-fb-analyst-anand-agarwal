
import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

def load_and_summarize(csv_path, days_window=14):
    """Load and summarize Facebook ads data with proper error handling."""
    try:
        df = pd.read_csv(csv_path, parse_dates=['date'])
        logger.info(f"Loaded CSV with {len(df)} rows and columns: {list(df.columns)}")
        
        # Check for required columns
        required_cols = ['date', 'spend', 'impressions', 'clicks', 'revenue', 'roas', 'ctr', 'campaign_name']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            logger.warning(f"Missing columns: {missing_cols}. Available: {list(df.columns)}")
        
        # basic cleaning - drop rows with missing date or critical metrics
        df = df.dropna(subset=['date'])
        
        # Ensure numeric columns
        numeric_cols = ['spend', 'impressions', 'clicks', 'revenue', 'roas', 'ctr']
        for c in numeric_cols:
            if c in df.columns:
                df[c] = pd.to_numeric(df[c], errors='coerce').fillna(0)
        
        # Handle purchases if it exists
        if 'purchases' in df.columns:
            df['purchases'] = pd.to_numeric(df['purchases'], errors='coerce').fillna(0)
        
        df = df.sort_values('date')
        logger.info(f"Data cleaned: {len(df)} rows remaining after cleaning")
        
        # aggregates
        total = df.agg({'spend':'sum','impressions':'sum','clicks':'sum','revenue':'sum'}).to_dict()
        
        # rolling / window comparisons
        recent = df[df['date'] >= (df['date'].max() - pd.Timedelta(days=days_window-1))]
        prior = df[df['date'] < (df['date'].max() - pd.Timedelta(days=days_window-1))]
        
        def agg(d):
            """Aggregate metrics safely."""
            if len(d) == 0:
                return {
                    'spend': 0.0,
                    'impressions': 0,
                    'clicks': 0,
                    'revenue': 0.0,
                    'roas': 0.0,
                    'ctr': 0.0
                }
            return {
                'spend': float(d['spend'].sum()),
                'impressions': int(d['impressions'].sum()),
                'clicks': int(d['clicks'].sum()),
                'revenue': float(d['revenue'].sum()),
                'roas': float(d['revenue'].sum()/d['spend'].sum()) if d['spend'].sum()>0 else 0,
                'ctr': float(d['clicks'].sum()/d['impressions'].sum()) if d['impressions'].sum()>0 else 0
            }
        
        summary = {
            'total': total,
            'recent_window_days': days_window,
            'recent': agg(recent),
            'prior': agg(prior),
            'by_campaign': df.groupby('campaign_name').agg({'spend':'sum','impressions':'sum','clicks':'sum','revenue':'sum'}).reset_index().to_dict(orient='records') if 'campaign_name' in df.columns else [],
            'raw_preview': df.head(10).to_dict(orient='records')
        }
        
        logger.info(f"Summary prepared: Recent ROAS: {summary['recent'].get('roas', 0):.2f}, Prior ROAS: {summary['prior'].get('roas', 0):.2f}")
        return summary, df
    
    except Exception as e:
        logger.error(f"Error in load_and_summarize: {str(e)}", exc_info=True)
        raise
