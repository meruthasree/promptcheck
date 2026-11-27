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
        status = "PASS" if r["passed"] else "FAIL"
        print(f"{r['case']:<25} {r['model']:<18} {status}  {r['latency']:.2f}s")
        if r["error"]:
            print(f"    error: {r['error']}")
        for c in r["checks"]:
            if not c["passed"]:
                print(f"    failed check: {c['type']} ({c['value']})")

    passed = sum(1 for r in results if r["passed"])
    print(f"\nPass rate: {passed}/{len(results)}")

    if passed < len(results):
        raise typer.Exit(code=1)