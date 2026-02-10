# Multi Company

Application SaaS multi-entreprises (multi-tenant) : authentification JWT, gestion des entreprises, projets et tâches, tableau de bord, notifications et exports.

## Prérequis

- Python 3.10+ (testé avec Python 3.10/3.13)

## Installation

Depuis la racine du projet :

```bash
python -m pip install -r backend/requirements.txt
```

## Lancer l'application

```bash
python run.py
```

Ouvrir : http://127.0.0.1:5000

## Notes

- Le token JWT est stocké en local par l'interface Web (localStorage).
- Les opérations projets/tâches nécessitent le header `X-Company-Id` (géré automatiquement par l'interface).
- Les exports Excel sont disponibles via l'interface (onglet Exports).
