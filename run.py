"""Ponto de entrada da aplicação web: python run.py"""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    # O modo debug fica desligado por padrão; ligue com LUAU_DEBUG=1.
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("LUAU_DEBUG") == "1")
