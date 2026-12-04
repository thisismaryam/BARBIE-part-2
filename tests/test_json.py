"""FRIDAY's task tests: the model's JSON is checked in code before FRIDAY trusts it (Week 4 deck 5).

    python -m pytest

The Week 4 add-on: put this file in your tests folder, next to test_chat.py. It fails until TODOs 6, 7 and 8
are done. Pretend models give good, bad and missing JSON, so these need no key and no internet.
"""
import urllib.error
from datetime import date

from friday import chat
from friday.chat import ask_task_with, parse_task


def reply_with(text):
    return {"choices": [{"message": {"role": "assistant", "content": text}}]}


def test_good_json_is_accepted():
    got = parse_task('{"title": "Dentist", "due": "2026-11-17"}')
    assert got == {"title": "Dentist", "due": "2026-11-17"}, f"TODO 6 in friday/chat.py: good JSON should come back as a dictionary, but parse_task returned {got!r}."
    got = parse_task('{"title": "Buy milk", "due": null}')
    assert got == {"title": "Buy milk", "due": None}, f"TODO 6: JSON's null becomes None, and a task with no day is fine, but parse_task returned {got!r}."


def test_bad_json_is_refused():
    for text in ["Sure! Your task is: Dentist", '{"title": "Dentist",}', '["Dentist", "2026-11-17"]', ""]:
        got = parse_task(text)
        assert got is None, f"TODO 6 in friday/chat.py: {text!r} isn't a JSON object, so parse_task should return None, but it returned {got!r}."


def test_missing_or_wrong_fields_are_refused():
    for text in ['{"due": null}', '{"title": "", "due": null}', '{"title": 7, "due": null}']:
        got = parse_task(text)
        assert got is None, f"TODO 6 in friday/chat.py: {text!r} has no usable title, so parse_task should return None, but it returned {got!r}."


def test_a_due_date_must_be_yyyy_mm_dd():
    for due in ['"Tuesday"', '"17/11/2026"', '"2026-13-01"', '"20261117"', '20261117']:
        text = '{"title": "Dentist", "due": ' + due + '}'
        got = parse_task(text)
        assert got is None, f"TODO 6 in friday/chat.py: due {due} isn't a real date written YYYY-MM-DD, so parse_task should return None, but it returned {got!r}."


def test_asks_again_once_then_takes_the_good_answer():
    answers = ["Sure thing!", '{"title": "Dentist", "due": null}']
    asked = []

    def send(request):
        asked.append(request)
        return reply_with(answers[len(asked) - 1])

    got = ask_task_with(send, "Dentist")
    assert got == {"title": "Dentist", "due": None}, f"TODO 7 in friday/chat.py: the first answer was bad and the second good, so the second should come back, but got {got!r}."
    assert len(asked) == 2, f"TODO 7: the model should be asked twice here, but it was asked {len(asked)} times."


def test_gives_up_after_two_bad_answers():
    asked = []

    def send(request):
        asked.append(request)
        return reply_with("I'd love to help!")

    got = ask_task_with(send, "Dentist")
    assert got is None, f"TODO 7 in friday/chat.py: after two bad answers ask_task_with should return None, but got {got!r}."
    assert len(asked) == 2, f"TODO 7: ask again once, so two tries in all, but the model was asked {len(asked)} times."


def test_a_failed_request_is_not_a_crash():
    def send(request):
        raise urllib.error.URLError("no network")

    try:
        got = ask_task_with(send, "Dentist")
    except urllib.error.URLError:
        raise AssertionError("TODO 7 in friday/chat.py: a failed request crashed FRIDAY. Send it inside try and catch urllib.error.URLError.") from None
    assert got is None, f"TODO 7: a failed request should give None, but got {got!r}."


def test_the_request_has_todays_date():
    seen = []
    ask_task_with(lambda request: seen.append(request) or reply_with('{"title": "x", "due": null}'), "Dentist on Tuesday")
    assert seen, "TODO 7 in friday/chat.py: ask_task_with should send task_request(message) to the model, but it sent nothing."
    text = " ".join(m["content"] for m in seen[0]["messages"])
    assert date.today().isoformat() in text and "Dentist on Tuesday" in text, "TODO 7: send task_request(message), which holds today's date and your message."


def test_the_task_command_adds_a_checked_task(monkeypatch):
    from friday.main import respond
    monkeypatch.setattr(chat, "send_to_model", lambda request: reply_with('{"title": "Dentist", "due": "2026-11-17"}'))
    tasks = []
    reply = respond(tasks, "task Dentist on Tuesday")
    assert tasks == ["Dentist"], f"TODO 8 in friday/main.py: a good answer should put its title on the list, but the list is {tasks}."
    assert "Dentist" in reply, f"TODO 8: the reply should name the task, but it was {reply!r}."


def test_the_task_command_fails_politely(monkeypatch):
    from friday.main import respond
    monkeypatch.setattr(chat, "send_to_model", lambda request: reply_with("No JSON today."))
    tasks = []
    reply = respond(tasks, "task Dentist on Tuesday")
    assert tasks == [], f"TODO 8 in friday/main.py: with no good answer the list should stay empty, but it is {tasks}."
    assert isinstance(reply, str) and reply and not reply.startswith("TODO"), f"TODO 8: say politely that FRIDAY couldn't make a task, but the reply was {reply!r}."
