import pytest

from friday import todo


def test_add_and_list():
    tasks = []
    todo.add_task(tasks, "  buy milk ", "2026-12-01")
    assert tasks == [{"title": "buy milk", "due": "2026-12-01", "done": False}]
    assert todo.list_tasks(tasks) == "1. [ ] buy milk (due 2026-12-01)"


def test_empty_list_message():
    assert todo.list_tasks([]) == "No tasks yet."


def test_empty_title_rejected():
    with pytest.raises(ValueError):
        todo.add_task([], "   ")


def test_complete_and_remove():
    tasks = []
    todo.add_task(tasks, "a")
    todo.add_task(tasks, "b")
    todo.complete_task(tasks, 1)
    assert "1. [x] a" in todo.list_tasks(tasks)
    assert todo.remove_task(tasks, 2)["title"] == "b"
    assert len(tasks) == 1


@pytest.mark.parametrize("number", [0, 3, -1, "1"])
def test_bad_numbers(number):
    tasks = [{"title": "a", "due": None, "done": False}]
    with pytest.raises(ValueError):
        todo.complete_task(tasks, number)


def test_save_and_load(tmp_path):
    path = tmp_path / "tasks.json"
    assert todo.load_tasks(path) == []
    tasks = [{"title": "a", "due": None, "done": False}]
    todo.save_tasks(tasks, path)
    assert todo.load_tasks(path) == tasks


def test_load_broken_file(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text("{oops")
    with pytest.raises(ValueError):
        todo.load_tasks(path)
