# Rapport QA — `story-todo-done-unknown-silent`

## Couverture des critères

| Critère | Test | Statut |
| --- | --- | --- |
| 1. Identifiant inconnu sur une liste existante (`todo done 99`) | `tests/test_cli_done_silent.py::test_done_unknown_on_existing_list_is_silent` | PASS |
| 2. Identifiant inconnu lorsque le fichier n'existe pas ou est vide (`todo done 3`) | `tests/test_cli_done_silent.py::test_done_unknown_missing_file_is_silent_and_does_not_create_file`, `tests/test_cli_done_silent.py::test_done_unknown_empty_list_is_silent` | PASS |
| 3. Marquage d'une tâche existante inchangé (`todo done 1`) | `tests/test_cli_done_silent.py::test_done_existing_task_unchanged` | PASS |
| 4. Identifiant invalide ou manquant (`todo done abc`, `todo done`) | `tests/test_cli_done_silent.py::test_done_invalid_or_missing_id` | PASS |

## Exécution

Commande lancée :

```bash
uv run pytest
```

Résultat :

```text
VERDICT: FAIL (exit 1)
```

## Tests en échec

- `tests/test_cli.py::test_done_unknown_returns_1` :
  ```text
  AssertionError: assert 0 == 1
   +  where 0 = main(['done', '3'])
  ```
  Note : ce test préexistant, protégé par la contrainte de la story interdisant de modifier `tests/test_cli.py`, contredit directement le critère 2 (`todo done 3` sur un fichier inexistant doit retourner `0` et non `1`).
