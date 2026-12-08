import pytest

from todo.cli import main
from todo.store import Store


def _spy_save(monkeypatch):
    save_calls = []
    orig_save = Store.save

    def _wrapped(self, tasks):
        save_calls.append(tasks)
        return orig_save(self, tasks)

    monkeypatch.setattr(Store, "save", _wrapped)
    return save_calls


def test_done_unknown_on_existing_list_is_silent(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    before = todo_file.read_text()
    before_mtime = todo_file.stat().st_mtime_ns
    save_calls = _spy_save(monkeypatch)

    assert main(["done", "99"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert save_calls == []
    assert todo_file.stat().st_mtime_ns == before_mtime
    assert todo_file.read_text() == before

    assert main(["list"]) == 0
    assert capsys.readouterr().out == "1 [ ] acheter du pain\n2 [x] appeler le médecin\n"


def test_done_unknown_missing_file_is_silent_and_does_not_create_file(
    tmp_path, monkeypatch, capsys
):
    todo_file = tmp_path / "missing.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    save_calls = _spy_save(monkeypatch)

    assert main(["done", "3"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert save_calls == []
    assert not todo_file.exists()


def test_done_unknown_empty_list_is_silent(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "empty.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    assert main(["add", "temporaire"]) == 0
    assert main(["remove", "1"]) == 0
    capsys.readouterr()

    before = todo_file.read_text()
    before_mtime = todo_file.stat().st_mtime_ns
    save_calls = _spy_save(monkeypatch)

    assert main(["done", "3"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""
    assert save_calls == []
    assert todo_file.stat().st_mtime_ns == before_mtime
    assert todo_file.read_text() == before


def test_done_non_positive_integer_ids_are_silent(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    before = todo_file.read_text()
    before_mtime = todo_file.stat().st_mtime_ns
    save_calls = _spy_save(monkeypatch)

    for raw_id in ("0", "-1"):
        assert main(["done", raw_id]) == 0
        captured = capsys.readouterr()
        assert captured.out == ""
        assert captured.err == ""
        assert save_calls == []
        assert todo_file.stat().st_mtime_ns == before_mtime
        assert todo_file.read_text() == before


def test_done_existing_task_unchanged(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "lire un livre"]) == 0
    capsys.readouterr()

    assert main(["done", "1"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "1 terminée\n"
    assert captured.err == ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out == "1 [x] acheter du pain\n2 [ ] lire un livre\n"

    assert main(["done", "1"]) == 0
    captured_second = capsys.readouterr()
    assert captured_second.out == "1 terminée\n"
    assert captured_second.err == ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out == "1 [x] acheter du pain\n2 [ ] lire un livre\n"


def test_done_invalid_or_missing_id(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()
    before = todo_file.read_text()
    before_mtime = todo_file.stat().st_mtime_ns
    save_calls = _spy_save(monkeypatch)

    for bad_args in (
        ["done", "abc"],
        ["done", "1.5"],
        ["done", ""],
        ["done"],
        ["done", "1", "2"],
    ):
        with pytest.raises(SystemExit) as exc_info:
            main(bad_args)
        assert isinstance(exc_info.value.code, int) and exc_info.value.code == 2
        captured = capsys.readouterr()
        assert captured.out == ""
        err_lower = captured.err.lower()
        assert "usage:" in err_lower and "error:" in err_lower
        assert save_calls == []
        assert todo_file.stat().st_mtime_ns == before_mtime
        assert todo_file.read_text() == before

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"
