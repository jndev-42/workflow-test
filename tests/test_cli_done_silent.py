import pytest

from todo.cli import main


def test_done_unknown_on_existing_list_is_silent(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    before = todo_file.read_text()
    assert main(["done", "99"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert todo_file.read_text() == before

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_done_unknown_missing_file_is_silent_and_does_not_create_file(
    tmp_path, monkeypatch, capsys
):
    todo_file = tmp_path / "missing.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))

    assert main(["done", "3"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert not todo_file.exists()


def test_done_unknown_empty_list_is_silent(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "empty.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    assert main(["add", "temporaire"]) == 0
    assert main(["remove", "1"]) == 0
    capsys.readouterr()
    before = todo_file.read_text()

    assert main(["done", "3"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert todo_file.read_text() == before


def test_done_existing_task_unchanged(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["done", "1"]) == 0
    captured = capsys.readouterr()
    assert captured.out.strip() == "1 terminée"
    assert captured.err == ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [x] acheter du pain"

    assert main(["done", "1"]) == 0
    assert capsys.readouterr().out.strip() == "1 terminée"


def test_done_invalid_or_missing_id(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    for bad_args in (["done", "abc"], ["done"]):
        with pytest.raises(SystemExit) as exc_info:
            main(bad_args)
        assert exc_info.value.code != 0
        captured = capsys.readouterr()
        assert captured.out == ""
        assert captured.err != ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"
