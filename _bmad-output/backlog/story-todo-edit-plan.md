---
title: 'Renommer une tâche avec todo edit <id> <titre>'
type: feature
ticket: 2
created: '2026-12-08'
status: built
baseline_revision: 'fea0e02493dfb3bb8e52207df2a2b1caf24f5eaf'
route: oneshot
route_source: auto
risk: low
review: none
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - '_bmad-output/backlog/story-todo-edit-architecture.md'
warnings: []
deferred: []
---

<intent-contract>

## Intent

**Problem:** L'outil en ligne de commande `todo` permet d'ajouter, lister, terminer et supprimer des tâches (`add`, `list`, `done`, `remove`), mais ne permet pas de renommer une tâche existante sans modifier son identifiant ni son état.

**Approach:** Ajouter `Store.edit(self, task_id: int, title: str) -> Task` dans `src/todo/store.py` (normalisant le titre via `strip()`, levant `ValueError("le titre est vide")` si vide avant accès disque, mutant `task.title` en place et sauvegardant uniquement si `task_id` existe, sinon levant `KeyError(task_id)` sans écriture disque) et déclarer la sous-commande `todo edit <id> <titre>` dans `src/todo/cli.py` (affichant `<id> <titre>` avec code `0`, `tâche <id> introuvable` ou `le titre est vide` avec code `1`, et laissant `argparse` rejeter les arguments manquants ou non entiers avec un code non nul sur `stderr`), accompagnés des tests unitaires et CLI dans `tests/test_store.py` et `tests/test_cli.py`.

</intent-contract>

## Implementation Notes

- Route `oneshot` retenue automatiquement (`route_source: auto`) : changement localisé d'environ 95 lignes ajoutées/modifiées sur 4 fichiers existants (`src/todo/store.py`, `src/todo/cli.py`, `tests/test_store.py`, `tests/test_cli.py`), sans nouveau fichier ni modification du workflow CI existant `.github/workflows/ci.yml`.
- Hypothèses retenues (mode sans questions, conformes à la story et à `_bmad-output/backlog/story-todo-edit-architecture.md`) :
  - `Store.edit(task_id, title)` valide et nettoie `title.strip()` en premier (lève `ValueError("le titre est vide")` si vide, sans lecture ni écriture disque), puis charge la liste et met à jour `task.title` en place sans changer `task.id`, `task.done` ni l'ordre de la liste ; lève `KeyError(task_id)` sans appeler `save()` si l'identifiant est absent.
  - Les messages `<id> <titre>`, `tâche <id> introuvable` et `le titre est vide` sont affichés sur `stdout` via `print()`, en cohérence avec `add`, `done` et `remove`.
  - La validation syntaxique des deux arguments positionnels (`id` entier via `type=int` et `title` chaîne) est assurée par `argparse`, qui écrit sur `stderr` et lève `SystemExit` avec un code non nul (`2`).
  - Les commandes existantes (`add`, `list`, `done`, `remove`) et la sélection du fichier via `TODO_FILE` (défaut `todo.json`) restent strictement inchangées.
- Fichiers modifiés lors de l'implémentation :
  - `src/todo/store.py` : ajout de `Store.edit(self, task_id: int, title: str) -> Task`.
  - `src/todo/cli.py` : mise à jour de la docstring du module, ajout du sous-parseur `edit` (`id: int`, `title: str`) et traitement de `args.cmd == "edit"`.
  - `tests/test_store.py` : ajout de 5 tests unitaires couvrant `Store.edit` (tâche active, tâche terminée, espaces autour du titre, titre vide/espaces sans création ni réécriture disque, identifiant inconnu sur fichier absent ou liste existante).
  - `tests/test_cli.py` : ajout de 6 tests CLI couvrant les 7 exigences de la story (`edit` tâche active, tâche terminée, normalisation des espaces, identifiant inconnu sur fichier absent/liste vide/liste existante, titre vide ou uniquement espaces, arguments invalides/manquants/surnuméraires).
  - `README.md` : ajout de l'exemple `uv run todo edit 1 "acheter du lait"` dans la section `Utiliser` et retrait de l'idée d'issue correspondante.

## Plan Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest` -- expected: code de sortie `0`, tous les tests existants (`add`, `list`, `done`, `remove`) et les nouveaux tests de `Store.edit` et `todo edit` passent.

## Auto Run Result

Status: built

- **Summary:** Implémentation du renommage en place d'une tâche existante via `Store.edit(task_id, title)` et la sous-commande `todo edit <id> <titre>`, avec normalisation du titre, préservation de l'identifiant, de l'état et de l'ordre des tâches, gestion des erreurs (`tâche <id> introuvable` et `le titre est vide` avec code `1`, erreurs d'usage `argparse` avec code `2`), tests unitaires/CLI complets et mise à jour de l'exemple d'utilisation dans `README.md`.
- **Files changed:**
  - `src/todo/store.py` -- ajout de `Store.edit(self, task_id: int, title: str) -> Task` validant le titre avant lecture/écriture et levant `ValueError` ou `KeyError` sans écriture disque en cas d'erreur.
  - `src/todo/cli.py` -- mise à jour de la docstring, ajout du sous-parseur `edit` (`id: int`, `title: str`) et traitement de `args.cmd == "edit"` dans `main()`.
  - `tests/test_store.py` -- ajout de 5 tests unitaires couvrant `Store.edit`.
  - `tests/test_cli.py` -- ajout de 6 tests CLI couvrant tous les critères d'acceptation de `todo edit`.
  - `README.md` -- ajout de `uv run todo edit 1 "acheter du lait"` dans `Utiliser` et retrait de l'idée d'issue déjà implémentée.
  - `_bmad-output/backlog/story-todo-edit-plan.md` -- plan d'implémentation et résultat d'exécution BMAD.
- **Review:** none, no lenses launched
- **Verification:** `uv run pytest` exécuté avec succès (code de sortie `0`, `26 passed`).
- **Residual risks:** un titre commençant par `-` (par exemple `"-urgent"`) est interprété comme une option par `argparse` sauf usage du séparateur `--`, comportement identique à `todo add <titre>` et conforme à la note d'architecture.
