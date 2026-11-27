# PromptCheck

A command-line tool that regression-tests LLM prompts.
Write test cases in YAML, run them against a model, and get PASS/FAIL results.

## Usage

    promptcheck run examples/summarizer.yaml

## Supported checks

- contains / not_contains
- max_words
- regex
- is_json

## Status

Work in progress. Next: real model providers, repeat runs, caching.