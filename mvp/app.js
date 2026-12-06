
// ==========================================
// RU ANALYTICS — INTELIGÊNCIA OPERACIONAL
// ==========================================

const dataInput = document.getElementById("data");
const cursoSelect = document.getElementById("curso");
const refeicaoSelect = document.getElementById("refeicao");
const botao = document.getElementById("consultar");
const formulario = document.getElementById("form-previsao");
const valor = document.getElementById("valor-previsao");
const explicacao = document.getElementById("explicacao");
const aviso = document.getElementById("aviso-dados");
const dataCorte = document.getElementById("data-corte");

const TODOS = "__todos__";

const diasSemana = [
    "segunda-feira",
    "terça-feira",
    "quarta-feira",
    "quinta-feira",
    "sexta-feira",
    "sábado",
    "domingo"
];

let base = null;
let animacao = null;

// ==========================================
// FORMATAÇÃO
// ==========================================

function formatarData(data) {
    return data.split("-").reverse().join("/");
}

function formatarNumero(numero) {
    return Math.round(numero).toLocaleString("pt-BR");
}

// ==========================================
// ANIMAÇÃO NUMÉRICA
// ==========================================

function cancelarAnimacao() {
    if (animacao !== null) {
        cancelAnimationFrame(animacao);
        animacao = null;
    }

    valor.classList.remove("atualizando");
}

function animarNumero(numero) {

    cancelarAnimacao();

    const destino = Math.round(numero);
    const duracao = 1800;

    const movimentoReduzido = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    if (movimentoReduzido) {
        valor.textContent = formatarNumero(destino);
        return;
    }

    const inicio = performance.now();

    valor.textContent = "0";

    void valor.offsetWidth;

    valor.classList.add("atualizando");

    function atualizar(tempoAtual) {

        const progresso = Math.min(
            (tempoAtual - inicio) / duracao,
            1
        );

        const suavizacao =
            (1 - Math.cos(Math.PI * progresso)) / 2;

        const numeroAtual = destino * suavizacao;

        valor.textContent = formatarNumero(numeroAtual);

        if (progresso < 1) {
            animacao = requestAnimationFrame(atualizar);
        } else {
            valor.textContent = formatarNumero(destino);
            animacao = null;
        }
    }

    animacao = requestAnimationFrame(atualizar);
}

// ==========================================
// LIMPAR RESULTADO
// ==========================================

function limparResultado(mensagem) {

    cancelarAnimacao();

    valor.textContent = "--";
    explicacao.textContent = mensagem;
}

// ==========================================
// ORGANIZAÇÃO DOS FILTROS
// ==========================================

function adicionarOpcao(select, id, nome) {

    const opcao = document.createElement("option");

    opcao.value = String(id);
    opcao.textContent = nome;

    select.appendChild(opcao);
}

function organizarOpcoes(lista, chaveId, chaveNome) {

    return [...lista].sort((a, b) => {

        if (String(a[chaveId]) === TODOS) return -1;
        if (String(b[chaveId]) === TODOS) return 1;

        return String(a[chaveNome]).localeCompare(
            String(b[chaveNome]),
            "pt-BR"
        );
    });
}

// ==========================================
// CARREGAMENTO DOS DADOS
// ==========================================

async function carregarDados() {

    try {

        const resposta = await fetch("medias-demo.json");

        if (!resposta.ok) {
            throw new Error("Base de dados indisponível.");
        }

        base = await resposta.json();

        if (base.tipo_dados === "real_local") {

            aviso.textContent =
                "Dados reais | Ambiente local de acesso restrito";

            dataInput.value = base.data_previsao;
            dataInput.min = base.data_previsao;
            dataInput.max = base.data_previsao;

        } else {

            aviso.textContent =
                "Dados sintéticos | Demonstração pública";

            dataInput.min = base.data_previsao;
            dataInput.value = base.data_previsao;
        }

        dataCorte.textContent =
            "Data de corte: " +
            formatarData(base.data_corte);

        const cursos = organizarOpcoes(
            base.cursos,
            "id_curso",
            "curso_nome"
        );

        const refeicoes = organizarOpcoes(
            base.refeicoes,
            "id_tipo_refeicao",
            "tipo_refeicao"
        );

        cursos.forEach(curso => {

            const nome =
                String(curso.id_curso) === TODOS
                ? "Todos os cursos técnicos"
                : curso.curso_nome;

            adicionarOpcao(
                cursoSelect,
                curso.id_curso,
                nome
            );
        });

        refeicoes.forEach(refeicao => {

            const nome =
                String(refeicao.id_tipo_refeicao) === TODOS
                ? "Todas as refeições"
                : refeicao.tipo_refeicao;

            adicionarOpcao(
                refeicaoSelect,
                refeicao.id_tipo_refeicao,
                nome
            );
        });

        botao.disabled = false;

        // Priorizar a previsão total na abertura

        const exemploTotal = base.medias_gerais.find(
            item =>
                String(item.id_curso) === TODOS &&
                String(item.id_tipo_refeicao) === TODOS
        );

        const exemplo = exemploTotal ||
            base.medias_gerais[0];

        if (exemplo) {

            cursoSelect.value = String(exemplo.id_curso);

            refeicaoSelect.value =
                String(exemplo.id_tipo_refeicao);

            consultarPrevisao();
        }

    } catch (erro) {

        aviso.textContent =
            "Não foi possível carregar a base de dados.";

        limparResultado(
            "Verifique se o arquivo JSON está disponível."
        );

        botao.disabled = true;

        console.error(erro);
    }
}

// ==========================================
// CONTEXTO DA PREVISÃO
// ==========================================

function obterContexto(curso, refeicao) {

    if (curso === TODOS && refeicao === TODOS) {

        return "todos os cursos técnicos e todas as refeições";
    }

    if (curso === TODOS) {

        return "todos os cursos técnicos e a refeição selecionada";
    }

    if (refeicao === TODOS) {

        return "o curso técnico selecionado e todas as refeições";
    }

    return "o curso técnico e a refeição selecionados";
}

// ==========================================
// MODELO PREDITIVO
// ==========================================

function consultarPrevisao() {

    if (!base) return;

    const data = dataInput.value;
    const curso = cursoSelect.value;
    const refeicao = refeicaoSelect.value;

    if (!data || !curso || !refeicao) {

        limparResultado(
            "Preencha todos os campos para gerar a previsão."
        );

        return;
    }

    if (
        data < base.data_previsao ||
        (
            base.tipo_dados === "real_local" &&
            data !== base.data_previsao
        )
    ) {

        limparResultado(
            "Data incompatível com o histórico disponível."
        );

        return;
    }

    const dia = new Date(data + "T12:00:00").getDay();

    const diaSemana = (dia + 6) % 7;

    const contexto = obterContexto(curso, refeicao);

    // Média histórica por dia da semana

    const mediaSemanal = base.medias_semanais.find(
        item =>
            String(item.id_curso) === curso &&
            String(item.id_tipo_refeicao) === refeicao &&
            Number(item.dia_semana) === diaSemana
    );

    // Média geral do grupo selecionado

    const mediaGeral = base.medias_gerais.find(
        item =>
            String(item.id_curso) === curso &&
            String(item.id_tipo_refeicao) === refeicao
    );

    // Cenário 1: histórico específico disponível

    if (
        mediaSemanal &&
        Number.isFinite(mediaSemanal.media)
    ) {

        explicacao.textContent =
            "Estimativa calculada pela média histórica " +
            "dos acessos registrados em " +
            diasSemana[diaSemana] +
            ", considerando " + contexto + ".";

        animarNumero(mediaSemanal.media);

    // Cenário 2: média geral como alternativa

    } else if (
        mediaGeral &&
        Number.isFinite(mediaGeral.media)
    ) {

        explicacao.textContent =
            "Não há histórico específico para esse dia " +
            "da semana. Foi utilizada a média histórica " +
            "geral dos acessos, considerando " +
            contexto + ".";

        animarNumero(mediaGeral.media);

    // Cenário 3: histórico insuficiente

    } else {

        limparResultado(
            "Histórico insuficiente para estimar a demanda " +
            "com os filtros selecionados."
        );
    }
}

// ==========================================
// EVENTOS DA INTERFACE
// ==========================================

formulario.addEventListener("submit", evento => {

    evento.preventDefault();

    consultarPrevisao();
});

[dataInput, cursoSelect, refeicaoSelect].forEach(campo => {

    campo.addEventListener("change", () => {

        limparResultado(
            "Filtros atualizados. Clique em Gerar previsão " +
            "para consultar o novo resultado."
        );
    });
});

// ==========================================
// INICIALIZAÇÃO
// ==========================================

carregarDados();