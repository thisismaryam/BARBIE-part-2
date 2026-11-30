from datetime import date

import pytest

from friday import chat, main


def sender(*answers):
    """A pretend model that gives `answers` in order and records what it was sent."""
    calls = []
    queue = list(answers)

    def send(history):
        calls.append(list(history))
        return queue.pop(0)

    send.calls = calls
    return send


def test_parse_good_json():
    assert chat.parse_task('{"title": "call mum", "due": "2026-12-02"}') == {
        "title": "call mum",
        "due": "2026-12-02",
    }


def test_parse_null_due_and_code_fence():
    assert chat.parse_task('```json\n{"title": "x", "due": null}\n```') == {"title": "x", "due": None}


@pytest.mark.parametrize(
    "bad",
    [
        None,
        "",
        "sure! here you go",
        "[1, 2]",
        '{"title": "", "due": null}',
        '{"title": 5, "due": null}',
        '{"due": null}',
        '{"title": "x", "due": "tomorrow"}',
        '{"title": "x", "due": "2026-13-40"}',
        '{"title": "x", "due": 20261202}',
    ],
)
def test_parse_rejects_bad_json(bad):
    with pytest.raises(ValueError):
        chat.parse_task(bad)


def test_good_answer_asks_once():
    send = sender('{"title": "a", "due": null}')
    assert chat.ask_task_with(send, "a") == {"title": "a", "due": None}
    assert len(send.calls) == 1


def test_bad_then_good_asks_again():
    send = sender("oops", '{"title": "a", "due": null}')
    assert chat.ask_task_with(send, "a") == {"title": "a", "due": None}
    assert len(send.calls) == 2


def test_missing_json_twice_fails_politely():
    send = sender(None, "")
    assert chat.ask_task_with(send, "a") is None
    assert len(send.calls) == 2  # asked again once, then stopped


def test_prompt_contains_todays_date():
    send = sender('{"title": "a", "due": null}')
    chat.ask_task_with(send, "a on Tuesday")
    assert date.today().isoformat() in send.calls[0][0]["content"]


def test_task_command_adds_task():
    tasks = []
    send = sender('{"title": "call mum", "due": "2026-12-02"}')
    assert main.respond(tasks, "task call mum on Tuesday", send=send) == "Added: call mum (due 2026-12-02)"
    assert tasks[0]["due"] == "2026-12-02"


def test_task_command_failure_is_polite_and_adds_nothing():
    tasks = []
    reply = main.respond(tasks, "task blah", send=sender("no", "still no"))
    assert reply == chat.POLITE_FAILURE
    assert tasks == []
