"""BARBIE's to-do list: plain functions over a list of task dicts."""

import json
from pathlib import Path


def add_task(tasks, title, due=None):
    """Add a task and return it. Raises ValueError for an empty title."""
    title = (title or "").strip()
    if not title:
        raise ValueError("A task needs a title.")
    task = {"title": title, "due": due, "done": False}
    tasks.append(task)
    return task


def complete_task(tasks, number):
    """Mark task `number` (1-based, as shown by list_tasks) as done."""
    task = _get(tasks, number)
    task["done"] = True
    return task


def remove_task(tasks, number):
    """Remove task `number` (1-based) and return it."""
    _get(tasks, number)
    return tasks.pop(number - 1)


def list_tasks(tasks):
    """Return the list as text, one numbered line per task."""
    if not tasks:
        return "No tasks yet."
    lines = []
    for i, task in enumerate(tasks, start=1):
        mark = "x" if task["done"] else " "
        due = f" (due {task['due']})" if task.get("due") else ""
        lines.append(f"{i}. [{mark}] {task['title']}{due}")
    return "\n".join(lines)


def save_tasks(tasks, path):
    Path(path).write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def load_tasks(path):
    """Load tasks from a JSON file; a missing file means an empty list."""
    path = Path(path)
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path} is not valid JSON: {err}") from err


def _get(tasks, number):
    if not isinstance(number, int) or not 1 <= number <= len(tasks):
        raise ValueError(f"There is no task number {number}.")
    return tasks[number - 1]


def handle(tasks, line):
    """A single dispatcher for todo commands (used by the sandbox)."""
    command, _, rest = line.partition(" ")
    command, rest = command.lower(), rest.strip()

    if command == "list":
        return list_tasks(tasks)
    if command == "add":
        task = add_task(tasks, rest)
        return f"Added: {task['title']}"
    if command in ("done", "remove"):
        if not rest.isdigit():
            return f"Which task? Try: {command} 1"
        action = complete_task if command == "done" else remove_task
        task = action(tasks, int(rest))
        return f"{'Done' if command == 'done' else 'Removed'}: {task['title']}"
    return "Unknown todo command."
