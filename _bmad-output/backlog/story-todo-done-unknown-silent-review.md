# Rapport de revue — `story-todo-done-unknown-silent` (Issue #5)

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-5`
- **Story** : `_bmad-output/backlog/story-todo-done-unknown-silent.md`
- **Plan** : `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md`
- **Commit relu** : `dd5ae871b41cbb8c57c29e0a6649f3f5ac26ab23` (passe 2 ; commits ajoutés depuis la passe 1 `33b0344` : `16e9e5e`, `56095df`, `dd5ae87`)
- **Base de comparaison (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Mode de revue** : `bmad-code-review` en mode `no-code` (inspection statique uniquement, sans modification de code ni exécution de tests/build), mode sans questions.
- **Lentilles exécutées** : `blind-hunter`, `edge-case-hunter`, `verification-gap`, `intent-alignment` (toutes terminées sans échec).

## Hypothèses retenues (mode sans questions)

- Le commit `7618427` (`BMAD mis à jour ... (ob-bmad)`) ne modifie aucun fichier hors `.agents/` et `_bmad/` (vérifié via `git diff-tree`) ; ces deux répertoires, le rapport de revue précédent (`_bmad-output/backlog/story-todo-done-unknown-silent-review.md`) ainsi que le fichier généré `graphify-out/graph.json` (vérifié séparément) ont été exclus du diff transmis aux 4 lentilles (`7` fichiers applicatifs/tests/doc/artefacts analysés, `+397 / -2` lignes).
- Conformément aux règles de Reviewer (`no-code`, aucun fichier modifié hors de ce rapport), les constats n'ont pas été ajoutés dans `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md` ni dans `_bmad-output/deferred-work.md` ; tout le détail actionnable figure directement dans ce rapport.
- Aucune commande de test ni de build n'a été exécutée par Reviewer ; les constats d'échec de `uv run pytest` reposent sur l'inspection directe du code (`src/todo/cli.py:29-30`, `tests/test_cli.py:13-15`, `.github/workflows/ci.yml:11`) et les rapports Dev/QA présents sur la branche.

## Évolution depuis la passe 1 (`33b0344` → `dd5ae87`)

- **Points non bloquants de la passe 1 traités dans `dd5ae87`** : durcissement des assertions de `tests/test_cli_done_silent.py` (contrôle de type `int` sur `SystemExit.code`, entrées invalides supplémentaires `1.5`/`""`/arguments en trop, vérification `st_mtime_ns` et espion `Store.save`, vérifications complètes du second appel `done 1`), documentation de l'asymétrie `done`/`remove` dans `README.md:19-22`, et exécution d'`ob-graph` (`56095df`).
- **Point bloquant inchangé** : le constat **`F1`** (contradiction directe entre `src/todo/cli.py:29-30` et `tests/test_cli.py:13-15`) n'a toujours pas été arbitré ni résolu ; `uv run pytest` et le job CI `ci` continuent d'échouer de façon déterministe.

## Synthèse `bmad-code-review`

> **Code review complete.** `1` `decision-needed`, `5` `patch`, `5` `defer`, `1` rejected.

## Vérifications CI, graphe et sécurité

- **Sécurité** : aucune faille détectée dans le diff.
- **CI (`.github/workflows/`)** : aucun fichier de workflow n'a été modifié (`git diff origin/main...HEAD -- .github/workflows/` vide ; le job `ci` est intact). En revanche, le job `ci` (`run: uv run pytest` dans `.github/workflows/ci.yml:11`) échoue en raison de la régression sur `tests/test_cli.py::test_done_unknown_returns_1` (constat `F1`).
- **Graphe (`graphify-out/graph.json`)** : seul commit touchant `graphify-out/` sur la branche : `56095df918c5a4476d1d6734df4aa8e9b17a5d5d` (`graphe graphify à jour (ob-graph)`), conforme à la règle `ob-graph` (aucune édition manuelle). Ce commit précède toutefois `dd5ae87`, laissant quelques numéros de ligne et l'import `Store` obsolètes pour `tests/test_cli_done_silent.py` (`F8`, différé pour le prochain passage d'`ob-graph`).

---

## Constats

### 1. Décision requise (`decision-needed`) — Bloquant

#### F1 — Contradiction non résolue entre `src/todo/cli.py:29-30` et `tests/test_cli.py:13-15` (régression cassant `uv run pytest` et la CI)
- **Gravité** : `high` (**bloquant — régression manifeste**)
- **Fichiers / lignes** : `src/todo/cli.py:26-31`, `tests/test_cli.py:13-15`, `tests/test_cli_done_silent.py:33-43`, `.github/workflows/ci.yml:11`
- **Sources** : `blind-hunter` + `edge-case-hunter` + `verification-gap` + `intent-alignment` (`R1`, `R12`, `R14`, `R15`)
- **Statut** : ouvert (aucune décision prise)
- **Problème** : Dans `src/todo/cli.py:29-30`, le remplacement de `print(f"tâche {args.id} introuvable")` + `return 1` par `return 0` sur `KeyError` implémente le critère 2 de la story mais provoque une régression manifeste sur le test préexistant `tests/test_cli.py::test_done_unknown_returns_1` (`assert main(["done", "3"]) == 1`). Or la section *Constraints* de la story interdit explicitement de modifier `tests/test_cli.py`. La suite de tests contient ainsi deux assertions mutuellement exclusives sur exactement le même appel `main(["done", "3"])` avec fichier absent (`tests/test_cli.py:15` attend `1` vs `tests/test_cli_done_silent.py:39` attend `0`), ce qui fait échouer `uv run pytest` (`AssertionError: assert 0 == 1`) ainsi que le job CI `ci` (`.github/workflows/ci.yml:11`).
- **Options** :
  - **Option A (recommandée)** : Lever la contrainte d'immuabilité sur `tests/test_cli.py` et mettre à jour ou supprimer `tests/test_cli.py::test_done_unknown_returns_1` afin qu'il reflète le nouveau contrat (`main(["done", "3"]) == 0`, sortie vide, aucun fichier créé — déjà couvert par `tests/test_cli_done_silent.py:33-43`). Recommandée car l'objet de l'issue `#5` est de modifier ce comportement précis, ce qui rend l'ancien test obsolète.
  - **Option B** : Rétablir `print(f"tâche {args.id} introuvable")` et `return 1` dans `src/todo/cli.py:29-30` pour garder `tests/test_cli.py` intact et vert, puis abandonner ou reformuler l'issue `#5` (par exemple derrière une option explicite comme `--ignore-missing`).

---

### 2. Correctifs recommandés (`patch`) — Non bloquants

#### F2 — Assertions d'erreur permissives (`or` au lieu de `and`, `!= 0` au lieu de `== 2`) dans `test_done_invalid_or_missing_id`
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `tests/test_cli_done_silent.py:109-116`
- **Source** : `blind-hunter` (`R5`)
- **Problème** : La ligne `113` utilise `assert "usage:" in err_lower or "error:" in err_lower` (qui laisse passer l'absence d'un des deux marqueurs standard `argparse`) et la ligne `109` vérifie `!= 0` au lieu de `== 2` (code d'erreur d'usage `argparse`), sans espionner `Store.save`.
- **Correctif** : Rester strict avec `and` (`"usage:" in err_lower and "error:" in err_lower`) et `exc_info.value.code == 2` (et espionner `Store.save` par cohérence avec les autres tests).

#### F3 — Lambda d'espionnage `Store.save` dupliquée retournant un tuple `(None, None)` et fixtures mono-tâche uniquement
- **Gravité** : `low` (non bloquant)
- **Fichiers / lignes** : `tests/test_cli_done_silent.py:17-19`, `tests/test_cli_done_silent.py:57-59`, `tests/test_cli_done_silent.py:70-89`
- **Source** : `blind-hunter` (`R6`)
- **Problème** : La lambda dupliquée `lambda self, tasks: (save_calls.append(tasks), orig_save(self, tasks))` renvoie un tuple `(None, None)` au lieu de `None` (signature de `Store.save`). De plus, toutes les fixtures n'insèrent qu'une seule tâche et ne vérifient pas que les tâches voisines restent intactes sur une liste multi-tâches.
- **Correctif** : Extraire un petit helper local retournant `orig_save(self, tasks)` (`None`) et ajouter au moins un cas avec plusieurs tâches (terminée et non terminée).

#### F4 — Absence de couverture de tests pour les identifiants entiers non positifs (`0`, `-1`)
- **Gravité** : `low` (non bloquant)
- **Fichiers / lignes** : `src/todo/cli.py:17`, `tests/test_cli_done_silent.py:92-118`
- **Sources** : `blind-hunter` + `intent-alignment` (`R2`, `R18`)
- **Problème** : `argparse` (`type=int`) accepte `0` et les entiers négatifs (ex. `-1`), qui déclenchent `KeyError` dans `Store.complete()` et réussissent en silence conformément à l'hypothèse de la story (« identifiant entier valide absent de la liste »), mais aucun test dans `tests/test_cli_done_silent.py` ne verrouille ce cas limite.
- **Correctif** : Ajouter une vérification pour `["done", "0"]` et `["done", "-1"]` (code `0`, sorties vides, fichier inchangé).

#### F6 — `README.md` : note comportementale incomplète et ligne obsolète `- todo remove <id>` conservée dans les idées d'issues
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `README.md:19-26`
- **Source** : `blind-hunter` (`R9`)
- **Problème** : La ligne `22` documente le succès silencieux (`0`) de `todo done <id>` sans préciser qu'aucun fichier n'est créé ni modifié, et la ligne `26` conserve `- todo remove <id> supprime une tâche.` sous `## Idées d'issues pour tester le workflow` alors que la ligne `19` vient d'ajouter `uv run todo remove 1` dans `## Utiliser`.
- **Correctif** : Préciser « sans créer ni modifier le fichier de tâches » à la ligne `22` et retirer l'entrée obsolète `- todo remove <id>` de la ligne `26`.

#### F7 — Artefacts BMAD (`plan`, `architecture`, `qa`) désynchronisés après le commit `dd5ae87`
- **Gravité** : `low` (non bloquant)
- **Fichiers / lignes** : `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md:4,11-14,36,43-49,63-67`, `_bmad-output/backlog/story-todo-done-unknown-silent-architecture.md:49-55`, `_bmad-output/backlog/story-todo-done-unknown-silent-qa.md:3-10`
- **Source** : `blind-hunter` (`R10`)
- **Problème** : Le plan et la note d'architecture ne mentionnent pas `README.md` (modifié dans `dd5ae87`), le plan laisse `review_loop_iteration: 0` / `lenses_ran: []` / `Review: none` et `ticket: 2` sans mentionner `#5`, et le rapport QA précède `dd5ae87` tout en omettant le SHA testé, le décompte `1 failed, 19 passed` et des lignes dédiées `Constraints` / `Boundaries`.
- **Correctif** : Mettre à jour les artefacts de suivi (notamment le rapport QA lors de sa prochaine exécution après résolution de `F1`).

---

### 3. Différés (`defer`) — Non bloquants

- **F5** (`low`, `blind-hunter`, `src/todo/cli.py:16-19`) — Aide CLI (`--help`) muette sur l'asymétrie `done`/`remove`. *Différé* : préexistant sur les 4 sous-parseurs de `src/todo/cli.py:13-19` sur `origin/main` ; l'asymétrie est désormais documentée dans `README.md:22`.
- **F8** (`low`, `blind-hunter` + `edge-case-hunter`, `graphify-out/graph.json:1`, `tests/test_cli_done_silent.py:4,7,33,46,70,92`) — Graphe `graphify-out/graph.json` désynchronisé pour `tests/test_cli_done_silent.py` après `dd5ae87` (anciens numéros de ligne `L6`/`L23`/`L36`/`L51`/`L68` et absence du lien `imports_from` vers `src_todo_store`). *Différé* : ne doit jamais être modifié manuellement ; sera régénéré automatiquement par `ob-graph` lors de l'étape dédiée.
- **F9** (`low`, `blind-hunter` + `intent-alignment`, `tests/test_cli_done_silent.py:7-118`, `src/todo/cli.py:22`) — Repli par défaut sur `todo.json` (quand `TODO_FILE` est absent) et frontière `todo remove <inconnu>` non exercés dans `tests/test_cli_done_silent.py`. *Différé* : préexistant (`src/todo/cli.py:22` et `32-38` inchangés ; `tests/test_cli.py` n'a jamais testé `TODO_FILE` absent et couvre déjà `todo remove`).
- **F10** (`low`, `blind-hunter` + `intent-alignment`, `tests/test_cli_done_silent.py:7-118`, `src/todo/cli.py:45-46`, `pyproject.toml:9`) — Tests CLI exécutés uniquement en mémoire via `todo.cli.main(argv)` sans sous-processus sur la commande `todo`. *Différé* : convention préexistante du dépôt (`tests/test_cli.py` utilise la même approche ; `pyproject.toml:9` et `src/todo/cli.py:45-46` sont inchangés).
- **F11** (`low`, `blind-hunter`, `_bmad-output/backlog/story-todo-done-unknown-silent.md:9,68,73`) — Frontmatter `hitl: false` dans la story alors que ses notes demandent un arbitrage humain. *Différé* : touche un fichier de ticket (routage `defer` selon `bmad-code-review`).

---

### 4. Annexe — Constats rejetés (`Rejected`)

- **R19** (`false`, `intent-alignment`, `README.md:19-22`, `_bmad-output/backlog/story-todo-done-unknown-silent*.md`) — *Modification de `README.md` et ajout de documents sous `_bmad-output/backlog/` hors surfaces nommées dans l'intention* : réfuté ; les documents `_bmad-output/backlog/*.md` sont les livrables requis des étapes Spec, Architect, Dev et QA du workflow BMAD, et la mise à jour de `README.md` répond à la note d'architecture (`story-todo-done-unknown-silent-architecture.md:97`) ainsi qu'au constat `F8` de la passe 1 sans enfreindre aucune limite de la story.

---

## Couverture des critères et limites de la story

| Élément de la story | Statut | Détail |
| --- | --- | --- |
| Critère 1 — Identifiant inconnu sur liste existante (`todo done 99`) | Couvert | `src/todo/cli.py:29-30` retourne `0` sans sortie ni appel à `Store.save()` ; testé par `tests/test_cli_done_silent.py:7-30` (incluant espion `Store.save` et `st_mtime_ns`). |
| Critère 2 — Identifiant inconnu sur fichier absent ou liste vide (`todo done 3`) | Couvert en implémentation, **en conflit avec `tests/test_cli.py:13-15`** | `src/todo/cli.py:29-30` et `tests/test_cli_done_silent.py:33-67` couvrent le comportement attendu, mais contredisent frontalement `tests/test_cli.py::test_done_unknown_returns_1` (`F1`). |
| Critère 3 — Marquage d'une tâche existante inchangé (`todo done 1`) | Couvert | `src/todo/cli.py:31` inchangé ; testé par `tests/test_cli_done_silent.py:70-89` (y compris tâche déjà terminée). |
| Critère 4 — Identifiant invalide ou manquant (`todo done abc`, `todo done`) | Couvert | `argparse` (`src/todo/cli.py:16-17`) inchangé ; testé par `tests/test_cli_done_silent.py:92-118` (améliorations mineures `F2`, `F4`). |
| Contrainte — Ne pas modifier les tests existants (`tests/test_cli.py`) | Respectée littéralement, **incompatible avec le passage de la suite** | `tests/test_cli.py` et `tests/test_store.py` sont intacts, mais `tests/test_cli.py::test_done_unknown_returns_1` échoue (`F1`). |
| Limites (*Boundaries*) — `add`, `list`, `remove`, `TODO_FILE`, hors périmètre | Respectées | Aucun changement hors branche `done` de `src/todo/cli.py`, aucune option CLI ajoutée, `Store.complete()` intact. |
| Vérification supplémentaire (Notes, ligne 73) — `uv run pytest` complet après arbitrage | **Non couverte / bloquée** | Le conflit sur `tests/test_cli.py` n'a pas été arbitré ; `uv run pytest` échoue (`AssertionError: assert 0 == 1`, `VERDICT: FAIL`). |

---

## Bloc de handoff pour l'agent de correction

- **Base comparée (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Commit relu (`HEAD`)** : `dd5ae871b41cbb8c57c29e0a6649f3f5ac26ab23`
- **Remarque** : aucune commande ni aucun test n'a été exécuté durant cette revue (`no-code`).

### Constats `decision-needed` non résolus (à arbitrer avant correction)

- **F1** (`src/todo/cli.py:26-31`, `tests/test_cli.py:13-15`, `tests/test_cli_done_silent.py:33-43`, `.github/workflows/ci.yml:11`) : ne pas contourner `test_done_unknown_returns_1` par une rustine conditionnelle. Obtenir une décision explicite entre **Option A (recommandée)** — lever la contrainte d'immuabilité sur `tests/test_cli.py` et mettre à jour/supprimer `test_done_unknown_returns_1` — et **Option B** — restaurer le retour `1` dans `src/todo/cli.py` et revoir l'issue `#5`. Une fois tranché, vérifier que `uv run pytest` complet sort avec le code `0`.

### Constats `patch` (non bloquants, actionnables)

1. **F2 (`tests/test_cli_done_silent.py:109-116`, `test_done_invalid_or_missing_id`)** :
   - *Problème* : `"usage:" in err_lower or "error:" in err_lower` est trop permissif et `code != 0` ne vérifie pas le code `2` d'`argparse` (sans espion `Store.save`).
   - *Résultat attendu* : vérifier les deux marqueurs (`usage:` et `error:`), le code de sortie `2` et l'absence d'appel à `Store.save`.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
2. **F3 (`tests/test_cli_done_silent.py:17-19,57-59,70-89`)** :
   - *Problème* : lambda d'espionnage `Store.save` dupliquée renvoyant `(None, None)` au lieu de `None`, et fixtures mono-tâche uniquement.
   - *Résultat attendu* : un helper d'espionnage retournant `None` (la valeur de `orig_save`) et au moins une vérification multi-tâches garantissant l'intégrité des tâches voisines.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
3. **F4 (`tests/test_cli_done_silent.py:92-118`, `src/todo/cli.py:17`)** :
   - *Problème* : aucune couverture explicite des identifiants entiers non positifs (`0`, `-1`).
   - *Résultat attendu* : vérifier que `todo done 0` et `todo done -1` retournent `0` sans sortie ni écriture disque.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
4. **F6 (`README.md:19-26`)** :
   - *Problème* : la note de la ligne `22` omet l'absence de création/modification du fichier de tâches et la ligne `26` conserve `- todo remove <id>` comme idée d'issue à faire.
   - *Résultat attendu* : note comportementale complète et suppression de l'idée d'issue déjà implémentée.
   - *Vérification* : inspection de `README.md`.
5. **F7 (`_bmad-output/backlog/story-todo-done-unknown-silent-{plan,architecture,qa}.md`)** :
   - *Problème* : artefacts BMAD désynchronisés après `dd5ae87` (`README.md` absent du plan/architecture ; rapport QA sans SHA, sans décompte `passed/failed` ni lignes `Constraints`/`Boundaries`).
   - *Résultat attendu* : plan et rapport QA à jour après résolution de `F1`.
   - *Vérification* : inspection des fichiers sous `_bmad-output/backlog/`.

### Constats `defer` (ne pas corriger dans cette boucle)

- **F5** (`src/todo/cli.py:16-19`) : textes d'aide `--help` absents sur les 4 sous-parseurs — préexistant.
- **F8** (`graphify-out/graph.json`) : graphe légèrement décalé après `dd5ae87` — à régénérer uniquement via `ob-graph`, jamais manuellement.
- **F9** (`tests/test_cli_done_silent.py:7-118`, `src/todo/cli.py:22`) : repli `todo.json` sans `TODO_FILE` et `todo remove` — préexistant.
- **F10** (`tests/test_cli_done_silent.py:7-118`, `pyproject.toml:9`) : absence de test CLI en sous-processus — convention préexistante.
- **F11** (`_bmad-output/backlog/story-todo-done-unknown-silent.md:9,68,73`) : frontmatter `hitl: false` dans la story — fichier de ticket routé en `defer`.

---

## Conclusion

**Conclusion** : à corriger — bien que `dd5ae87` ait durci `tests/test_cli_done_silent.py` et documenté l'asymétrie dans `README.md`, la régression manifeste sur `tests/test_cli.py::test_done_unknown_returns_1` (`F1`) demeure non résolue et fait échouer `uv run pytest` ainsi que la CI (`.github/workflows/ci.yml`), en raison de la contradiction non arbitrée dans l'issue `#5` entre le retour `0` de `todo done <id>` inconnu et l'interdiction de modifier `tests/test_cli.py`. Un arbitrage explicite reste indispensable avant toute ouverture de PR.

Bloquant : oui
