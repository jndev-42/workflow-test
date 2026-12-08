"""Interface en ligne de commande : todo add|list|done|remove."""

import argparse
import os
from pathlib import Path

from todo.store import Store


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="todo")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    add = sub.add_parser("add")
    add.add_argument("title")
    done = sub.add_parser("done")
    done.add_argument("id", type=int)
    remove = sub.add_parser("remove")
    remove.add_argument("id", type=int)
    args = parser.parse_args(argv)

    store = Store(Path(os.environ.get("TODO_FILE", "todo.json")))
    if args.cmd == "add":
        task = store.add(args.title)
        print(f"{task.id} {task.title}")
    elif args.cmd == "done":
        try:
            task = store.complete(args.id)
        except KeyError:
            print(f"tâche {args.id} introuvable")
            return 1
        print(f"{task.id} terminée")
    elif args.cmd == "remove":
        try:
            task = store.remove(args.id)
        except KeyError:
            print(f"tâche {args.id} introuvable")
            return 1
        print(f"{task.id} supprimée")
    else:
        for task in store.load():
            print(f"{task.id} [{'x' if task.done else ' '}] {task.title}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
