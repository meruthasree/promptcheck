from promptcheck.runner import run_suite


def test_repeat_runs_with_fake_model():
    suite = {
        "prompt": "Say hi to {name}",
        "repeat": 3,
        "models": ["fake"],
        "cases": [
            {
                "name": "demo",
                "vars": {"name": "Sam"},
                "checks": [{"type": "contains", "value": "Python"}],
            }
        ],
    }
    results = run_suite(suite)
    assert results[0]["total"] == 3
    assert results[0]["passes"] == 3
    assert results[0]["pass_rate"] == 1.0


def test_failing_check_is_counted():
    suite = {
        "prompt": "Say hi",
        "repeat": 2,
        "models": ["fake"],
        "cases": [
            {"name": "bad", "vars": {},
             "checks": [{"type": "contains", "value": "banana"}]}
        ],
    }
    results = run_suite(suite)
    assert results[0]["passes"] == 0
    assert results[0]["pass_rate"] == 0.0