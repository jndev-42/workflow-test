# Rapport de revue — `story-todo-done-unknown-silent` (Issue #5)

- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-5`
- **Story** : `_bmad-output/backlog/story-todo-done-unknown-silent.md`
- **Plan** : `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md`
- **Commit relu** : `55c77710e0c681da4ae13d7141629caffca21df8` (passe 3 ; commits ajoutés depuis la passe 2 `dd5ae87` : `da486ec`, `b65229b`, `55c7771`)
- **Base de comparaison (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Mode de revue** : `bmad-code-review` en mode `no-code` (inspection statique uniquement, sans modification de code ni exécution de tests/build), mode sans questions.
- **Lentilles exécutées** : `blind-hunter`, `edge-case-hunter`, `verification-gap`, `intent-alignment` (toutes terminées sans échec).

## Hypothèses retenues (mode sans questions)

- Le commit `7618427` (`BMAD mis à jour ... (ob-bmad)`) ne modifie aucun fichier hors `.agents/` et `_bmad/` (vérifié via `git show --name-status`) ; ces deux répertoires, le rapport de revue précédent (`_bmad-output/backlog/story-todo-done-unknown-silent-review.md`) ainsi que le fichier généré `graphify-out/graph.json` (contrôlé séparément) ont été exclus du diff transmis aux 4 lentilles (`7` fichiers applicatifs/tests/doc/artefacts analysés, `+436 / -3` lignes).
- Conformément aux règles de Reviewer (`no-code`, aucun fichier modifié hors de ce rapport), les constats n'ont pas été écrits dans `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md` ni dans `_bmad-output/deferred-work.md` ; tout le détail actionnable figure directement dans ce rapport.
- Aucune commande de test ni de build n'a été exécutée par Reviewer ; le constat de régression sur `uv run pytest` repose sur l'inspection directe du code (`src/todo/cli.py:29-30`, `tests/test_cli.py:13-15`, `.github/workflows/ci.yml:11`) et les résultats consignés dans le plan (`story-todo-done-unknown-silent-plan.md:78`) et le rapport QA (`story-todo-done-unknown-silent-qa.md:23-33`).

## Évolution depuis la passe 2 (`dd5ae87` → `55c7771`)

- **Points non bloquants de la passe 2 traités dans `55c7771`** :
  - `tests/test_cli_done_silent.py` : helper `_spy_save` retournant la valeur de `orig_save` (`None`), fixtures multi-tâches, nouveau test `test_done_non_positive_integer_ids_are_silent` (`0` et `-1`), assertions strictes dans `test_done_invalid_or_missing_id` (`code == 2`, `"usage:" in err_lower and "error:" in err_lower`, espion `Store.save`).
  - `README.md` : mention explicite de l'absence de création/modification du fichier de tâches (ligne `22`) et retrait de l'idée d'issue `- todo remove <id>` déjà implémentée.
  - `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md` : mise à jour des sections *Intent*, *Implementation Notes*, *Plan Change Log*, *Review Triage Log* et *Auto Run Result* (mais décalages résiduels sur `deferred: []`, `architecture.md` et `qa.md`, voir `F2`).
  - `graphify-out/graph.json` : régénéré par `ob-graph` dans `b65229b` (antérieur à `55c7771`, voir `F6`).
- **Point bloquant inchangé** : le constat **`F1`** (contradiction directe entre `src/todo/cli.py:29-30` et `tests/test_cli.py:13-15`) n'est toujours pas arbitré ; `uv run pytest` et le job CI `ci` continuent d'échouer de manière déterministe.

## Synthèse `bmad-code-review`

> **Code review complete.** `1` `decision-needed`, `5` `patch`, `3` `defer`, `2` rejected.

## Vérifications CI, graphe et sécurité

- **Sécurité** : aucune faille détectée dans le diff.
- **CI (`.github/workflows/`)** : aucun fichier de workflow n'a été modifié (`git diff origin/main...HEAD -- .github/workflows/` vide ; le job `ci` est intact). Toutefois, le job `ci` (`run: uv run pytest` dans `.github/workflows/ci.yml:11`) échoue en raison de la régression manifeste sur `tests/test_cli.py::test_done_unknown_returns_1` (`F1`).
- **Graphe (`graphify-out/graph.json`)** : les seuls commits touchant `graphify-out/` sur la branche sont `b65229b5d22a353030eb793bfc8121577371b6eb` et `56095df918c5a4476d1d6734df4aa8e9b17a5d5d`, tous deux issus d'`ob-graph` (message exact `graphe graphify à jour (ob-graph)`), sans aucune édition manuelle — conforme à la règle graphe. `b65229b` précédant `55c7771`, les nœuds de `tests/test_cli_done_silent.py` seront rafraîchis au prochain passage d'`ob-graph` (`F6`).

---

## Constats

### 1. Décision requise (`decision-needed`) — Bloquant

#### F1 — Contradiction non résolue entre `src/todo/cli.py:29-30` et `tests/test_cli.py:13-15` (régression cassant `uv run pytest` et la CI)
- **Gravité** : `high` (**bloquant — régression manifeste**)
- **Fichiers / lignes** : `src/todo/cli.py:26-31`, `tests/test_cli.py:13-15`, `tests/test_cli_done_silent.py:43-55`, `.github/workflows/ci.yml:11`
- **Sources** : `blind-hunter` + `edge-case-hunter` + `verification-gap` + `intent-alignment` (`R1`, `R11`, `R14`, `R15`)
- **Statut** : ouvert (aucune décision prise)
- **Problème** : Dans `src/todo/cli.py:29-30`, le remplacement de `print(f"tâche {args.id} introuvable")` + `return 1` par `return 0` sur `KeyError` implémente les critères 1 et 2 de la story mais provoque une régression manifeste sur le test préexistant `tests/test_cli.py::test_done_unknown_returns_1` (`assert main(["done", "3"]) == 1`). La section *Constraints* de la story interdit explicitement de modifier `tests/test_cli.py`, laissant dans la suite de tests deux assertions mutuellement exclusives sur le même appel `main(["done", "3"])` sur fichier inexistant (`tests/test_cli.py:15` attend `1` vs `tests/test_cli_done_silent.py:50` attend `0`). L'exécution de `uv run pytest` et du job CI `ci` (`.github/workflows/ci.yml:11`) échoue ainsi de façon déterministe (`AssertionError: assert 0 == 1`, `1 failed, 20 passed`).
- **Options** :
  - **Option A (recommandée)** : Lever la contrainte d'immuabilité sur `tests/test_cli.py` et mettre à jour ou supprimer `tests/test_cli.py::test_done_unknown_returns_1` afin qu'il reflète le nouveau contrat (`main(["done", "3"]) == 0`, sortie vide, aucun fichier créé — déjà couvert par `tests/test_cli_done_silent.py:43-55`). Recommandée car l'objet même de l'issue `#5` est de modifier ce comportement précis, rendant l'ancien test obsolète.
  - **Option B** : Rétablir `print(f"tâche {args.id} introuvable")` et `return 1` dans `src/todo/cli.py:29-30` pour conserver `tests/test_cli.py` intact et vert, puis abandonner ou reformuler l'issue `#5` (par exemple derrière une option explicite).

---

### 2. Correctifs recommandés (`patch`) — Non bloquants

#### F2 — Artefacts BMAD (`plan`, `architecture`, `qa`) partiellement désynchronisés après `55c7771`
- **Gravité** : `low` (non bloquant)
- **Fichiers / lignes** : `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md:19,50-56`, `_bmad-output/backlog/story-todo-done-unknown-silent-architecture.md:49-59,79-85`, `_bmad-output/backlog/story-todo-done-unknown-silent-qa.md:3-33`
- **Sources** : `blind-hunter` + `edge-case-hunter` (`R7`, `R8`, `R9`, `R12`)
- **Problème** : `_bmad-output/backlog/story-todo-done-unknown-silent-plan.md:55` indique que `F7` a été appliqué, alors que : (1) le frontmatter du plan garde `deferred: []` (ligne `19`) en contradiction avec la ligne `56` qui cite cinq constats différés, et les lignes `50` et `54-56` référencent des identifiants `F1`–`F11` sans résumé autonome ; (2) `architecture.md` omet `README.md` dans le tableau des fichiers (`49-55`), omet le 6e test (`79-85`) et cite encore `src/todo/cli.py, lignes 26–32` (ligne `59`) au lieu de `26–31` ; (3) `qa.md` précède `dd5ae87`/`55c7771` et omet le 6e test `test_done_non_positive_integer_ids_are_silent`, le décompte `20 passed, 1 failed` et le hash du commit testé.
- **Correctif** : Synchroniser `plan.md`, `architecture.md` et relancer/mettre à jour `qa.md` une fois `F1` arbitré.

#### F3 — Cas limites supplémentaires non couverts dans `tests/test_cli_done_silent.py`
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `tests/test_cli_done_silent.py:19-40,121-149`
- **Source** : `blind-hunter` (`R3`)
- **Problème** : Aucun test explicite ne vérifie : (a) `todo done <id>` sur un identifiant précédemment supprimé dans une liste non vide à trous (ex. ajout `1` et `2`, suppression `1`, puis `done 1`), (b) les arguments invalides/manquants (`["done", "abc"]`, `["done"]`) lorsque le fichier de tâches n'existe pas encore (critère 4 « n'importe quel état de la liste des tâches » — confirmer qu'aucun fichier n'est créé), ni (c) le rejet d'options hors périmètre (`--quiet`, `--ignore-missing`).
- **Correctif** : Compléter `tests/test_cli_done_silent.py` avec ces cas limites (sans modifier `tests/test_cli.py`).

#### F4 — Ergonomie et portabilité de locale dans `tests/test_cli_done_silent.py`
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `tests/test_cli_done_silent.py:58-96,121-149`
- **Source** : `blind-hunter` (`R4`)
- **Problème** : `test_done_non_positive_integer_ids_are_silent` (`88-95`) et `test_done_invalid_or_missing_id` (`130-146`) itèrent dans des boucles `for` au lieu d'utiliser `@pytest.mark.parametrize` (un échec précoce masque les cas suivants) ; `test_done_unknown_empty_list_is_silent` (`58-75`) ne vérifie pas la précondition `before.strip() == "[]"` ; et la ligne `143` vérifie les sous-chaînes anglaises `"usage:"` et `"error:"` d'`argparse`, sensibles à un environnement `gettext` localisé.
- **Correctif** : Paramétrer les cas de test avec `@pytest.mark.parametrize`, ajouter `assert before.strip() == "[]"` dans le test de liste vide, et vérifier la sortie d'erreur de façon tolérante à la locale (ou forcer `LANG=C`).

#### F5 — Absence de commentaire inline expliquant l'asymétrie volontaire `done` / `remove` dans `src/todo/cli.py`
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `src/todo/cli.py:26-38`
- **Source** : `blind-hunter` (`R5`)
- **Problème** : La branche `done` (`except KeyError: return 0`) figure juste au-dessus de la branche `remove` (`except KeyError: print(...); return 1`) sans commentaire court précisant que le silence de `done` est intentionnel, ce qui peut induire en erreur un futur mainteneur.
- **Correctif** : Ajouter un bref commentaire sur `src/todo/cli.py:29-30` indiquant que le succès silencieux sur identifiant inconnu est intentionnel.

#### F8 — `README.md` : précision manquante sur `TODO_FILE`/`todo.json` et les identifiants invalides, et nettoyage `todo remove` hors sujet
- **Gravité** : `low` (non bloquant)
- **Fichier / ligne** : `README.md:19-27`
- **Source** : `blind-hunter` (`R6`)
- **Problème** : La ligne `22` mentionne « le fichier de tâches » sans indiquer dans le `README.md` le fichier par défaut `todo.json` ni la variable `TODO_FILE`, ni rappeler qu'un identifiant non entier ou manquant reste une erreur d'usage ; par ailleurs, l'ajout de `uv run todo remove 1` (`19`) et le retrait de `- todo remove <id>` (`26`) relèvent d'un nettoyage d'une fonctionnalité antérieure mêlé à l'issue `#5`.
- **Correctif** : Mentionner `todo.json` / `TODO_FILE` (et le maintien de l'erreur sur identifiant invalide) ou conserver le diff `README.md` strictement centré sur l'issue `#5`.

---

### 3. Différés (`defer`) — Non bloquants

- **F6** (`low`, `blind-hunter+edge-case-hunter`, `graphify-out/graph.json:1`, `tests/test_cli_done_silent.py:7,19,43,58,78,98,121`) — Le graphe `graphify-out/graph.json` issu du commit `ob-graph` `b65229b` précède `55c7771` : il lui manque les nœuds `_spy_save` et `test_done_non_positive_integer_ids_are_silent` ainsi que les nouveaux numéros de ligne (`L19`/`L43`/`L58`/`L98`/`L121` au lieu de `L7`/`L33`/`L46`/`L70`/`L92`). *Différé* : ne doit jamais être modifié manuellement ; sera régénéré automatiquement par `ob-graph` lors de l'étape dédiée.
- **F7** (`low`, `blind-hunter`, `tests/test_cli_done_silent.py:19-149`, `src/todo/cli.py:22`) — Le repli par défaut sur `todo.json` lorsque `TODO_FILE` n'est pas définie n'est exercé par aucun test de la suite. *Différé* : préexistant (`src/todo/cli.py:22` est inchangé et `tests/test_cli.py` n'a jamais testé l'absence de `TODO_FILE`).
- **F9** (`low`, `intent-alignment`, `tests/test_cli_done_silent.py:19-149`, `src/todo/cli.py:45-46`, `pyproject.toml:9`) — Les tests CLI invoquent `todo.cli.main(argv)` en mémoire sans lancer le script console `todo` en sous-processus. *Différé* : convention préexistante du dépôt (identique à `tests/test_cli.py` ; `pyproject.toml:9` et `src/todo/cli.py:45-46` sont inchangés).

---

### 4. Annexe — Constats rejetés (`Rejected`)

- **R17** (`false`, `intent-alignment`, `src/todo/cli.py:17`, `tests/test_cli_done_silent.py:78-95`) — *Ambiguïté sur les identifiants entiers non positifs (`0`, `-1`) réussissant en silence* : réfuté ; la story (`_bmad-output/backlog/story-todo-done-unknown-silent.md:58,70`) stipule explicitement que « changement de comportement pour un identifiant non entier ou manquant » est hors périmètre et que « seul un identifiant entier valide absent de la liste réussit en silence ».
- **R18** (`false`, `intent-alignment`, `README.md:19-27`, `_bmad-output/backlog/story-todo-done-unknown-silent*.md`) — *Modifications `README.md` et ajouts `_bmad-output/backlog/*.md` hors intention textuelle* : réfuté ; les documents `_bmad-output/backlog/*.md` sont les livrables requis des étapes Spec, Architect, Dev et QA du workflow BMAD, et la note `README.md` suit la note d'architecture (`story-todo-done-unknown-silent-architecture.md:97`) sans enfreindre aucune limite de la story (le nettoyage mineur sur `todo remove` est suivi dans `F8`).

---

## Couverture des critères et limites de la story

| Élément de la story | Statut | Détail |
| --- | --- | --- |
| Critère 1 — Identifiant inconnu sur liste existante (`todo done 99`) | Couvert | `src/todo/cli.py:29-30` retourne `0` sans sortie ni écriture ; testé par `tests/test_cli_done_silent.py:19-40` (liste multi-tâches, espion `_spy_save`, `st_mtime_ns` et contenu identiques). |
| Critère 2 — Identifiant inconnu sur fichier absent ou liste vide (`todo done 3`) | Couvert en implémentation, **en conflit avec `tests/test_cli.py:13-15`** | `src/todo/cli.py:29-30` et `tests/test_cli_done_silent.py:43-76` couvrent le comportement attendu, mais contredisent frontalement `tests/test_cli.py::test_done_unknown_returns_1` (`F1`). |
| Critère 3 — Marquage d'une tâche existante inchangé (`todo done 1`) | Couvert | `src/todo/cli.py:31` inchangé ; testé par `tests/test_cli_done_silent.py:98-118` (liste multi-tâches, tâche active et déjà terminée). |
| Critère 4 — Identifiant invalide ou manquant (`todo done abc`, `todo done`) | Couvert | `argparse` (`src/todo/cli.py:16-17`) inchangé ; testé par `tests/test_cli_done_silent.py:121-149` (`code == 2`, `stderr` non vide, `_spy_save` vide ; améliorations mineures `F3`, `F4`). |
| Contrainte — Ne pas modifier les tests existants (`tests/test_cli.py`) | Respectée littéralement, **incompatible avec le passage de la suite** | `tests/test_cli.py` et `tests/test_store.py` sont strictement intacts, mais `tests/test_cli.py::test_done_unknown_returns_1` échoue (`F1`). |
| Limites (*Boundaries*) — `add`, `list`, `remove`, `TODO_FILE`, hors périmètre | Respectées | Aucun changement hors branche `done` de `src/todo/cli.py`, aucune option CLI ajoutée, `Store.complete()` intact. |
| Vérification supplémentaire (Notes, ligne 73) — `uv run pytest` complet après arbitrage | **Non couverte / bloquée** | Le conflit sur `tests/test_cli.py` n'a pas été arbitré ; `uv run pytest` échoue (`1 failed, 20 passed`, `AssertionError: assert 0 == 1`, `VERDICT: FAIL`). |

---

## Bloc de handoff pour l'agent de correction

- **Base comparée (`origin/main`)** : `f6374e3a8719e671af03c5434b4e1e09d9eccb75`
- **Commit relu (`HEAD`)** : `55c77710e0c681da4ae13d7141629caffca21df8`
- **Remarque** : aucune commande ni aucun test n'a été exécuté durant cette revue (`no-code`).

### Constats `decision-needed` non résolus (à arbitrer avant correction)

- **F1** (`src/todo/cli.py:26-31`, `tests/test_cli.py:13-15`, `tests/test_cli_done_silent.py:43-55`, `.github/workflows/ci.yml:11`) : ne pas contourner `test_done_unknown_returns_1` par une rustine conditionnelle. Obtenir une décision explicite entre **Option A (recommandée)** — lever la contrainte d'immuabilité sur `tests/test_cli.py` et mettre à jour/supprimer `test_done_unknown_returns_1` — et **Option B** — restaurer le retour `1` dans `src/todo/cli.py` et revoir l'issue `#5`. Une fois arbitré, vérifier que `uv run pytest` complet sort avec le code `0`.

### Constats `patch` (non bloquants, actionnables)

1. **F2 (`_bmad-output/backlog/story-todo-done-unknown-silent-{plan,architecture,qa}.md`)** :
   - *Problème* : `plan.md:19` garde `deferred: []` en contradiction avec `plan.md:56` (qui cite des IDs opaques `F1`–`F11`), `architecture.md:49-59,79-85` omet `README.md`, le 6e test et cite `26–32` au lieu de `26–31`, et `qa.md:3-33` omet le 6e test, le décompte `20 passed, 1 failed` et le SHA testé.
   - *Résultat attendu* : artefacts alignés avec l'état réel de la branche après résolution de `F1`.
   - *Vérification* : inspection des fichiers sous `_bmad-output/backlog/` et réexécution QA.
2. **F3 (`tests/test_cli_done_silent.py:19-40,121-149`)** :
   - *Problème* : pas de test dédié pour un identifiant supprimé dans une liste à trous, pour un argument invalide/manquant sur fichier absent, ni pour le rejet d'options hors périmètre (`--quiet`, `--ignore-missing`).
   - *Résultat attendu* : ces trois cas limites vérifient respectivement le retour `0` silencieux sans écriture, la non-création du fichier sur erreur `argparse`, et le code `2` sur option inconnue.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
3. **F4 (`tests/test_cli_done_silent.py:58-96,121-149`)** :
   - *Problème* : boucles `for` au lieu de `@pytest.mark.parametrize`, absence d'assertion `before.strip() == "[]"` dans le test liste vide, et vérification de chaînes anglaises `usage:`/`error:` sensibles à la locale.
   - *Résultat attendu* : cas paramétrés individuellement, précondition `[]` explicitement vérifiée et assertion `stderr` indépendante de la locale.
   - *Vérification* : exécuter `uv run pytest tests/test_cli_done_silent.py`.
4. **F5 (`src/todo/cli.py:26-38`)** :
   - *Problème* : asymétrie `done` (`return 0` silencieux) vs `remove` (message + `return 1`) non commentée en regard du code.
   - *Résultat attendu* : un commentaire concis à `src/todo/cli.py:29-30` indique le caractère intentionnel du succès silencieux.
   - *Vérification* : inspection de `src/todo/cli.py`.
5. **F8 (`README.md:19-27`)** :
   - *Problème* : `README.md:22` mentionne le fichier de tâches sans préciser `todo.json` / `TODO_FILE` ni l'erreur d'usage sur identifiant invalide, et inclut le nettoyage `todo remove` d'une issue antérieure.
   - *Résultat attendu* : documentation précise et cohérente avec le périmètre de la branche.
   - *Vérification* : inspection de `README.md`.

### Constats `defer` (ne pas corriger dans cette boucle)

- **F6** (`graphify-out/graph.json`) : graphe issu d'`ob-graph` `b65229b` antérieur à `55c7771` — à régénérer uniquement via `ob-graph`, jamais manuellement.
- **F7** (`tests/test_cli_done_silent.py:19-149`, `src/todo/cli.py:22`) : repli par défaut `todo.json` sans `TODO_FILE` — préexistant.
- **F9** (`tests/test_cli_done_silent.py:19-149`, `src/todo/cli.py:45-46`, `pyproject.toml:9`) : tests CLI en mémoire via `main(argv)` sans sous-processus `todo` — convention préexistante.

---

## Conclusion

**Conclusion** : à corriger — bien que le commit `55c7771` ait intégré les correctifs non bloquants sur `tests/test_cli_done_silent.py`, `README.md` et le plan, la régression manifeste sur `tests/test_cli.py::test_done_unknown_returns_1` (`F1`) demeure non résolue et fait échouer `uv run pytest` ainsi que la CI (`.github/workflows/ci.yml`), en raison de la contradiction non arbitrée dans l'issue `#5` entre le retour `0` de `todo done <id>` inconnu et l'interdiction de modifier `tests/test_cli.py`. Un arbitrage explicite reste indispensable avant toute ouverture de PR.

Bloquant : oui
