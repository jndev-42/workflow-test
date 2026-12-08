# Rapport de revue — `story-todo-done-unknown-silent` (Issue #5)

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-5`
- **Story** : `_bmad-output/backlog/story-todo-done-unknown-silent.md`
- **Plan** : `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md`
- **Commit relu** : `33b0344095b5b21844d7c403fc873639ee93aff4`
- **Base de comparaison (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Mode de revue** : `bmad-code-review` en mode `no-code` (inspection statique uniquement, sans modification de code ni exécution de tests/build), mode sans questions.
- **Lentilles exécutées** : `blind-hunter`, `edge-case-hunter`, `verification-gap`, `intent-alignment` (toutes terminées sans échec).

## Hypothèses retenues (mode sans questions)

- Le commit `7618427` (`BMAD mis à jour ... (ob-bmad)`) ne modifie aucun fichier hors `.agents/` et `_bmad/` (vérifié via `git diff-tree`) ; ces deux répertoires ont donc été exclus du diff transmis aux 4 lentilles (`6` fichiers applicatifs/tests/artefacts analysés, `+358 / -2` lignes).
- Conformément aux règles de Reviewer (`no-code`, aucun fichier modifié hors de ce rapport), les constats n'ont pas été ajoutés dans `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md` ni dans `_bmad-output/deferred-work.md` ; tout le détail actionnable figure directement dans ce rapport.
- Aucune commande de test ni de build n'a été exécutée par Reviewer ; les constats d'échec de `uv run pytest` reposent sur l'inspection directe du code (`src/todo/cli.py:29-30`, `tests/test_cli.py:13-15`, `.github/workflows/ci.yml:11`) et les rapports Dev/QA présents sur la branche.

## Synthèse `bmad-code-review`

> **Code review complete.** `1` `decision-needed`, `6` `patch`, `4` `defer`, `2` rejected.

## Vérifications CI, graphe et sécurité

- **Sécurité** : aucune faille détectée dans le diff.
- **CI (`.github/workflows/`)** : aucun fichier de workflow n'a été modifié (`git diff origin/main...HEAD -- .github/workflows/` vide ; le job `ci` est intact). En revanche, le job `ci` (`run: uv run pytest` dans `.github/workflows/ci.yml:11`) échoue en raison de la régression sur `tests/test_cli.py::test_done_unknown_returns_1` (constat `F1`).
- **Graphe (`graphify-out/graph.json`)** : aucune modification manuelle du graphe (`git log origin/main..HEAD -- graphify-out/` vide). Le rafraîchissement du graphe par `ob-graph` reste à effectuer une fois la branche stabilisée (`F9`, non bloquant).

---

## Constats

### 1. Décision requise (`decision-needed`) — Bloquant

#### F1 — Contradiction non résolue entre `src/todo/cli.py:29-30` et `tests/test_cli.py:13-15` (régression cassant `uv run pytest` et la CI)
- **Gravité** : `high` (**bloquant — régression manifeste**)
- **Fichiers / lignes** : `src/todo/cli.py:26-31`, `tests/test_cli.py:13-15`, `tests/test_cli_done_silent.py:29`, `.github/workflows/ci.yml:11`
- **Sources** : `blind-hunter` + `edge-case-hunter` + `intent-alignment` + `verification-gap` (`R1`, `R3`, `R4`, `R14`)
- **Statut** : ouvert (aucune décision prise)
- **Problème** : Dans `src/todo/cli.py:29-30`, le remplacement de `print(f"tâche {args.id} introuvable")` + `return 1` par `return 0` sur `KeyError` implémente le critère 2 de la story mais provoque une régression manifeste sur le test préexistant `tests/test_cli.py::test_done_unknown_returns_1` (`assert main(["done", "3"]) == 1`). Or la section *Constraints* de la story interdit explicitement de modifier `tests/test_cli.py`. La suite de tests contient ainsi deux assertions mutuellement exclusives sur exactement le même appel `main(["done", "3"])` avec fichier absent (`tests/test_cli.py:15` attend `1` vs `tests/test_cli_done_silent.py:29` attend `0`), ce qui fait échouer `uv run pytest` (`AssertionError: assert 0 == 1`, confirmé par le plan `status: blocked` et le rapport QA `VERDICT: FAIL`) ainsi que le job CI `ci` (`.github/workflows/ci.yml:11`).
- **Options** :
  - **Option A (recommandée)** : Lever la contrainte d'immuabilité sur `tests/test_cli.py` et mettre à jour ou supprimer `tests/test_cli.py::test_done_unknown_returns_1` afin qu'il reflète le nouveau contrat (`main(["done", "3"]) == 0`, sortie vide, aucun fichier créé — déjà couvert par `tests/test_cli_done_silent.py:23-33`). Recommandée car l'objet de l'issue `#5` est de modifier ce comportement précis, ce qui rend l'ancien test obsolète.
  - **Option B** : Rétablir `print(f"tâche {args.id} introuvable")` et `return 1` dans `src/todo/cli.py:29-30` pour garder `tests/test_cli.py` intact et vert, puis abandonner ou reformuler l'issue `#5` (par exemple derrière une option explicite comme `--ignore-missing` / `--quiet`).

---

### 2. Correctifs recommandés (`patch`) — Non bloquants

#### F2 — Assertion `exc_info.value.code != 0` permissive face à `SystemExit()` (`code=None`)
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `tests/test_cli_done_silent.py:76`
- **Source** : `edge-case-hunter` (`R2`)
- **Problème** : En Python, `SystemExit()` sans argument produit `code=None` (code de sortie `0`), qui satisfait `None != 0`.
- **Correctif** : Remplacer `assert exc_info.value.code != 0` par `assert isinstance(exc_info.value.code, int) and exc_info.value.code != 0` (ou `== 2`).

#### F4 — Couverture perfectible des entrées invalides et du message d'usage dans `test_done_invalid_or_missing_id`
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `tests/test_cli_done_silent.py:68-82`
- **Sources** : `blind-hunter` + `intent-alignment` (`R7`, `R16b`)
- **Problème** : Le test vérifie uniquement `["done", "abc"]` et `["done"]` avec `captured.err != ""`, sans couvrir d'autres entrées invalides (`["done", "1.5"]`, `["done", ""]`, arguments en trop), ni vérifier la présence d'un texte d'usage (`usage:` / `error:`) sur `stderr` ni l'intégrité brute du fichier JSON sur disque.
- **Correctif** : Étendre `test_done_invalid_or_missing_id` pour vérifier ces cas d'erreur d'usage, le contenu de `stderr` et l'absence de modification du fichier de tâches.

#### F5 — Vérification de non-modification limitée au contenu texte sans preuve d'absence de réécriture disque
- **Gravité** : `low` (non bloquant)
- **Fichiers / lignes** : `tests/test_cli_done_silent.py:12-17`, `tests/test_cli_done_silent.py:42-48`
- **Source** : `blind-hunter` (`R8`)
- **Problème** : Comparer `todo_file.read_text() == before` garantit l'identité du contenu mais ne prouve pas que le fichier n'a pas été réécrit sur disque (`Store.complete()` n'appelle pas `save()` en cas de `KeyError`, mais le test ne le verrouille pas).
- **Correctif** : Vérifier également `todo_file.stat().st_mtime_ns` inchangé (ou espionner `Store.save` pour vérifier qu'il n'est pas appelé).

#### F6 — Vérifications partielles lors du second appel `main(["done", "1"])` sur tâche déjà terminée
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `tests/test_cli_done_silent.py:64-65`
- **Source** : `blind-hunter` (`R9`)
- **Problème** : Sur le second `main(["done", "1"])` (tâche déjà terminée), le test omet de vérifier `captured.err == ""`, la sortie exacte `"1 terminée\n"` et la stabilité de la liste persistée après l'appel.
- **Correctif** : Capturer `out`/`err` dans une variable, vérifier `captured.out == "1 terminée\n"`, `captured.err == ""` et l'état de la tâche après ce second appel.

#### F8 — Asymétrie `todo done` (silencieux `0`) vs `todo remove` (erreur `1`) non documentée
- **Gravité** : `low` (non bloquant)
- **Fichiers / lignes** : `src/todo/cli.py:16-19`, `README.md:13-19`
- **Source** : `blind-hunter` (`R10`)
- **Problème** : La note d'architecture (`_bmad-output/backlog/story-todo-done-unknown-silent-architecture.md:97`) recommande de documenter l'asymétrie entre `todo done <id>` (succès silencieux) et `todo remove <id>` (message d'erreur et code `1`), mais ni `README.md` ni les textes d'aide `argparse` ne la mentionnent.
- **Correctif** : Documenter brièvement cette différence dans `README.md` (et éventuellement dans les descriptions `help=` des sous-commandes `argparse`).

#### F11 — Rapport QA sans lignes dédiées `Constraints`/`Boundaries`, SHA de commit ni décompte pytest
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `_bmad-output/backlog/story-todo-done-unknown-silent-qa.md:3-10`
- **Source** : `blind-hunter` (`R13`)
- **Problème** : Le tableau QA couvre uniquement les 4 critères fonctionnels et omet des entrées explicites pour `Constraints` / `Boundaries`, le SHA du commit vérifié et le décompte `1 failed, 19 passed`.
- **Correctif** : Compléter le rapport QA lors de sa prochaine mise à jour après arbitrage de `F1`.

---

### 3. Différés (`defer`) — Non bloquants

- **F3** (`low`, `blind-hunter` + `intent-alignment`, `tests/test_cli_done_silent.py:6-82`, `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md:54`) — Repli par défaut sur `todo.json` (quand `TODO_FILE` est absent) non couvert par les tests, et commande ciblée du plan omettant `tests/test_cli.py`. *Différé* : préexistant (`src/todo/cli.py:22` est inchangé et `tests/test_cli.py` n'a jamais testé `TODO_FILE` absent ; `todo remove` sera ré-exécuté avec `tests/test_cli.py` une fois `F1` tranché).
- **F7** (`low`, `intent-alignment`, `tests/test_cli_done_silent.py:6-82`, `pyproject.toml:9`) — Tests exécutés uniquement en mémoire via `todo.cli.main(argv)` sans sous-processus sur la commande `todo`. *Différé* : convention préexistante du dépôt (`tests/test_cli.py` utilise la même approche et `pyproject.toml:9` n'est pas modifié).
- **F9** (`low`, `blind-hunter`, `graphify-out/graph.json`) — Graphe `graphify-out/graph.json` non encore mis à jour pour `tests/test_cli_done_silent.py` et les lignes décalées de `src/todo/cli.py`. *Différé* : ne doit jamais être édité à la main ; sera régénéré automatiquement par `ob-graph` lors de l'étape dédiée.
- **F10** (`low`, `blind-hunter`, `_bmad-output/backlog/story-todo-done-unknown-silent.md:9,68`, `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md:4`) — Métadonnées BMAD mineures (`hitl: false` dans la story malgré la note demandant un arbitrage humain, et `ticket: 2` dans le plan sans référence à l'issue `#5`). *Différé* : touche un fichier de ticket (routage `defer` selon `bmad-code-review`).

---

### 4. Annexe — Constats rejetés (`Rejected`)

- **R5** (`false`, `blind-hunter`, `src/todo/cli.py:27-31`) — *Capture de `KeyError` susceptible de masquer un `KeyError` accidentel dans `Store.complete()`/`load()`/`save()`* : réfuté après lecture de `src/todo/store.py:19-44` ; aucune indexation de dictionnaire n'existe dans ces méthodes (`Task(**t)` lève `TypeError`, pas `KeyError`), le seul `KeyError` atteignable est `raise KeyError(task_id)` à la ligne `44`.
- **R17** (`false`, `intent-alignment`, `_bmad-output/backlog/story-todo-done-unknown-silent*.md`) — *Ajout de 4 documents Markdown sous `_bmad-output/backlog/` hors code* : réfuté ; ces fichiers sont les livrables attendus des étapes Spec, Architect, Dev et QA du workflow BMAD.

---

## Couverture des critères et limites de la story

| Élément de la story | Statut | Détail |
| --- | --- | --- |
| Critère 1 — Identifiant inconnu sur liste existante (`todo done 99`) | Couvert | `src/todo/cli.py:29-30` retourne `0` sans sortie ni appel à `Store.save()` ; testé par `tests/test_cli_done_silent.py:6-20`. |
| Critère 2 — Identifiant inconnu sur fichier absent ou liste vide (`todo done 3`) | Couvert en implémentation, **en conflit avec `tests/test_cli.py:13-15`** | `src/todo/cli.py:29-30` et `tests/test_cli_done_silent.py:23-48` couvrent le comportement attendu, mais contredisent frontalement `tests/test_cli.py::test_done_unknown_returns_1` (`F1`). |
| Critère 3 — Marquage d'une tâche existante inchangé (`todo done 1`) | Couvert | `src/todo/cli.py:31` inchangé ; testé par `tests/test_cli_done_silent.py:51-65`. |
| Critère 4 — Identifiant invalide ou manquant (`todo done abc`, `todo done`) | Couvert | `argparse` (`src/todo/cli.py:16-17`) inchangé ; testé par `tests/test_cli_done_silent.py:68-82` (améliorations mineures `F2`, `F4`). |
| Contrainte — Ne pas modifier les tests existants (`tests/test_cli.py`) | Respectée littéralement, **incompatible avec le passage de la suite** | `tests/test_cli.py` et `tests/test_store.py` sont intacts, mais `tests/test_cli.py::test_done_unknown_returns_1` échoue (`F1`). |
| Limites (*Boundaries*) — `add`, `list`, `remove`, `TODO_FILE`, hors périmètre | Respectées | Aucun changement hors branche `done` de `src/todo/cli.py`, aucune option CLI ajoutée, `Store.complete()` intact. |
| Vérification supplémentaire (Notes, ligne 73) — `uv run pytest` complet après arbitrage | **Non couverte / bloquée** | Le conflit sur `tests/test_cli.py` n'a pas été arbitré ; `uv run pytest` échoue (`1 failed`, `VERDICT: FAIL`). |

---

## Bloc de handoff pour l'agent de correction

- **Base comparée (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Commit relu (`HEAD`)** : `33b0344095b5b21844d7c403fc873639ee93aff4`
- **Remarque** : aucune commande ni aucun test n'a été exécuté durant cette revue (`no-code`).

### Constats `decision-needed` non résolus (à arbitrer avant correction)

- **F1** (`src/todo/cli.py:26-31`, `tests/test_cli.py:13-15`, `.github/workflows/ci.yml:11`) : ne pas contourner `test_done_unknown_returns_1` par une rustine conditionnelle. Obtenir une décision explicite entre **Option A (recommandée)** — autoriser la mise à jour/suppression de `tests/test_cli.py::test_done_unknown_returns_1` — et **Option B** — restaurer le retour `1` dans `src/todo/cli.py` et revoir l'issue `#5`. Une fois tranché, vérifier que `uv run pytest` complet sort avec le code `0`.

### Constats `patch` (non bloquants, actionnables)

1. **F2 (`tests/test_cli_done_silent.py:76`, `test_done_invalid_or_missing_id`)** :
   - *Problème* : `assert exc_info.value.code != 0` laisse passer `SystemExit()` (`code=None`, soit un code de sortie `0`).
   - *Résultat attendu* : l'assertion échoue si `code` n'est pas un entier non nul.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
2. **F4 (`tests/test_cli_done_silent.py:68-82`, `test_done_invalid_or_missing_id`)** :
   - *Problème* : couverture limitée à `["done", "abc"]` et `["done"]`, vérification `stderr` réduite à `!= ""`, pas de contrôle brut du fichier sur disque.
   - *Résultat attendu* : vérifier aussi des entrées invalides supplémentaires (`1.5`, `""`, arguments en trop), la présence d'un message d'usage sur `stderr` et l'absence de modification du fichier de tâches.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
3. **F5 (`tests/test_cli_done_silent.py:12-17,42-48`)** :
   - *Problème* : `read_text() == before` ne prouve pas l'absence de réécriture disque.
   - *Résultat attendu* : verrouiller qu'aucune écriture disque (`st_mtime_ns` ou appel `Store.save`) n'a lieu sur identifiant inconnu.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
4. **F6 (`tests/test_cli_done_silent.py:64-65`, `test_done_existing_task_unchanged`)** :
   - *Problème* : le second appel `main(["done", "1"])` ne vérifie ni `captured.err == ""`, ni le format exact avec saut de ligne, ni l'état persisté ensuite.
   - *Résultat attendu* : vérifier `stdout`, `stderr` vide et la persistance intacte après ce second appel.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
5. **F8 (`README.md:13-19`, `src/todo/cli.py:16-19`)** :
   - *Problème* : l'asymétrie `todo done <id>` (silencieux `0`) vs `todo remove <id>` (erreur `1`) n'est documentée nulle part pour l'utilisateur.
   - *Résultat attendu* : mention explicite de ce comportement dans `README.md` (et aides `argparse` si souhaité).
   - *Vérification* : inspection du `README.md` et exécution de `uv run todo --help`.
6. **F11 (`_bmad-output/backlog/story-todo-done-unknown-silent-qa.md:3-10`)** :
   - *Problème* : le rapport QA n'indique ni le SHA testé, ni le décompte `passed/failed`, ni de lignes explicites pour `Constraints` et `Boundaries`.
   - *Résultat attendu* : rapport QA mis à jour avec ces éléments après résolution de `F1`.

### Constats `defer` (ne pas corriger dans cette boucle)

- **F3** (`tests/test_cli_done_silent.py:6-82`) : repli `todo.json` sans `TODO_FILE` non testé — préexistant.
- **F7** (`tests/test_cli_done_silent.py:6-82`, `pyproject.toml:9`) : absence de test CLI en sous-processus — convention préexistante.
- **F9** (`graphify-out/graph.json`) : graphe à mettre à jour uniquement via `ob-graph`, jamais manuellement.
- **F10** (`_bmad-output/backlog/story-todo-done-unknown-silent.md:9,68`, `...-plan.md:4`) : métadonnées de ticket/plan — routé en `defer`.

---

## Conclusion

**Conclusion** : à corriger — la branche introduit une régression manifeste sur le test existant `tests/test_cli.py::test_done_unknown_returns_1` qui fait échouer `uv run pytest` et la CI (`.github/workflows/ci.yml`), en raison d'une contradiction non arbitrée dans l'issue `#5` entre le nouveau code de retour `0` de `todo done <id>` inconnu et l'interdiction de modifier `tests/test_cli.py`. Un arbitrage explicite est indispensable avant toute ouverture de PR.

Bloquant : oui
