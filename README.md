# 📋 Painel de Controle de Clientes e Cobranças Automáticas

Sistema web responsivo desenvolvido em **Python (Flask)** para gerenciamento de clientes, controle de vencimentos e automação de lembretes de cobrança via **WhatsApp** a partir de planilhas Excel.

---

## ✨ Funcionalidades

- **Resumo Financeiro Dinâmico:** Cards informativos com total de clientes cadastrados, pagamentos atrasados, vencimentos próximos e o valor total a receber.
- **Gestão Completa (CRUD):** Cadastro, edição e exclusão de clientes integrados diretamente à planilha Excel (`clientes.xlsx`).
- **Robô de Cobrança Automática (`enviar_avisos.py`):** Script automatizado que verifica vencimentos próximos, personaliza a mensagem com chave PIX ou link de pagamento e dispara o aviso via WhatsApp utilizando `pywhatkit`.
- **Execução Simplificada (`rodar_bot.bat`):** Atalho executável para iniciar a rotina de envio de avisos no Windows com um clique.
- **Busca Inteligente e por Voz:** Pesquisa instantânea por nome ou telefone, com suporte a comando de voz nativo do navegador (`pt-BR`).
- **Design Responsivo:** Interface adaptada para computador e telemóvel através da rede local (Wi-Fi).

---


## 🛠️ Tecnologias Utilizadas

- **Backend & Automação:** Python 3, Flask, Pandas, OpenPyXL, PyWhatKit
- **Frontend:** HTML5, CSS3 (Grid & Flexbox), JavaScript (Vanilla)
- **Ícones:** [Phosphor Icons](https://phosphoricons.com/)

---

## 📁 Estrutura do Projeto

```text
cobranca_whatsapp/
├── app.py                    # Servidor Flask e rotas da API
├── enviar_avisos.py          # Robô de disparo automático de mensagens no WhatsApp
├── rodar_bot.bat             # Atalho para execução automática no Windows
├── clientes_exemplo.xlsx     # Modelo de planilha com as colunas necessárias
├── requirements.txt          # Dependências do Python
├── .gitignore                # Ficheiros ignorados pelo Git (planilha real, logs)
├── static/
│   ├── logo.png              # Ícone (Favicon) do sistema
│   ├── style.css             # Estilização e responsividade
│   └── script.js             # Lógica de tabela, filtros e busca por voz
└── templates/
    └── index.html            # Interface principal do painel
```

---

## 🚀 Como Executar o Projeto

### 1. Instalar as dependências
```bash
pip install -r requirements.txt
```[cite: 7]

### 2. Preparar a planilha de dados
Renomeie `clientes_exemplo.xlsx` para `clientes.xlsx` (ou crie uma planilha Excel na raiz com as colunas: `Nome`, `Contato`, `Valor`, `Vencimento`, `Status`, `Chave_PIX`)[cite: 7].

### 3. Iniciar o Painel Web
```bash
python app.py
```[cite: 7]
- **Computador:** `http://127.0.0.1:5000`
- **Telemóvel (mesma rede Wi-Fi):** Endereço IPv4 exibido no terminal (ex: `http://192.168.0.X:5000`)

### 4. Disparar Lembretes no WhatsApp
Com o WhatsApp Web conectado no navegador padrão, execute o ficheiro `rodar_bot.bat` ou rode no terminal:
```bash
python enviar_avisos.py
```[cite: 7]