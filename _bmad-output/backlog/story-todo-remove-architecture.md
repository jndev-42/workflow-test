# Note d'architecture — `todo remove <id>`

- **Story** : `_bmad-output/backlog/story-todo-remove.md` (Issue `#2`)
- **Dépôt** : `jndev-42/workflow-test`
- **Branche** : `feature/issue-2`

## Contexte et choix directeurs

L'application suit une architecture simple en deux couches sans dépendance externe :

1. **Persistance** (`src/todo/store.py`) : classe `Store` manipulant une liste de `Task` sérialisée dans un fichier JSON local.
2. **Interface CLI** (`src/todo/cli.py`) : fonction `main()` utilisant `argparse` et instanciant `Store` à partir de la variable d'environnement `TODO_FILE` (par défaut `todo.json`).

La sous-commande `todo remove <id>` s'intègre directement dans ce modèle existant, en miroir exact de `todo done <id>` / `Store.complete(task_id)`. Aucune nouvelle dépendance ni nouveau module n'est nécessaire.

### Hypothèses retenues (mode sans questions)

- La signature `Store.remove(self, task_id: int) -> Task` retourne la tâche supprimée (cohérence avec `Store.add` et `Store.complete`) et lève `KeyError(task_id)` si l'identifiant est inconnu.
- Les messages utilisateur (`<id> supprimée` et `tâche <id> introuvable`) sont écrits sur `stdout` via `print()`, exactement comme `todo done <id>`.
- Les erreurs de syntaxe CLI (`todo remove` sans argument ou `todo remove abc`) sont laissées à `argparse` (`type=int`), qui affiche un message d'usage sur `stderr` et quitte avec un code non nul (`2`).
- Le mécanisme d'attribution des identifiants dans `Store.add()` (`max(..., default=0) + 1`) reste inchangé : aucune renumérotation après suppression.

## Nœuds du graphe

Nœuds extraits de `graphify-out/graph.json` touchés par le changement ou en interaction directe avec lui :

- `src_todo_store` (`src/todo/store.py`) — module de persistance à modifier.
- `src_todo_store_store` (`Store` dans `src/todo/store.py`) — classe à enrichir avec `.remove()`.
- `src_todo_store_store_load` (`Store.load()`) — appelée par `Store.remove()` pour charger la liste courante (renvoie `[]` si le fichier n'existe pas).
- `src_todo_store_store_save` (`Store.save()`) — appelée par `Store.remove()` uniquement lorsqu'une tâche est effectivement supprimée.
- `src_todo_store_store_complete` (`Store.complete()`) — méthode de référence pour la recherche par `task_id` et la levée de `KeyError(task_id)`.
- `src_todo_store_store_add` (`Store.add()`) — inchangée, impact indirect sur le calcul du prochain `id` après suppression (voir section Risques).
- `src_todo_store_task` (`Task` dans `src/todo/store.py`) — type de retour de `Store.remove()`.
- `src_todo_cli` (`src/todo/cli.py`) — module CLI à modifier.
- `src_todo_cli_main` (`main()` dans `src/todo/cli.py`) — ajout du sous-parseur `remove` et du branchement d'exécution.
- `src_todo_cli_rationale_1` (docstring de `src/todo/cli.py`) — à actualiser en `todo add|list|done|remove`.
- `tests_test_store` (`tests/test_store.py`) — ajout des tests unitaires de `Store.remove()`.
- `tests_test_cli` (`tests/test_cli.py`) — ajout des tests CLI de `todo remove`.

> **Remarque sur le graphe (`graphify`)** : le dépôt ne possède pas de fichier `.graphifyignore` excluant la documentation, les PDF, les images, les vidéos (ainsi que `_bmad/` et `.agents/`). Lors de `graphify update . --no-cluster`, 771 fichiers (10 622 nœuds) ont donc été indexés au lieu du seul code applicatif. Ajouter un `.graphifyignore` adapté est recommandé hors du périmètre de cette story.

## Fichiers à créer ou modifier

Aucun fichier à créer.

| Fichier | Nature du changement |
| --- | --- |
| `src/todo/store.py` | Ajouter la méthode `Store.remove(self, task_id: int) -> Task`. |
| `src/todo/cli.py` | Mettre à jour la docstring du module, déclarer le sous-parseur `remove` avec l'argument `id` (`type=int`), et traiter `args.cmd == "remove"` dans `main()`. |
| `tests/test_store.py` | Ajouter les tests unitaires couvrant `Store.remove()`. |
| `tests/test_cli.py` | Ajouter les tests CLI couvrant `todo remove` (succès, tâche terminée, dernière tâche, ID inconnu, fichier absent, ID invalide/manquant). |
| `README.md` *(optionnel)* | Ajouter `uv run todo remove 1` dans la section `Utiliser` si souhaité par l'équipe. |

## Interface à ajouter

### 1. Méthode `Store.remove` (`src/todo/store.py`)

```python
def remove(self, task_id: int) -> Task:
    tasks = self.load()
    for index, task in enumerate(tasks):
        if task.id == task_id:
            removed = tasks.pop(index)
            self.save(tasks)
            return removed
    raise KeyError(task_id)
```

- Si le fichier n'existe pas ou est vide, `self.load()` renvoie `[]` : `KeyError(task_id)` est levée sans appel à `self.save()`, ce qui évite de créer un fichier vide parasite.
- Si la dernière tâche est supprimée, `self.save([])` écrit `[]` dans le fichier JSON ; `todo list` retourne ensuite une liste vide avec le code `0`.
- L'ordre, les identifiants, les titres et l'état `done` des autres tâches ne sont pas modifiés.

### 2. Sous-commande `todo remove <id>` (`src/todo/cli.py`)

Dans `main(argv: list[str] | None = None) -> int` :

- Déclaration du sous-parseur :
  ```python
  remove = sub.add_parser("remove")
  remove.add_argument("id", type=int)
  ```
- Branchement dans la dispatch `if / elif` (avant le `else` de `list`, ou avec un `elif args.cmd == "list":` explicite) :
  ```python
  elif args.cmd == "remove":
      try:
          task = store.remove(args.id)
      except KeyError:
          print(f"tâche {args.id} introuvable")
          return 1
      print(f"{task.id} supprimée")
  ```
- Codes de sortie :
  - `0` : tâche supprimée.
  - `1` : identifiant inconnu (liste existante, vide ou fichier inexistant).
  - `2` (via `argparse`) : argument manquant ou non entier.

## Tests à écrire

### `tests/test_store.py`

1. **`test_remove_deletes_existing_task`** : ajoute deux tâches (`1` non terminée, `2` terminée), appelle `store.remove(1)`, vérifie que la tâche retournée a `id == 1` et que `store.load()` ne contient plus que la tâche `2` (ID, titre et `done=True` inchangés).
2. **`test_remove_done_task`** : marque une tâche comme terminée puis la supprime via `store.remove()`, vérifie qu'elle n'est plus dans `store.load()`.
3. **`test_remove_last_task_leaves_empty_list`** : supprime l'unique tâche, vérifie que `store.load() == []`.
4. **`test_remove_unknown_raises`** :
   - sur un store inexistant : `pytest.raises(KeyError)` et le fichier JSON n'est pas créé ;
   - sur un store contenant une tâche `1` : `store.remove(99)` lève `KeyError` et la tâche `1` reste intacte.

### `tests/test_cli.py`

1. **`test_remove_existing_task`** : ajoute deux tâches, marque la `2` comme terminée, exécute `main(["remove", "1"])` → retour `0`, sortie contenant `1 supprimée` ; puis `main(["list"])` → retour `0`, la tâche `1` n'apparaît plus et `2 [x] ...` reste affichée.
2. **`test_remove_done_task`** : exécute `main(["remove", "2"])` sur une tâche terminée → retour `0`, sortie contenant `2 supprimée`.
3. **`test_remove_last_task_then_list`** : supprime l'unique tâche → retour `0`, puis `main(["list"])` → retour `0` et sortie vide.
4. **`test_remove_unknown_returns_1`** :
   - sur une liste contenant la tâche `1` : `main(["remove", "99"]) == 1`, sortie contenant `tâche 99 introuvable`, et la tâche `1` est toujours présente via `list` ;
   - sur un fichier inexistant : `main(["remove", "1"]) == 1` et sortie contenant `tâche 1 introuvable`.
5. **`test_remove_invalid_or_missing_id`** : `main(["remove", "abc"])` et `main(["remove"])` lèvent `SystemExit` avec un code non nul (`!= 0`), sans modifier la liste existante.

Exécuter `uv run pytest` pour valider les nouveaux tests et la non-régression des commandes `add`, `list` et `done`.

## Risques

- **Réutilisation d'identifiant après suppression de l'ID maximal** : `Store.add()` (`src_todo_store_store_add`) calcule le nouvel ID via `max((t.id for t in tasks), default=0) + 1`. Supprimer la tâche ayant le plus grand ID (ou la dernière tâche restante) fera réattribuer cet ID au prochain `todo add`. Ce comportement est conforme aux hypothèses de la story, mais à garder en tête si des références externes durables aux IDs sont ajoutées plus tard.
- **Branche `else:` par défaut dans `main()`** : `list` est actuellement géré par le `else:` final dans `src_todo_cli_main`. Veiller à placer `elif args.cmd == "remove":` avant le `else:` (ou à remplacer `else:` par `elif args.cmd == "list":`) pour ne pas casser `todo list`.
- **Cohérence `stdout` / `stderr`** : les messages d'erreur métier (`tâche <id> introuvable`) sont imprimés sur `stdout` comme pour `todo done`, tandis que les erreurs `argparse` partent sur `stderr`. Si un script appelant redirige uniquement `stderr`, il ne verra pas l'erreur métier ; ce compromis préserve la cohérence avec `done` et les tests existants.
- **Écriture JSON non atomique** : `Store.save()` (`src_todo_store_store_save`) utilise `Path.write_text()`. Risque faible pour une CLI locale mono-processus, conservé tel quel pour ne pas sur-complexifier le dépôt.
- **Graphe non filtré (`.graphifyignore` absent)** : risque de bruit dans `graphify-out/graph.json` et de ralentissement des mises à jour tant que `.graphifyignore` n'exclut pas la doc, les médias, `_bmad/` et `.agents/`.
