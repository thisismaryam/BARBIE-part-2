"""The to-do list: add, complete, remove, list, save, and load."""

import json


def add_task(tasks, title, due=None):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Task title cannot be empty.")
    task = {"title": title.strip(), "due": due, "done": False}
    tasks.append(task)
    return task


def complete_task(tasks, number):
    task = _get(tasks, number)
    task["done"] = True
    return task


def remove_task(tasks, number):
    task = _get(tasks, number)
    tasks.remove(task)
    return task


def list_tasks(tasks):
    if not tasks:
        return "No tasks yet."
    lines = []
    for i, task in enumerate(tasks, 1):
        mark = "x" if task["done"] else " "
        due = f" (due {task['due']})" if task["due"] else ""
        lines.append(f"{i}. [{mark}] {task['title']}{due}")
    return "\n".join(lines)


def save_tasks(tasks, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


def load_tasks(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as err:
        raise ValueError(f"Could not read tasks: {err}") from err


def _get(tasks, number):
    if not isinstance(number, int) or isinstance(number, bool) or number < 1 or number > len(tasks):
        raise ValueError("no task number like that")
    return tasks[number - 1]


def handle(tasks, line):
    command, _, rest = line.partition(" ")
    command, rest = command.lower(), rest.strip()
    try:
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
        return "Unknown command."
    except ValueError as err:
        return str(err)
