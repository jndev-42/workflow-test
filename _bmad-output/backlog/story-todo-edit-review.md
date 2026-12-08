# Rapport de revue — `story-todo-edit`

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-7`
- **Issue** : `#7`
- **Story** : `_bmad-output/backlog/story-todo-edit.md`
- **Base comparée (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Commit relu (`HEAD`)** : `033cbeb51b90db4a0020cfa02988f304a461d903`
- **Mode de revue** : `bmad-code-review` en mode `no-code` (`workflow.fixes=handoff`, `workflow.interactive=false`) — inspection statique seule, sans exécution de tests ni modification du code ou du plan.

## Hypothèses retenues (mode sans questions)

1. Le commit d'outillage `b4ea405` (« BMAD mis à jour … (ob-bmad) ») représente 10 670 lignes sur 161 fichiers exclusivement sous `.agents/` et `_bmad/` (vérifié par `git show --name-status b4ea405 -- ':(exclude).agents' ':(exclude)_bmad'` vide et `git log b4ea405..HEAD -- .agents _bmad` vide). Il a été contrôlé séparément et exclu du diff soumis aux 4 lentilles (`724` lignes sur `10` fichiers applicatifs/tests/doc/artefacts BMAD).
2. Conformément aux instructions de rôle Reviewer (`no-code`), aucun fichier du dépôt n'est modifié en dehors de ce rapport (`_bmad-output/backlog/story-todo-edit-plan.md` et `_bmad-output/deferred-work.md` n'ont pas été édités ; l'ensemble des constats et du bloc de reprise est consigné ici).
3. Aucun test ni outil de build n'a été exécuté durant cette revue (le verdict d'exécution relève de QA).

## Contrôles de garde (CI, graphe et périmètre)

- **CI (`.github/workflows/`)** : `git diff origin/main...HEAD -- .github/workflows/` vide. Le fichier `.github/workflows/ci.yml` et le job `ci` sont intacts. **OK.**
- **Graphe (`graphify-out/`)** : `git log origin/main..HEAD -- graphify-out/` et `git diff origin/main...HEAD -- graphify-out/` vides. Aucun commit hors `ob-graph` n'a modifié `graphify-out/graph.json`. **OK** (le graphe pourra être rafraîchi via `ob-graph`, constat `F12` non bloquant).
- **Sécurité** : aucune faille de sécurité détectée dans les changements introduits (`src/todo/store.py`, `src/todo/cli.py`). **OK.**

## Vérification des critères et limites de la story

| Critère / Limite | Statut | Vérification par inspection |
| --- | --- | --- |
| 1. Renommage d'une tâche non terminée | Couvert | `Store.edit` (`src/todo/store.py:55-66`) mute `task.title` en place, conserve `id`, `done` et les autres tâches ; `cli.py:52,56` affiche `<id> <titre>` et retourne `0`. Couvert dans `tests/test_store.py:84-99`, `tests/test_cli.py:104-120`, `tests/test_qa_todo_edit.py:6-21`. |
| 2. Renommage d'une tâche déjà terminée | Couvert | `Store.edit` ne touche pas `task.done` ; `todo list` conserve `[x]`. Couvert dans `tests/test_store.py:102-113`, `tests/test_cli.py:123-137`, `tests/test_qa_todo_edit.py:24-36`. |
| 3. Normalisation des espaces début/fin | Couvert | `title = title.strip()` (`src/todo/store.py:57`) avant enregistrement et retour. Couvert dans `tests/test_store.py:116-122`, `tests/test_cli.py:140-149`, `tests/test_qa_todo_edit.py:39-48`. |
| 4. Identifiant inconnu sur liste existante | Couvert | `Store.edit` lève `KeyError(task_id)` sans appeler `save()` ; `cli.py:46-48` affiche `tâche <id> introuvable` et retourne `1`. Couvert dans `tests/test_store.py:150-155`, `tests/test_cli.py:166-175`, `tests/test_qa_todo_edit.py:51-61`. |
| 5. Identifiant inconnu sur fichier inexistant ou liste vide | Couvert | `Store.load()` retourne `[]` sans créer le fichier ; `Store.edit` lève `KeyError(task_id)` sans appeler `save()` ; `cli.py` affiche `tâche 1 introuvable` et retourne `1`. Couvert dans `tests/test_store.py:141-148`, `tests/test_cli.py:152-165`, `tests/test_qa_todo_edit.py:64-79`. |
| 6. Nouveau titre vide ou espaces uniquement | Couvert | `Store.edit` lève `ValueError("le titre est vide")` avant `load()`/`save()` ; `cli.py:49-51` affiche `le titre est vide` et retourne `1`. Couvert dans `tests/test_store.py:125-138`, `tests/test_cli.py:178-188`, `tests/test_qa_todo_edit.py:82-93`. |
| 7. Arguments invalides ou manquants | Couvert | `argparse` (`id` avec `type=int` et `title` positionnel, `cli.py:20-22`) rejette les arguments invalides/manquants/surnuméraires sur `stderr` avec `SystemExit(2)` sans modifier la liste. Couvert dans `tests/test_cli.py:191-208`, `tests/test_qa_todo_edit.py:96-114`. |
| Limite : `add`, `list`, `done`, `remove` inchangés | Respectée | Aucune ligne modifiée dans les branches existantes de `src/todo/cli.py` et `src/todo/store.py` ; `elif args.cmd == "edit":` est placé avant le `else:` de `list`. |
| Limite : `TODO_FILE` (défaut `todo.json`) inchangé | Respectée | `src/todo/cli.py:25` inchangé. |
| Limite : hors périmètre (état, éditeur, batch, historique, ordre) | Respectée | Aucune fonctionnalité hors périmètre introduite. |

**Critères de la story non couverts** : aucun.

---

## Synthèse `bmad-code-review`

> **Code review complete.** 0 `decision-needed`, 5 `patch`, 7 `defer`, 2 rejected.

Lentilles exécutées : `blind-hunter`, `edge-case-hunter`, `verification-gap` (aucun écart de vérification signalé), `intent-alignment`. Aucune lentille en échec.

## Constats détaillés

### `decision-needed` (0)

Aucun constat nécessitant un arbitrage humain.

### `patch` (5 — non bloquants)

| ID | Gravité | Fichier & ligne | Sources | Problème |
| --- | --- | --- | --- | --- |
| F1 | `medium` | `src/todo/cli.py:49-51` | `blind-hunter+edge-case-hunter` | `except ValueError as exc:` autour de `store.edit(...)` capture aussi `json.JSONDecodeError` et `UnicodeDecodeError` (sous-classes de `ValueError`) levées par `store.load()` sur un fichier JSON corrompu, vide (0 octet) ou invalide en UTF-8, et imprime le message interne du décodeur sur `stdout` comme s'il s'agissait d'une erreur de titre vide. |
| F6 | `low` | `src/todo/store.py:63-64` | `blind-hunter` | `Store.edit` appelle `self.save(tasks)` même lorsque le titre nettoyé est identique à `task.title`, provoquant une réécriture disque et un changement de `mtime` inutiles. |
| F8 | `low` | `tests/test_qa_todo_edit.py:24-114` | `blind-hunter+intent-alignment` | Assertions plus faibles que `tests/test_cli.py` : `test_edit_done_task_preserves_done_state` (ligne 36) ne vérifie ni la tâche `1` ni l'ordre complet ; `test_edit_unknown_id_when_missing_or_empty_file` (lignes 77-79) ne vérifie pas l'intégrité du fichier liste vide ; `test_edit_empty_or_whitespace_title_rejected` (ligne 90) vérifie seulement que la sortie est non vide ; `test_edit_invalid_or_missing_arguments` (lignes 109-111) ne vérifie pas `stderr` et omet le cas d'arguments surnuméraires. *(Note : la langue anglaise par défaut d'`argparse` est préexistante sur toutes les sous-commandes et différée.)* |
| F9 | `low` | `tests/test_store.py:84-155`, `tests/test_cli.py:104-208` | `blind-hunter+intent-alignment` | Cas limites secondaires non couverts par les tests : édition d'un ID non contigu après `remove` et d'une tâche centrale dans une liste de 3 tâches ; repli par défaut sur `todo.json` quand `TODO_FILE` n'est pas défini ; test d'intégration sous-processus de l'entrée `todo` ; ID `0` et `-1` ; titre composé de `\t\n` ; combinaison ID inconnu + titre vide via CLI ; titre commençant par `-` passé après `--` ; fichier JSON de 0 octet ou mal formé. |
| F11 | `low` | `_bmad-output/backlog/story-todo-edit-plan.md:34,69`, `_bmad-output/backlog/story-todo-edit-qa.md:1-19` | `blind-hunter` | Légères divergences de traçabilité dans les artefacts BMAD : `story-todo-edit-plan.md` mentionne ~95 lignes sur 4 fichiers (ligne 34) alors que les lignes 40-45 listent 5 fichiers modifiés (`README.md` inclus) et `26 passed` reflète l'état avant les tests QA ; `story-todo-edit-qa.md` omet le hash du commit testé et le nombre total de tests exécutés. |

### `defer` (7 — préexistants ou hors périmètre)

- [x] **[Review][Defer] F2 (`low`) — Messages d'erreur métier écrits sur `stdout` au lieu de `stderr`** `[src/todo/cli.py:46-51]` — *deferred* : convention préexistante de `todo done` (`cli.py:33`) et `todo remove` (`cli.py:40`), documentée dans `story-todo-edit-architecture.md:19` ; modifier les commandes existantes enfreindrait les limites de la story et ne changer que `edit` introduirait une incohérence.
- [x] **[Review][Defer] F3 (`low`) — Retours à la ligne embarqués (`\n`, `\r`) acceptés dans le titre** `[src/todo/store.py:57-59]` — *deferred* : comportement préexistant partagé avec `Store.add` (`store.py:28-30`), qui applique uniquement `title.strip()` ; durcir la politique de caractères sur toutes les commandes dépasse le périmètre de l'issue `#7`.
- [x] **[Review][Defer] F4 (`low`) — Titres commençant par `-` rejetés par `argparse` sans `--`** `[src/todo/cli.py:22]` — *deferred* : comportement standard préexistant d'`argparse` partagé avec `todo add <titre>`, contournable via `--` et explicitement accepté comme risque résiduel dans `story-todo-edit-architecture.md:133` et `story-todo-edit-plan.md:70`.
- [x] **[Review][Defer] F5 (`low`) — Lecture-modification-écriture non atomique et sans verrou de fichier** `[src/todo/store.py:60-65]` — *deferred* : architecture de persistance préexistante de `Store` commune à `add`, `complete`, `remove` et `edit`, hors périmètre de l'issue `#7`.
- [x] **[Review][Defer] F7 (`low`) — Absence de `help=` sur le sous-parseur `edit` et branche `else:` implicite pour `list`** `[src/todo/cli.py:20-22, 53-55]` — *deferred* : style `argparse` préexistant sur tous les sous-parseurs (`list`, `add`, `done`, `remove`).
- [x] **[Review][Defer] F10 (`low`) — Documentation `README.md` (`--` non mentionné, `todo remove` encore listé en idée)** `[README.md:17, 24]` — *deferred* : la ligne 24 (`todo remove <id>`) est préexistante et l'ajout d'une note sur `--` relève d'un nettoyage documentaire ultérieur.
- [x] **[Review][Defer] F12 (`low`) — Graphe `graphify-out/graph.json` non encore rafraîchi** `[graphify-out/graph.json]` — *deferred* : à rafraîchir uniquement par `ob-graph` (message « graphe graphify à jour (ob-graph) »), jamais manuellement ; aucune atteinte au graphe constatée.

### Annexe `Rejected` (2)

- **R18 (`intent-alignment`, `false`)** : l'ordre de validation titre vide avant recherche d'ID (`todo edit 99 ""` affichant `le titre est vide`) n'est pas un défaut — la story n'impose pas de priorité sur cette combinaison, l'architecture (`story-todo-edit-architecture.md:18`) documente explicitement ce choix pour éviter l'accès disque, et `tests/test_store.py:129-131` le vérifie.
- **R22 (`intent-alignment`, `false`)** : la couverture de non-régression des commandes existantes (`add`, `list`, `done`, `remove`) n'est pas manquante — les tests préexistants dans `tests/test_store.py:6-82` et `tests/test_cli.py:6-102` sont intacts et exécutés par `uv run pytest`.

---

## Bloc de reprise (`handoff`) pour correctifs optionnels

- **Base (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Commit relu (`HEAD`)** : `033cbeb51b90db4a0020cfa02988f304a461d903`
- **Note** : aucun test n'a été exécuté lors de cette revue ; toute modification ultérieure devra être validée par `uv run pytest`.

### Correctifs (`patch`)

1. **F1 (`medium`) — Ne pas capturer `json.JSONDecodeError` / `UnicodeDecodeError` comme erreur de titre vide**
   - **Constat** : dans `src/todo/cli.py:44-51`, `except ValueError as exc:` intercepte toute sous-classe de `ValueError`, dont `json.JSONDecodeError` et `UnicodeDecodeError` levées par `Store.load()` (`src/todo/store.py:22`) sur un fichier JSON de 0 octet, corrompu ou non-UTF-8. Le programme imprime alors le message brut du parseur JSON sur `stdout` au lieu de distinguer erreur de persistance et erreur de validation du titre.
   - **Fichiers / symboles** : `src/todo/cli.py` (`main`), `tests/test_cli.py`.
   - **Résultat attendu** : seule l'erreur de validation de titre levée par `Store.edit` est interceptée et affichée comme erreur métier `ValueError` ; une erreur de décodage JSON ou UTF-8 (`json.JSONDecodeError`, `UnicodeDecodeError`) se propage comme pour `add`, `list`, `done` et `remove` (ou est traitée explicitement comme erreur de lecture du fichier).
   - **Vérification** : ajouter un test CLI avec un fichier `TODO_FILE` vide (0 octet) ou contenant `"{invalid"` et vérifier que `main(["edit", "1", "titre"])` ne confond pas l'erreur de décodage avec une erreur de titre vide, puis lancer `uv run pytest`.

2. **F6 (`low`) — Éviter la réécriture disque lors d'un renommage sans changement effectif**
   - **Constat** : dans `src/todo/store.py:63-65`, `self.save(tasks)` est appelé même lorsque `task.title == title`.
   - **Fichiers / symboles** : `src/todo/store.py` (`Store.edit`), `tests/test_store.py`.
   - **Résultat attendu** : si le titre nettoyé est déjà égal à `task.title`, `Store.edit` retourne la tâche sans réécrire le fichier JSON.
   - **Vérification** : vérifier par test unitaire que `store.edit(1, "acheter du pain")` (ou `"  acheter du pain  "`) retourne la tâche inchangée sans invoquer d'écriture superflue, puis lancer `uv run pytest`.

3. **F8 (`low`) — Renforcer les assertions dans `tests/test_qa_todo_edit.py`**
   - **Constat** : `tests/test_qa_todo_edit.py` vérifie moins strictement certains critères que `tests/test_cli.py` (lignes 36, 77-79, 90, 109-111).
   - **Fichiers / symboles** : `tests/test_qa_todo_edit.py` (`test_edit_done_task_preserves_done_state`, `test_edit_unknown_id_when_missing_or_empty_file`, `test_edit_empty_or_whitespace_title_rejected`, `test_edit_invalid_or_missing_arguments`).
   - **Résultat attendu** : vérifier la liste complète et l'ordre dans `test_edit_done_task_preserves_done_state`, l'intégrité du fichier liste vide dans `test_edit_unknown_id_when_missing_or_empty_file`, la mention explicite du titre vide dans `test_edit_empty_or_whitespace_title_rejected`, et un message d'erreur non vide sur `stderr` (plus le cas d'arguments surnuméraires) dans `test_edit_invalid_or_missing_arguments`.
   - **Vérification** : exécuter `uv run pytest tests/test_qa_todo_edit.py`.

4. **F9 (`low`) — Compléter les tests sur cas limites secondaires**
   - **Constat** : les tests positifs utilisent tous des IDs contigus `1` et `2`, `TODO_FILE` est toujours défini et aucun test n'invoque le script `todo` en sous-processus.
   - **Fichiers / symboles** : `tests/test_store.py`, `tests/test_cli.py`.
   - **Résultat attendu** : couvrir l'édition d'un ID non contigu (après `remove`), l'édition de la tâche centrale d'une liste de 3 tâches, le repli sur `todo.json` quand `TODO_FILE` est absent, les titres `"\t\n"` et `-- -urgent`, les IDs `0`/`-1`, la combinaison ID inconnu + titre vide via CLI et un test rapide du point d'entrée `todo` en sous-processus.
   - **Vérification** : exécuter `uv run pytest`.

5. **F11 (`low`) — Harmoniser les métadonnées des artefacts BMAD**
   - **Constat** : `_bmad-output/backlog/story-todo-edit-plan.md` mentionne 4 fichiers / ~95 lignes et `26 passed`, et `_bmad-output/backlog/story-todo-edit-qa.md` omet le hash de commit testé et le nombre total de tests.
   - **Fichiers / symboles** : `_bmad-output/backlog/story-todo-edit-plan.md`, `_bmad-output/backlog/story-todo-edit-qa.md`.
   - **Résultat attendu** : aligner le décompte de fichiers/tests si ces documents sont mis à jour et ajouter le hash de commit et le nombre de tests dans le rapport QA.
   - **Vérification** : relecture directe des deux fichiers Markdown.

### Non résolus (`decision-needed`)

Aucun.

### Différés (`defer` — ne pas traiter dans cette boucle)

- **F2** (`src/todo/cli.py:46-51`) : erreurs métier sur `stdout` (parité intentionnelle avec `done`/`remove`).
- **F3** (`src/todo/store.py:57-59`) : retours à la ligne embarqués dans les titres (parité avec `Store.add`).
- **F4** (`src/todo/cli.py:22`) : titres commençant par `-` sans `--` (risque résiduel accepté, parité avec `todo add`).
- **F5** (`src/todo/store.py:60-65`) : absence de verrouillage/écriture atomique (architecture préexistante de `Store`).
- **F7** (`src/todo/cli.py:20-22, 53-55`) : `help=` absent et `else:` pour `list` (style préexistant).
- **F10** (`README.md:17, 24`) : nettoyage mineur de la documentation (`todo remove` préexistant, note `--`).
- **F12** (`graphify-out/graph.json`) : rafraîchissement du graphe à effectuer uniquement via `ob-graph`.

---

## Conclusion

Tous les critères d'acceptation et toutes les limites de la story `_bmad-output/backlog/story-todo-edit.md` sont respectés, aucune faille de sécurité ni régression manifeste n'est constatée, et la CI ainsi que le graphe `graphify-out/graph.json` sont intacts. Les constats relevés (dont `F1` sur la capture trop large de `ValueError` face à un JSON corrompu ou de 0 octet) sont non bloquants et documentés pour la PR : **rien de bloquant**.

Bloquant : non
