# BARBIE: a to-do assistant with a personality

BARBIE keeps a to-do list from the command line and chats with you through a free AI model.

## Run it
You need Python 3.12 or newer. Create a free key at https://console.groq.com/keys, then in PowerShell:
```powershell
$env:FRIDAY_URL = "https://api.groq.com/openai/v1/chat/completions"
$env:FRIDAY_MODEL = "openai/gpt-oss-120b"
$env:FRIDAY_API_KEY = "paste-your-key-here"
python -m friday
```
On Mac or Linux use `export NAME="value"` instead. Never put your key in a file in this repo.

Commands: `add <task>`, `list`, `done <number>`, `chat <message>`,
`task <sentence>` (the model turns it into checked JSON), `quit`.
The to-do commands work without a key.

## Layout
| File | Job |
|---|---|
| `friday/todo.py` | to-do list functions |
| `friday/chat.py` | persona, requests, `send_to_model`, JSON checking, ask-once-more |
| `friday/main.py` | `respond(tasks, line)` and the input loop |
| `friday/persona.md` | BARBIE's system prompt (personality and rules) |
| `tests/` | pytest, with pretend models only: no network needed |
| `PLAN.md`, `MODELS.md` | the plan and drawing, and the model comparison |

## Tests
```bash
python -m pip install -r requirements.txt
python -m pytest
```
The workflow in `.github/workflows/tests.yml` runs them on every push and once a day.

## Season 2 ideas
Save the list between runs, reminders, and streaming replies.
