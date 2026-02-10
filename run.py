"""
Entrypoint racine (lance le backend Flask).

Usage (depuis la racine du projet):
  python run.py
"""

from backend.app import create_app

flask_app = create_app()

if __name__ == "__main__":
    flask_app.run(debug=True, host="127.0.0.1", port=5000)