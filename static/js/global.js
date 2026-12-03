// JavaScript global do Luau (a Julie expande este arquivo: validação no
// navegador e demais interações).
//
// Versão inicial, usada pelas telas de atividades e inscrições:
//  - formulários com data-confirmar pedem confirmação antes de enviar;
//  - o botão de envio é desativado após o clique, evitando envio duplo.

document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("form[data-confirmar]").forEach((form) => {
        form.addEventListener("submit", (evento) => {
            if (!window.confirm(form.dataset.confirmar)) {
                evento.preventDefault();
            }
        });
    });

    document.querySelectorAll("form").forEach((form) => {
        form.addEventListener("submit", (evento) => {
            if (evento.defaultPrevented) {
                return;
            }
            const botao = form.querySelector("button[type='submit']");
            if (botao) {
                botao.disabled = true;
            }
        });
    });
});
