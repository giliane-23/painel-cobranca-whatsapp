let todosClientes = [];
let filtroAtual = 'todos';

const btnNovoCliente = document.getElementById('btnNovoCliente');
const btnFecharModal = document.getElementById('btnFecharModal');
const modalOverlay = document.getElementById('modalOverlay');
const formNovoCliente = document.getElementById('formNovoCliente');
const inputBusca = document.getElementById('inputBusca');
const filterBtns = document.querySelectorAll('.filter-btn');

let criterioAtual = 'nome'; // Já começa ordenado por nome (A-Z)
const btnFiltroMenu = document.getElementById('btnFiltroMenu');
const menuFiltroOpcoes = document.getElementById('menuFiltroOpcoes');
const dropdownItems = document.querySelectorAll('.dropdown-item');

// Abrir modal para NOVO cliente
btnNovoCliente.addEventListener('click', () => {
    document.getElementById('modalTitulo').textContent = 'Novo cliente';
    document.getElementById('clienteId').value = '';
    document.getElementById('grupopix').style.display = 'flex';
    formNovoCliente.reset();
    modalOverlay.classList.add('active');
});

// Fechar modal
btnFecharModal.addEventListener('click', () => modalOverlay.classList.remove('active'));
modalOverlay.addEventListener('click', (e) => {
    if (e.target === modalOverlay) modalOverlay.classList.remove('active');
});

// Carregar dados da API Python
async function carregarDados() {
    try {
        const resposta = await fetch('/api/dados');
        const dados = await resposta.json();

        // Atualiza os 4 cards do topo
        document.getElementById('cardTotalClientes').textContent = dados.resumo.total_clientes;
        document.getElementById('cardAtrasados').textContent = dados.resumo.atrasados;
        document.getElementById('cardVencem7Dias').textContent = dados.resumo.vencem_7_dias;
        document.getElementById('cardAReceber').textContent =
            `R$ ${dados.resumo.a_receber.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

        todosClientes = dados.clientes;
        renderizarTabela();
    } catch (erro) {
        console.error('Erro ao carregar dados:', erro);
    }
}

// Desenhar linhas da tabela conforme filtro e pesquisa
function renderizarTabela() {
    const tbody = document.getElementById('tabelaCorpo');
    const termoBusca = inputBusca.value.toLowerCase().trim();
    tbody.innerHTML = '';

    const filtrados = todosClientes.filter(cliente => {
        const bateFiltro = filtroAtual === 'todos' || cliente.situacao === filtroAtual;
        const bateBusca = cliente.Nome.toLowerCase().includes(termoBusca) ||
            cliente.Contato.includes(termoBusca);
        return bateFiltro && bateBusca;
    });

    filtrados.sort((a, b) => {
        if (criterioAtual === 'nome') {
            return a.Nome.localeCompare(b.Nome, 'pt-BR', { sensitivity: 'base' });
        }
        if (criterioAtual === 'valor') {
            return b.Valor - a.Valor;
        }
        if (criterioAtual === 'telefone') {
            return a.Contato.localeCompare(b.Contato);
        }
        if (criterioAtual === 'vencimento') {
            const dataA = a.Vencimento ? a.Vencimento.split('/').reverse().join('-') : '9999-12-31';
            const dataB = b.Vencimento ? b.Vencimento.split('/').reverse().join('-') : '9999-12-31';
            return dataA.localeCompare(dataB);
        }
        return 0;
    });

    filtrados.forEach(cliente => {
        const tr = document.createElement('tr');

        // Subtexto de atraso ou vencimento próximo
        let subtextoVenc = '';
        if (cliente.situacao === 'atrasado') {
            subtextoVenc = `<span class="text-danger">${cliente.dias_atraso} dia(s) atrasado</span>`;
        } else if (cliente.situacao === '7dias') {
            const msg = cliente.dias_restantes === 0 ? 'Vence hoje' : `Vence em ${cliente.dias_restantes} dia(s)`;
            subtextoVenc = `<span class="text-warning">${msg}</span>`;
        }

        const classeStatus = cliente.Status.toLowerCase() === 'pago' ? 'paid' : 'pending';
        const valorFormatado = `R$ ${cliente.Valor.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

        tr.innerHTML = `
            <td class="td-nome">${cliente.Nome}</td>
            <td>${valorFormatado}</td>
            <td>${cliente.Vencimento}${subtextoVenc}</td>
            <td><span class="status-chip ${classeStatus}">${cliente.Status}</span></td>
            <td>
                <button class="btn-icon" onclick="editarCliente(${cliente.id})" title="Editar">
                    <i class="ph ph-pencil-simple"></i>
                </button>
               <button class="btn-icon btn-delete" onclick="deletarCliente(${cliente.id}, '${cliente.Nome}')" title="Excluir">
                    <i class="ph ph-trash"></i>
                </button>
            </td>

        `;
        tbody.appendChild(tr);
    });
}

// Abrir modal preenchido para EDITAR cliente
window.editarCliente = function (id) {
    const cliente = todosClientes.find(c => c.id === id);
    if (!cliente) return;

    document.getElementById('modalTitulo').textContent = 'Editar cliente';
    document.getElementById('clienteId').value = cliente.id;
    document.getElementById('nome').value = cliente.Nome;
    document.getElementById('contato').value = cliente.Contato;
    document.getElementById('valor').value = cliente.Valor;
    document.getElementById('status').value = cliente.Status;
    document.getElementById('grupopix').style.display = 'none';


    // Converte DD/MM/AAAA para AAAA-MM-DD para o campo input[type="date"]
    if (cliente.Vencimento && cliente.Vencimento.includes('/')) {
        const [dia, mes, ano] = cliente.Vencimento.split('/');
        document.getElementById('vencimento').value = `${ano}-${mes}-${dia}`;
    }

    modalOverlay.classList.add('active');
};

window.deletarCliente = async function (id, nome) {
    const confirmou = confirm(`Tem certeza que deseja excluir o cliente "${nome}"?`)
    if (!confirmou) return;
    try {
        const resposta = await fetch(`/api/clientes/${id}`, {
            method: 'DELETE'
        });

        if (resposta.ok) {
            carregarDados();
        } else {
            alert('Erro ao excluir! Verifique se o arquivo clientes.xlsx não está aberto no Excel.');
        }
    } catch (erro) {
        console.error('Erro ao excluir:', erro);
    }
};



// Salvar (Novo ou Edição) na planilha
formNovoCliente.addEventListener('submit', async (e) => {
    e.preventDefault();

    const payload = {
        id: document.getElementById('clienteId').value,
        nome: document.getElementById('nome').value,
        contato: document.getElementById('contato').value,
        valor: document.getElementById('valor').value,
        vencimento: document.getElementById('vencimento').value,
        status: document.getElementById('status').value,
        pix: document.getElementById('pix')?.value || '',
    };

    const resposta = await fetch('/api/clientes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });

    if (resposta.ok) {
        alert('Cliente cadastrado com sucesso!');
        modalOverlay.classList.remove('active');
        formNovoCliente.reset();
        carregarDados();
    } else {
        alert('Erro ao salvar! Verifica se o ficheiro clientes.xlsx não está aberto no Excel.');
    }
});

// Eventos de pesquisa e botões de filtro
inputBusca.addEventListener('input', renderizarTabela);

filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        filtroAtual = btn.dataset.filtro;
        renderizarTabela();
    });
});

// Iniciar
carregarDados();

btnFiltroMenu.addEventListener('click', (e) => {
    e.stopPropagation();
    menuFiltroOpcoes.classList.toggle('show');
});

document.addEventListener('click', () => {
    menuFiltroOpcoes.classList.remove('show');
});

dropdownItems.forEach(item => {
    item.addEventListener('click', () => {
        dropdownItems.forEach(i => i.classList.remove('active'));
        item.classList.add('active');
        criterioAtual = item.dataset.criterio;

        btnFiltroMenu.classList.toggle('active', criterioAtual !== 'nome');
        menuFiltroOpcoes.classList.remove('show');
        renderizarTabela();
    });

    // Comando de busca por voz
    const btnVoz = document.getElementById('btnVoz');
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (SpeechRecognition) {
        const reconhecimento = new SpeechRecognition();
        reconhecimento.lang = 'pt-BR'; // Reconhecimento em Português do Brasil
        reconhecimento.interimResults = false;

        btnVoz.addEventListener('click', () => {
            reconhecimento.start();
        });

        reconhecimento.onstart = () => {
            btnVoz.classList.add('ouvindo');
            inputBusca.placeholder = 'Ouvindo... fale o nome';
        };

        reconhecimento.onresult = (evento) => {
            // Pega o texto falado e remove ponto final caso o navegador adicione
            const textoFalado = evento.results[0][0].transcript.replace(/\.$/, '').trim();
            inputBusca.value = textoFalado;
            renderizarTabela(); // Filtra a tabela na mesma hora
        };

        reconhecimento.onend = () => {
            btnVoz.classList.remove('ouvindo');
            inputBusca.placeholder = 'Buscar por nome ou contato';
        };

        reconhecimento.onerror = (evento) => {
            btnVoz.classList.remove('ouvindo');
            inputBusca.placeholder = 'Buscar por nome ou contato';
            console.error('Erro no reconhecimento de voz:', evento.error);
        };
    } else {
        // Se abrir em um navegador sem suporte (ex: Firefox antigo), esconde o botão
        btnVoz.style.display = 'none';
    }
});