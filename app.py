from flask import Flask, render_template, request, jsonify
import pandas as pd
from datetime import datetime
import os

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PLANILHA = os.path.join(BASE_DIR, 'clientes.xlsx')
COLUNAS = ['Nome', 'Contato', 'Valor', 'Vencimento', 'Status', 'Chave_PIX']


def ler_planilha():
    if not os.path.exists(PLANILHA):
        return pd.DataFrame(columns=COLUNAS)

    df = pd.read_excel(
        PLANILHA,
        dtype={'Contato': str, 'Chave_PIX': str}
    )

    # Remove espaços extras dos nomes das colunas
    df.columns = df.columns.str.strip()

    # Remove linhas completamente vazias
    df = df.dropna(how='all')

    # Remove linhas sem nome de cliente
    df = df[df['Nome'].notna() & (df['Nome'].astype(str).str.strip() != '')]

    # Preenche células vazias
    df = df.fillna('')

    print('==============================')
    print('CAMINHO:', PLANILHA)
    print('COLUNAS:', df.columns.tolist())
    print('TOTAL DE CLIENTES:', len(df))
    print(df.head())
    print('==============================')

    def formatar_data(val):
        if pd.isna(val) or val == '':
            return ''
        if hasattr(val, 'strftime'):
            return val.strftime('%d/%m/%Y')
        val_str = str(val).strip()
        if '-' in val_str and len(val_str) >= 10:
            try:
                return datetime.strptime(val_str[:10], '%Y-%m-%d').strftime('%d/%m/%Y')
            except ValueError:
                pass
        return val_str

    if 'Vencimento' in df.columns:
        df['Vencimento'] = df['Vencimento'].apply(formatar_data)
    return df


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/dados', methods=['GET'])
def obter_dados():
    df = ler_planilha()
    hoje = datetime.now().date()

    clientes = []
    total_clientes = len(df)
    atrasados_qtd = 0
    vencem_7_dias_qtd = 0
    valor_a_receber = 0.0

    for idx, row in df.iterrows():
        status = str(row.get('Status', 'Pendente')).strip()
        venc_str = str(row.get('Vencimento', '')).strip()
        try:
            valor = float(str(row.get('Valor', 0)).replace(',', '.'))
        except ValueError:
            valor = 0.0

        dias_diff = None
        situacao = 'normal'

        if status.lower() == 'pago':
            situacao = 'pago'
        else:
            valor_a_receber += valor
            if venc_str:
                try:
                    data_venc = datetime.strptime(venc_str, '%d/%m/%Y').date()
                    dias_diff = (data_venc - hoje).days

                    if dias_diff < 0:
                        atrasados_qtd += 1
                        situacao = 'atrasado'
                    elif 0 <= dias_diff <= 7:
                        vencem_7_dias_qtd += 1
                        situacao = '7dias'
                except ValueError:
                    pass

        clientes.append({
            'id': int(idx),
            'Nome': str(row.get('Nome', '')),
            'Contato': str(row.get('Contato', '')),
            'Valor': valor,
            'Vencimento': venc_str,
            'Status': status,
            'Chave_PIX': str(row.get('Chave_PIX', '')),
            'dias_atraso': abs(dias_diff) if dias_diff is not None and dias_diff < 0 else 0,
            'dias_restantes': dias_diff if dias_diff is not None and dias_diff >= 0 else None,
            'situacao': situacao
        })

    return jsonify({
        'resumo': {
            'total_clientes': total_clientes,
            'atrasados': atrasados_qtd,
            'vencem_7_dias': vencem_7_dias_qtd,
            'a_receber': valor_a_receber
        },
        'clientes': clientes
    })


@app.route('/api/clientes', methods=['POST'])
def salvar_cliente():
    dados = request.json
    df = ler_planilha()

    venc_input = dados.get('vencimento', '')
    if '-' in venc_input:
        venc_formatado = datetime.strptime(
            venc_input, '%Y-%m-%d').strftime('%d/%m/%Y')
    else:
        venc_formatado = venc_input

    novo_registro = {
        'Nome': dados.get('nome', '').strip(),
        'Contato': str(dados.get('contato', '')).strip(),
        'Valor': float(dados.get('valor', 0)),
        'Vencimento': venc_formatado,
        'Status': dados.get('status', 'Pendente'),
    }

    cliente_id = dados.get('id')
    if cliente_id is not None and cliente_id != '':
        idx = int(cliente_id)
        for col, val in novo_registro.items():
            df.at[idx, col] = val
    else:
        novo_registro['Chave_PIX'] = str(dados.get('pix', '')).strip()
        df = pd.concat([df, pd.DataFrame([novo_registro])], ignore_index=True)

    df.to_excel(PLANILHA, index=False)
    return jsonify({'mensagem': 'Salvo com sucesso!'})


@app.route('/api/clientes/<int:cliente_id>', methods=['DELETE'])
def deletar_cliente(cliente_id):
    try:
        df = ler_planilha()
        if cliente_id in df.index:
            df = df.drop(index=cliente_id)
            df.to_excel(PLANILHA, index=False)
            return jsonify({'mensagem': 'Cliente excluído com sucesso!'})
        return jsonify({'erro': 'Cliente não encontrado'}), 404
    except Exception as e:
        return jsonify({'erro': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=False, port=5000)
