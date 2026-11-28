import asyncio
import time

from promptcheck.cache import load_cached, make_key, save_cached
from promptcheck.checks import run_check
from promptcheck.providers import call_model


def run_case(template, case, model, run_number=0, use_cache=True):
    prompt = template.format(**case.get("vars", {}))

    key = make_key(model, prompt, run_number)
    cached = load_cached(key) if use_cache else None

    start = time.perf_counter()
    if cached is not None:
        output, error, was_cached = cached, None, True
    else:
        was_cached = False
        try:
            output = call_model(model, prompt)
            error = None
            if use_cache:
                save_cached(key, output)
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
        "cached": was_cached,
    }


async def run_suite_async(suite, concurrency=1, use_cache=True):
    repeat = suite.get("repeat", 1)
    semaphore = asyncio.Semaphore(concurrency)

    async def limited(case, model, run_number):
        async with semaphore:
            return await asyncio.to_thread(
                run_case, suite["prompt"], case, model, run_number, use_cache
            )

    jobs = []
    for model in suite["models"]:
        for case in suite["cases"]:
            for run_number in range(repeat):
                jobs.append((model, case, run_number))

    outputs = await asyncio.gather(
        *(limited(case, model, n) for model, case, n in jobs)
    )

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


def run_suite(suite, concurrency=1, use_cache=True):
    return asyncio.run(run_suite_async(suite, concurrency, use_cache))