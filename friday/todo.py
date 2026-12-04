"""BARBIE's to-do list: the add, list and done commands from part 1."""


def handle(tasks, line):
    """Run one to-do command on the list called tasks. Returns the reply, or None for quit."""
    parts = line.strip().split(maxsplit=1)
    if not parts:
        return ""
    command = parts[0]
    rest = parts[1] if len(parts) > 1 else ""

    if command == "add":
        if not rest:
            return "Add what? Try: add buy milk"
        tasks.append(rest)
        return f"Added: {rest}"
    if command == "list":
        if not tasks:
            return "(no tasks)"
        return "\n".join(f"{i}. {task}" for i, task in enumerate(tasks, 1))
    if command == "done":
        try:
            number = int(rest)
        except ValueError:
            return f"Sorry, '{rest}' is not a number."
        if not 1 <= number <= len(tasks):
            return f"Sorry, there's no task numbered {number}."
        return f"Done: {tasks.pop(number - 1)}"
    if command == "quit":
        return None
    return f"Sorry, I don't know '{command}'. I can do: add, list, done, chat, task, quit."
