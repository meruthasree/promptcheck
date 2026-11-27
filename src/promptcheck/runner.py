import asyncio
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

async def run_suite_async(suite, concurrency=1):
    repeat = suite.get("repeat", 1)
    semaphore = asyncio.Semaphore(concurrency)

    async def limited(case, model):
        async with semaphore:
            return await asyncio.to_thread(run_case, suite["prompt"], case, model)

    jobs = []
    for model in suite["models"]:
        for case in suite["cases"]:
            for _ in range(repeat):
                jobs.append((model, case))

    outputs = await asyncio.gather(*(limited(case, model) for model, case in jobs))

    results = []
    position = 0
    for model in suite["models"]:
        for case in suite["cases"]:
            runs = outputs[position:position + repeat]
            position += repeat
            passes = sum(1 for r in runs if r["passed"])
            results.append({
                "case": case["name"],
                "model": model,
                "runs": runs,
                "passes": passes,
                "total": repeat,
                "pass_rate": passes / repeat,
                "avg_latency": sum(r["latency"] for r in runs) / repeat,
            })
    return results


def run_suite(suite, concurrency=1):
    return asyncio.run(run_suite_async(suite, concurrency))