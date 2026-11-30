# BARBIE: a to-do assistant with a personality

BARBIE keeps a to-do list from the command line and chats with you through a free AI model.

## Run it
```bash
uv venv && uv pip install -r requirements.txt   # or: python -m venv .venv && pip install -r requirements.txt
export FRIDAY_API_KEY=...        # your model key
export FRIDAY_MODEL=llama3.2     # any model name your service offers
export FRIDAY_URL=http://localhost:11434/v1   # Ollama (default); or any OpenAI-compatible service
python -m friday
```

Commands: `add <title>`, `list`, `done <n>`, `remove <n>`, `task <sentence>` (the model turns it into
validated JSON, e.g. `task dentist next Tuesday`), `help`, `quit`. Anything else is chat.
Without a key, to-do commands still work; chat says it can't reach its brain.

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
python -m pytest
```
The workflow in `.github/workflows/tests.yml` runs them on every push and once a day.

## Season 2 ideas
Save the list between runs (`load_tasks`/`save_tasks` already exist), reminders, and streaming replies.
