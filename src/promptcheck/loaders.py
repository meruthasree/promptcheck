import yaml


def load_suite(path):
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    for key in ("prompt", "models", "cases"):
        if key not in data:
            raise ValueError(f"Test file is missing '{key}'")
    return data