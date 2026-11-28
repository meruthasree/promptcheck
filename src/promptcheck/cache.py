import hashlib
import json
from pathlib import Path

CACHE_DIR = Path(".promptcheck_cache")


def make_key(model, prompt, run_number):
    text = json.dumps([model, prompt, run_number])
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_cached(key):
    path = CACHE_DIR / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))["output"]
    return None


def save_cached(key, output):
    CACHE_DIR.mkdir(exist_ok=True)
    path = CACHE_DIR / f"{key}.json"
    path.write_text(json.dumps({"output": output}), encoding="utf-8")