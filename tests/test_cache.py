from promptcheck import cache


def test_save_and_load(tmp_path, monkeypatch):
    monkeypatch.setattr(cache, "CACHE_DIR", tmp_path / "c")
    key = cache.make_key("fake", "hello", 0)
    assert cache.load_cached(key) is None
    cache.save_cached(key, "answer")
    assert cache.load_cached(key) == "answer"


def test_key_changes_with_run_number():
    assert cache.make_key("m", "p", 0) != cache.make_key("m", "p", 1)