import json
import re
def contains(output, value):
    return value.lower() in output.lower()


def not_contains(output, value):
    return value.lower() not in output.lower()


def max_words(output, value):
    return len(output.split()) <= int(value)
def regex(output, value):
    return re.search(value, output) is not None


def is_json(output, value=None):
    try:
        json.loads(output)
        return True
    except json.JSONDecodeError:
        return False

CHECKS = {
    "contains": contains,
    "not_contains": not_contains,
    "max_words": max_words,
    "regex": regex,
    "is_json": is_json,
}


def run_check(output, check):
    kind = check["type"]
    if kind not in CHECKS:
        raise ValueError(f"Unknown check type: {kind}")
    passed = CHECKS[kind](output, check.get("value"))
    return {"type": kind, "value": check.get("value"), "passed": passed}