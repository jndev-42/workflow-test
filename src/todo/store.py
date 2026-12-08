"""Lecture et écriture des tâches dans un fichier JSON."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Task:
    id: int
    title: str
    done: bool = False


class Store:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> list[Task]:
        if not self.path.exists():
            return []
        return [Task(**t) for t in json.loads(self.path.read_text())]

    def save(self, tasks: list[Task]) -> None:
        self.path.write_text(json.dumps([asdict(t) for t in tasks], indent=2))

    def add(self, title: str) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("le titre est vide")
        tasks = self.load()
        task = Task(id=max((t.id for t in tasks), default=0) + 1, title=title)
        tasks.append(task)
        self.save(tasks)
        return task

    def complete(self, task_id: int) -> Task:
        tasks = self.load()
        for task in tasks:
            if task.id == task_id:
                task.done = True
                self.save(tasks)
                return task
        raise KeyError(task_id)

    def remove(self, task_id: int) -> Task:
        tasks = self.load()
        for index, task in enumerate(tasks):
            if task.id == task_id:
                removed = tasks.pop(index)
                self.save(tasks)
                return removed
        raise KeyError(task_id)

    def edit(self, task_id: int, title: str) -> Task:
        """Renomme la tâche `task_id` en place sans écrire si le titre est vide ou l'ID inconnu."""
        title = title.strip()
        if not title:
            raise ValueError("le titre est vide")
        tasks = self.load()
        for task in tasks:
            if task.id == task_id:
                task.title = title
                self.save(tasks)
                return task
        raise KeyError(task_id)
