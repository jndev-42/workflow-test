# Rapport de revue de code — Supprimer une tâche avec `todo remove <id>`

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-2`
- **Issue** : `#2`
- **Story** : `_bmad-output/backlog/story-todo-remove.md`
- **Plan de référence** : `_bmad-output/backlog/story-todo-remove-plan.md` (et `_bmad-output/backlog/story-todo-remove-architecture.md`)
- **Base comparée (`origin/main`)** : `442991a7203365cd3d7160b725102d90e63ee51b`
- **Commit relu (`HEAD`)** : `55e0c569c17f1803c484ddeab9f3090492d73d56`
- **Mode de revue** : `bmad-code-review` (`no-code` / `workflow.fixes=handoff`, `workflow.interactive=false`, inspection statique seule sans modification de code ni exécution de tests)
- **Date** : `2026-12-08`

> **Code review complete.** 2 `decision-needed`, 5 `patch`, 4 `defer`, 6 rejected. (4 lentilles exécutées : `blind-hunter`, `edge-case-hunter`, `verification-gap`, `intent-alignment` — aucun échec de lentille.)

## Hypothèses retenues (mode sans questions)

- **Filtrage du diff transmis aux lentilles** : le diff complet `origin/main...HEAD` comporte 916 fichiers (141 527 insertions, 1 suppression) en raison de l'installation BMAD (`bbe12e8`, 904 fichiers sous `.agents/` et `_bmad/`), du graphe généré (`55e0c56`, `graphify-out/graph.json`, 1 ligne JSON de 33 Ko) et du rapport de revue antérieur (`8e2b5b4`, `_bmad-output/backlog/story-todo-remove-review.md`). Le diff transmis aux 4 lentilles indépendantes a été filtré sur `origin/main...HEAD -- . ':(exclude).agents' ':(exclude)_bmad' ':(exclude)graphify-out/graph.json' ':(exclude)_bmad-output/backlog/story-todo-remove-review.md'` (12 fichiers, 496 insertions, 1 suppression) pour concentrer l'inspection sur le code, les tests, la CI, la configuration et les artefacts de la story, tout en contrôlant séparément `graphify-out/graph.json`, `.github/workflows/` et l'historique complet des commits.
- **Portée des fichiers modifiés** : conformément aux règles du rôle Reviewer en mode `no-code`, seul ce rapport est mis à jour et commité sur la branche ; `_bmad-output/backlog/story-todo-remove-plan.md` et `_bmad-output/deferred-work.md` n'ont pas été modifiés ni créés.

## Couverture des critères de la story

Aucun critère non couvert : les 6 critères d'acceptation et toutes les limites (*Boundaries*) de `_bmad-output/backlog/story-todo-remove.md` sont respectés par l'implémentation et couverts par les tests.

| Critère / Limite | Vérification par inspection | Statut |
| --- | --- | --- |
| 1. Suppression d'une tâche existante (`todo remove 1`) | `Store.remove()` (`src/todo/store.py:46-53`) retire la tâche via `tasks.pop(index)` et préserve les autres tâches intactes ; `main()` (`src/todo/cli.py:33-39`) affiche `1 supprimée` et renvoie `0`. Couvert dans `tests/test_cli.py:18-31` et `tests/test_store.py:29-43`. | Couvert |
| 2. Suppression d'une tâche déjà terminée (`todo remove 2`) | `Store.remove()` ne filtre pas sur `done` ; affiche `2 supprimée` et renvoie `0`. Couvert dans `tests/test_cli.py:34-45` et `tests/test_store.py:46-55`. | Couvert |
| 3. Suppression de la dernière tâche restante | `Store.remove()` sauvegarde `[]` ; `todo list` ultérieur n'affiche rien et renvoie `0`. Couvert dans `tests/test_cli.py:48-57` et `tests/test_store.py:58-64`. | Couvert |
| 4. Identifiant inconnu sur une liste existante (`todo remove 99`) | `Store.remove()` lève `KeyError(99)` sans appeler `save()` ; `main()` affiche `tâche 99 introuvable` et renvoie `1`, liste inchangée. Couvert dans `tests/test_cli.py:76-86` et `tests/test_store.py:75-81`. | Couvert |
| 5. Identifiant inconnu sur fichier inexistant ou liste vide | `Store.load()` renvoie `[]`, `Store.remove()` lève `KeyError(1)` sans créer le fichier ; `main()` affiche `tâche 1 introuvable` et renvoie `1`. Couvert dans `tests/test_cli.py:64-74` et `tests/test_store.py:71-73`. | Couvert |
| 6. Identifiant invalide ou manquant (`todo remove abc`, `todo remove`) | `remove.add_argument("id", type=int)` (`src/todo/cli.py:18-19`) fait rejeter la commande par `argparse` avant tout accès au store (`stderr`, `SystemExit(2)`). Couvert dans `tests/test_cli.py:89-101`. | Couvert |
| Limite : `add`, `list`, `done` et `TODO_FILE` inchangés | Aucune ligne existante de `add`, `list`, `done`, `load`, `save`, `complete` ou `TODO_FILE` n'est modifiée ; `elif args.cmd == "remove":` est inséré avant le `else:` de `list`. | Respecté |
| Limite : hors périmètre (multi-ID, filtre, confirmation, corbeille, renumérotation) | Aucun comportement hors périmètre introduit. | Respecté |

## Contrôles CI, sécurité et graphe `graphify`

- **Sécurité** : aucune faille de sécurité détectée dans `src/todo/store.py`, `src/todo/cli.py`, `.github/workflows/ci.yml` ni `.graphifyignore`.
- **CI (`.github/workflows/`)** : `origin/main` ne contenait aucun fichier sous `.github/workflows/`. `.github/workflows/ci.yml` est un ajout neuf (conformément à `README.md:5`) et définit bien le job `ci` exécutant `uv run pytest`. Aucun workflow existant n'a été réécrit ni remplacé, et le job `ci` n'est ni retiré ni renommé.
- **Graphe (`graphify-out/graph.json`)** : `git log origin/main..HEAD -- graphify-out/` ne contient qu'un seul commit, `55e0c569c17f1803c484ddeab9f3090492d73d56`, avec le message exact `graphe graphify à jour (ob-graph)` (précédé de `f6a329e` `graphe graphify : fichiers d'ignore (ob-graph)`). Le fichier JSON est valide (50 nœuds, 107 liens), indexe bien `src_todo_store_store_remove` et les nouveaux tests, et n'indexe ni `.venv/`, ni `__pycache__/`, ni `_bmad/`, ni `.agents/`.

## Constats détaillés

Tous les constats ci-dessous sont non bloquants (durcissement CI, robustesse préexistante, conventions de flux CLI, style, documentation et tests complémentaires).

### Décisions ouvertes (`decision-needed`)

- **[F4] [low] Séparation des flux d'erreur (`stdout` pour identifiant inconnu vs `stderr` pour `argparse`)** — `[src/todo/cli.py:18-19]`, `[src/todo/cli.py:37]` *(sources : `blind-hunter+intent-alignment`)*
  - **Problème** : `print(f"tâche {args.id} introuvable")` écrit sur `stdout`, alors que les erreurs de parsing `argparse` écrivent sur `stderr`.
  - **Options** :
    1. Conserver `stdout` pour `tâche <id> introuvable` afin de maintenir une parité exacte avec `todo done <id>` (gelé par les *Boundaries* de la story) et les hypothèses documentées.
    2. Basculer le message d'erreur métier de `remove` vers `stderr`, au prix d'une incohérence de flux avec `todo done`.
  - **Recommandation** : Option 1 — cohérence stricte avec `todo done` et avec la story/note d'architecture. *(Statut : ouvert, aucune décision prise.)*

- **[F5] [low] Gestion par `argparse` (`type=int`) des entiers non positifs (`0`, `-1`) et diagnostics d'usage en anglais** — `[src/todo/cli.py:19]` *(sources : `blind-hunter+intent-alignment`)*
  - **Problème** : `type=int` accepte `0` (retour `1`, `tâche 0 introuvable` sur `stdout`), rejette `-1` comme option inconnue (`SystemExit(2)` sur `stderr` sauf après `--`), et affiche les messages d'usage `argparse` en anglais alors que les messages métier sont en français.
  - **Options** :
    1. Conserver `argparse` `type=int` par défaut pour rester aligné avec `todo done <id>`.
    2. Ajouter un validateur d'entier strictement positif et/ou des messages d'usage francisés sur `remove`, au prix d'une divergence avec `todo done`.
  - **Recommandation** : Option 1 — parité avec `todo done` et simplicité. *(Statut : ouvert, aucune décision prise.)*

### Améliorations recommandées (`patch` — non bloquantes)

- **[F3] [medium] Durcissement et hygiène du workflow CI** — `[.github/workflows/ci.yml:1-11]` *(source : `blind-hunter`)*
  - **Problème** : `.github/workflows/ci.yml` omet `permissions: { contents: read }`, un bloc `concurrency` (provoquant des exécutions en double sur les PR de la même branche via `push` + `pull_request`), `timeout-minutes` sur le job `ci`, l'option `--frozen` sur `uv run pytest` malgré la présence de `uv.lock`, et l'épinglage des actions par SHA de commit (`@v4`, `@v6`).
- **[F7] [low] Descriptions `help` absentes sur le sous-parseur `remove` et l'argument `id`** — `[src/todo/cli.py:18-19]` *(source : `blind-hunter`)*
  - **Problème** : `todo --help` et `todo remove --help` n'affichent pas de texte d'aide pour la sous-commande `remove` ni son argument `id` (style minimal identique à `add`/`list`/`done`).
- **[F8] [low] Absence de docstring sur `Store.remove()`** — `[src/todo/store.py:46-53]` *(source : `blind-hunter`)*
  - **Problème** : la méthode ne documente pas sa valeur de retour (`Task`), la levée de `KeyError(task_id)` ni la garantie de non-écriture disque lorsque l'identifiant est introuvable.
- **[F9] [low] Couverture de tests complémentaires et précision des assertions** — `[tests/test_cli.py:18-101]`, `[tests/test_store.py:29-81]` *(sources : `blind-hunter+intent-alignment`)*
  - **Problème** : des tests supplémentaires renforceraient la suite : (a) suppression d'une tâche médiane sur 3+ tâches suivie d'un `add` vérifiant l'absence de renumérotation, (b) rejet multi-ID (`todo remove 1 2`) et cas `0`/`-1`, (c) côté `test_store.py`, liste vide existante `[]`, vérification de l'argument de `KeyError` et de la non-réécriture du fichier en cas d'échec, (d) assertions exactes sur `stdout`/`stderr`, repli par défaut `todo.json` sans `TODO_FILE`, et test fumée via le point d'entrée console `todo`.
- **[F10] [low] `README.md` non mis à jour pour `todo remove <id>`** — `[README.md:13-25]` *(source : `blind-hunter`)*
  - **Problème** : la section `Utiliser` ne mentionne pas `uv run todo remove 1` et `todo remove <id>` figure encore dans `Idées d'issues`.

### Constats différés (`defer` — préexistants ou hors portée de la modification)

- **[F1] [medium] Écriture non atomique et absence de verrouillage fichier dans `Store.remove()`** — `[src/todo/store.py:46-52]` *(sources : `blind-hunter+edge-case-hunter`)* — Différé : architecture de persistance préexistante (`Path.write_text()` dans `Store.save()`), partagée avec `add` et `complete` et explicitement acceptée dans la note d'architecture pour une CLI locale mono-processus.
- **[F2] [medium] `JSONDecodeError` / `OSError` non interceptées sur `TODO_FILE` vide (0 octet), corrompu, dossier ou non inscriptible** — `[src/todo/cli.py:34-38]`, `[src/todo/store.py:19-22]` *(sources : `edge-case-hunter+intent-alignment`)* — Différé : comportement préexistant de `Store.load()`/`Store.save()` commun à toutes les commandes (`add`, `list`, `done`, `remove`).
- **[F6] [low] Branchement `list` via `else:` implicite dans `main()`** — `[src/todo/cli.py:40-42]` *(source : `blind-hunter`)* — Différé : structure de dispatch préexistante sur `origin/main`, sans défaut fonctionnel avec les 4 sous-commandes actuelles.
- **[F11] [low] Légère dérive chronologique et de métadonnées dans les artefacts BMAD** — `[_bmad-output/backlog/story-todo-remove-architecture.md:40,44,126]`, `[_bmad-output/backlog/story-todo-remove-plan.md:4,40-67]`, `[_bmad-output/backlog/story-todo-remove.md:2]` *(source : `blind-hunter`)* — Différé : artefacts de processus (dont le fichier ticket) sans impact sur le code ni la CI (`.graphifyignore` ajouté ultérieurement par `ob-graph` ; `id: 1`/`ticket: 1` BMAD local vs Issue `#2` GitHub).

## Annexe — Constats rejetés (`Rejected`)

- **R5 (`blind-hunter`, `low`) — Duplication du bloc `try / except KeyError` entre `done` et `remove`** (`src/todo/cli.py:26-39`) : rejeté car l'extraction d'un helper toucherait la branche `done` (gelée par les *Boundaries*) et ajouterait de l'indirection inutile dans un module de 47 lignes.
- **R14 (`blind-hunter`, `false`) — Fichiers CI/graphify/BMAD hors périmètre, `.graphifyignore` incomplet et `graphify-out/graph.json` non mis à jour** (`.graphifyignore`, `graphify-out/graph.json`) : réfuté — `README.md:5` exige explicitement l'ajout de la CI, de BMAD et du graphe sur la première PR ; le commit `55e0c56` (`ob-graph`) a bien mis à jour `graphify-out/graph.json` avec `src_todo_store_store_remove` et tous les nouveaux tests (simplement exclu du diff transmis aux lentilles pour sa taille) ; et `graphify-out/graph.json` n'indexe ni `.venv/` ni `__pycache__/`.
- **R17 (`edge-case-hunter`, `low`) — Passage d'un booléen `True`/`False` à `Store.remove()`** (`src/todo/store.py:46-49`) : rejeté car inatteignable via la CLI (`argparse` `type=int` retourne toujours un `int`), suppose de violer l'annotation `task_id: int`, et ajouter une garde dynamique créerait une complexité défensive superflue.
- **R18 (`edge-case-hunter`, `false`) — Doublons d'identifiants dans le fichier JSON** (`src/todo/store.py:48-52`) : réfuté car l'invariant de `Store.add()` (`src/todo/store.py:32`, `max(..., default=0) + 1`) empêche la création d'identifiants dupliqués.
- **R23 (`intent-alignment`, `false`) — Non-régression de `add`/`list`/`done` reposant sur la suite existante** (`tests/test_cli.py`) : réfuté — observation descriptive et non défaut ; le code existant est intact et déjà testé.
- **R24 (`intent-alignment`, `false`) — Présence de fichiers CI, `.gitignore`, `.graphifyignore` et `_bmad-output/` dans le diff** : réfuté par `README.md:5` et les conventions du workflow de l'équipe.

## Bloc de transmission (`no-code` handoff)

- **Base comparée (`origin/main`)** : `442991a7203365cd3d7160b725102d90e63ee51b`
- **Commit relu (`HEAD`)** : `55e0c569c17f1803c484ddeab9f3090492d73d56`
- **Note** : revue réalisée par inspection statique uniquement ; aucun test ni correctif n'a été exécuté. Les points ci-dessous sont des améliorations non bloquantes optionnelles.

### Points `patch` (améliorations optionnelles)

1. **F3 — Durcir `.github/workflows/ci.yml`**
   - **Constat** : `.github/workflows/ci.yml:1-11` omet `permissions: { contents: read }`, `concurrency`, `timeout-minutes`, `--frozen` sur `uv run pytest`, et l'épinglage par SHA des actions.
   - **Fichier touché** : `.github/workflows/ci.yml` (en conservant impérativement le nom de job `ci`).
   - **Résultat attendu** : le workflow limite `GITHUB_TOKEN` à `contents: read`, borne la durée du job `ci` (`timeout-minutes`), annule les exécutions redondantes sur une même branche/PR (`concurrency`), et exécute `uv run --frozen pytest`.
   - **Vérification** : valider le YAML et exécuter `uv run --frozen pytest` localement puis sur GitHub Actions.

2. **F7 — Ajouter des descriptions `help` sur `remove` et `id`**
   - **Constat** : `src/todo/cli.py:18-19` ne définit pas `help=` sur le sous-parseur `remove` ni sur l'argument `id`.
   - **Symbole touché** : `main()` dans `src/todo/cli.py`.
   - **Résultat attendu** : `todo --help` et `todo remove --help` affichent une description concise sans changer la signature ni les codes de retour.
   - **Vérification** : vérifier `uv run todo --help`, `uv run todo remove --help` et `uv run pytest`.

3. **F8 — Documenter `Store.remove()`**
   - **Constat** : `src/todo/store.py:46-53` n'a pas de docstring.
   - **Symbole touché** : `Store.remove` dans `src/todo/store.py`.
   - **Résultat attendu** : une courte docstring précisant le retour (`Task`), la levée de `KeyError(task_id)` et l'absence d'écriture disque lorsque la tâche est introuvable.
   - **Vérification** : relecture et `uv run pytest`.

4. **F9 — Enrichir les tests de cas limites**
   - **Constat** : `tests/test_cli.py:18-101` et `tests/test_store.py:29-81` ne couvrent pas encore la suppression d'une tâche médiane suivie d'un `add`, le rejet de `todo remove 1 2`, les cas `0`/`-1`, le fichier existant `[]` côté `test_store.py` (avec argument `KeyError` et non-réécriture), le repli par défaut `todo.json`, ni un appel via le point d'entrée console `todo`.
   - **Fichiers touchés** : `tests/test_cli.py`, `tests/test_store.py`.
   - **Résultat attendu** : chaque scénario ci-dessus est testé avec assertions précises sur les sorties et l'état du fichier.
   - **Vérification** : exécuter `uv run pytest`.

5. **F10 — Mettre à jour `README.md`**
   - **Constat** : `README.md:13-25` omet `uv run todo remove 1` dans `Utiliser` et garde l'item dans `Idées d'issues`.
   - **Fichier touché** : `README.md`.
   - **Résultat attendu** : `Utiliser` documente `uv run todo remove 1` et la ligne correspondante est retirée de `Idées d'issues`.
   - **Vérification** : relecture de `README.md`.

### Points `decision-needed` (non résolus — ne pas modifier sans décision humaine)

- **F4** (`src/todo/cli.py:18-19,37`) : conservation de `stdout` pour `tâche <id> introuvable` (parité `todo done`) vs bascule sur `stderr`.
- **F5** (`src/todo/cli.py:19`) : conservation de `argparse` `type=int` (parité `todo done`) vs validation stricte d'entier `> 0` / messages d'usage en français.

### Points `defer` (hors périmètre de cette PR — ne pas modifier ici)

- **F1** (`src/todo/store.py:46-52`) : écriture atomique et verrouillage fichier dans `Store` (préexistant, accepté en architecture).
- **F2** (`src/todo/cli.py:34-38`, `src/todo/store.py:19-22`) : gestion de JSON mal formé / fichier 0 octet / `OSError` (préexistant dans `Store.load()`/`Store.save()`).
- **F6** (`src/todo/cli.py:40-42`) : `else:` implicite pour `list` dans `main()` (préexistant sur `origin/main`).
- **F11** (`_bmad-output/backlog/story-todo-remove*.md`) : légère dérive chronologique et de métadonnées dans les artefacts de processus BMAD.

## Conclusion

L'implémentation de `todo remove <id>` dans `src/todo/store.py` et `src/todo/cli.py` est propre, minimale et conforme à tous les critères et limites de la story, sans régression sur `add`/`list`/`done`/`TODO_FILE`, sans faille de sécurité, sans atteinte à la CI et avec un graphe `graphify` mis à jour par `ob-graph` (`55e0c56`) : **rien de bloquant**.

Bloquant : non
