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
uv run todo remove 1
```

Sur un identifiant entier inconnu, `todo done <id>` réussit en silence (code `0`) sans créer ni modifier le fichier de tâches, tandis que `todo remove <id>` affiche `tâche <id> introuvable` et retourne le code `1`.

## Idées d'issues pour tester le workflow

- `todo list --pending` n'affiche que les tâches non terminées.
- `todo edit <id> <titre>` renomme une tâche.
