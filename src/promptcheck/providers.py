import httpx


def fake_model(prompt):
    return "Python is a versatile language for web, data and AI."


def ollama_model(model_name, prompt):
    try:
        response = httpx.post(
            "http://localhost:11434/api/generate",
            json={"model": model_name, "prompt": prompt, "stream": False},
            timeout=120,
        )
    except httpx.ConnectError:
        raise RuntimeError("Cannot reach Ollama. Is it running?")
    response.raise_for_status()
    return response.json()["response"]


def call_model(model, prompt):
    if model == "fake":
        return fake_model(prompt)
    if model.startswith("ollama:"):
        return ollama_model(model.split(":", 1)[1], prompt)
    raise ValueError(f"Unknown model: {model}")