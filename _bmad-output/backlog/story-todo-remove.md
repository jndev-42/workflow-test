---
id: 1
type: story
title: "Supprimer une tâche avec todo remove <id>"
sources: []
companions: []
after: []
refined: true
hitl: false
risk: low
---

# Supprimer une tâche avec todo remove <id>

## Description

Permettre à l'utilisateur de supprimer une tâche existante de sa liste en ligne de commande via `todo remove <id>`. Si l'identifiant demandé n'existe pas, la commande affiche une erreur claire, laisse la liste intacte et se termine avec un code de sortie non nul, sans modifier le comportement des commandes existantes (`add`, `list`, `done`).

## Requirements

1. **Suppression d'une tâche existante**
   **Given** une liste contenant les tâches `1` (« acheter du pain », non terminée) et `2` (« appeler le médecin », terminée)
   **When** l'utilisateur exécute `todo remove 1`
   **Then** la tâche `1` n'apparaît plus dans la liste retournée par `todo list`
   **And** la tâche `2` reste présente avec son identifiant `2`, son titre et son état inchangés
   **And** un message de confirmation `<id> supprimée` (ici `1 supprimée`) s'affiche
   **And** la commande se termine avec le code de sortie `0`

2. **Suppression d'une tâche déjà terminée**
   **Given** une liste contenant une tâche `2` marquée comme terminée
   **When** l'utilisateur exécute `todo remove 2`
   **Then** la tâche `2` est supprimée de la liste
   **And** la commande affiche `2 supprimée` et se termine avec le code de sortie `0`

3. **Suppression de la dernière tâche restante**
   **Given** une liste contenant uniquement la tâche `1`
   **When** l'utilisateur exécute `todo remove 1`
   **Then** la liste devient vide (un `todo list` ultérieur n'affiche aucune tâche et sort avec le code `0`)
   **And** la commande `todo remove 1` se termine avec le code de sortie `0`

4. **Identifiant inconnu sur une liste existante**
   **Given** une liste contenant uniquement la tâche `1`
   **When** l'utilisateur exécute `todo remove 99`
   **Then** un message d'erreur clair indiquant que la tâche `99` est introuvable s'affiche (ex. `tâche 99 introuvable`)
   **And** la tâche `1` reste intacte dans la liste
   **And** la commande se termine avec un code de sortie non nul (`1`)

5. **Identifiant inconnu lorsque le fichier de tâches n'existe pas ou est vide**
   **Given** aucun fichier de tâches existant (ou une liste vide)
   **When** l'utilisateur exécute `todo remove 1`
   **Then** un message d'erreur clair indiquant que la tâche `1` est introuvable s'affiche
   **And** la commande se termine avec un code de sortie non nul (`1`)

6. **Identifiant invalide ou manquant**
   **Given** n'importe quel état de la liste des tâches
   **When** l'utilisateur exécute `todo remove abc` ou `todo remove` sans argument
   **Then** la CLI rejette la commande avec un message d'erreur d'usage clair
   **And** la liste des tâches n'est pas modifiée
   **And** la commande se termine avec un code de sortie non nul

## Boundaries

- Must not change: le comportement, les arguments, le format de sortie et les codes de retour des commandes existantes `todo add <titre>`, `todo list` et `todo done <id>`.
- Must not change: la sélection du fichier de tâches via la variable d'environnement `TODO_FILE` (avec repli par défaut sur `todo.json`).
- Hors périmètre : suppression de plusieurs identifiants en un seul appel, suppression par filtre (ex. toutes les tâches terminées), demande de confirmation interactive, mécanisme d'annulation ou de corbeille, et renumérotation des tâches restantes après suppression.

## References

- issue — https://github.com/jndev-42/workflow-test/issues/2, Issue #2
- readme — README.md, Utiliser

## Notes

- Assumption: le message de confirmation suit le format de `todo done <id>` (`<id> supprimée`), et le message d'erreur pour un identifiant inconnu suit le même format (`tâche <id> introuvable`) avec le code de sortie `1`.
- Assumption: la suppression est immédiate, sans confirmation interactive ni option `--force`.
- Assumption: la commande accepte un unique identifiant entier `<id>` par invocation.
- Assumption: les identifiants des tâches restantes ne sont pas renumérotés après une suppression ; un ajout ultérieur continue d'utiliser le mécanisme d'incrément existant.
- Assumption: risque évalué à `low` car il s'agit d'une sous-commande CLI isolée sur un fichier JSON local, sans impact sur les commandes existantes.
