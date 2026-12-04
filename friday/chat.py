"""BARBIE's chat, personality and checked tasks."""
import json
import os
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

HISTORY = []  # every message so far, yours and the model's, while FRIDAY runs
PERSONA_FILE = Path(__file__).parent / "persona.md"  # next to this file, wherever FRIDAY is started from


def user_message(text):
    return {"role": "user", "content": text}


def assistant_message(text):
    return {"role": "assistant", "content": text}


def load_persona():
    """BARBIE's system prompt: the text of friday/persona.md."""
    return PERSONA_FILE.read_text(encoding="utf-8")


def make_request(history):
    """The request: the model's name, then the messages, with the system prompt first."""
    messages = [{"role": "system", "content": load_persona()}] + history
    return {"model": os.environ.get("FRIDAY_MODEL", "a-free-model"), "messages": messages}


def answer_text(reply):
    """The text inside a reply: choices, item 0, message, content."""
    return reply["choices"][0]["message"]["content"]


def send_to_model(request):
    """Sends one request to the real model and returns its reply as a dictionary (the same as part 1)."""
    req = urllib.request.Request(
        os.environ.get("FRIDAY_URL", "http://localhost:11434/v1/chat/completions"),
        data=json.dumps(request).encode(),
        headers={"Content-Type": "application/json",
                 "User-Agent": "BARBIE/1.0",
                 "Authorization": "Bearer " + os.environ.get("FRIDAY_API_KEY", "none")},
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read())


def chat_turn(history, text, send):
    """One turn of the chat. send is the real model, or a pretend one in the tests."""
    history.append(user_message(text))
    try:
        answer = answer_text(send(make_request(history)))
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        history.pop()
        return "BARBIE couldn't get an answer from the model: " + str(error)
    history.append(assistant_message(answer))
    return answer


def ask(text):
    """What the chat command calls: one turn with the real model, using HISTORY above."""
    return chat_turn(HISTORY, text, send_to_model)


# ---- Week 4: the task command, with answers checked in code ----

def task_request(message):
    """The request for one task: the job, rules and shape first, with today's date, then your message as data."""
    today = date.today().isoformat()  # like 2026-11-16, so the model can turn "on Tuesday" into a date
    rules = ("Job: turn the message into one to-do. Today is " + today + ". "
             "Rules: a short title. due is the day it is due, or null when the message gives no day. "
             'Shape: reply with JSON only, no other words: {"title": text, "due": "YYYY-MM-DD" or null}')
    return {"model": os.environ.get("FRIDAY_MODEL", "a-free-model"),
            "messages": [{"role": "system", "content": rules},
                         {"role": "user", "content": "<message>" + message + "</message>"}],
            "temperature": 0}  # a low temperature for JSON (Week 4 deck 5)


def parse_task(text):
    """Returns {"title": ..., "due": ...} when the answer is right, or None when it isn't."""
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return None
    due = data.get("due")
    if due is not None:
        if not isinstance(due, str) or len(due) != 10:
            return None
        try:
            date.fromisoformat(due)
        except ValueError:
            return None
    return {"title": title, "due": due}


def ask_task_with(send, message):
    """Asks for one task and checks it. One more try if it fails; None after two failures."""
    for attempt in range(2):
        try:
            task = parse_task(answer_text(send(task_request(message))))
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            return None
        if task is not None:
            return task
    return None


def ask_task(message):
    """What the task command calls: ask_task_with() and the real model."""
    return ask_task_with(send_to_model, message)
