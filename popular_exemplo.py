"""Preenche o banco com os dados de exemplo: python popular_exemplo.py"""

from app import create_app
from app.exemplo import popular
from app.servicos import criar_servicos

app = create_app()

if __name__ == "__main__":
    if popular(criar_servicos(app.config["DATABASE"])):
        print("Dados de exemplo cadastrados.")
    else:
        print("O banco já tem dados; nada foi alterado.")
