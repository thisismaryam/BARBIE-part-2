"""BARBIE's front door: the input loop, and respond(), which sends each line to the right module."""
from friday.chat import ask, ask_task
from friday.todo import handle


def respond(tasks, line):
    """BARBIE's reply to one line. Returns None for quit."""
    parts = line.strip().split(maxsplit=1)
    command = parts[0] if parts else ""
    rest = parts[1] if len(parts) > 1 else ""

    if command == "chat":
        return ask(rest)
    if command == "task":
        found = ask_task(rest)
        if found is None:
            return "Sorry, I couldn't make a task from that. You can use: add <task>"
        tasks.append(found["title"])
        due = f" (due {found['due']})" if found["due"] else ""
        return f"Added: {found['title']}{due}"
    return handle(tasks, line)


def run():
    try:
        name = input("What's your name? ").strip() or "friend"
        print(f"Hello, {name}! Commands: add, list, done, chat, task, quit.")
        tasks = []
        while True:
            reply = respond(tasks, input("> "))
            if reply is None:
                break
            if reply:
                print(reply)
    except (EOFError, KeyboardInterrupt):
        print()
    print("Goodbye.")
