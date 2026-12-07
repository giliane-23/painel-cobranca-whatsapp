
import datetime
import time
import csv
import os
import re
import pandas as pd
import requests

from playwright.sync_api import sync_playwright
from whatsapp import iniciar_whatsapp, enviar_mensagem


# ==========================================
# 1. CONFIGURAÇÕES
# ==========================================

ARQUIVO_EXCEL = "clientes.xlsx"
URL_PLANILHA = "https://paineldeclientes.pythonanywhere.com/api/baixar-planilha-gili2026"


def atualizar_planilha_da_nuvem():
    try:
        print("Baixando planilha atualizada do site...")
        resposta = requests.get(URL_PLANILHA, timeout=30)
        if resposta.status_code == 200:
            with open(ARQUIVO_EXCEL, "wb") as f:
                f.write(resposta.content)
            print("Planilha sincronizada com sucesso!")
        else:
            print(
                f"Aviso: erro {resposta.status_code} ao baixar. Usando planilha local.")
    except Exception as erro:
        print(f"Sem conexão com o site ({erro}). Usando planilha local.")


atualizar_planilha_da_nuvem()

ARQUIVO_HISTORICO = "historico_envios.csv"

# Testar primeiro com apenas 1 cliente
MAX_CLIENTES = None


# ==========================================
# 2. REGISTRAR HISTÓRICO
# ==========================================

def registrar_historico(nome, telefone, resultado):

    arquivo_existe = os.path.exists(ARQUIVO_HISTORICO)

    with open(
        ARQUIVO_HISTORICO,
        "a",
        newline="",
        encoding="utf-8-sig"
    ) as arquivo:

        campos = [
            "Data",
            "Nome",
            "Telefone",
            "Resultado"
        ]

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=campos
        )

        if not arquivo_existe:
            escritor.writeheader()

        escritor.writerow({
            "Data": datetime.datetime.now().strftime(
                "%d/%m/%Y %H:%M:%S"
            ),
            "Nome": nome,
            "Telefone": telefone,
            "Resultado": resultado
        })


# ==========================================
# 3. NORMALIZAR TELEFONE
# ==========================================

def normalizar_telefone(contato):

    telefone = re.sub(r"\D", "", str(contato))

    if not telefone:
        raise ValueError("Telefone vazio ou inválido.")

    if len(telefone) in (10, 11):
        telefone = "55" + telefone

    if len(telefone) not in (12, 13) or not telefone.startswith("55"):
        raise ValueError(f"Telefone inválido: {telefone}")

    return telefone


# ==========================================
# 4. CONVERTER VALOR
# ==========================================

def converter_valor(valor):

    if isinstance(valor, (int, float)):
        return float(valor)

    valor = str(valor).strip()
    valor = valor.replace("R$", "").replace(" ", "")

    if "," in valor:
        valor = valor.replace(".", "").replace(",", ".")

    return float(valor)


# ==========================================
# 5. CARREGAR PLANILHA
# ==========================================

print("\nIniciando sistema de cobranças...")

if not os.path.exists(ARQUIVO_EXCEL):
    raise FileNotFoundError(
        f"Arquivo {ARQUIVO_EXCEL} não encontrado."
    )

df = pd.read_excel(
    ARQUIVO_EXCEL,
    dtype={"Contato": str}
)

df.columns = df.columns.str.strip()
df = df.fillna("")

colunas_obrigatorias = [
    "Nome",
    "Contato",
    "Valor",
    "Vencimento",
    "Status"
]

for coluna in colunas_obrigatorias:

    if coluna not in df.columns:
        raise ValueError(
            f"Coluna não encontrada na planilha: {coluna}"
        )

# Identificar automaticamente a coluna PIX
coluna_pix = next(
    (
        coluna for coluna in df.columns
        if "PIX" in coluna.upper()
    ),
    None
)

print("Planilha carregada com sucesso!")


# ==========================================
# 6. IDENTIFICAR CLIENTES PENDENTES
# ==========================================

data_alvo = (
    datetime.date.today()
    + datetime.timedelta(days=2)
)

dia_vencimento = data_alvo.strftime("%d")

df["Vencimento_data"] = pd.to_datetime(
    df["Vencimento"],
    dayfirst=True,
    errors="coerce"
).dt.date

df["Status"] = (
    df["Status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

pendentes = df[
    (df["Status"] == "pendente") &
    (df["Vencimento_data"] == data_alvo)
].copy()

print(f"\nData de vencimento procurada: {data_alvo}")
print(f"Clientes encontrados: {len(pendentes)}")

if pendentes.empty:

    print("Nenhum aviso pendente para enviar hoje.")

    raise SystemExit

if MAX_CLIENTES is not None:
    pendentes = pendentes.head(MAX_CLIENTES)


# ==========================================
# 7. LINKS DE PAGAMENTO
# ==========================================

links_pagamento = {

    35.0: "https://payment-link-v3.ton.com.br/pl_bPKj8k3AQNYXj8OT5UBMn5OlvgEqx7Wp",

    70.0: "https://payment-link-v3.ton.com.br/pl_oAOLR859xmYMQofQ6hg6e37jZVDBPzQp",

    55.0: "https://payment-link-v3.ton.com.br/pl_6OeJ8DkabyWqrL8pTAikr2dj0M4gYxvG"

}

link_padrao = (
    "https://payment-link-v3.ton.com.br/"
    "pl_y25q7a8OVAYnJDNCBaUgjzWZGlmeDkw4"
)


# ==========================================
# 8. INICIAR WHATSAPP
# ==========================================

print("\nPreparando conexão com WhatsApp...")

with sync_playwright() as p:

    navegador, pagina = iniciar_whatsapp(p)

    try:

        # ==================================
        # 9. PROCESSAR CLIENTES
        # ==================================

        for _, cliente in pendentes.iterrows():

            nome = str(cliente["Nome"]).strip()

            print(f"\nProcessando cliente: {nome}")

            try:

                telefone = normalizar_telefone(
                    cliente["Contato"]
                )

                valor_num = converter_valor(
                    cliente["Valor"]
                )

                valor_texto = f"{valor_num:g}"

                pix = (
                    str(cliente[coluna_pix]).strip()
                    if coluna_pix
                    else ""
                )

                print("\n--- DIAGNÓSTICO PIX ---")

                print(f"Coluna PIX encontrada: {coluna_pix}")
                print(f"Existe chave PIX? {bool(pix)}")
                print(f"Tamanho da chave: {len(pix)} caracteres")

                print("----------------------\n")

                # Selecionar link de pagamento
                link_escolhido = links_pagamento.get(
                    valor_num,
                    link_padrao
                )

                # Montar mensagem
                mensagem = (
                    f"Olá, {nome}! Seu pacote *MEGATV* "
                    f"expira no próximo dia {dia_vencimento}. "

                    f"Para efetuar a renovação do pacote, "
                    f"basta realizar um PIX no valor de "
                    f"*{valor_texto}* reais para a chave PIX "
                    f"que irei deixar logo abaixo, ou se for "
                    f"de sua preferência, você também pode "
                    f"pagar com seu cartão de crédito através "
                    f"do link:\n"

                    f"{link_escolhido}\n\n"

                    f"- Após realizar o pagamento, por favor "
                    f"enviar uma foto do comprovante via WhatsApp.\n"

                    f"Obrigado pela atenção e tenha um bom dia ☀️."
                )

                print(f"Telefone: {telefone}")
                print(f"Valor: R$ {valor_texto}")
                print("Enviando mensagem principal...")

                # ==================================
                # 10. ENVIAR MENSAGEM PRINCIPAL
                # ==================================

                sucesso = enviar_mensagem(
                    pagina,
                    telefone,
                    mensagem
                )

                if not sucesso:

                    registrar_historico(
                        nome,
                        telefone,
                        "Mensagem principal não confirmada"
                    )

                    print("Envio não confirmado. Interrompendo.")
                    break

                resultado = "Mensagem principal confirmada"

                time.sleep(2)

                # ==================================
                # 11. ENVIAR CHAVE PIX
                # ==================================

                if pix and pix.lower() != "nan":

                    print("Enviando chave PIX...")

                    sucesso_pix = enviar_mensagem(
                        pagina,
                        telefone,
                        pix,
                        mesma_conversa=True
                    )

                    if not sucesso_pix:

                        resultado = (
                            "Mensagem principal confirmada; "
                            "PIX não confirmado"
                        )

                        registrar_historico(
                            nome,
                            telefone,
                            resultado
                        )

                        print("PIX não confirmado. Interrompendo.")
                        break

                    resultado = (
                        "Mensagem e chave PIX confirmadas"
                    )

                # ==================================
                # 12. REGISTRAR RESULTADO
                # ==================================

                registrar_historico(
                    nome,
                    telefone,
                    resultado
                )

                print(f"Concluído: {nome}")
                time.sleep(5)

            except Exception as erro:

                print(f"Erro ao processar {nome}: {erro}")

                registrar_historico(
                    nome,
                    str(cliente["Contato"]),
                    f"Erro: {erro}"
                )

                break

    finally:

        navegador.close()

print("\nProcessamento finalizado!")
