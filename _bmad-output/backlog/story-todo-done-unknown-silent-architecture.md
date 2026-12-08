# Note d'architecture — `todo done <id>` silencieux sur identifiant inconnu

- **Story** : `_bmad-output/backlog/story-todo-done-unknown-silent.md` (Issue `#5`)
- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-5`

## Contexte et choix directeurs

L'application repose sur deux couches sans dépendance externe :

1. **Persistance** (`src/todo/store.py`) : `Store.complete(task_id)` charge le fichier JSON (ou `[]` s'il n'existe pas), marque la tâche trouvée et sauvegarde, ou lève `KeyError(task_id)` sans écrire sur disque si l'identifiant est absent.
2. **Interface CLI** (`src/todo/cli.py`) : `main()` parse les arguments via `argparse`, appelle `Store.complete(args.id)` pour `done` et traduit actuellement `KeyError` en `print(f"tâche {args.id} introuvable")` + `return 1`.

**Choix directeur : limiter le changement fonctionnel à la couche CLI (`src/todo/cli.py`) et laisser `Store.complete()` inchangé.**
- `Store.complete()` conserve son contrat (`KeyError` si introuvable), reste symétrique avec `Store.remove()`, ne crée pas de fichier JSON absent et n'impacte pas `tests/test_store.py` (`test_complete_unknown_raises`).
- La tolérance silencieuse (« ne rien afficher et retourner `0` ») est une politique de présentation/sortie CLI, pas une règle de stockage.

> **Alerte architecturale (blocage de validation)** : la story combine une exigence fonctionnelle (`main(["done", "3"]) == 0` sur fichier inexistant) et une contrainte interdisant toute modification des tests existants, notamment `tests/test_cli.py`. Or `tests/test_cli.py::test_done_unknown_returns_1` vérifie explicitement `assert main(["done", "3"]) == 1`. Ces deux exigences sont mathématiquement incompatibles : la suite `uv run pytest` (et la CI `.github/workflows/ci.yml`) échouera tant qu'un arbitrage explicite n'est pas rendu (voir section **Risques**).

### Hypothèses retenues (mode sans questions)

- `Store.complete()` continue de lever `KeyError(task_id)` pour tout identifiant absent ; seule la branche `args.cmd == "done"` dans `main()` est modifiée pour retourner `0` sans rien écrire sur `stdout` ni `stderr`.
- Pour respecter la contrainte de ne pas toucher aux fichiers de tests existants (`tests/test_cli.py`, `tests/test_store.py`), les nouveaux tests couvrant la story sont placés dans un fichier dédié `tests/test_cli_done_silent.py`.
- Aucune option CLI supplémentaire (`--quiet`, etc.) n'est ajoutée ; les identifiants non entiers ou manquants restent rejetés par `argparse` (`type=int`, code de sortie `2`, message d'usage sur `stderr`).
- Le développeur ne doit en aucun cas contourner `test_done_unknown_returns_1` par un comportement conditionnel (détection de `pytest`, cas particulier sur l'ID `3`, etc.) : en l'absence d'arbitrage sur `tests/test_cli.py`, l'échec de `uv run pytest` doit être remonté tel quel.

## Nœuds du graphe

Nœuds extraits de `graphify-out/graph.json` touchés par le changement ou en interaction directe avec lui :

- `src_todo_cli` (`src/todo/cli.py`) — seul module applicatif à modifier.
- `src_todo_cli_main` (`main()` dans `src/todo/cli.py`) — branche `elif args.cmd == "done":` à modifier pour retourner `0` sans affichage en cas de `KeyError`.
- `src_todo_store` (`src/todo/store.py`) — inchangé.
- `src_todo_store_store` (`Store` dans `src/todo/store.py`) — inchangée.
- `src_todo_store_store_complete` (`Store.complete()` dans `src/todo/store.py`) — inchangée ; appelée par `src_todo_cli_main`, lève `KeyError(task_id)` sans appeler `save()` si la tâche n'existe pas.
- `src_todo_store_store_load` (`Store.load()` dans `src/todo/store.py`) — inchangée ; renvoie `[]` sans créer de fichier si `TODO_FILE` n'existe pas.
- `src_todo_store_store_save` (`Store.save()` dans `src/todo/store.py`) — inchangée ; non appelée en cas d'identifiant inconnu.
- `src_todo_store_store_remove` (`Store.remove()` dans `src/todo/store.py`) — inchangée ; la commande `remove` continue d'afficher une erreur et de retourner `1` sur identifiant inconnu.
- `tests_test_cli` (`tests/test_cli.py`) — protégé par la contrainte de l'issue (ne pas modifier).
- `tests_test_cli_test_done_unknown_returns_1` (`test_done_unknown_returns_1()` dans `tests/test_cli.py`) — **en conflit direct** avec le critère d'acceptation n° 2 (`assert main(["done", "3"]) == 1`).
- `tests_test_store` (`tests/test_store.py`) — inchangé.
- `tests_test_store_test_complete_unknown_raises` (`test_complete_unknown_raises()` dans `tests/test_store.py`) — reste vert grâce au maintien de `KeyError` dans `Store.complete()`.
- `github_workflows_ci` (`.github/workflows/ci.yml`) et `github_workflows_ci_steps_run` (`run: uv run pytest`) — exécuteront `tests/test_cli.py` en CI et échoueront sur `test_done_unknown_returns_1` tant que le conflit n'est pas arbitré.

*(Le dépôt dispose d'un `.graphifyignore` qui exclut déjà la documentation, les PDF, les images, les vidéos et l'outillage BMAD ; le graphe ne couvre que le code.)*

## Fichiers à créer ou modifier

| Fichier | Nature du changement |
| --- | --- |
| `src/todo/cli.py` | Modifier la gestion de `KeyError` dans la branche `args.cmd == "done"` de `main()` pour ne rien afficher et retourner `0`. |
| `tests/test_cli_done_silent.py` *(à créer)* | Ajouter les tests CLI couvrant le succès silencieux de `todo done <id>` sur identifiant inconnu, sans modifier `tests/test_cli.py`. |
| `src/todo/store.py` | Aucune modification. |
| `tests/test_cli.py` | Aucune modification (contrainte explicite de l'issue #5 ; conflit documenté ci-dessous). |
| `tests/test_store.py` | Aucune modification. |

## Interface à ajouter ou modifier

Aucune nouvelle fonction, méthode, classe ni option CLI n'est ajoutée. Le changement est strictement localisé dans `main(argv: list[str] | None = None) -> int` (`src/todo/cli.py`, lignes 26–32) :

```python
    elif args.cmd == "done":
        try:
            task = store.complete(args.id)
        except KeyError:
            return 0
        print(f"{task.id} terminée")
```

Comportement résultant pour `todo done <id>` :
- **Identifiant existant** (terminé ou non) : tâche marquée `done=True`, fichier sauvegardé, affichage `<id> terminée` sur `stdout`, code de sortie `0` (inchangé).
- **Identifiant entier inconnu (liste existante)** : `Store.complete()` lève `KeyError` avant `save()`, `main()` n'écrit rien sur `stdout` ni `stderr`, la liste reste intacte, code de sortie `0`.
- **Identifiant entier inconnu (fichier inexistant ou liste vide)** : `Store.load()` renvoie `[]`, `Store.complete()` lève `KeyError`, aucun fichier n'est créé, aucune sortie sur `stdout`/`stderr`, code de sortie `0`.
- **Identifiant non entier (`abc`) ou manquant** : `argparse` (`add_argument("id", type=int)`) écrit le message d'usage sur `stderr` et lève `SystemExit(2)` avant l'accès au `Store` (inchangé).
- **Autres commandes (`add`, `list`, `remove`)** : strictement inchangées (en particulier `todo remove <id>` inconnu continue d'afficher `tâche <id> introuvable` et de retourner `1`).

## Tests à écrire

Créer `tests/test_cli_done_silent.py` (sans modifier `tests/test_cli.py` ni `tests/test_store.py`) avec les cas suivants :

1. **`test_done_unknown_on_existing_list_is_silent`** : ajoute la tâche `1` (« acheter du pain »), vide `capsys`, exécute `main(["done", "99"])` → vérifie retour `0`, `captured.out == ""`, `captured.err == ""`, puis vérifie via `main(["list"])` que `1 [ ] acheter du pain` est intacte.
2. **`test_done_unknown_missing_file_is_silent_and_does_not_create_file`** : pointe `TODO_FILE` sur un chemin inexistant, exécute `main(["done", "3"])` → vérifie retour `0`, `captured.out == ""`, `captured.err == ""`, et `not todo_file.exists()`.
3. **`test_done_unknown_empty_list_is_silent`** : crée une liste vide (via `add` puis `remove`, ou fichier contenant `[]`), exécute `main(["done", "3"])` → vérifie retour `0`, `captured.out == ""`, `captured.err == ""`.
4. **`test_done_existing_task_unchanged`** : ajoute la tâche `1`, exécute `main(["done", "1"])` → vérifie retour `0`, sortie `1 terminée`, et `1 [x] ...` dans `list`.
5. **`test_done_invalid_or_missing_id`** : vérifie que `main(["done", "abc"])` et `main(["done"])` lèvent `SystemExit` avec un code `!= 0`, un message non vide sur `stderr`, et ne modifient pas la liste existante.

Exécution de vérification :
- `uv run pytest tests/test_cli_done_silent.py tests/test_store.py` valide l'ensemble des nouveaux critères et la non-régression de la couche `Store`.
- `uv run pytest` (suite complète) **échouera sur `tests/test_cli.py::test_done_unknown_returns_1`** tant que le conflit n'est pas tranché.

## Risques

- **Risque critique (bloquant) — Contradiction directe entre l'issue #5 et `tests/test_cli.py`** : `tests_test_cli_test_done_unknown_returns_1` impose `main(["done", "3"]) == 1` alors que le critère n° 2 de l'issue impose `main(["done", "3"]) == 0` sans modifier `tests/test_cli.py`. Il est impossible de satisfaire simultanément les deux conditions et de faire passer la CI (`github_workflows_ci`). **Arbitrage requis avant merge** :
  - *Option A* : lever la contrainte sur `tests/test_cli.py` et mettre à jour (ou remplacer) `test_done_unknown_returns_1` pour refléter le nouveau contrat (`== 0`, sortie vide).
  - *Option B* : conserver le contrat historique (`== 1` sur identifiant inconnu) et introduire un comportement opt-in (ex. option dédiée) ou annuler l'issue #5.
  - *Interdit* : contourner le test par détection de l'environnement de test ou cas spécial sur l'identifiant `3`.
- **Asymétrie fonctionnelle entre `done` et `remove`** : `todo done <id>` sur un identifiant inconnu réussira en silence (`0`), tandis que `todo remove <id>` continuera d'afficher `tâche <id> introuvable` et de retourner `1`. Cette asymétrie est explicitement demandée par les *Boundaries* de la story, mais peut surprendre les utilisateurs ; bien la garder documentée.
- **Échec silencieux masquant les fautes de frappe** : un utilisateur tapant `todo done 12` au lieu de `todo done 2` n'aura aucun retour visuel ni code d'erreur. C'est le comportement spécifié, mais il rend le diagnostic plus difficile dans des scripts appelants.
