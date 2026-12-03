# workflow-test

Dépôt pilote du workflow OpenBot « issue GitHub → PR ». C'est une petite liste de tâches en ligne de commande, en Python, testée avec pytest.

Le dépôt part volontairement **sans CI, sans BMAD et sans graphe graphify** : la première PR du workflow doit les ajouter.

## Lancer les tests

```bash
uv run pytest
```

## Utiliser

```bash
uv run todo add "acheter du pain"
uv run todo list
uv run todo done 1
```

## Idées d'issues pour tester le workflow

- `todo remove <id>` supprime une tâche.
- `todo list --pending` n'affiche que les tâches non terminées.
- `todo edit <id> <titre>` renomme une tâche.
