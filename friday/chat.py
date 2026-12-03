"""Talking to the model: persona, requests, and answers your code can check."""

import json
import os
import re
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

PERSONA_PATH = Path(__file__).with_name("persona.md")
DEFAULT_BASE_URL = "http://localhost:11434/v1"
POLITE_FAILURE = "Sorry, I couldn't turn that into a task. Could you say it another way?"

TASK_PROMPT = (
    "Today's date is {today}. Turn the message below into one task. "
    'Reply with JSON only, exactly like {{"title": "<string>", "due": "YYYY-MM-DD" or null}}. '
    "Use null when no date is given. Work out dates like 'on Tuesday' from today's date.\n\n"
    "Message: {message}"
)
RETRY_PROMPT = (
    "That was not valid. Reply with JSON only, exactly like "
    '{"title": "<string>", "due": "YYYY-MM-DD" or null}, and nothing else.'
)

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_persona():
    try:
        text = PERSONA_PATH.read_text(encoding="utf-8").strip()
    except FileNotFoundError as err:
        raise RuntimeError(f"Missing persona file: {PERSONA_PATH}") from err
    if not text:
        raise RuntimeError("friday/persona.md is empty.")
    return text


def make_request(history):
    messages = [{"role": "system", "content": load_persona()}] + list(history)
    return {
        "model": os.environ.get("FRIDAY_MODEL", "llama3.2"),
        "messages": messages,
    }


def send_to_model(history):
    key = os.environ.get("FRIDAY_API_KEY")
    base = os.environ.get("FRIDAY_URL", DEFAULT_BASE_URL).rstrip("/")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps(make_request(history)).encode("utf-8"),
        headers=headers,
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.load(response)
        return body["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as err:
        raise RuntimeError(f"The model service said {err.code}.") from err
    except (urllib.error.URLError, TimeoutError) as err:
        raise RuntimeError("Couldn't reach the model service.") from err
    except (KeyError, IndexError, json.JSONDecodeError) as err:
        raise RuntimeError(
            "The model service sent an answer I couldn't read.") from err


def chat_reply(history, message, send=None):
    if send is None:
        send = send_to_model
    history.append({"role": "user", "content": message})
    try:
        reply = send(history)
    except Exception as err:
        history.pop()
        raise RuntimeError(str(err) or type(err).__name__) from err
    history.append({"role": "assistant", "content": reply})
    return reply


def parse_task(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("The model returned nothing.")
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", cleaned).strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as err:
        raise ValueError(f"Not valid JSON: {err}") from err
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValueError('"title" must be a non-empty string.')
    due = data.get("due")
    if due is not None:
        if not isinstance(due, str) or not _DATE_RE.match(due):
            raise ValueError('"due" must be YYYY-MM-DD or null.')
        try:
            date.fromisoformat(due)
        except ValueError as err:
            raise ValueError(f'"due" is not a real date: {due}') from err
    return {"title": title.strip(), "due": due}


def ask_task_with(send, message):
    prompt = TASK_PROMPT.format(
        today=date.today().isoformat(), message=message)
    history = [{"role": "user", "content": prompt}]
    for attempt in range(2):
        try:
            answer = send(history)
        except Exception:
            return None
        try:
            return parse_task(answer)
        except ValueError:
            if attempt == 1:
                return None
            history.append({"role": "assistant", "content": answer or ""})
            history.append({"role": "user", "content": RETRY_PROMPT})
    return None


def task_command(message, send=None):
    if send is None:
        send = send_to_model
    task = ask_task_with(send, message)
    if task is None:
        return None, POLITE_FAILURE
    return task, f"Added: {task['title']}" + (f" (due {task['due']})" if task["due"] else "")
