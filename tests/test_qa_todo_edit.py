import pytest

from todo.cli import main


def test_edit_open_task_keeps_other_tasks(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    assert main(["edit", "1", "acheter du lait"]) == 0
    assert capsys.readouterr().out.strip() == "1 acheter du lait"

    assert main(["list"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert lines == [
        "1 [ ] acheter du lait",
        "2 [x] appeler le médecin",
    ]


def test_edit_done_task_preserves_done_state(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["add", "appeler le médecin"]) == 0
    assert main(["done", "2"]) == 0
    capsys.readouterr()

    assert main(["edit", "2", "appeler le dentiste"]) == 0
    assert capsys.readouterr().out.strip() == "2 appeler le dentiste"

    assert main(["list"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert "2 [x] appeler le dentiste" in lines


def test_edit_strips_whitespace_from_title(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["edit", "1", "  acheter du beurre  "]) == 0
    assert capsys.readouterr().out.strip() == "1 acheter du beurre"

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du beurre"


def test_edit_unknown_id_on_existing_list(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["edit", "99", "nouveau titre"]) == 1
    out = capsys.readouterr()
    assert "tâche 99 introuvable" in (out.out + out.err)

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


def test_edit_unknown_id_when_missing_or_empty_file(tmp_path, monkeypatch, capsys):
    todo_file = tmp_path / "t.json"
    monkeypatch.setenv("TODO_FILE", str(todo_file))

    assert main(["edit", "1", "nouveau titre"]) == 1
    out = capsys.readouterr()
    assert "tâche 1 introuvable" in (out.out + out.err)
    assert not todo_file.exists()

    assert main(["add", "temporaire"]) == 0
    assert main(["remove", "1"]) == 0
    capsys.readouterr()

    assert main(["edit", "1", "nouveau titre"]) == 1
    out = capsys.readouterr()
    assert "tâche 1 introuvable" in (out.out + out.err)


@pytest.mark.parametrize("empty_title", ["", "   "])
def test_edit_empty_or_whitespace_title_rejected(tmp_path, monkeypatch, capsys, empty_title):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    assert main(["edit", "1", empty_title]) == 1
    out = capsys.readouterr()
    assert (out.out + out.err).strip() != ""

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"


@pytest.mark.parametrize(
    "args",
    [
        ["edit", "abc", "nouveau titre"],
        ["edit", "1"],
        ["edit"],
    ],
)
def test_edit_invalid_or_missing_arguments(tmp_path, monkeypatch, capsys, args):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    capsys.readouterr()

    with pytest.raises(SystemExit) as exc_info:
        main(args)
    assert exc_info.value.code != 0

    assert main(["list"]) == 0
    assert capsys.readouterr().out.strip() == "1 [ ] acheter du pain"
