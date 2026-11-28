import time
import webbrowser

from typing import Optional

import typer

from promptcheck.baseline import find_regressions, load_baseline, save_baseline
from promptcheck.loader import load_suite
from promptcheck.runner import run_suite

app = typer.Typer(help="Regression-test your LLM prompts.")


@app.callback()
def main():
    """PromptCheck: regression-test your LLM prompts."""


@app.command()
def run(
    file: str,
    show: bool = False,
    concurrency: int = 1,
    no_cache: bool = False,
    save_baseline_to: Optional[str] = typer.Option(None, "--save-baseline"),
    baseline: Optional[str] = typer.Option(None, "--baseline"),
    tolerance: float = 0.0,
):
    """Run all test cases in FILE. Use --show to print model outputs."""
    suite = load_suite(file)

    start = time.perf_counter()
    results = run_suite(suite, concurrency, use_cache=not no_cache)
    total = time.perf_counter() - start

    for r in results:
        rate = f"{r['passes']}/{r['total']} ({r['pass_rate']:.0%})"
        print(f"{r['case']:<22} {r['model']:<18} {rate:<14} {r['avg_latency']:.2f}s")

        failed = {}
        for run_result in r["runs"]:
            if show:
                words = len(run_result["output"].split())
                print(f"    output ({words} words): {run_result['output'].strip()}")
            if run_result["error"]:
                key = f"error: {run_result['error']}"
                failed[key] = failed.get(key, 0) + 1
            for c in run_result["checks"]:
                if not c["passed"]:
                    key = f"{c['type']} ({c['value']})"
                    failed[key] = failed.get(key, 0) + 1
        for key, count in failed.items():
            print(f"    failed {count}x: {key}")

    perfect = sum(1 for r in results if r["passes"] == r["total"])
    all_runs = [x for r in results for x in r["runs"]]
    hits = sum(1 for x in all_runs if x["cached"])

    print(f"\nFully passing: {perfect}/{len(results)}")
    print(f"Cache hits: {hits}/{len(all_runs)}")
    print(f"Total time: {total:.1f}s (concurrency {concurrency})")

    if save_baseline_to:
        save_baseline(results, save_baseline_to)
        print(f"Baseline saved to {save_baseline_to}")

    if baseline:
        regressions = find_regressions(results, load_baseline(baseline), tolerance)
        if regressions:
            print("\nREGRESSIONS vs baseline:")
            for key, old, new in regressions:
                print(f"  {key}: {old:.0%} -> {new:.0%}")
            raise typer.Exit(code=1)
        print("\nNo regressions vs baseline.")
        return

    if perfect < len(results):
        raise typer.Exit(code=1)

@app.command()
def serve(port: int = 8000, no_browser: bool = False):
    """Start the web interface."""
    import uvicorn

    if not no_browser:
        webbrowser.open(f"http://localhost:{port}")
    uvicorn.run("promptcheck.server:app", port=port)