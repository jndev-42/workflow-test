# Rapport QA — story-todo-edit

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-7`
- **Story** : `_bmad-output/backlog/story-todo-edit.md`
- **Commande exécutée** : `ob-verdict -- uv run pytest`
- **Verdict** : `VERDICT: PASS (exit 0)`

## Couverture des critères

| Critère | Test | Résultat |
| --- | --- | --- |
| 1. Renommage d'une tâche non terminée | `tests/test_qa_todo_edit.py::test_edit_open_task_keeps_other_tasks` | Pass |
| 2. Renommage d'une tâche déjà terminée | `tests/test_qa_todo_edit.py::test_edit_done_task_preserves_done_state` | Pass |
| 3. Normalisation des espaces en début et fin de titre | `tests/test_qa_todo_edit.py::test_edit_strips_whitespace_from_title` | Pass |
| 4. Identifiant inconnu sur une liste existante | `tests/test_qa_todo_edit.py::test_edit_unknown_id_on_existing_list` | Pass |
| 5. Identifiant inconnu lorsque le fichier de tâches n'existe pas ou est vide | `tests/test_qa_todo_edit.py::test_edit_unknown_id_when_missing_or_empty_file` | Pass |
| 6. Nouveau titre vide ou composé uniquement d'espaces | `tests/test_qa_todo_edit.py::test_edit_empty_or_whitespace_title_rejected` | Pass |
| 7. Arguments invalides ou manquants | `tests/test_qa_todo_edit.py::test_edit_invalid_or_missing_arguments` | Pass |
