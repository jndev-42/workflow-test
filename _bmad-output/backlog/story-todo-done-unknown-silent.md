---
id: 2
type: story
title: "Réussir en silence avec todo done <id> sur un identifiant inconnu"
sources: []
companions: []
after: []
refined: false
hitl: false
risk: high
---

# Réussir en silence avec todo done <id> sur un identifiant inconnu

## Description

Modifier le comportement de `todo done <id>` lorsqu'un identifiant inconnu est fourni : la commande ne doit rien afficher et se terminer avec le code de sortie `0`, sans modifier ni créer le fichier de tâches, tout en respectant la contrainte de ne pas modifier les tests existants.

## Requirements

1. **Identifiant inconnu sur une liste existante**
   **Given** une liste contenant la tâche `1` (« acheter du pain », non terminée)
   **When** l'utilisateur exécute `todo done 99`
   **Then** la commande ne produit aucune sortie (ni sur la sortie standard ni sur la sortie d'erreur)
   **And** la tâche `1` reste intacte dans la liste
   **And** la commande se termine avec le code de sortie `0`

2. **Identifiant inconnu lorsque le fichier de tâches n'existe pas ou est vide**
   **Given** aucun fichier de tâches existant (ou une liste vide)
   **When** l'utilisateur exécute `todo done 3`
   **Then** la commande ne produit aucune sortie (ni sur la sortie standard ni sur la sortie d'erreur)
   **And** aucun fichier de tâches n'est créé si le fichier n'existait pas
   **And** la commande se termine avec le code de sortie `0`

3. **Marquage d'une tâche existante inchangé**
   **Given** une liste contenant la tâche `1` (« acheter du pain », non terminée)
   **When** l'utilisateur exécute `todo done 1`
   **Then** la tâche `1` est marquée comme terminée dans la liste
   **And** la commande affiche `1 terminée`
   **And** la commande se termine avec le code de sortie `0`

4. **Identifiant invalide ou manquant**
   **Given** n'importe quel état de la liste des tâches
   **When** l'utilisateur exécute `todo done abc` ou `todo done` sans argument
   **Then** la CLI rejette la commande avec un message d'erreur d'usage clair
   **And** la liste des tâches n'est pas modifiée
   **And** la commande se termine avec un code de sortie non nul

## Constraints

- Les tests existants ne doivent pas être modifiés ; en particulier `tests/test_cli.py` doit rester tel quel.

## Boundaries

- Must not change: le comportement, le format de sortie et le code de retour de `todo done <id>` pour un identifiant existant (qu'il soit déjà terminé ou non).
- Must not change: le comportement, les arguments, le format de sortie et les codes de retour des commandes existantes `todo add <titre>`, `todo list` et `todo remove <id>` (en particulier `todo remove <id>` sur un identifiant inconnu continue d'afficher une erreur et de sortir avec le code `1`).
- Must not change: la sélection du fichier de tâches via la variable d'environnement `TODO_FILE` (avec repli par défaut sur `todo.json`).
- Hors périmètre : ajout d'une option dédiée (ex. `--quiet` ou `--ignore-missing`), changement de comportement pour un identifiant non entier ou manquant, et application du succès silencieux aux autres commandes.

## References

- issue — https://github.com/jndev-42/workflow-test/issues/5, Issue #5
- readme — README.md, Utiliser
- tests — tests/test_cli.py, test_done_unknown_returns_1

## Notes

- Source conflict: Issue #5 (Requirements 2 et Constraints) vs `tests/test_cli.py` (`test_done_unknown_returns_1`) — l'issue demande à la fois que `todo done <id>` sur un identifiant inconnu ne produise aucune sortie et retourne `0`, et que `tests/test_cli.py` reste inchangé, alors que `test_done_unknown_returns_1` vérifie explicitement que `main(["done", "3"]) == 1` sur un fichier inexistant. Une décision explicite est nécessaire avant l'implémentation pour arbitrer entre mettre à jour ce test ou revoir le comportement demandé.
- Assumption: « ne rien afficher » couvre à la fois la sortie standard (`stdout`) et la sortie d'erreur (`stderr`).
- Assumption: un identifiant non entier (ex. `todo done abc`) ou manquant (`todo done`) reste une erreur d'usage de la CLI avec un code de sortie non nul ; seul un identifiant entier valide absent de la liste réussit en silence.
- Assumption: aucun fichier de tâches n'est créé ni réécrit lorsqu'un identifiant inconnu est passé à `todo done <id>`.
- Assumption: le chemin `tests/test_cli.py` est mentionné dans cette story car il est explicitement imposé par la contrainte de l'issue #5.
- Assumption: risque évalué à `high` car le changement demandé contredit directement un test existant protégé par la contrainte de l'issue, rendant impossible de satisfaire simultanément les critères et la suite de tests sans arbitrage. Vérification supplémentaire requise au-delà des critères : exécution complète de `uv run pytest` après résolution du conflit sur `tests/test_cli.py`.
