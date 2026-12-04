"""FRIDAY's chat tests. Pretend models only: no key and no internet, as in part 1.

    python -m pytest

The persona and JSON tests are Week 4's: they come in the Week 4 add-on (/tools/friday-week4.zip),
so every test in this folder can pass at the end of Week 3.
"""
import urllib.error

from friday import chat
from friday.chat import chat_turn

ANSWER = "Hello from the pretend model."


def fake_send(request):
    """A pretend model: it always gives the same answer, and never touches the network."""
    return {"choices": [{"message": {"role": "assistant", "content": ANSWER}}]}


def test_one_turn_returns_the_answer_and_keeps_both_messages():
    history = []
    reply = chat_turn(history, "Hi, I'm Sam.", fake_send)
    assert reply == ANSWER, f"TODO 4 in friday/chat.py: copy your part 1 chat_turn(). It should return the model's answer, but it returned {reply!r}."
    want = [{"role": "user", "content": "Hi, I'm Sam."}, {"role": "assistant", "content": ANSWER}]
    assert history == want, f"TODO 4: after one turn the history should be {want}, but it is {history}."


def test_the_whole_history_is_sent_every_turn():
    sent = []

    def counting_send(request):
        sent.append(len([m for m in request["messages"] if m["role"] != "system"]))
        return fake_send(request)

    history = []
    chat_turn(history, "My name is Sam.", counting_send)
    chat_turn(history, "What is my name?", counting_send)
    assert sent == [1, 3], f"TODO 4 in friday/chat.py: turn 2 must send all 3 messages so far, but the pretend model was sent {sent}."


def test_a_failed_request_gives_a_clear_message_not_a_crash():
    def broken_send(request):
        raise urllib.error.URLError("no network")

    try:
        reply = chat_turn([], "Hello?", broken_send)
    except urllib.error.URLError:
        raise AssertionError("TODO 4 in friday/chat.py: a failed request crashed FRIDAY. Copy chat_turn() with its try and except.") from None
    assert "no network" in reply, f"TODO 4: the reply should say what went wrong, but it was {reply!r}."


def test_the_chat_command_reaches_chat_py(monkeypatch):
    from friday.main import respond
    monkeypatch.setattr(chat, "send_to_model", fake_send)  # no real call: ask() uses the pretend model
    monkeypatch.setattr(chat, "HISTORY", [])
    reply = respond(["buy milk"], "chat hello")
    assert reply == ANSWER, f"friday/main.py: respond() should answer 'chat hello' with the model's answer, but it replied {reply!r}."
