# Diagrama de classes

![Diagrama de classes](diagramas/classes.png)

- **Herança:** `Convidado` e `Organizador` herdam de `Pessoa`; `AtividadeEsportiva` e `AtividadeRecreativa` de `Atividade`; `Alimento`, `Bebida` e `Material` de `Item` (classe abstrata). Todas as exceções herdam de `EventoError`.
- **Polimorfismo:** cada subclasse de `Item` implementa `descrever()` e `detalhes()` do seu jeito; cada tipo de atividade informa o próprio `TIPO`.
- **Relacionamento:** `Inscricao` liga um `Convidado` a uma `Atividade`. `Organizador` guarda os convidados que cadastrou (comportamento da versão 1).
- **Encapsulamento:** atributos privados (`__nome`...) e acesso por propriedades e métodos que validam. As camadas de services e repositories não aparecem aqui; ver [arquitetura](arquitetura.md).
