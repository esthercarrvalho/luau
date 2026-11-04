

class Pessoa:
    def __init__(self, nome, idade, telefone, email):
        self.__nome = self._validar_texto(nome, "nome")
        self.__idade = self._validar_idade(idade)
        self.__telefone = self._validar_texto(telefone, "telefone")
        self.__email = self._validar_email(email)


    # Validações
    def _validar_texto(self, valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(f"O campo {campo} é obrigatório.")
        return valor.strip()


    def _validar_idade(self, idade):
        if not isinstance(idade, int) or isinstance(idade, bool) or idade < 0:
            raise ValueError("A idade deve ser um número inteiro válido.")
        return idade


    def _validar_email(self, email):
        email = self._validar_texto(email, "email")
        if "@" not in email or "." not in email:
            raise ValueError("E-mail inválido.")
        return email


    # Getters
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


    # Atualizar informações
    def atualizar_dados(self, nome=None, idade=None,
                        telefone=None, email=None):


        if nome is not None:
            self.__nome = self._validar_texto(nome, "nome")


        if idade is not None:
            self.__idade = self._validar_idade(idade)


        if telefone is not None:
            self.__telefone = self._validar_texto(
                telefone, "telefone"
            )


        if email is not None:
            self.__email = self._validar_email(email)


    def exibir_dados(self):
        return (
            f"Nome: {self.nome}\n"
            f"Idade: {self.idade}\n"
            f"Telefone: {self.telefone}\n"
            f"E-mail: {self.email}"
        )


    def __str__(self):
        return self.exibir_dados()