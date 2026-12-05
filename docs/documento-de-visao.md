# Documento de Visão — Luau (versão 2, web)

Sistema de Organização de Eventos · Disciplina de Programação Orientada a Objetos (POO)
Autoras: Camyla, Kauany, Julie e Esther

> Esta versão atualiza o documento da versão 1 ([PDF](Documento%20de%20Vis%C3%A3o%20%E2%80%94%20Luau%20%28v1%29.pdf)). O problema, o público, as funcionalidades e as regras de negócio continuam os mesmos; mudaram a interface (agora web), a persistência (agora banco de dados) e o escopo.

## 1. Nome do sistema
Luau — Sistema de Organização de Eventos.

## 2. Descrição do problema
A organização de um luau envolve muitas informações ao mesmo tempo: quem foi convidado, quais atividades vão acontecer e quantas vagas cada uma tem, quem já se inscreveu e quais alimentos, bebidas e materiais precisam ser providenciados. Quando esse controle é feito em papel, mensagens de aplicativo ou planilhas soltas, surgem problemas frequentes:

- informações espalhadas e desatualizadas;
- atividades com mais inscritos do que o limite de vagas;
- convidados inscritos duas vezes na mesma atividade;
- falta ou excesso de comida, bebida e materiais, por falta de controle de quantidades;
- dificuldade de enxergar rapidamente como está a organização geral do evento.

## 3. Justificativa
Um sistema que centraliza o cadastro e o acompanhamento do evento reduz erros, evita retrabalho e dá à equipe organizadora uma visão clara do que já está pronto e do que ainda falta. Do ponto de vista acadêmico, o projeto aplica os pilares da POO (classes e objetos, encapsulamento, herança, polimorfismo, exceções e relacionamento entre objetos) e, nesta versão, a separação do sistema em camadas: interface web, serviços, modelos e persistência em banco relacional.

## 4. Objetivo geral
Desenvolver um sistema **web**, com **banco de dados relacional**, que permita organizar um luau de forma simples e confiável, centralizando o cadastro de convidados e organizadores, atividades, inscrições, alimentos, bebidas e materiais, além de oferecer um resumo geral do evento.

### Objetivos específicos
- Cadastrar e gerenciar convidados e organizadores.
- Cadastrar atividades esportivas e recreativas com limite de participantes e permitir a inscrição de convidados.
- Controlar o estoque de alimentos, bebidas e materiais.
- Apresentar um resumo com os principais números do evento.
- Validar os dados informados (no navegador e, de novo, no servidor) e tratar erros sem interromper o uso do sistema.
- Guardar os dados em banco de dados, que permanecem disponíveis depois de reiniciar o sistema.
- Aplicar os conceitos de POO e uma arquitetura em camadas de forma clara e demonstrável.

## 5. Público-alvo
- **Organizadores do evento:** principais usuários, responsáveis por cadastrar convidados, atividades e itens e acompanhar o resumo.
- **Equipe de apoio:** pessoas que consultam o que está cadastrado (quantidades de itens, horários e vagas das atividades), inclusive pelo celular.
- **Professores e avaliadores:** público acadêmico, que avalia a aplicação dos conceitos e a qualidade da solução.

Não é necessário conhecimento técnico para usar o sistema: a interface é visual, com menu lateral, listas, busca, filtros e botões de ação, e se adapta a telas de computador e de celular.

## 6. Funcionalidades
- **RF01 — Gerenciar convidados:** cadastrar, listar, buscar por nome, editar e excluir convidados, incluindo a confirmação de presença.
- **RF02 — Gerenciar organizadores:** cadastrar, listar, buscar, editar e excluir organizadores, com a função de cada um.
- **RF03 — Gerenciar atividades:** cadastrar atividades esportivas ou recreativas, informando nome, horário, limite de participantes e status; listar, buscar por nome, editar e excluir.
- **RF04 — Inscrever convidados em atividades:** registrar a inscrição, com verificação de vagas, e cancelar inscrições.
- **RF05 — Gerenciar alimentos e bebidas:** cadastrar, listar, buscar, editar e excluir itens, com filtro por categoria (todos, alimentos ou bebidas).
- **RF06 — Gerenciar materiais:** cadastrar, listar, buscar, editar e excluir os materiais necessários.
- **RF07 — Consultar detalhes e estoque:** exibir os detalhes de cada item, que variam conforme o tipo, e adicionar ou retirar unidades do estoque.
- **RF08 — Exibir o resumo do luau:** mostrar as quantidades de convidados, organizadores, atividades, inscrições, itens de comida e bebida e materiais.
- **RF09 — Navegar pelo sistema:** menu lateral com acesso a todas as telas.
- **RF10 — Informar erros ao usuário:** mensagens claras quando um dado for inválido, uma atividade estiver lotada, uma inscrição for repetida ou ocorrer uma falha.

## 7. Escopo

### Está dentro do escopo
- Aplicação web em Python (Flask) com interface em HTML, CSS e JavaScript, seguindo o protótipo desenvolvido no Figma.
- Persistência em banco de dados relacional (SQLite): os dados continuam salvos depois de reiniciar o sistema.
- Cadastro e gerenciamento de convidados, organizadores, atividades, inscrições, alimentos, bebidas e materiais.
- Controle de vagas das atividades e de quantidades dos itens.
- Validações e tratamento de exceções.
- Resumo geral do evento.
- Testes automatizados, documentação do projeto (README, arquitetura, DER, UML) e instruções de execução.

### Está fora do escopo
- Aplicativo nativo para celular (o site é responsivo, mas não há aplicativo instalável).
- Login de usuários, perfis de acesso e controle de permissões.
- Acesso simultâneo de vários usuários em rede.
- Envio de convites por e-mail ou mensagem.
- Controle financeiro, orçamento e pagamentos.

## 8. Regras de negócio específicas
- **RN01 — Nome obrigatório.** Nenhuma pessoa, atividade ou item pode ser cadastrado com o nome vazio.
- **RN02 — Limite de vagas.** Toda atividade deve ter limite de participantes maior que zero.
- **RN03 — Atividade lotada.** Não é permitido inscrever um convidado em uma atividade que já atingiu o limite. O sistema informa que não há vagas.
- **RN04 — Inscrição única.** Um mesmo convidado não pode ser inscrito duas vezes na mesma atividade.
- **RN05 — Inscrição com convidado e atividade.** Uma inscrição só existe se estiver ligada a um convidado e a uma atividade.
- **RN06 — Cancelamento libera a vaga.** Ao cancelar uma inscrição, a vaga volta a ficar disponível.
- **RN07 — Quantidade válida.** A quantidade de um item é um inteiro maior ou igual a zero.
- **RN08 — Estoque suficiente.** Não é permitido retirar de um item mais unidades do que existem.
- **RN09 — Nome de item único.** Não podem existir dois itens com o mesmo nome, sem diferenciar maiúsculas de minúsculas (nem letras acentuadas).
- **RN10 — Tipo de item.** Todo item é um alimento, uma bebida ou um material.
- **RN11 — Volume da bebida.** O volume de uma bebida, em mililitros, deve ser maior que zero.
- **RN12 — Tipo de atividade.** Toda atividade é esportiva ou recreativa.
- **RN13 — Dados protegidos.** Os atributos dos objetos são encapsulados e só mudam por métodos e propriedades que aplicam as validações.
- **RN14 — Erros específicos.** Dados inválidos geram exceções próprias do sistema, exibidas ao usuário em mensagens claras, sem encerrar o programa.
- **RN15 — E-mail único** *(nova)*. Duas pessoas não podem ter o mesmo e-mail.
- **RN16 — Limite não menor que os inscritos** *(nova)*. O limite de uma atividade não pode ser reduzido abaixo do número de inscritos, e uma atividade com inscritos não pode ser excluída.
- **RN17 — Só convidados se inscrevem** *(nova)*. Organizadores não ocupam vagas.
- **RN18 — Regras também no servidor** *(nova)*. A validação do navegador é só um apoio; todas as regras são verificadas de novo no servidor e, quando possível, no próprio banco de dados.
