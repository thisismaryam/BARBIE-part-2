from friday import chat, main


def fake_send(history):
    return "pretend reply"


def test_chat_reply_keeps_history():
    history = []
    assert chat.chat_reply(history, "hi", fake_send) == "pretend reply"
    assert [m["role"] for m in history] == ["user", "assistant"]


def test_respond_commands():
    tasks = []
    assert main.respond(tasks, "add buy milk") == "Added: buy milk"
    assert main.respond(tasks, "list") == "1. [ ] buy milk"
    assert main.respond(tasks, "done 1") == "Done: buy milk"
    assert main.respond(tasks, "remove 1") == "Removed: buy milk"
    assert tasks == []


def test_respond_bad_input_is_readable():
    tasks = []
    assert "no task number" in main.respond(tasks, "done 5")
    assert main.respond(tasks, "done") == "Which task? Try: done 1"
    assert main.respond(tasks, "") == "Say something, or type help."


def test_respond_chat_uses_model():
    assert main.respond([], "how are you?", send=fake_send) == "pretend reply"


def test_respond_survives_model_outage():
    def broken(history):
        raise RuntimeError("no network")

    assert "can't reach my brain" in main.respond([], "hello", send=broken)
