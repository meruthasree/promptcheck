import json
from pathlib import Path


def result_key(result):
    return f"{result['case']} | {result['model']}"


def save_baseline(results, path):
    data = {result_key(r): r["pass_rate"] for r in results}
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")


def load_baseline(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def find_regressions(results, baseline, tolerance=0.0):
    regressions = []
    for r in results:
        key = result_key(r)
        if key not in baseline:
            continue
        old = baseline[key]
        new = r["pass_rate"]
        if new < old - tolerance - 1e-9:
            regressions.append((key, old, new))
    return regressions