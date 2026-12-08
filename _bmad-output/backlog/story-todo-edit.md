---
id: 2
type: story
title: "Renommer une tâche avec todo edit <id> <titre>"
sources: []
companions: []
after: []
refined: true
hitl: false
risk: low
---

# Renommer une tâche avec todo edit <id> <titre>

## Description

Permettre à l'utilisateur de renommer une tâche existante de sa liste en ligne de commande via `todo edit <id> <titre>`, sans modifier son état ni son identifiant. Si l'identifiant demandé n'existe pas ou si le nouveau titre est vide, la commande affiche une erreur claire, laisse la liste intacte et se termine avec un code de sortie non nul, sans modifier le comportement des commandes existantes (`add`, `list`, `done`, `remove`).

## Requirements

1. **Renommage d'une tâche non terminée**
   **Given** une liste contenant les tâches `1` (« acheter du pain », non terminée) et `2` (« appeler le médecin », terminée)
   **When** l'utilisateur exécute `todo edit 1 "acheter du lait"`
   **Then** la tâche `1` apparaît dans la liste retournée par `todo list` comme `1 [ ] acheter du lait` (son identifiant et son état non terminé sont conservés)
   **And** la tâche `2` reste présente avec son identifiant `2`, son titre « appeler le médecin » et son état terminé inchangés
   **And** un message de confirmation `<id> <titre>` (ici `1 acheter du lait`) s'affiche
   **And** la commande se termine avec le code de sortie `0`

2. **Renommage d'une tâche déjà terminée**
   **Given** une liste contenant la tâche `2` (« appeler le médecin », marquée comme terminée)
   **When** l'utilisateur exécute `todo edit 2 "appeler le dentiste"`
   **Then** la tâche `2` apparaît dans la liste retournée par `todo list` comme `2 [x] appeler le dentiste` (son état terminé est conservé)
   **And** la commande affiche `2 appeler le dentiste` et se termine avec le code de sortie `0`

3. **Normalisation des espaces en début et fin de titre**
   **Given** une liste contenant la tâche `1` (« acheter du pain », non terminée)
   **When** l'utilisateur exécute `todo edit 1 "  acheter du beurre  "`
   **Then** la tâche `1` est enregistrée et affichée avec le titre nettoyé `acheter du beurre`
   **And** la commande affiche `1 acheter du beurre` et se termine avec le code de sortie `0`

4. **Identifiant inconnu sur une liste existante**
   **Given** une liste contenant uniquement la tâche `1` (« acheter du pain », non terminée)
   **When** l'utilisateur exécute `todo edit 99 "nouveau titre"`
   **Then** un message d'erreur clair indiquant que la tâche `99` est introuvable s'affiche (`tâche 99 introuvable`)
   **And** la tâche `1` reste intacte dans la liste
   **And** la commande se termine avec un code de sortie non nul (`1`)

5. **Identifiant inconnu lorsque le fichier de tâches n'existe pas ou est vide**
   **Given** aucun fichier de tâches existant (ou une liste vide)
   **When** l'utilisateur exécute `todo edit 1 "nouveau titre"`
   **Then** un message d'erreur clair indiquant que la tâche `1` est introuvable s'affiche (`tâche 1 introuvable`)
   **And** aucun fichier de tâches n'est créé s'il n'existait pas
   **And** la commande se termine avec un code de sortie non nul (`1`)

6. **Nouveau titre vide ou composé uniquement d'espaces**
   **Given** une liste contenant la tâche `1` (« acheter du pain », non terminée)
   **When** l'utilisateur exécute `todo edit 1 ""` ou `todo edit 1 "   "`
   **Then** un message d'erreur clair indiquant que le titre est vide s'affiche
   **And** la tâche `1` conserve son titre « acheter du pain » et son état inchangés
   **And** la commande se termine avec un code de sortie non nul (`1`)

7. **Arguments invalides ou manquants**
   **Given** n'importe quel état de la liste des tâches
   **When** l'utilisateur exécute `todo edit abc "nouveau titre"`, `todo edit 1`, ou `todo edit` sans argument
   **Then** la CLI rejette la commande avec un message d'erreur d'usage clair
   **And** la liste des tâches n'est pas modifiée
   **And** la commande se termine avec un code de sortie non nul

## Boundaries

- Must not change: le comportement, les arguments, le format de sortie et les codes de retour des commandes existantes `todo add <titre>`, `todo list`, `todo done <id>` et `todo remove <id>`.
- Must not change: la sélection du fichier de tâches via la variable d'environnement `TODO_FILE` (avec repli par défaut sur `todo.json`).
- Hors périmètre : modification de l'état d'une tâche lors de l'édition, édition interactive dans un éditeur externe, renommage de plusieurs tâches en un seul appel, historique des anciens titres ou annulation, et réordonnancement des tâches dans la liste.

## References

- issue — https://github.com/jndev-42/workflow-test/issues/7, Issue #7
- readme — README.md, Utiliser

## Notes

- Assumption: le message de confirmation suit le format de `todo add <titre>` (`<id> <titre>`), et le message d'erreur pour un identifiant inconnu suit le format de `todo done <id>` et `todo remove <id>` (`tâche <id> introuvable`) avec le code de sortie `1`.
- Assumption: comme pour `todo add <titre>`, les espaces en début et fin de `<titre>` sont supprimés et un titre vide (ou composé uniquement d'espaces) est refusé avec un message d'erreur clair et le code de sortie `1`, sans modifier la tâche.
- Assumption: la commande accepte exactement deux arguments positionnels (`<id>` entier et `<titre>` chaîne) ; un titre contenant des espaces est passé entre guillemets en un seul argument.
- Assumption: la position de la tâche dans la liste et son identifiant ne changent pas lors du renommage.
- Assumption: risque évalué à `low` car il s'agit d'une sous-commande CLI isolée sur un fichier JSON local, sans impact sur les commandes existantes.
