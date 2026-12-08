# Rapport de revue de code — Supprimer une tâche avec `todo remove <id>`

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-2`
- **Issue** : `#2`
- **Story** : `_bmad-output/backlog/story-todo-remove.md`
- **Plan de référence** : `_bmad-output/backlog/story-todo-remove-plan.md` (et `_bmad-output/backlog/story-todo-remove-architecture.md`)
- **Base comparée (`origin/main`)** : `442991a7203365cd3d7160b725102d90e63ee51b`
- **Commit relu (`HEAD`)** : `9b4ceac86a2733aad964483d17e594c32806d7ac`
- **Mode de revue** : `bmad-code-review` (`no-code` / `workflow.fixes=handoff`, `workflow.interactive=false`, inspection seule sans modification de code ni exécution de tests)
- **Date** : `2026-12-08`

> **Code review complete.** 2 `decision-needed`, 6 `patch`, 5 `defer`, 3 rejected. (4 lentilles exécutées : `blind-hunter`, `edge-case-hunter`, `verification-gap`, `intent-alignment` — aucun échec de lentille.)

## Hypothèses retenues (mode sans questions)

- **Filtrage du diff BMAD vendored** : le commit `bbe12e824ed9bbf273dc1d52a448912cfd7c91c9` (`BMAD installé (ob-bmad)`) ajoute 904 fichiers (140 880 lignes) sous `.agents/` et `_bmad/`. Le diff transmis aux 4 lentilles indépendantes a été filtré sur `origin/main...HEAD -- . ':(exclude).agents' ':(exclude)_bmad'` (11 fichiers, 471 ajouts, 1 suppression) afin que l'inspection porte sur le code applicatif, les tests, la CI et les artefacts de la story, tout en vérifiant séparément `.gitignore`, `.github/workflows/` et `graphify-out/` sur le diff complet.
- **Portée des fichiers modifiés** : conformément aux règles du rôle Reviewer en revue `no-code`, seul ce fichier de rapport est créé et commité ; le plan (`story-todo-remove-plan.md`) et un éventuel `deferred-work.md` n'ont pas été modifiés.

## Couverture des critères de la story

Aucun critère non couvert : l'ensemble des 6 critères d'acceptation et des limites (*Boundaries*) de `_bmad-output/backlog/story-todo-remove.md` est satisfait par l'implémentation et couvert par les tests ajoutés.

| Critère / Limite | Vérification par inspection | Statut |
| --- | --- | --- |
| 1. Suppression d'une tâche existante (`todo remove 1`) | `Store.remove()` (`src/todo/store.py:46-53`) retire la tâche via `tasks.pop(index)` et conserve les autres tâches intactes ; `main()` (`src/todo/cli.py:33-39`) affiche `<id> supprimée` et renvoie `0`. Couvert dans `tests/test_cli.py:18-31` et `tests/test_store.py:29-43`. | Couvert |
| 2. Suppression d'une tâche déjà terminée (`todo remove 2`) | `Store.remove()` ne filtre pas sur `done` ; affiche `2 supprimée` et renvoie `0`. Couvert dans `tests/test_cli.py:34-45` et `tests/test_store.py:46-55`. | Couvert |
| 3. Suppression de la dernière tâche restante | `Store.remove()` sauvegarde `[]` ; `todo list` ultérieur n'affiche rien et renvoie `0`. Couvert dans `tests/test_cli.py:48-57` et `tests/test_store.py:58-64`. | Couvert |
| 4. Identifiant inconnu sur une liste existante (`todo remove 99`) | `Store.remove()` lève `KeyError(99)` sans appeler `save()` ; `main()` affiche `tâche 99 introuvable` et renvoie `1`, liste inchangée. Couvert dans `tests/test_cli.py:76-86` et `tests/test_store.py:75-81`. | Couvert |
| 5. Identifiant inconnu sur fichier inexistant ou liste vide | `Store.load()` renvoie `[]`, `Store.remove()` lève `KeyError(1)` sans créer le fichier ; `main()` affiche `tâche 1 introuvable` et renvoie `1`. Couvert dans `tests/test_cli.py:64-74` et `tests/test_store.py:71-73`. | Couvert |
| 6. Identifiant invalide ou manquant (`todo remove abc`, `todo remove`) | `remove.add_argument("id", type=int)` (`src/todo/cli.py:18-19`) fait rejeter la commande par `argparse` avant tout accès au store (message d'usage sur `stderr`, `SystemExit(2)`). Couvert dans `tests/test_cli.py:89-101`. | Couvert |
| Limite : `add`, `list`, `done` et `TODO_FILE` inchangés | Aucune ligne existante de `add`, `list`, `done`, `load`, `save`, `complete` ou `TODO_FILE` n'est altérée ; `elif args.cmd == "remove":` est inséré avant le `else:` de `list`. | Respecté |
| Limite : hors périmètre (multi-ID, filtre, confirmation, corbeille, renumérotation) | Aucun comportement hors périmètre introduit. | Respecté |

## Contrôles CI, sécurité et graphe `graphify`

- **Sécurité** : aucune faille de sécurité détectée dans `src/todo/store.py`, `src/todo/cli.py` ni `.github/workflows/ci.yml`.
- **CI (`.github/workflows/`)** : `origin/main` ne contenait aucun fichier sous `.github/workflows/`. Le fichier `.github/workflows/ci.yml` est un ajout neuf (conformément à `README.md:5`) et définit bien le job `ci`. Aucun workflow existant n'a été réécrit ni remplacé, et le job `ci` n'est ni retiré ni renommé.
- **Graphe (`graphify-out/graph.json`)** : `git log origin/main..HEAD -- graphify-out/` est vide ; `graphify-out/graph.json` n'est pas modifié par un commit sur la branche.

## Constats détaillés

Tous les constats ci-dessous sont non bloquants (durcissement CI, améliorations de robustesse préexistantes, style, documentation et tests complémentaires).

### Décisions ouvertes (`decision-needed`)

- **[F4] [low] Message d'erreur métier écrit sur `stdout` et messages `argparse` en anglais sur `stderr`** — `[src/todo/cli.py:18-19]`, `[src/todo/cli.py:37]` *(sources : `blind-hunter+intent-alignment`)*
  - **Problème** : `print(f"tâche {args.id} introuvable")` écrit sur `stdout`, tandis que les erreurs `argparse` partent sur `stderr` en anglais.
  - **Options** :
    1. Conserver `stdout` et les messages `argparse` par défaut pour maintenir une parité exacte avec `todo done <id>` (gelé par les *Boundaries* de la story).
    2. Basculer les erreurs de `remove` vers `stderr` (et/ou traduire les messages d'usage), au prix d'une incohérence de flux avec `todo done`.
  - **Recommandation** : Option 1 — cohérence avec `todo done` et avec les hypothèses documentées dans la story et la note d'architecture. *(Statut : ouvert, aucune décision prise.)*

- **[F6] [low] Absence de validation d'entier strictement positif pour `<id>` (`0` vs `-1`)** — `[src/todo/cli.py:19]` *(sources : `blind-hunter+intent-alignment`)*
  - **Problème** : `type=int` accepte `0` (qui échoue en `tâche 0 introuvable`, code `1` sur `stdout`), tandis que `-1` est rejeté par `argparse` comme option inconnue (`SystemExit(2)` sur `stderr`) sauf après `--`.
  - **Options** :
    1. Conserver `type=int` à l'identique de `todo done <id>`.
    2. Ajouter un validateur d'entier strictement positif sur `remove` uniquement, ce qui diverge de `todo done`.
  - **Recommandation** : Option 1 — parité avec `todo done` et simplicité. *(Statut : ouvert, aucune décision prise.)*

### Améliorations recommandées (`patch` — non bloquantes)

- **[F2] [medium] Workflow CI sans `permissions` explicites, sans `timeout-minutes` et sans groupe `concurrency`** — `[.github/workflows/ci.yml:1-11]` *(sources : `blind-hunter+edge-case-hunter`)*
  - **Problème** : le workflow ne fixe pas `permissions: { contents: read }`, n'a pas de `timeout-minutes` sur le job `ci` (limite par défaut de 360 min en cas de blocage de `uv` ou `pytest`), et se déclenche sur `push` et `pull_request` sans bloc `concurrency` (runs dupliqués sur les branches de PR).
- **[F8] [low] Descriptions `help` absentes sur le sous-parseur `remove` et son argument `id`** — `[src/todo/cli.py:18-19]` *(source : `blind-hunter`)*
  - **Problème** : `todo --help` et `todo remove --help` n'expliquent pas la sous-commande `remove` ni son argument `id` (style minimal identique aux commandes existantes).
- **[F9] [low] Absence de docstring sur `Store.remove()`** — `[src/todo/store.py:46-53]` *(source : `blind-hunter`)*
  - **Problème** : la méthode ne documente pas sa valeur de retour (`Task`), la levée de `KeyError` ni la garantie de non-écriture si l'identifiant est absent.
- **[F10] [low] Durcissement et reproductibilité du workflow CI** — `[.github/workflows/ci.yml:9-11]` *(source : `blind-hunter`)*
  - **Problème** : les actions sont épinglées sur des tags majeurs (`actions/checkout@v4`, `astral-sh/setup-uv@v6`) plutôt que des SHA de commit, la version de Python n'est pas épinglée explicitement, et `uv run pytest` ne passe pas `--frozen` malgré la présence de `uv.lock`.
- **[F11] [low] Couverture de tests perfectible sur les cas limites et la surface exécutable** — `[tests/test_cli.py:60-101]`, `[tests/test_store.py:67-81]` *(sources : `blind-hunter+intent-alignment`)*
  - **Problème** : il manque des tests pour (a) la suppression d'une tâche médiane sur une liste de 3+ tâches et l'allocation d'ID d'un `add` ultérieur, (b) le rejet de plusieurs IDs (`todo remove 1 2`) et les IDs non positifs (`0`, `-1`), (c) le repli par défaut sur `todo.json` quand `TODO_FILE` n'est pas définie, (d) `Store.remove()` sur un fichier existant contenant `[]` avec vérification de l'argument de `KeyError` et d'absence de réécriture, et (e) des assertions plus strictes sur `stdout`/`stderr` ainsi qu'un test via le point d'entrée console `todo`.
- **[F12] [low] `README.md` non mis à jour avec `todo remove <id>`** — `[README.md:13-25]` *(source : `blind-hunter`)*
  - **Problème** : la section `Utiliser` n'inclut pas `uv run todo remove 1` et `todo remove <id>` figure encore dans `Idées d'issues`.

### Constats différés (`defer` — préexistants ou hors portée de la modification)

- **[F1] [medium] Écriture non atomique et absence de verrouillage dans `Store.remove()`** — `[src/todo/store.py:46-52]` *(sources : `blind-hunter+edge-case-hunter`)* — Différé : architecture de persistance préexistante (`Path.write_text()` dans `Store.save()`), partagée avec `add` et `complete` et explicitement acceptée dans la note d'architecture pour une CLI locale mono-processus.
- **[F3] [medium] Exception non gérée sur fichier JSON vide (0 octet) ou mal formé** — `[src/todo/cli.py:34-38]`, `[src/todo/store.py:19-22]` *(source : `edge-case-hunter`)* — Différé : comportement préexistant de `Store.load()` commun à toutes les commandes (`add`, `list`, `done`, `remove`).
- **[F5] [low] Branchement `list` via `else:` implicite dans `main()`** — `[src/todo/cli.py:40]` *(source : `blind-hunter`)* — Différé : structure de dispatch préexistante sur `origin/main`, sans défaut fonctionnel avec les 4 sous-commandes actuelles.
- **[F7] [low] `OSError` non interceptée si `TODO_FILE` est vide (`""`) ou non inscriptible** — `[src/todo/cli.py:22]`, `[src/todo/cli.py:34-38]` *(source : `edge-case-hunter`)* — Différé : comportement préexistant partagé avec l'ensemble des sous-commandes de `cli.py`.
- **[F13] [low] Légères incohérences documentaires dans les artefacts BMAD** — `[ _bmad-output/backlog/story-todo-remove-architecture.md:44 ]`, `[ _bmad-output/backlog/story-todo-remove-plan.md:61-67 ]`, `[ _bmad-output/.gitkeep ]` *(source : `blind-hunter`)* — Différé : artefacts de processus sans impact sur le code ni sur la CI (`Aucun fichier à créer` alors que `.github/workflows/ci.yml` a été ajouté conformément à `README.md:5` ; `id: 1`/`ticket: 1` BMAD local vs `Issue #2` GitHub).

## Annexe — Constats rejetés (`Rejected`)

- **R18 (`edge-case-hunter`, `low`) — Passage d'un booléen `True` à `Store.remove()`** (`src/todo/store.py:46-49`) : rejeté car inatteignable depuis la CLI (`argparse` avec `type=int` produit toujours un `int`), nécessite de violer l'annotation de type `task_id: int`, et ajouter une garde dynamique ajoute de la complexité inutile.
- **R19 (`edge-case-hunter`, `false`) — Doublons d'identifiants dans le fichier JSON** (`src/todo/store.py:48-52`) : réfuté car l'invariant de `Store.add()` (`src/todo/store.py:32`, `max(..., default=0) + 1`) empêche la création de tâches partageant le même `id`.
- **R24 (`intent-alignment`, `false`) — Fichiers CI / `.gitignore` / `_bmad-output/` hors périmètre** (`.github/workflows/ci.yml`, `.gitignore`, `_bmad-output/`) : réfuté car `README.md:5` exige explicitement l'ajout de la CI et de BMAD sur la première PR du workflow.

## Bloc de transmission (`no-code` handoff)

- **Base comparée (`origin/main`)** : `442991a7203365cd3d7160b725102d90e63ee51b`
- **Commit relu (`HEAD`)** : `9b4ceac86a2733aad964483d17e594c32806d7ac`
- **Note** : revue réalisée uniquement par inspection statique ; aucun test ni correctif n'a été exécuté. Les points ci-dessous sont des améliorations non bloquantes pouvant être appliquées en suivi ou intégrées si souhaité.

### Points `patch` (améliorations optionnelles)

1. **F2 — Durcir `.github/workflows/ci.yml` (`permissions`, `timeout-minutes`, `concurrency`)**
   - **Constat** : `.github/workflows/ci.yml:1-11` omet `permissions`, `timeout-minutes` et `concurrency`.
   - **Fichier touché** : `.github/workflows/ci.yml` (job `ci` conservé sous le nom `ci`).
   - **Résultat attendu** : le workflow déclare `permissions: { contents: read }`, un `timeout-minutes` borné (ex. `10`) sur le job `ci`, et un bloc `concurrency` annulant les exécutions obsolètes sur une même ref sans renommer ni supprimer le job `ci`.
   - **Vérification** : valider la syntaxe YAML du workflow et observer l'exécution du job `ci` sur GitHub Actions.

2. **F10 — Reproductibilité du workflow CI (`--frozen`, épinglage)**
   - **Constat** : `.github/workflows/ci.yml:9-11` exécute `uv run pytest` sans `--frozen` malgré la présence de `uv.lock`, et épingle les actions sur des tags majeurs.
   - **Fichier touché** : `.github/workflows/ci.yml`.
   - **Résultat attendu** : la CI exécute `uv run --frozen pytest` (et, si souhaité, épingle les actions GitHub par SHA de commit avec commentaire de version).
   - **Vérification** : exécuter `uv run --frozen pytest` localement et sur la CI.

3. **F8 — Ajouter des textes `help` sur `remove` et `id`**
   - **Constat** : `src/todo/cli.py:18-19` ne passe pas `help=` au sous-parseur `remove` ni à l'argument `id`.
   - **Symbole touché** : `main()` dans `src/todo/cli.py`.
   - **Résultat attendu** : `todo --help` et `todo remove --help` affichent une description concise de la sous-commande et de l'argument `id` sans changer les arguments ni les codes de retour.
   - **Vérification** : inspecter la sortie de `uv run todo --help` et `uv run todo remove --help` et relancer `uv run pytest`.

4. **F9 — Documenter `Store.remove()`**
   - **Constat** : `src/todo/store.py:46-53` n'a pas de docstring.
   - **Symbole touché** : `Store.remove` dans `src/todo/store.py`.
   - **Résultat attendu** : une docstring courte précisant la valeur retournée (`Task`), la levée de `KeyError` et l'absence d'écriture disque si l'identifiant est inconnu.
   - **Vérification** : relecture et `uv run pytest`.

5. **F11 — Enrichir les tests de cas limites**
   - **Constat** : `tests/test_cli.py:60-101` et `tests/test_store.py:67-81` ne couvrent pas encore une suppression médiane sur 3 tâches + `add` ultérieur, `todo remove 1 2`, `0`, le fichier JSON existant contenant `[]` côté `test_store.py`, ni le repli par défaut `todo.json`.
   - **Fichiers touchés** : `tests/test_cli.py`, `tests/test_store.py`.
   - **Résultat attendu** : chaque cas limite ci-dessus est vérifié par un test dédié avec assertions explicites sur `stdout`/`stderr` et intégrité du fichier.
   - **Vérification** : exécuter `uv run pytest`.

6. **F12 — Mettre à jour `README.md`**
   - **Constat** : `README.md:13-25` ne documente pas `uv run todo remove 1` dans `Utiliser` et garde la commande dans `Idées d'issues`.
   - **Fichier touché** : `README.md`.
   - **Résultat attendu** : la section `Utiliser` inclut `uv run todo remove 1` et l'item correspondant est retiré de `Idées d'issues`.
   - **Vérification** : relecture de `README.md`.

### Points `decision-needed` (non résolus — ne pas modifier sans décision humaine)

- **F4** (`src/todo/cli.py:18-19,37`) : conservation de `stdout` pour `tâche <id> introuvable` (parité `todo done`) vs bascule sur `stderr`.
- **F6** (`src/todo/cli.py:19`) : conservation de `type=int` (parité `todo done`) vs validation stricte d'entier `> 0`.

### Points `defer` (hors périmètre de cette PR — ne pas modifier ici)

- **F1** (`src/todo/store.py:46-52`) : écriture atomique / verrouillage de fichier dans `Store` (préexistant, accepté en architecture).
- **F3** (`src/todo/cli.py:34-38`, `src/todo/store.py:19-22`) : gestion de JSON mal formé / fichier 0 octet (préexistant dans `Store.load()`).
- **F5** (`src/todo/cli.py:40`) : `else:` implicite pour `list` dans `main()` (préexistant sur `origin/main`).
- **F7** (`src/todo/cli.py:22,34-38`) : gestion de `OSError` sur `TODO_FILE` vide ou non inscriptible (préexistant).
- **F13** (`_bmad-output/backlog/story-todo-remove-architecture.md:44`, `_bmad-output/backlog/story-todo-remove-plan.md:61-67`, `_bmad-output/.gitkeep`) : légères incohérences documentaires d'artefacts BMAD.

## Conclusion

L'implémentation de `todo remove <id>` dans `src/todo/store.py` et `src/todo/cli.py` est propre, minimale, conforme à tous les critères et limites de la story, sans régression sur `add`/`list`/`done`/`TODO_FILE`, sans faille de sécurité, et sans atteinte à la CI ni au graphe `graphify` : **rien de bloquant**.

Bloquant : non
