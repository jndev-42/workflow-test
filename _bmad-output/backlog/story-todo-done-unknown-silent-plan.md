---
title: 'Réussir en silence avec todo done <id> sur un identifiant inconnu'
type: feature
ticket: 2
created: '2026-12-08'
status: blocked
baseline_revision: '7ed2afe03db3fa6d68dfcd5349f56b5cb933f17f'
route: oneshot
route_source: auto
risk: high
review: ''
review_source: ''
lenses_ran: []
review_loop_iteration: 0
followup_review_recommended: false
context:
  - '_bmad-output/backlog/story-todo-done-unknown-silent-architecture.md'
warnings: []
deferred: []
blocked_at: "2026-12-08"
blocked_reason: "implementation verification failed: uv run pytest fails on tests/test_cli.py::test_done_unknown_returns_1 (assert 0 == 1) while story forbids modifying tests/test_cli.py"
---

<intent-contract>

## Intent

**Problem:** La commande `todo done <id>` affiche actuellement `tâche <id> introuvable` et retourne le code `1` lorsqu'un identifiant entier inconnu est fourni, alors que la story demande un succès silencieux (aucune sortie sur `stdout` ni `stderr`, aucune création ou modification du fichier de tâches, code de retour `0`) sans modifier les tests existants.

**Approach:** Modifier uniquement la gestion de `KeyError` dans la branche `args.cmd == "done"` de `main()` dans `src/todo/cli.py` pour retourner `0` sans affichage tout en conservant `Store.complete()` intact dans `src/todo/store.py`, et ajouter les nouveaux tests CLI dans un fichier dédié `tests/test_cli_done_silent.py` afin de laisser `tests/test_cli.py` et `tests/test_store.py` strictement inchangés.

</intent-contract>

## Implementation Notes

- Route `oneshot` retenue automatiquement (`route_source: auto`) : le changement représente moins de 100 lignes ajoutées ou modifiées, circonscrites à `src/todo/cli.py` et au nouveau fichier de tests `tests/test_cli_done_silent.py`.
- Hypothèses retenues (mode sans questions, conformes à la story et à `_bmad-output/backlog/story-todo-done-unknown-silent-architecture.md`) :
  - `Store.complete(task_id)` conserve son contrat (`KeyError(task_id)` sans écriture disque lorsque l'identifiant est absent).
  - En cas de `KeyError` sur `todo done <id>`, `main()` retourne `0` sans écrire ni sur `stdout` ni sur `stderr`, et sans créer ni réécrire le fichier JSON pointé par `TODO_FILE`.
  - Les identifiants non entiers ou manquants restent rejetés par `argparse` (`type=int`) avec un message d'erreur sur `stderr` et un code de sortie non nul.
  - Les autres commandes (`add`, `list`, `remove`) et le marquage d'une tâche existante avec `done` restent inchangés.
  - Conformément à la contrainte explicite de la story, `tests/test_cli.py` et `tests/test_store.py` ne sont pas modifiés, et aucun contournement conditionnel de `tests/test_cli.py::test_done_unknown_returns_1` n'est introduit.
- Fichiers modifiés / créés lors de l'implémentation :
  - `src/todo/cli.py` : dans `main()`, la branche `elif args.cmd == "done":` retourne désormais `0` sans affichage lorsque `store.complete(args.id)` lève `KeyError`.
  - `tests/test_cli_done_silent.py` : ajout de 5 tests CLI vérifiant le retour `0` sans sortie (`stdout` ni `stderr`) et sans création/modification du fichier de tâches pour un identifiant inconnu (liste existante, fichier absent, liste vide), le comportement inchangé sur une tâche existante (active ou déjà terminée), et le rejet `argparse` sur identifiant non entier ou manquant.

## Plan Change Log

## Review Triage Log

## Verification

**Commands:**
- `uv run pytest tests/test_cli_done_silent.py tests/test_store.py` -- expected: code de sortie `0`, tous les critères de la story et les tests unitaires de `Store` passent.
- `uv run pytest` -- expected: exécution de la suite complète du dépôt (échoue sur `tests/test_cli.py::test_done_unknown_returns_1` tant que la contrainte interdisant de modifier `tests/test_cli.py` est maintenue).

## Auto Run Result

Status: blocked
Blocking condition: implementation verification failed: uv run pytest fails on tests/test_cli.py::test_done_unknown_returns_1 (assert 0 == 1) while story forbids modifying tests/test_cli.py

- **Summary:** Implémentation du succès silencieux de `todo done <id>` sur un identifiant entier inconnu dans `src/todo/cli.py` (retour `0` sans affichage ni écriture disque lorsque `Store.complete()` lève `KeyError`) et ajout des tests dédiés dans `tests/test_cli_done_silent.py`, sans modifier `src/todo/store.py`, `tests/test_store.py` ni `tests/test_cli.py`.
- **Files changed:**
  - `src/todo/cli.py` -- remplacement de l'affichage d'erreur et du retour `1` par `return 0` lors d'un `KeyError` dans la branche `args.cmd == "done"`.
  - `tests/test_cli_done_silent.py` -- ajout de 5 tests CLI couvrant l'ensemble des exigences et limites de la story.
  - `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md` -- plan d'implémentation et résultat d'exécution BMAD.
- **Review:** none, no lenses launched (workflow arrêté à l'étape de vérification avec sélection `workflow.review=none`).
- **Verification:**
  - `uv run pytest tests/test_cli_done_silent.py tests/test_store.py` : code de sortie `0` (`13 passed`).
  - `uv run pytest` : code de sortie `1` (`1 failed, 19 passed` — échec attendu sur `tests/test_cli.py::test_done_unknown_returns_1`, `AssertionError: assert 0 == 1`, non modifiable selon la contrainte de la story).
- **Residual risks:** contradiction directe entre l'exigence fonctionnelle (`main(["done", "3"]) == 0`) et l'assertion historique `tests/test_cli.py::test_done_unknown_returns_1` (`assert main(["done", "3"]) == 1`), bloquante pour la suite complète `uv run pytest` et le job CI `ci` tant qu'un arbitrage humain ne lève pas l'une des deux contraintes.
