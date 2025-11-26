
import argparse, yaml, json, sys, os, traceback
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ensure repo root on path
repo_root = Path(__file__).resolve().parents[1]  # src -> repo root
sys.path.insert(0, str(repo_root))
from src.orchestrator.orchestrator import run_pipeline

def main():
    try:
        p = argparse.ArgumentParser()
        p.add_argument('query', nargs='?', default='Analyze ROAS drop in last 14 days')
        args = p.parse_args()
        
        # Load configuration
        config_path = repo_root / 'config' / 'config.yaml'
        if not config_path.exists():
            logger.error(f"Config file not found: {config_path}")
            sys.exit(1)
        
        with open(config_path) as f:
            cfg = yaml.safe_load(f)
        
        csv = cfg.get('data_csv', str(repo_root / 'data' / 'sample_fb_ads.csv'))
        
        # Verify CSV exists
        csv_path = Path(csv)
        if not csv_path.exists():
            logger.error(f"Data file not found: {csv_path}")
            sys.exit(1)
        
        logger.info(f"Starting pipeline with data: {csv}")
        out = run_pipeline(csv, str(repo_root / 'reports'), days_window=14)
        logger.info(f"Pipeline completed successfully!")
        print('Outputs written:', out)
        
    except Exception as e:
        logger.error(f"Pipeline failed with error: {str(e)}")
        logger.error(traceback.format_exc())
        sys.exit(1)

if __name__ == '__main__':
    main()
