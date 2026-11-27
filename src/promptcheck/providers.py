def fake_model(prompt):
    return "Python is a versatile language for web, data and AI."


def call_model(model, prompt):
    if model == "fake":
        return fake_model(prompt)
    raise ValueError(f"Unknown model: {model}")