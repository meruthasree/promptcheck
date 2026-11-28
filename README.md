![CI](https://github.com/meruthasree/promptcheck/actions/workflows/ci.yml/badge.svg)
# PromptCheck

A command-line tool that regression-tests LLM prompts.
Write test cases in YAML, run them against a model, and get PASS/FAIL results.

## Usage

    promptcheck run examples/summarizer.yaml

 ## Example

A prompt that passes only 2 out of 5 runs. A single run would have hidden this.

![PromptCheck catching a flaky prompt](docs/flaky-demo.png)

## Supported checks

- contains / not_contains
- max_words
- regex
- is_json

## Status

Work in progress. Next: real model providers, repeat runs, caching.

## Performance

Benchmark: 20 model calls (10 repeats x 2 models), llama3.2 via Ollama on a 16 GB laptop.

| Concurrency | Total time |
|---|---|
| 1 | 39.8s |
| 4 | 19.8s |

About 2x faster with `--concurrency 4`.

### Caching

| Run | Total time | Cache hits |
|---|---|---|
| Fresh (`--no-cache`) | 15.8s | 0/10 |
| Rerun, unchanged tests | 0.1s | 10/10 |

Use `--no-cache` to re-sample the model.

## Blocks bad prompt changes in CI

A pull request that makes a prompt fail its rules is rejected automatically.

![Pull request blocked by PromptCheck](docs/pr-blocked.png)