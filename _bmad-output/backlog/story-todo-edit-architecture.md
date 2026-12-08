# Note d'architecture — `todo edit <id> <titre>`

- **Story** : `_bmad-output/backlog/story-todo-edit.md` (Issue `#7`)
- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-7`

## Contexte et choix directeurs

L'application repose sur deux modules sans dépendance externe :

1. **Persistance** (`src/todo/store.py`) : classe `Store` lisant et écrivant une liste de `Task` dans un fichier JSON local.
2. **Interface CLI** (`src/todo/cli.py`) : fonction `main()` reposant sur `argparse` et instanciant `Store` depuis `TODO_FILE` (par défaut `todo.json`).

La sous-commande `todo edit <id> <titre>` s'intègre directement dans cette séparation : la validation du titre et la mise à jour en place de la tâche vivent dans une nouvelle méthode `Store.edit(task_id, title)`, tandis que `main()` déclare le sous-parseur `edit`, traduit les exceptions métier (`ValueError`, `KeyError`) en messages clairs avec code de retour `1`, et affiche la confirmation `<id> <titre>` avec code de retour `0`. Aucune nouvelle dépendance ni nouveau module n'est requis.

### Hypothèses retenues (mode sans questions)

- **Validation du titre en premier** : `Store.edit()` nettoie et valide `title` (`title.strip()`, lève `ValueError("le titre est vide")` si vide) avant de charger le fichier JSON, exactement comme `Store.add()`. Si `id` est inconnu et `title` vide simultanément, l'erreur de titre vide est renvoyée sans accès disque.
- **Format des messages et flux** : la confirmation (`<id> <titre>`) et les erreurs métier (`tâche <id> introuvable`, `le titre est vide`) sont écrites sur `stdout` via `print()`, en cohérence avec `todo add`, `todo done` et `todo remove`.
- **Erreurs de syntaxe CLI** : les arguments manquants (`todo edit`, `todo edit 1`) ou un identifiant non entier (`todo edit abc "titre"`) sont gérés par `argparse` (`type=int`), qui écrit l'erreur d'usage sur `stderr` et lève `SystemExit` avec un code non nul (`2`).
- **Commandes existantes inchangées** : `add`, `list`, `done` et `remove` ne sont pas modifiées (y compris le fait que `add` ne capture pas `ValueError` dans `cli.py`).

## Nœuds du graphe

Nœuds extraits de `graphify-out/graph.json` (`.graphifyignore` présent et configuré pour exclure la documentation, les PDF, les images, les vidéos et l'outillage BMAD) touchés par le changement ou servant de référence directe :

- `src_todo_store` (`src/todo/store.py`) — module de persistance à modifier.
- `src_todo_store_store` (`Store` dans `src/todo/store.py`) — classe à enrichir avec `.edit()`.
- `src_todo_store_store_load` (`Store.load()`) — appelée par `Store.edit()` pour lire les tâches existantes (`[]` si le fichier n'existe pas).
- `src_todo_store_store_save` (`Store.save()`) — appelée par `Store.edit()` uniquement si le titre est valide et la tâche trouvée.
- `src_todo_store_store_add` (`Store.add()`) — référence pour la normalisation `title.strip()` et la levée de `ValueError("le titre est vide")`.
- `src_todo_store_store_complete` (`Store.complete()`) — référence pour la modification en place d'un champ de `Task` sans changer sa position ni ses autres attributs, et la levée de `KeyError(task_id)`.
- `src_todo_store_store_remove` (`Store.remove()`) — référence pour la non-création du fichier JSON lorsque `task_id` est introuvable.
- `src_todo_store_task` (`Task` dans `src/todo/store.py`) — modèle muté en place (`task.title = title`) et retourné par `Store.edit()`.
- `src_todo_cli` (`src/todo/cli.py`) — module CLI à modifier.
- `src_todo_cli_main` (`main()` dans `src/todo/cli.py`) — ajout du sous-parseur `edit` et de son branchement d'exécution.
- `src_todo_cli_rationale_1` (docstring de `src/todo/cli.py`) — à actualiser en `todo add|list|done|remove|edit`.
- `tests_test_store` (`tests/test_store.py`) — ajout des tests unitaires de `Store.edit()`.
- `tests_test_cli` (`tests/test_cli.py`) — ajout des tests CLI de `todo edit`.

## Fichiers à créer ou modifier

Aucun fichier à créer.

| Fichier | Nature du changement |
| --- | --- |
| `src/todo/store.py` | Ajouter la méthode `Store.edit(self, task_id: int, title: str) -> Task`. |
| `src/todo/cli.py` | Mettre à jour la docstring du module, déclarer le sous-parseur `edit` avec les arguments `id` (`type=int`) et `title`, et traiter `args.cmd == "edit"` dans `main()`. |
| `tests/test_store.py` | Ajouter les tests unitaires couvrant `Store.edit()`. |
| `tests/test_cli.py` | Ajouter les tests CLI couvrant `todo edit` (tâche non terminée, tâche terminée, espaces autour du titre, ID inconnu, fichier inexistant/vide, titre vide/espaces, arguments invalides ou manquants). |
| `README.md` *(optionnel)* | Ajouter un exemple `uv run todo edit 1 "acheter du lait"` dans la section `Utiliser` si souhaité. |

## Interface à ajouter

### 1. Méthode `Store.edit` (`src/todo/store.py`)

```python
def edit(self, task_id: int, title: str) -> Task:
    title = title.strip()
    if not title:
        raise ValueError("le titre est vide")
    tasks = self.load()
    for task in tasks:
        if task.id == task_id:
            task.title = title
            self.save(tasks)
            return task
    raise KeyError(task_id)
```

- La mutation en place (`task.title = title`) garantit que `task.id`, `task.done` et l'ordre des tâches dans la liste restent inchangés.
- En cas de titre vide ou d'identifiant inconnu, `self.save()` n'est pas appelée : la liste existante reste intacte et aucun fichier JSON n'est créé s'il n'existait pas.

### 2. Sous-commande `todo edit <id> <titre>` (`src/todo/cli.py`)

Dans `main(argv: list[str] | None = None) -> int` :

- Déclaration du sous-parseur :
  ```python
  edit = sub.add_parser("edit")
  edit.add_argument("id", type=int)
  edit.add_argument("title")
  ```
- Branchement dans la chaîne `if / elif` (avant le `else` de `list`) :
  ```python
  elif args.cmd == "edit":
      try:
          task = store.edit(args.id, args.title)
      except KeyError:
          print(f"tâche {args.id} introuvable")
          return 1
      except ValueError as exc:
          print(exc)
          return 1
      print(f"{task.id} {task.title}")
  ```
- Codes de sortie :
  - `0` : tâche renommée avec succès (`<id> <titre>` affiché).
  - `1` : identifiant inconnu (`tâche <id> introuvable`) ou titre vide / uniquement espaces (`le titre est vide`).
  - `2` (via `argparse`) : argument manquant ou `<id>` non entier.

## Tests à écrire

### `tests/test_store.py`

1. **`test_edit_renames_existing_task`** : ajoute deux tâches (`1` non terminée, `2` terminée), appelle `store.edit(1, "acheter du lait")`, vérifie la tâche retournée (`id == 1`, `title == "acheter du lait"`, `done is False`), l'ordre conservé dans `store.load()` et l'intégrité de la tâche `2`.
2. **`test_edit_preserves_done_state`** : appelle `store.edit(2, "appeler le dentiste")` sur une tâche terminée, vérifie `done is True` et le nouveau titre.
3. **`test_edit_strips_title`** : appelle `store.edit(1, "  acheter du beurre  ")`, vérifie que le titre stocké et retourné est `"acheter du beurre"`.
4. **`test_edit_rejects_empty_title`** : vérifie que `store.edit(1, "")` et `store.edit(1, "   ")` lèvent `ValueError` sans modifier le titre ni l'état de la tâche `1`.
5. **`test_edit_unknown_raises`** :
   - sur un fichier inexistant : `pytest.raises(KeyError)` et le fichier JSON n'est pas créé ;
   - sur une liste existante : `store.edit(99, "nouveau titre")` lève `KeyError` et la tâche `1` reste intacte.

### `tests/test_cli.py`

1. **`test_edit_existing_task`** : ajoute `1` (non terminée) et `2` (terminée), exécute `main(["edit", "1", "acheter du lait"])` → retour `0`, sortie exacte `1 acheter du lait` ; puis `main(["list"])` → `1 [ ] acheter du lait` suivi de `2 [x] appeler le médecin`.
2. **`test_edit_done_task`** : exécute `main(["edit", "2", "appeler le dentiste"])` → retour `0`, sortie `2 appeler le dentiste`, puis `list` affiche `2 [x] appeler le dentiste`.
3. **`test_edit_strips_whitespace`** : exécute `main(["edit", "1", "  acheter du beurre  "])` → retour `0`, sortie `1 acheter du beurre`, puis `list` affiche `1 [ ] acheter du beurre`.
4. **`test_edit_unknown_returns_1`** :
   - fichier inexistant : `main(["edit", "1", "nouveau titre"]) == 1`, sortie contenant `tâche 1 introuvable`, fichier non créé ;
   - liste vide (après `add` puis `remove`) : `main(["edit", "1", "nouveau titre"]) == 1`, sortie contenant `tâche 1 introuvable` ;
   - liste existante : `main(["edit", "99", "nouveau titre"]) == 1`, sortie contenant `tâche 99 introuvable`, tâche `1` inchangée dans `list`.
5. **`test_edit_empty_title_returns_1`** : pour `""` et `"   "`, `main(["edit", "1", titre]) == 1`, sortie non vide indiquant le titre vide (`le titre est vide`), et la tâche `1` conserve son titre et son état dans `list`.
6. **`test_edit_invalid_or_missing_args`** : `main(["edit", "abc", "nouveau titre"])`, `main(["edit", "1"])` et `main(["edit"])` lèvent `SystemExit` avec `code != 0`, `stderr` non vide, et la liste existante reste inchangée.

Exécuter `uv run pytest` pour valider l'ensemble de la suite et la non-régression des commandes `add`, `list`, `done` et `remove`.

## Risques

- **Oubli de la capture de `ValueError` dans `cli.py`** : contrairement à `done` et `remove` qui ne lèvent que `KeyError`, `Store.edit()` lève aussi `ValueError` pour un titre vide. Sans `except ValueError`, la CLI afficherait une trace Python au lieu d'un message clair avec code de sortie `1`.
- **Création involontaire de `todo.json`** : si `self.save()` était appelée avant vérification ou sur erreur, un fichier vide serait créé sur `todo edit 1 "x"` sans fichier préalable. Ne sauvegarder qu'après avoir trouvé la tâche écarte ce risque.
- **Collision avec le `else:` de `list` dans `cli.py`** : le branchement `elif args.cmd == "edit":` doit impérativement être placé avant le `else:` final, sinon `todo edit` exécuterait `list`.
- **Titres commençant par `-`** : avec `argparse`, un titre comme `"-urgent"` peut être interprété comme une option par défaut (sauf usage de `--`). Comportement identique à `todo add <titre>`, acceptable dans le périmètre de la story.
