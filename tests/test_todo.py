"""FRIDAY's to-do tests, for the package. Run them from the folder above friday/:

    python -m pytest

They are part 1's tests, now reading handle() from friday/todo.py. They fail until TODO 3 is done:
copy your part 1 handle() into friday/todo.py.
"""
from friday.todo import handle


def reply_to(tasks, line):
    reply = handle(tasks, line)
    assert isinstance(reply, str), f"handle() should return FRIDAY's reply as text, but it returned {reply!r}."
    return reply


def test_add_puts_the_task_on_the_list():
    tasks = []
    reply = reply_to(tasks, "add buy milk")
    assert tasks == ["buy milk"], f"TODO 3 in friday/todo.py: after 'add buy milk' the list should be ['buy milk'], but it is {tasks}."
    assert "buy milk" in reply, f"TODO 3: the reply to add should name the task, but it was {reply!r}."


def test_list_numbers_every_task_from_1():
    tasks = ["buy milk", "call mum"]
    reply = reply_to(tasks, "list")
    assert "1. buy milk" in reply and "2. call mum" in reply, f"TODO 3 in friday/todo.py: list should show '1. buy milk' and '2. call mum', but it showed {reply!r}."


def test_done_takes_that_task_off_the_list():
    tasks = ["buy milk", "call mum"]
    reply_to(tasks, "done 1")
    assert tasks == ["call mum"], f"TODO 3 in friday/todo.py: after 'done 1' only 'call mum' should be left, but the list is {tasks}."


def test_unknown_command_gets_a_literal_answer():
    tasks = ["buy milk"]
    reply = reply_to(tasks, "dance")
    assert "dance" in reply, f"TODO 3 in friday/todo.py: the reply to an unknown command should repeat it (dance), but it was {reply!r}."
    assert tasks == ["buy milk"], f"TODO 3: an unknown command should leave the list alone, but the list is {tasks}."
