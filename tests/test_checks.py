import pytest

from promptcheck.checks import contains, max_words, regex, is_json, run_check


def test_contains_is_case_insensitive():
    assert contains("Hello World", "hello")


def test_max_words():
    assert max_words("one two three", 3)
    assert not max_words("one two three four", 3)


def test_regex():
    assert regex("Order 1234 shipped", r"\d{4}")


def test_is_json():
    assert is_json('{"a": 1}')
    assert not is_json("not json")


def test_run_check_unknown_type():
    with pytest.raises(ValueError):
        run_check("text", {"type": "nope"})