---
title: 'Supprimer une tâche avec todo remove <id>'
type: feature
ticket: 1
created: '2026-12-08'
status: built
baseline_revision: '2f62f74cc4f26bacd0eed14a4f1ce95c66aad25f'
route: oneshot
route_source: auto
risk: low
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - '_bmad-output/backlog/story-todo-remove-architecture.md'
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** L'outil en ligne de commande `todo` permet d'ajouter, lister et terminer des tâches (`add`, `list`, `done`), mais ne permet pas de supprimer une tâche existante par son identifiant.

**Approach:** Ajouter `Store.remove(self, task_id: int) -> Task` dans `src/todo/store.py` (levant `KeyError(task_id)` sans écriture disque si l'identifiant est introuvable, et sauvegardant la liste restante sinon) ainsi que la sous-commande `todo remove <id>` dans `src/todo/cli.py` (affichant `<id> supprimée` avec code `0`, `tâche <id> introuvable` avec code `1`, ou une erreur `argparse` avec code non nul pour un argument manquant/invalide, sans toucher à `add`, `list`, `done` ni à `TODO_FILE`), accompagnés des tests unitaires et CLI dans `tests/test_store.py` et `tests/test_cli.py`, et du workflow CI `.github/workflows/ci.yml` absent du dépôt.

</intent-contract>

## Implementation Notes

- Route `oneshot` retenue automatiquement (`route_source: auto`) : le changement est localisé et représente moins de 100 lignes ajoutées/modifiées sur 4 fichiers applicatifs/tests existants plus le fichier de workflow CI `.github/workflows/ci.yml`.
- Hypothèses retenues (mode sans questions, conformes à la story et à la note d'architecture) :
  - `Store.remove(task_id)` retourne la `Task` supprimée et lève `KeyError(task_id)` si l'identifiant est absent (sans créer ni réécrire le fichier JSON).
  - Les messages `<id> supprimée` et `tâche <id> introuvable` sont écrits sur `stdout` via `print()`, en cohérence avec `todo done <id>`.
  - La validation d'argument entier unique `<id>` est déléguée à `argparse` (`type=int`), qui écrit sur `stderr` et quitte avec un code non nul (`2`).
  - Aucune renumérotation des tâches restantes après suppression ; `Store.add` conserve `max(..., default=0) + 1`.
- Fichiers modifiés / créés lors de l'implémentation :
  - `src/todo/store.py` : ajout de `Store.remove(self, task_id: int) -> Task`.
  - `src/todo/cli.py` : mise à jour de la docstring, ajout du sous-parseur `remove` (`id: int`) et traitement de `args.cmd == "remove"`.
  - `tests/test_store.py` : ajout de 4 tests unitaires couvrant la suppression d'une tâche existante, terminée, dernière restante, et un identifiant inconnu (fichier absent ou liste existante).
  - `tests/test_cli.py` : ajout de 5 tests CLI couvrant tous les critères d'acceptation de la story (`remove` tâche active, terminée, dernière tâche, identifiant inconnu sur fichier absent/liste vide/liste existante, identifiant invalide ou manquant).
  - `.github/workflows/ci.yml` : création du workflow GitHub Actions avec le job `ci` exécutant `uv run pytest`.

## Plan Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest` -- expected: code de sortie `0`, tous les tests existants (`add`, `list`, `done`) et les nouveaux tests de `Store.remove` et `todo remove` passent.

## Auto Run Result

Status: built

- **Summary:** Implémentation de la suppression d'une tâche par identifiant via `Store.remove(task_id)` et la sous-commande `todo remove <id>`, ajout de la couverture de tests unitaires et CLI correspondante, et création du workflow CI `.github/workflows/ci.yml`.
- **Files changed:**
  - `src/todo/store.py` -- ajout de `Store.remove(self, task_id: int) -> Task` levant `KeyError` sans écriture disque si l'identifiant est inconnu.
  - `src/todo/cli.py` -- ajout du sous-parseur `remove` (`id: int`) et de son exécution dans `main()`.
  - `tests/test_store.py` -- ajout des tests unitaires de `Store.remove`.
  - `tests/test_cli.py` -- ajout des tests CLI de `todo remove` (succès, tâche terminée, dernière tâche, identifiant inconnu, fichier absent, identifiant invalide ou manquant).
  - `.github/workflows/ci.yml` -- ajout du workflow GitHub Actions exécutant le job `ci` (`uv run pytest`).
  - `_bmad-output/backlog/story-todo-remove-plan.md` -- plan d'implémentation et résultat d'exécution BMAD.
- **Review:** none, no lenses launched
- **Verification:** `uv run pytest` exécuté avec succès (code de sortie `0`, `15 passed in 0.13s`).
- **Residual risks:** la réattribution d'un identifiant supprimé lorsqu'il s'agissait de l'ID maximal découle du calcul existant `max(..., default=0) + 1` dans `Store.add()`, conformément aux hypothèses de la story et de la note d'architecture.
