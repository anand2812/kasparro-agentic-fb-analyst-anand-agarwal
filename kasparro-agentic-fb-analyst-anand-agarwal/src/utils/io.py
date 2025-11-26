
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)

def load_json(path):
    with open(path,'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path,'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, default=_serialize_helper, ensure_ascii=False)
    logger.info(f"Saved JSON to {path}")

def _serialize_helper(o):
    try:
        return o.tolist()
    except:
        return str(o)

def save_text(txt, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path,'w', encoding='utf-8') as f:
        f.write(txt)
    logger.info(f"Saved text to {path}")
