![CI](https://github.com/meruthasree/promptcheck/actions/workflows/ci.yml/badge.svg)
![Prompt check](https://github.com/meruthasree/promptcheck/actions/workflows/prompt-check.yml/badge.svg)

# PromptCheck

**Regression-test your LLM prompts from the command line.**

LLM outputs change from run to run, so one passing test proves little. PromptCheck runs every test case several times, reports a pass rate, and fails your CI pipeline when a prompt change makes results worse.

![PromptCheck catching a flaky prompt](docs/flaky-demo.png)

*The same prompt passed only 2 of 5 runs. A single run could have shown PASS or FAIL by luck.*

## Features

- **YAML test files:** describe prompts, models and checks in plain text
- **Repeat runs:** pass rate per case, plus a count of which checks failed
- **Checks:** `contains`, `not_contains`, `max_words`, `regex`, `is_json`
- **Models:** local models through Ollama, plus a built-in fake model for offline tests
- **Async runner:** run calls in parallel with `--concurrency`
- **Response cache:** unchanged reruns finish almost instantly
- **Baseline comparison:** fail only when a pass rate drops below a saved baseline
- **CI ready:** exits with code 1 on failure, so GitHub Actions can block a bad change

## Quickstart

```
git clone https://github.com/meruthasree/promptcheck.git
cd promptcheck
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
promptcheck run examples/ci.yaml
```

On Mac or Linux, activate with `source .venv/bin/activate`.

To use a real local model, install [Ollama](https://ollama.com), run `ollama pull llama3.2`, then:

```
promptcheck run examples/summarizer.yaml --concurrency 4 --show
```

## Writing a test file

```yaml
prompt: "Summarize this in one sentence: {text}"
repeat: 5
models:
  - fake
  - ollama:llama3.2
cases:
  - name: short summary
    vars:
      text: "Python is a popular language used for web, data, and AI."
    checks:
      - type: contains
        value: "Python"
      - type: max_words
        value: 25
```

## Command options

| Option | What it does |
|---|---|
| `--show` | Print every model answer with its word count |
| `--concurrency N` | Run up to N calls at once |
| `--no-cache` | Ignore saved answers and call the model again |
| `--save-baseline FILE` | Save current pass rates as a baseline |
| `--baseline FILE` | Fail if any pass rate drops below the baseline |
| `--tolerance X` | Allow a drop of up to X (for example 0.2) |

## Blocks bad prompt changes in CI

A pull request that makes a prompt fail its rules is rejected automatically.

![Pull request blocked by PromptCheck](docs/pr-blocked.png)

## Performance

Measured with llama3.2 through Ollama on a 16 GB laptop.

| Concurrency | Total time (20 calls) |
|---|---|
| 1 | 39.8s |
| 4 | 19.8s |

| Run (10 calls) | Total time | Cache hits |
|---|---|---|
| Fresh (`--no-cache`) | 15.8s | 0/10 |
| Rerun, unchanged tests | 0.1s | 10/10 |

## Design decisions

- **Repeat runs instead of single runs:** model output varies, so a pass rate describes reliability better than one PASS or FAIL.
- **Cache key includes the repeat number:** if the key were only model and prompt, all repeats would replay one saved answer and hide flakiness.
- **Semaphore for concurrency:** it caps simultaneous calls so a local model or an API rate limit is not overloaded.
- **Checks in a dictionary:** a new check is one function plus one line, with no other code changed.
- **Baseline-only exit code:** with `--baseline`, only a drop fails the build, so a case that was already weak does not block every pull request.
- **Fake model in CI:** GitHub's servers have no local model, so CI tests the pipeline logic with a deterministic model.

## Limitations and roadmap

- CI currently tests only the fake model. A cloud provider is planned.
- `--tolerance` is a manual number. A statistical significance test is planned.
- Planned: JSON-schema check, LLM-as-judge check, PyPI release.

## Development

```
pytest
```
## Web interface

Run `uvicorn promptcheck.server:app` and open http://localhost:8000

![PromptCheck web interface](docs/web-demo.png)

Run `promptcheck serve` and the app opens at http://localhost:8000