# Multi_Company (Flask)

## Installation
1) Créer venv et installer deps
2) Configurer .env
3) Init DB + migrations
4) Lancer l'app

## Commandes
- Windows PowerShell (exemple) :
  - pip install -r requirements.txt
  - flask --app run.py db init
  - flask --app run.py db migrate -m "init"
  - flask --app run.py db upgrade
  - python run.py

## Auth
- POST /auth/register
- POST /auth/login
- GET /auth/me

## Multi-entreprises
- Header requis pour endpoints company-scoped : X-Company-Id: <id>
# Multi_company
