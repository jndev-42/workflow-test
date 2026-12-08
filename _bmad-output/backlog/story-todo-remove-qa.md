# Rapport QA — Supprimer une tâche avec `todo remove <id>`

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-2`
- **Story** : `_bmad-output/backlog/story-todo-remove.md`
- **Commande de test** : `ob-verdict -- uv run pytest`
- **Verdict** : `VERDICT: PASS (exit 0)`

## Couverture des critères de la story

| Critère | Test(s) couvrant le critère | Statut |
| --- | --- | --- |
| 1. Suppression d'une tâche existante (`todo remove 1`) | `tests/test_cli.py::test_remove_existing_task` | PASS |
| 2. Suppression d'une tâche déjà terminée (`todo remove 2`) | `tests/test_cli.py::test_remove_done_task` | PASS |
| 3. Suppression de la dernière tâche restante | `tests/test_cli.py::test_remove_last_task_then_list` | PASS |
| 4. Identifiant inconnu sur une liste existante (`todo remove 99`) | `tests/test_cli.py::test_remove_unknown_returns_1` | PASS |
| 5. Identifiant inconnu sur fichier inexistant ou liste vide | `tests/test_cli.py::test_remove_unknown_returns_1` | PASS |
| 6. Identifiant invalide ou manquant (`todo remove abc`, `todo remove`) | `tests/test_cli.py::test_remove_invalid_or_missing_id` | PASS |

## Résultat d'exécution

15 passed in 0.09s (`tests/test_cli.py` : 7, `tests/test_store.py` : 8).
Aucune modification du code applicatif ni des tests existants n'a été nécessaire.
