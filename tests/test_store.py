import pytest

from todo.store import Store


def test_add_numbers_tasks(tmp_path):
    store = Store(tmp_path / "t.json")
    assert store.add("a").id == 1
    assert store.add("b").id == 2


def test_add_rejects_empty_title(tmp_path):
    with pytest.raises(ValueError):
        Store(tmp_path / "t.json").add("  ")


def test_complete_marks_done(tmp_path):
    store = Store(tmp_path / "t.json")
    store.add("a")
    store.complete(1)
    assert store.load()[0].done


def test_complete_unknown_raises(tmp_path):
    with pytest.raises(KeyError):
        Store(tmp_path / "t.json").complete(9)
