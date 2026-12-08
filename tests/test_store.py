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


def test_remove_deletes_existing_task(tmp_path):
    store = Store(tmp_path / "t.json")
    store.add("acheter du pain")
    store.add("appeler le médecin")
    store.complete(2)

    removed = store.remove(1)
    assert removed.id == 1
    assert removed.title == "acheter du pain"

    remaining = store.load()
    assert len(remaining) == 1
    assert remaining[0].id == 2
    assert remaining[0].title == "appeler le médecin"
    assert remaining[0].done is True


def test_remove_done_task(tmp_path):
    store = Store(tmp_path / "t.json")
    store.add("acheter du pain")
    store.add("appeler le médecin")
    store.complete(2)

    removed = store.remove(2)
    assert removed.id == 2
    assert removed.done is True
    assert [t.id for t in store.load()] == [1]


def test_remove_last_task_leaves_empty_list(tmp_path):
    store = Store(tmp_path / "t.json")
    store.add("acheter du pain")

    removed = store.remove(1)
    assert removed.id == 1
    assert store.load() == []


def test_remove_unknown_raises(tmp_path):
    path = tmp_path / "t.json"
    store = Store(path)

    with pytest.raises(KeyError):
        store.remove(1)
    assert not path.exists()

    store.add("acheter du pain")
    with pytest.raises(KeyError):
        store.remove(99)
    remaining = store.load()
    assert len(remaining) == 1
    assert remaining[0].id == 1
    assert remaining[0].title == "acheter du pain"
