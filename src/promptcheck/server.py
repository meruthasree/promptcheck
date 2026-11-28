from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from promptcheck.runner import run_suite

app = FastAPI(title="PromptCheck")

PAGE = Path(__file__).parent / "index.html"


class RunRequest(BaseModel):
    yaml_text: str
    concurrency: int = 1
    no_cache: bool = False


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE.read_text(encoding="utf-8")


@app.post("/run")
def run(req: RunRequest):
    try:
        suite = yaml.safe_load(req.yaml_text)
        for key in ("prompt", "models", "cases"):
            if key not in suite:
                raise ValueError(f"Test file is missing '{key}'")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid YAML: {e}")

    results = run_suite(suite, req.concurrency, use_cache=not req.no_cache)

    rows = []
    for r in results:
        failed = {}
        for run_result in r["runs"]:
            if run_result["error"]:
                key = f"error: {run_result['error']}"
                failed[key] = failed.get(key, 0) + 1
            for c in run_result["checks"]:
                if not c["passed"]:
                    key = f"{c['type']} ({c['value']})"
                    failed[key] = failed.get(key, 0) + 1
        rows.append({
            "case": r["case"],
            "model": r["model"],
            "passes": r["passes"],
            "total": r["total"],
            "pass_rate": r["pass_rate"],
            "avg_latency": r["avg_latency"],
            "failed": failed,
            "outputs": [x["output"] for x in r["runs"]],
        })
    return {"results": rows}