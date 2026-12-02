import datetime
import time
import pandas as pd
import pywhatkit as kit

# 1. Carregar a planilha de clientes
df = pd.read_excel("clientes.xlsx")

# Limpa espaços nas pontas das colunas
df.columns = df.columns.str.strip()

# 2. Calcular a data alvo (Hoje + 2 dias)
data_alvo = datetime.date.today() + datetime.timedelta(days=2)
data_alvo_str = data_alvo.strftime("%Y-%m-%d")
# Pega apenas o dia do vencimento (ex: "29")
dia_vencimento = data_alvo.strftime("%d")

print(f"--- Iniciando verificacao para vencimentos em: {data_alvo_str} ---")

# 3. Tratamento de colunas e dados
df["Vencimento"] = pd.to_datetime(
    df["Vencimento"], dayfirst=True).dt.strftime("%Y-%m-%d")
df["Status"] = df["Status"].astype(str).str.strip().str.lower()

# 4. Filtrar clientes com status pendente que vencem daqui a 2 dias
pendentes = df[(df["Status"] == "pendente") &
               (df["Vencimento"] == data_alvo_str)]

if pendentes.empty:
    print("Nenhum aviso de vencimento pendente para enviar hoje.")
else:
    for index, cliente in pendentes.iterrows():
        nome = cliente["Nome"]
        telefone = f"+{str(cliente['Contato']).strip()}"
        valor = str(cliente["Valor"]).strip()

        # Busca a coluna do PIX mesmo se estiver salva como 'Chave _PIX' ou 'Chave_PIX'
        coluna_pix = [c for c in df.columns if "PIX" in c.upper()][0]
        pix = str(cliente[coluna_pix]).strip()

        # Mensagem 1: Texto adaptado para 2 dias antes
        mensagem = (
            f"Olá, {nome}! Seu pacote *MEGATV* expira no próximo dia {dia_vencimento}. "
            f"Para efetuar a renovação do pacote, basta realizar um PIX no valor de *{valor}* (reais) "
            f"para a CHAVE PIX que irei deixar logo abaixo, ou se for de sua preferência, "
            f"você também pode pagar com o seu cartão de crédito através do link:\n"
            f"https://payment-link-v3.ton.com.br/pl_y25q7a8OVAYnJDNCBaUgjzWZGlmeDkw4\n\n"
            f"- Após realizar o pagamento, por favor enviar uma foto do comprovante via WhatsApp.\n"
            f"Obrigado pela atenção e tenha um bom dia ☀️."
        )

        print(f"Enviando mensagem para {nome} ({telefone})...")

        try:
            # Envia o texto principal e mantém a aba aberta
            kit.sendwhatmsg_instantly(
                phone_no=telefone,
                message=mensagem,
                wait_time=15,
                tab_close=False,
            )

            time.sleep(3)

            # Mensagem 2: Envia apenas a chave PIX isolada e fecha a aba
            kit.sendwhatmsg_instantly(
                phone_no=telefone,
                message=pix,
                wait_time=5,
                tab_close=True,
                close_time=3,
            )

            print(f" Mensagem e Chave PIX enviadas com sucesso para {nome}!")
            time.sleep(10)

        except Exception as e:
            print(f" Erro ao enviar para {nome}: {e}")

print("--- Processo finalizado! ---")
