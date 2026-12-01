from friday import main


def run_loop(monkeypatch, capsys, lines):
    answers = iter(lines)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    main.main()
    return capsys.readouterr().out


def test_loop_runs_commands_until_quit(monkeypatch, capsys):
    out = run_loop(monkeypatch, capsys, ["add milk", "list", "quit"])
    assert "Added: milk" in out
    assert "1. [ ] milk" in out
    assert out.strip().endswith("Bye!")


def test_loop_ends_cleanly_at_end_of_input(monkeypatch, capsys):
    def eof(prompt=""):
        raise EOFError

    monkeypatch.setattr("builtins.input", eof)
    main.main()
    assert "Bye!" in capsys.readouterr().out
