// JavaScript global do Luau.
//
// A validação aqui é só conforto: ela mostra os problemas antes de enviar,
// mas todas as regras de negócio são verificadas de novo no back-end.
//
//  1. Menu em telas pequenas (botão que abre e fecha).
//  2. Formulários com data-confirmar pedem confirmação antes de enviar
//     (usado em todas as exclusões e cancelamentos).
//  3. Validação de formulários no navegador, com destaque dos campos com erro.
//  4. Campos específicos de cada categoria de item (alimento, bebida, material).
//  5. Botões de envio desativados após o clique, evitando envio duplo.
//  6. Mensagens de sucesso somem sozinhas depois de alguns segundos.

(function () {
    "use strict";

    // ---------- 1. Menu em telas pequenas ----------
    function iniciarMenu() {
        var botao = document.querySelector("[data-menu-botao]");
        var menu = document.querySelector(".menu");
        if (!botao || !menu) { return; }

        function definir(aberto) {
            menu.classList.toggle("menu-aberto", aberto);
            botao.setAttribute("aria-expanded", aberto ? "true" : "false");
        }

        botao.addEventListener("click", function () {
            definir(!menu.classList.contains("menu-aberto"));
        });
        document.addEventListener("keydown", function (evento) {
            if (evento.key === "Escape" && menu.classList.contains("menu-aberto")) {
                definir(false);
                botao.focus();
            }
        });
    }

    // ---------- 2. Confirmação antes de excluir ----------
    function iniciarConfirmacoes() {
        document.querySelectorAll("form[data-confirmar]").forEach(function (form) {
            form.addEventListener("submit", function (evento) {
                if (!window.confirm(form.dataset.confirmar)) {
                    evento.preventDefault();
                }
            });
        });
    }

    // ---------- 3. Validação de formulários ----------
    function rotuloDoCampo(campo) {
        var rotulo = campo.id && document.querySelector('label[for="' + campo.id + '"]');
        return rotulo ? rotulo.textContent.trim().replace(/\s*\(.*\)\s*$/, "") : "Este campo";
    }

    function mensagemDe(campo) {
        var v = campo.validity;
        if (v.valueMissing) {
            return campo.tagName === "SELECT" ? "Escolha uma opção." : "Preencha este campo.";
        }
        if (v.typeMismatch) {
            return campo.type === "email" ? "Informe um e-mail válido, como nome@exemplo.com."
                                          : "O valor informado não é válido.";
        }
        if (v.rangeUnderflow) { return "O valor mínimo é " + campo.min + "."; }
        if (v.rangeOverflow) { return "O valor máximo é " + campo.max + "."; }
        if (v.stepMismatch || v.badInput) { return "Informe um número inteiro."; }
        if (v.tooLong) { return "Use no máximo " + campo.maxLength + " caracteres."; }
        if (v.patternMismatch) { return campo.title || "O formato informado não é válido."; }
        return "Confira este campo.";
    }

    function textoVazio(campo) {
        // Espaços em branco não contam como preenchimento.
        return campo.required && campo.type !== "checkbox" && campo.tagName !== "SELECT"
            && campo.value.trim() === "";
    }

    function mostrarErro(campo, texto) {
        var bloco = campo.closest(".campo") || campo.parentElement;
        var aviso = bloco.querySelector(".erro-campo");
        if (!aviso) {
            aviso = document.createElement("p");
            aviso.className = "erro-campo";
            aviso.id = (campo.id || campo.name) + "-erro";
            bloco.appendChild(aviso);
        }
        aviso.textContent = texto;
        bloco.classList.add("campo-erro");
        campo.setAttribute("aria-invalid", "true");
        campo.setAttribute("aria-describedby", aviso.id);
    }

    function limparErro(campo) {
        var bloco = campo.closest(".campo") || campo.parentElement;
        var aviso = bloco.querySelector(".erro-campo");
        if (aviso) { aviso.remove(); }
        bloco.classList.remove("campo-erro");
        campo.removeAttribute("aria-invalid");
        campo.removeAttribute("aria-describedby");
    }

    function validarCampo(campo) {
        if (campo.disabled || campo.type === "hidden") { return true; }
        if (textoVazio(campo)) {
            mostrarErro(campo, "Preencha este campo.");
            return false;
        }
        if (!campo.checkValidity()) {
            mostrarErro(campo, mensagemDe(campo));
            return false;
        }
        limparErro(campo);
        return true;
    }

    function iniciarValidacao() {
        document.querySelectorAll("form.formulario, form.estoque-form").forEach(function (form) {
            // Usamos as nossas mensagens no lugar das do navegador.
            form.setAttribute("novalidate", "");
            var campos = form.querySelectorAll("input, select, textarea");

            form.addEventListener("submit", function (evento) {
                var primeiro = null;
                campos.forEach(function (campo) {
                    if (!validarCampo(campo) && !primeiro) { primeiro = campo; }
                });
                if (primeiro) {
                    evento.preventDefault();
                    primeiro.focus();
                }
            });

            campos.forEach(function (campo) {
                campo.addEventListener("blur", function () {
                    if (campo.value !== "" || campo.required) { validarCampo(campo); }
                });
                campo.addEventListener("input", function () {
                    if (campo.getAttribute("aria-invalid") === "true") { validarCampo(campo); }
                });
            });
        });

        // Campos que o servidor devolveu com erro: o primeiro recebe o foco.
        var erro = document.querySelector(".mensagem-erro");
        var formulario = document.querySelector("form.formulario");
        if (erro && formulario) {
            var campo = formulario.querySelector("input:not([type=hidden]):not([type=checkbox]), select");
            if (campo) { campo.focus(); }
        }
    }

    // ---------- 4. Campos por categoria de item ----------
    function iniciarCategorias() {
        var seletor = document.querySelector("[data-alterna-categoria]");
        var grupos = document.querySelectorAll(".grupo-categoria");
        if (!grupos.length) { return; }

        function atualizar() {
            grupos.forEach(function (grupo) {
                var ativo = !seletor || seletor.value === grupo.dataset.categoria;
                grupo.hidden = !ativo;
                grupo.querySelectorAll("input").forEach(function (campo) {
                    campo.disabled = !ativo;
                    if (campo.hasAttribute("data-obrigatorio")) { campo.required = ativo; }
                    if (!ativo) { limparErro(campo); }
                });
            });
        }

        if (seletor) { seletor.addEventListener("change", atualizar); }
        atualizar();
    }

    // ---------- 5. Evitar envio duplo ----------
    function iniciarEnvioUnico() {
        document.querySelectorAll("form").forEach(function (form) {
            form.addEventListener("submit", function (evento) {
                if (evento.defaultPrevented) { return; }
                // Adia um instante: o navegador ainda precisa ler o botão clicado.
                setTimeout(function () {
                    form.querySelectorAll("button[type='submit']").forEach(function (botao) {
                        botao.disabled = true;
                    });
                }, 0);
            });
        });
        // Ao voltar pelo histórico, os botões precisam funcionar de novo.
        window.addEventListener("pageshow", function () {
            document.querySelectorAll("button[type='submit']").forEach(function (botao) {
                botao.disabled = false;
            });
        });
    }

    // ---------- 6. Mensagens de sucesso ----------
    function iniciarMensagens() {
        document.querySelectorAll(".mensagem-sucesso").forEach(function (mensagem) {
            setTimeout(function () { mensagem.classList.add("some"); }, 6000);
            setTimeout(function () { mensagem.remove(); }, 6600);
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        iniciarMenu();
        iniciarConfirmacoes();
        iniciarValidacao();
        iniciarCategorias();
        iniciarEnvioUnico();
        iniciarMensagens();
    });
})();
