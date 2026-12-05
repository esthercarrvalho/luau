from app.exceptions import DadoInvalidoError


class Pessoa:
    """Classe base de Convidado e Organizador."""

    def __init__(self, nome, idade, telefone, email, id=None):
        self.__id = id
        self.__nome = self._validar_texto(nome, "nome")
        self.__idade = self._validar_idade(idade)
        self.__telefone = self._validar_texto(telefone, "telefone")
        self.__email = self._validar_email(email)

    # Validações
    def _validar_texto(self, valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalidoError(f"O campo {campo} é obrigatório.")
        return valor.strip()

    def _validar_idade(self, idade):
        if (not isinstance(idade, int) or isinstance(idade, bool)
                or not 0 <= idade <= 130):
            raise DadoInvalidoError(
                "A idade deve ser um número inteiro entre 0 e 130."
            )
        return idade

    def _validar_email(self, email):
        email = self._validar_texto(email, "e-mail")
        antes, _, depois = email.partition("@")
        if not antes or "." not in depois or " " in email or depois.endswith("."):
            raise DadoInvalidoError("E-mail inválido.")
        return email

    # Getters
    @property
    def id(self):
        return self.__id

    @property
    def nome(self):
        return self.__nome

    @property
    def idade(self):
        return self.__idade

    @property
    def telefone(self):
        return self.__telefone

    @property
    def email(self):
        return self.__email

    @property
    def tipo(self):
        return "Pessoa"

    # Atualizar informações (valida tudo antes de alterar qualquer campo)
    def atualizar_dados(self, nome=None, idade=None, telefone=None, email=None):
        novo_nome = self.__nome if nome is None else self._validar_texto(nome, "nome")
        nova_idade = self.__idade if idade is None else self._validar_idade(idade)
        novo_telefone = (self.__telefone if telefone is None
                         else self._validar_texto(telefone, "telefone"))
        novo_email = self.__email if email is None else self._validar_email(email)

        self.__nome = novo_nome
        self.__idade = nova_idade
        self.__telefone = novo_telefone
        self.__email = novo_email

    def exibir_dados(self):
        return (
            f"Nome: {self.nome}\n"
            f"Idade: {self.idade}\n"
            f"Telefone: {self.telefone}\n"
            f"E-mail: {self.email}"
        )

    def __str__(self):
        return self.exibir_dados()
