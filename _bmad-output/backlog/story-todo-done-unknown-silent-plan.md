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
review: 'none'
review_source: 'invocation'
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

**Problem:** La commande `todo done <id>` (issue `#5`, ticket `2`) affiche actuellement `tâche <id> introuvable` et retourne le code `1` lorsqu'un identifiant entier inconnu est fourni, alors que la story demande un succès silencieux (aucune sortie sur `stdout` ni `stderr`, aucune création ou modification du fichier de tâches, code de retour `0`) sans modifier les tests existants.

**Approach:** Modifier uniquement la gestion de `KeyError` dans la branche `args.cmd == "done"` de `main()` dans `src/todo/cli.py` pour retourner `0` sans affichage tout en conservant `Store.complete()` intact dans `src/todo/store.py`, documenter le comportement dans `README.md`, et placer les nouveaux tests CLI dans un fichier dédié `tests/test_cli_done_silent.py` afin de laisser `tests/test_cli.py` et `tests/test_store.py` strictement inchangés.

</intent-contract>

## Implementation Notes

- Route `oneshot` retenue automatiquement (`route_source: auto`) : le changement applicatif est circonscrit à `src/todo/cli.py`, complété par `tests/test_cli_done_silent.py` et `README.md`.
- Hypothèses retenues (mode sans questions, conformes à la story et à `_bmad-output/backlog/story-todo-done-unknown-silent-architecture.md`) :
  - `Store.complete(task_id)` conserve son contrat (`KeyError(task_id)` sans écriture disque lorsque l'identifiant est absent).
  - En cas de `KeyError` sur `todo done <id>`, `main()` retourne `0` sans écrire ni sur `stdout` ni sur `stderr`, et sans créer ni réécrire le fichier JSON pointé par `TODO_FILE` (y compris pour les identifiants entiers non positifs `0` et `-1`).
  - Les identifiants non entiers ou manquants restent rejetés par `argparse` (`type=int`) avec un message d'erreur d'usage sur `stderr` et le code de sortie `2`.
  - Les autres commandes (`add`, `list`, `remove`) et le marquage d'une tâche existante avec `done` restent inchangés.
  - Conformément à la contrainte explicite de la story et aux instructions de boucle (`ob-guard reason`), `tests/test_cli.py` et `tests/test_store.py` ne sont pas modifiés, et aucun contournement conditionnel de `tests/test_cli.py::test_done_unknown_returns_1` n'est introduit.
- Fichiers modifiés / créés :
  - `src/todo/cli.py` : dans `main()`, la branche `elif args.cmd == "done":` retourne `0` sans affichage lorsque `store.complete(args.id)` lève `KeyError`.
  - `tests/test_cli_done_silent.py` : 6 tests CLI couvrant le retour `0` sans sortie (`stdout`/`stderr`) ni création/modification du fichier de tâches sur identifiant inconnu (liste multi-tâches existante, fichier absent, liste vide, entiers non positifs `0` et `-1`), le comportement inchangé sur une tâche existante (active ou déjà terminée, avec tâches voisines préservées), et le rejet `argparse` (`SystemExit(2)`, `usage:` et `error:` sur `stderr`, aucun appel `Store.save`).
  - `README.md` : documentation de l'asymétrie entre `todo done <id>` (succès silencieux `0` sans créer ni modifier le fichier de tâches) et `todo remove <id>` (erreur et code `1`), et retrait de l'idée d'issue `todo remove <id>` déjà implémentée.

## Plan Change Log

- Boucle de reprise (`next: loop`, issue `#5`) : exécution de `ob-guard reason "jndev-42/workflow-test" 5` (CI rouge sur `FAILED tests/test_cli.py::test_done_unknown_returns_1`) et de `bmad-build-auto` (`workflow.review=none`, arrêt sur plan `blocked`). Intégration des correctifs non bloquants `F2`, `F3`, `F4`, `F6` et `F7` du rapport de revue passe 2 ; maintien de l'interdiction de modifier `tests/test_cli.py` (`F1` reste en attente d'arbitrage humain).

## Review Triage Log

- `F1` (`decision-needed`, bloquant) : contradiction entre `main(["done", "3"]) == 0` exigé par la story et `assert main(["done", "3"]) == 1` dans `tests/test_cli.py:15` protégé par *Constraints* — non modifiable sans arbitrage humain.
- `F2`, `F3`, `F4`, `F6`, `F7` (`patch`, non bloquants) : appliqués dans `tests/test_cli_done_silent.py`, `README.md` et ce plan.
- `F5`, `F8`, `F9`, `F10`, `F11` (`defer`) : conservés en différé conformément au rapport de revue.

## Verification

**Commands:**
- `uv run pytest tests/test_cli_done_silent.py tests/test_store.py` -- expected: code de sortie `0` (`14 passed`).
- `uv run pytest` -- expected: exécution de la suite complète du dépôt (échoue avec code `1` uniquement sur `tests/test_cli.py::test_done_unknown_returns_1` tant que la contrainte interdisant de modifier `tests/test_cli.py` est maintenue).

## Auto Run Result

Status: blocked
Blocking condition: implementation verification failed: uv run pytest fails on tests/test_cli.py::test_done_unknown_returns_1 (assert 0 == 1) while story forbids modifying tests/test_cli.py

- **Summary:** Implémentation du succès silencieux de `todo done <id>` sur un identifiant entier inconnu dans `src/todo/cli.py`, documentation dans `README.md` et durcissement des tests dédiés dans `tests/test_cli_done_silent.py` (6 tests), sans modifier `src/todo/store.py`, `tests/test_store.py` ni `tests/test_cli.py`.
- **Files changed:**
  - `src/todo/cli.py` -- retour `0` silencieux lors d'un `KeyError` dans la branche `args.cmd == "done"`.
  - `tests/test_cli_done_silent.py` -- 6 tests CLI couvrant l'ensemble des exigences, cas limites (`0`, `-1`, multi-tâches) et rejets `argparse` (`code == 2`).
  - `README.md` -- documentation complète du comportement de `todo done <id>` sur identifiant inconnu et nettoyage des idées d'issues.
  - `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md` -- synchronisation du plan et du journal de triage après la passe 2 de revue.
- **Review:** none, no lenses launched (`workflow.review=none` ; revue assurée séparément par l'agent Reviewer).
- **Verification:**
  - `uv run pytest tests/test_cli_done_silent.py tests/test_store.py` : code de sortie `0` (`14 passed`).
  - `uv run pytest` : code de sortie `1` (`1 failed, 20 passed` — échec unique sur `tests/test_cli.py::test_done_unknown_returns_1`, `AssertionError: assert 0 == 1`, non modifiable selon la contrainte de la story).
- **Residual risks:** contradiction directe entre l'exigence fonctionnelle (`main(["done", "3"]) == 0`) et l'assertion préexistante `tests/test_cli.py::test_done_unknown_returns_1` (`assert main(["done", "3"]) == 1`), bloquante pour la suite complète `uv run pytest` et le job CI `ci` tant qu'un arbitrage humain ne lève pas l'une des deux contraintes.
