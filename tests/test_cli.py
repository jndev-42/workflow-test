from todo.cli import main


def test_add_then_list(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["add", "acheter du pain"]) == 0
    assert main(["list"]) == 0
    assert "1 [ ] acheter du pain" in capsys.readouterr().out


def test_done_unknown_returns_1(tmp_path, monkeypatch):
    monkeypatch.setenv("TODO_FILE", str(tmp_path / "t.json"))
    assert main(["done", "3"]) == 1
