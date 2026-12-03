"""Starting BARBIE: read a line, answer it, repeat."""

from friday import chat, todo

_history = []

HELP = (
    "Commands: add <title> | list | done <n> | remove <n> | task <sentence> | help | quit\n"
    "Anything else is a chat with BARBIE."
)


def respond(tasks, line, history=None, send=None):
    line = (line or "").strip()
    if not line:
        return "Say something, or type help."

    if line.lower() in ("quit", "exit"):
        return "Bye!"

    command, _, rest = line.partition(" ")
    command, rest = command.lower(), rest.strip()

    try:
        if command == "help":
            return HELP
        if command == "list":
            return todo.list_tasks(tasks)
        if command == "add":
            task = todo.add_task(tasks, rest)
            return f"Added: {task['title']}"
        if command in ("done", "remove"):
            if not rest.isdigit():
                return f"Which task? Try: {command} 1"
            action = todo.complete_task if command == "done" else todo.remove_task
            task = action(tasks, int(rest))
            return f"{'Done' if command == 'done' else 'Removed'}: {task['title']}"
        if command == "task":
            if not rest:
                return "Tell me the task, e.g. task call mum on Tuesday"
            task, text = chat.task_command(rest, send)
            if task:
                todo.add_task(tasks, task["title"], task["due"])
            return text

        history = _history if history is None else history
        if send is None:
            send = chat.send_to_model
        return chat.chat_reply(history, line, send)

    except ValueError as err:
        return str(err)
    except RuntimeError as err:
        return f"Sorry, I can't reach my brain right now. ({err})"


def main():
    print("BARBIE here. Type help for commands, quit to leave.")
    tasks, history = [], []

    try:
        first_input = input("What's your name? ").strip()
        command = first_input.split(" ")[0].lower()
        if command in ("add", "list", "done", "remove", "task", "help", "quit", "exit"):
            if command in ("quit", "exit"):
                print("Bye!")
                return
            print(respond(tasks, first_input, history))
        else:
            print(f"Hello {first_input}!")
    except (EOFError, KeyboardInterrupt):
        print()

    while True:
        try:
            line = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if line.strip().lower() in ("quit", "exit"):
            break

        print(respond(tasks, line, history))

    print("Bye!")


if __name__ == "__main__":
    main()
