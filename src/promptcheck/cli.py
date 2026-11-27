import typer

from promptcheck.loader import load_suite
from promptcheck.runner import run_suite

app = typer.Typer(help="Regression-test your LLM prompts.")


@app.callback()
def main():
    """PromptCheck: regression-test your LLM prompts."""


@app.command()
def run(file: str):
    """Run all test cases in FILE."""
    suite = load_suite(file)
    results = run_suite(suite)

    for r in results:
        rate = f"{r['passes']}/{r['total']} ({r['pass_rate']:.0%})"
        print(f"{r['case']:<22} {r['model']:<18} {rate:<14} {r['avg_latency']:.2f}s")

        failed = {}
        for run_result in r["runs"]:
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
    print(f"\nFully passing: {perfect}/{len(results)}")

    if perfect < len(results):
        raise typer.Exit(code=1)