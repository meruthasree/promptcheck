from promptcheck.baseline import find_regressions, load_baseline, save_baseline


def fake_result(rate):
    return {"case": "demo", "model": "fake", "pass_rate": rate}


def test_save_and_load(tmp_path):
    path = tmp_path / "b.json"
    save_baseline([fake_result(0.8)], path)
    assert load_baseline(path) == {"demo | fake": 0.8}


def test_detects_drop():
    baseline = {"demo | fake": 1.0}
    assert len(find_regressions([fake_result(0.6)], baseline)) == 1


def test_tolerance_allows_small_drop():
    baseline = {"demo | fake": 1.0}
    assert find_regressions([fake_result(0.8)], baseline, tolerance=0.2) == []