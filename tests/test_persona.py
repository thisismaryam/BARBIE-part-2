from friday import chat


def test_persona_loads():
    assert "BARBIE" in chat.load_persona()


def test_persona_contains_rules_from_plan():
    text = chat.load_persona().lower()
    assert text.count("rule") >= 3 or text.count("\n1.") + text.count("\n2.") + text.count("\n3.") >= 3
    assert "never" in text and "refuse" in text


def test_request_starts_with_persona_then_history():
    history = [{"role": "user", "content": "hi"}]
    request = chat.make_request(history)
    assert request["messages"][0] == {"role": "system", "content": chat.load_persona()}
    assert request["messages"][1:] == history
    assert request["model"]


def test_request_uses_model_from_environment(monkeypatch):
    monkeypatch.setenv("FRIDAY_MODEL", "my-model")
    assert chat.make_request([])["model"] == "my-model"
