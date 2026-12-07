from playwright.sync_api import sync_playwright


def iniciar_whatsapp(playwright):

    navegador = playwright.chromium.launch_persistent_context(
        user_data_dir="./perfil_whatsapp",
        headless=False,
        channel="chrome"
    )

    pagina = (
        navegador.pages[0]
        if navegador.pages
        else navegador.new_page()
    )

    pagina.goto("https://web.whatsapp.com")

    print("Aguardando conexão com WhatsApp...")

    pagina.locator("#pane-side").wait_for(
        state="visible",
        timeout=0
    )

    print("WhatsApp conectado!")

    return navegador, pagina


def enviar_mensagem(pagina, telefone, mensagem, mesma_conversa=False):

    try:
        # Abre a conversa somente se já não estiver nela
        if not mesma_conversa:
            pagina.goto(
                f"https://web.whatsapp.com/send?phone={telefone}",
                wait_until="domcontentloaded"
            )

        # Aguarda o campo de mensagem ficar visível
        campo = pagina.locator(
            'footer [contenteditable="true"]'
        ).last

        campo.wait_for(
            state="visible",
            timeout=60000
        )

        # Clica no campo, garante que está limpo e preenche o texto
        campo.click()
        campo.fill(mensagem)

        # Pequena pausa para o WhatsApp habilitar o botão Enviar (e carregar preview se houver link)
        pagina.wait_for_timeout(1500)

        # Localiza e clica no botão Enviar
        botao = pagina.locator(
            'footer button[aria-label="Enviar"]'
        )
        botao.wait_for(state="visible", timeout=15000)
        botao.click()

        print(f"Aguardando confirmação para {telefone}...")

        # Confirma o envio verificando se a caixa de texto esvaziou
        pagina.wait_for_function(
            """
            () => {
                const caixas = document.querySelectorAll('footer [contenteditable="true"]');
                const caixa = caixas[caixas.length - 1];
                return caixa && caixa.innerText.trim() === '';
            }
            """,
            timeout=15000
        )

        # Pausa curta para estabilizar antes da próxima mensagem (ex: Chave PIX)
        pagina.wait_for_timeout(1000)

        print(f"SUCESSO: mensagem enviada para {telefone}")
        return True

    except Exception as erro:
        print(f"Falha na confirmação para {telefone}: {erro}")
        return False
