"""Starting BARBIE: read a line, answer it, repeat."""

from friday import chat, todo

_history = []  # the conversation, kept between calls so BARBIE remembers earlier turns

HELP = (
    "Commands: add <title> | list | done <n> | remove <n> | task <sentence> | help | quit\n"
    "Anything else is a chat with BARBIE."
)


def respond(tasks, line, history=None, send=None):
    """Handle one line of input and return the text to show.

    `tasks` is the to-do list (changed in place). `send` is the model call;
    tests pass a pretend one.
    """
    line = (line or "").strip()
    if not line:
        return "Say something, or type help."

    # Handle quit immediately so the sandbox stops cleanly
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
        # Ensure the sandbox's pretend model is used if no specific send is provided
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
