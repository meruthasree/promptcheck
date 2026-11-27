import time

from promptcheck.checks import run_check
from promptcheck.providers import call_model


def run_case(template, case, model):
    prompt = template.format(**case.get("vars", {}))

    start = time.perf_counter()
    try:
        output = call_model(model, prompt)
        error = None
    except Exception as e:
        output = ""
        error = str(e)
    latency = time.perf_counter() - start

    checks = []
    if error is None:
        for check in case["checks"]:
            checks.append(run_check(output, check))

    passed = error is None and all(c["passed"] for c in checks)

    return {
        "case": case["name"],
        "model": model,
        "output": output,
        "latency": latency,
        "checks": checks,
        "error": error,
        "passed": passed,
    }


def run_suite(suite):
    results = []
    for model in suite["models"]:
        for case in suite["cases"]:
            results.append(run_case(suite["prompt"], case, model))
    return results