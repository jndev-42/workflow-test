import pytest

from todo.cli import main


def test_add_then_list(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["list"]) == 0
    assert "1 [ ] acheter du pain" in capsys.readouterr().out


def test_done_unknown_returns_1(tmp_path, monkeypatch):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["done", "3"]) == 1


def test_remove_existing_task(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    assert main(["remove", "1"]) == 0
    assert capsys.readouterr().out.strip() == "1 supprimée"

    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "acheter du pain" not in out
    assert out.strip() == "2 [x] appeler le médecin"


def test_remove_done_task(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    assert main(["remove", "2"]) == 0
    assert capsys.readouterr().out.strip() == "2 supprimée"

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_remove_last_task_then_list(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["remove", "1"]) == 0
    assert capsys.readouterr().out.strip() == "1 supprimée"

    assert main(["list"]) == 0
    assert capsys.readouterr().out == ""


def test_remove_unknown_returns_1(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))

    # Fichier inexistant
    assert main(["remove", "1"]) == 1
    assert "tâche 1 introuvable" in capsys.readouterr().out
    assert not todo_file.exists()

    # Liste vide (après suppression de la dernière tâche)
    assert main(["add", "temporaire"]) == 0
    assert main(["remove", "1"]) == 0
    capsys.readouterr()
    assert main(["remove", "1"]) == 1
    assert "tâche 1 introuvable" in capsys.readouterr().out

    # Liste existante avec tâche 1
    todo_file_2 = tmp_path / "t2.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file_2))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["remove", "99"]) == 1
    assert "tâche 99 introuvable" in capsys.readouterr().out

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_remove_invalid_or_missing_id(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    for bad_args in (["remove", "abc"], ["remove"]):
        with pytest.raises(SystemExit) as exc_info:
            main(bad_args)
        assert exc_info.value.code != 0
        assert capsys.readouterr().err != ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_edit_existing_task(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    assert main(["edit", "1", "acheter du lait"]) == 0
    captured = capsys.readouterr()
    assert captured.out.strip() == "1 acheter du lait"
    assert captured.err == ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "1 [ ] acheter du lait",
        "2 [x] appeler le médecin",
    ]


def test_edit_done_task(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    assert main(["edit", "2", "appeler le dentiste"]) == 0
    assert capsys.readouterr().out.strip() == "2 appeler le dentiste"

    assert main(["list"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "1 [ ] acheter du pain",
        "2 [x] appeler le dentiste",
    ]


def test_edit_strips_whitespace(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["edit", "1", "  acheter du beurre  "]) == 0
    assert capsys.readouterr().out.strip() == "1 acheter du beurre"

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du beurre"


def test_edit_unknown_returns_1(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))

    assert main(["edit", "1", "nouveau titre"]) == 1
    assert capsys.readouterr().out.strip() == "tâche 1 introuvable"
    assert not todo_file.exists()

    assert main(["add", "temporaire"]) == 0
    assert main(["remove", "1"]) == 0
    capsys.readouterr()
    assert main(["edit", "1", "nouveau titre"]) == 1
    assert capsys.readouterr().out.strip() == "tâche 1 introuvable"

    todo_file_2 = tmp_path / "t2.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file_2))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["edit", "99", "nouveau titre"]) == 1
    assert capsys.readouterr().out.strip() == "tâche 99 introuvable"

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_edit_empty_title_returns_1(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    for empty in ("", "   "):
        assert main(["edit", "1", empty]) == 1
        assert capsys.readouterr().out.strip() == "le titre est vide"

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_edit_invalid_or_missing_args(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    for bad_args in (
        ["edit", "abc", "nouveau titre"],
        ["edit", "1"],
        ["edit"],
        ["edit", "1", "a", "b"],
    ):
        with pytest.raises(SystemExit) as exc_info:
            main(bad_args)
        assert exc_info.value.code != 0
        assert capsys.readouterr().err != ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"
