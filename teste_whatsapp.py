
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    navegador = p.chromium.launch_persistent_context(
        user_data_dir="./perfil_whatsapp",
        headless=False,
        channel="chrome"
    )

    pagina = navegador.pages[0] if navegador.pages else navegador.new_page()

    pagina.goto("https://web.whatsapp.com")

    print("\nAguardando conexão com WhatsApp...")

    try:
        # Aguarda até que a lista de conversas apareça
        pagina.locator("#pane-side").wait_for(
            state="visible",
            timeout=0
        )

        print("\nWhatsApp conectado com sucesso!")

        input("\nPressione ENTER quando quiser fechar o navegador...")

    except Exception as erro:
        print(f"Erro: {erro}")

    finally:
        navegador.close()
