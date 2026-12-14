"use strict";
const TODOS = "__todos__";
const gruposRefeicoesReais = new Map([
    ["Café", ["1", "4"]],
    ["Almoço", ["2", "5"]],
    ["Jantar", ["3", "6"]],
    ["Lanche Noturno", ["7", "8"]],
].flatMap(([nome, codigos]) => codigos.map(codigo => [codigo, {id: codigos[0], nome}])));
const numero = new Intl.NumberFormat("pt-BR");
const real = new Intl.NumberFormat("pt-BR", {style:"currency",currency:"BRL",minimumFractionDigits:0,maximumFractionDigits:2});
const mes = new Intl.DateTimeFormat("pt-BR",{month:"short",year:"numeric"});
const asDate = iso => new Date(iso+"T12:00:00");
const iso = d => [d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
const deslocar = (d,n) => {const x=asDate(d);x.setDate(x.getDate()+n);return iso(x);};
const fmtData = d => d.split("-").reverse().join("/");
const fmtDinheiro = c => c === null ? "—" : real.format(c/100);
const fmtQtd = n => n === null ? "—" : numero.format(n);
const chave = (c,r) => JSON.stringify([c,r]);
const dataValida = d => typeof d === "string" && /^\d{4}-\d{2}-\d{2}$/.test(d) && !Number.isNaN(+asDate(d)) && iso(asDate(d))===d;

function validarBase(b) {
    if(b.tipo_dados!=="sintetico" || b.alvo!=="quantidade_acessos_registrados" || b.origem!=="data/catraca_ru.csv") throw Error("Não é a base sintética autorizada.");
    if(!Array.isArray(b.cursos)||!Array.isArray(b.refeicoes)||!Array.isArray(b.registros)||!b.registros.length) throw Error("Base incompleta.");
    const idsC=new Set(b.cursos.map(c=>c.id)),idsR=new Set(b.refeicoes.map(r=>r.id));
    if(idsC.size!==b.cursos.length||idsR.size!==b.refeicoes.length||idsC.has(TODOS)||idsR.has(TODOS)) throw Error("Identificadores inválidos.");
    for(const c of b.cursos) if(typeof c.id!=="string"||!/^CURSO_TECNICO_[A-F]$/.test(c.nome)) throw Error("Curso fora do mock.");
    for(const r of b.refeicoes) if(typeof r.id!=="string"||typeof r.nome!=="string"||!Number.isSafeInteger(r.custo_centavos)||r.custo_centavos<=0) throw Error("Custo inválido.");
    const vistos=new Set();
    let inicio="9999-12-31",fim="0000-01-01";
    for(const item of b.registros){
        if(!Array.isArray(item)||item.length!==4) throw Error("Registro inválido.");
        const [d,c,r,n]=item, k=JSON.stringify([d,c,r]);
        if(!dataValida(d)||!idsC.has(c)||!idsR.has(r)||!Number.isSafeInteger(n)||n<0||vistos.has(k)) throw Error("Registro não reconciliado.");
        vistos.add(k); if(d<inicio)inicio=d;if(d>fim)fim=d;
    }
    if(b.inicio!==inicio||b.fim!==fim) throw Error("Cobertura inválida.");
    return b;
}

function scope(base, curso) {return base.cursos.filter(c=>curso===TODOS||c.id===curso);}
function resumir(base, registros, curso){
    const custos=new Map(base.refeicoes.map(r=>[r.id,r.custo_centavos]));
    const cursos=scope(base,curso).map(c=>({id:c.id,nome:c.nome,n:null,valor:null}));
    const cMap=new Map(cursos.map(c=>[c.id,c]));
    const grupos = base.tipo_dados === "real_local" ? gruposRefeicoesReais : null;
    const refeicoesPorGrupo = new Map();
    const rMap = new Map();
    // Os códigos continuam separados na base e nas médias por curso e refeição.
    for (const refeicao of base.refeicoes) {
        const {id, nome} = grupos?.get(refeicao.id) ?? refeicao;
        if (!refeicoesPorGrupo.has(id)) {
            refeicoesPorGrupo.set(id, {id, nome, n: null, valor: null});
        }
        rMap.set(refeicao.id, refeicoesPorGrupo.get(id));
    }
    let n=null,valor=null;
    for(const [,c,r,q] of registros){
        if(!cMap.has(c))continue;
        const v=q*custos.get(r), a=cMap.get(c), b=rMap.get(r);
        n=(n??0)+q;valor=(valor??0)+v;
        for(const x of [a,b]){x.n=(x.n??0)+q;x.valor=(x.valor??0)+v;}
    }
    // Ordena pelo valor monetário, mantendo ausência de registro por último.
    const porValor=(a,b)=>(b.valor??-1)-(a.valor??-1)||a.nome.localeCompare(b.nome,"pt-BR");
    const refeicoes = [...refeicoesPorGrupo.values()].sort(porValor);
    cursos.sort(porValor);
    return {n,valor,cursos,refeicoes};
}

// Previsão bottom-up: média dos dias observados para cada curso × refeição,
// do mesmo dia da semana; fallback para a média geral da combinação.
// Arredondar cada combinação uma única vez garante totais aditivos.
function prever(base, hoje, curso) {
    const amanha=deslocar(hoje,1),dia=asDate(amanha).getDay(),mapa=new Map();
    const usaJanelaRecente = base.tipo_dados === "real_local";
    const inicioAtividade = usaJanelaRecente ? deslocar(amanha, -365) : null;
    const inicioMedia = usaJanelaRecente ? deslocar(amanha, -90) : null;
    for(const [d,c,r,n] of base.registros){
        if(d>hoje||(curso!==TODOS&&c!==curso))continue;
        const k=chave(c,r);
        if (!mapa.has(k)) {
            mapa.set(k, {c, r, soma: 0, num: 0, somaDia: 0, numDia: 0, ativo: false,
                recente: {soma: 0, num: 0, somaDia: 0, numDia: 0}});
        }
        const x = mapa.get(k);
        const mesmoDia = asDate(d).getDay() === dia;
        x.soma += n;
        x.num++;
        if (mesmoDia) {
            x.somaDia += n;
            x.numDia++;
        }
        if (inicioAtividade && d >= inicioAtividade) x.ativo = true;
        if (inicioMedia && d >= inicioMedia) {
            x.recente.soma += n;
            x.recente.num++;
            if (mesmoDia) {
                x.recente.somaDia += n;
                x.recente.numDia++;
            }
        }
    }
    const registros=[];let fallback=0;
    for(const x of mapa.values()){
        if (inicioAtividade && !x.ativo) continue;
        const janela = x.recente.num ? x.recente : x;
        if (!janela.numDia) fallback++;
        const media = janela.numDia ? janela.somaDia / janela.numDia : janela.soma / janela.num;
        registros.push([amanha, x.c, x.r, Math.round(media)]);
    }
    return {...resumir(base,registros,curso),amanha,fallback,combinacoes:registros.length};
}

function chavePeriodo(d,grupo){
    if(grupo==="dia")return d;
    if(grupo==="mes")return d.slice(0,7);
    if(grupo==="trimestre")return d.slice(0,4)+"-T"+Math.ceil(Number(d.slice(5,7))/3);
    return d.slice(0,4);
}
function rotuloPeriodo(k,grupo){
    if(grupo==="dia")return fmtData(k);
    if(grupo==="mes")return mes.format(asDate(k+"-01")).replace(".","");
    if(grupo==="trimestre")return k.slice(6)+"º tri/"+k.slice(0,4);
    return k;
}
function historico(base,inicio,fim,curso,grupo){
    const linhas=base.registros.filter(([d,c])=>d>=inicio&&d<=fim&&(curso===TODOS||curso===c));
    const custos=new Map(base.refeicoes.map(r=>[r.id,r.custo_centavos]));
    const valores=new Map(),dias=new Set();
    for(const [d,,r,n] of linhas){
        const k=chavePeriodo(d,grupo);dias.add(d);
        valores.set(k,(valores.get(k)??0)+n*custos.get(r));
    }
    // Inclui períodos sem observações sem inventar zero.
    const periodos=[];
    for(let d=inicio;d<=fim;d=deslocar(d,1)){
        const k=chavePeriodo(d,grupo);
        if(periodos.at(-1)?.k!==k)periodos.push({k,rotulo:rotuloPeriodo(k,grupo),valor:valores.get(k)??null,inicio:d,fim:d});
        else periodos.at(-1).fim=d;
    }
    return {...resumir(base,linhas,curso),periodos,dias:dias.size};
}
function intervaloPadrao(hoje, base) {
    if (base?.tipo_dados === "real_local" && base.inicio <= hoje) {
        return [base.inicio, base.fim < hoje ? base.fim : hoje];
    }
    return [deslocar(hoje, -29), hoje];
}
// Compacta apenas lacunas consecutivas do modo Dia. O histórico original,
// o intervalo escolhido e todos os valores observados permanecem intactos.
function compactarLacunas(periodos){
    const saida=[];
    for(const p of periodos){
        const anterior=saida.at(-1);
        if(p.valor===null&&anterior?.valor===null&&deslocar(anterior.fim,1)===p.k){
            anterior.fim=p.k;anterior.dias++;
        }else saida.push({...p,fim:p.k,dias:p.valor===null?1:0});
    }
    return saida;
}
function rotuloLacuna(p){
    const a=fmtData(p.k),b=fmtData(p.fim);
    return p.dias>1?(p.k.slice(0,4)===p.fim.slice(0,4)?a.slice(0,5)+"–"+b.slice(0,5):a+"–"+b):p.rotulo;
}


if(typeof module!=="undefined"&&module.exports)module.exports={validarBase,resumir,prever,historico,intervaloPadrao,deslocar,chavePeriodo,compactarLacunas};

if(typeof document!=="undefined"){
    const $=id=>document.getElementById(id);
    let base=null,grupo="dia",hoje=iso(new Date()),ultimaData=hoje,prev=null;
    const inicio=$("inicio"),fim=$("fim"),curso=$("curso");
    [inicio.value,fim.value]=intervaloPadrao(hoje);
    inicio.max=fim.max=hoje;
    $("data-previsao").textContent="Amanhã · "+fmtData(deslocar(hoje,1));
    const el=(tag,classe,texto)=>{const x=document.createElement(tag);if(classe)x.className=classe;if(texto!==undefined)x.textContent=texto;return x;};
    function aviso(texto,erro=false){$("aviso").textContent=texto;$("aviso").classList.toggle("erro",erro);}
    function desenharLinhas(id,lista){
        const div=typeof id==="string"?$(id):id;div.replaceChildren();
        const max=Math.max(1,...lista.map(x=>x.n??0));
        for(const item of lista){
            const linha=el("div","linha"), nome=el("span","linha-nome",item.nome.replace(/^CURSO_TECNICO_([A-F])$/,"Curso técnico $1"));
            const meio=el("div","linha-grafico");
            const trilho=el("div","trilho"),barra=el("div","barra");
            barra.style.width=(item.n===null?0:item.n/max*100)+"%";trilho.append(barra);trilho.setAttribute("aria-hidden","true");
            meio.append(trilho,el("span",item.n===null?"sem-registro":"quantidade",fmtQtd(item.n)));
            linha.append(nome,meio,el("span","linha-valor",fmtDinheiro(item.valor)));
            if(item.n===null)linha.title="Sem registro";
            div.append(linha);
        }
    }
    function detalhamentos(prefixo,dados){
        desenharLinhas(prefixo+"-cursos",dados.cursos);
        desenharLinhas(prefixo+"-refeicoes",dados.refeicoes);
    }
    function painel(prefixo,dados){
        $(prefixo+"-total").textContent=fmtQtd(dados.n);
        $(prefixo+"-valor").textContent=fmtDinheiro(dados.valor);
        detalhamentos(prefixo,dados);
    }
    const NS="http://www.w3.org/2000/svg";
    function svgEl(tag,attrs={},txt){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));if(txt!==undefined)n.textContent=txt;return n;}
    function grafico(periodos,previsao){
        const mostra=grupo==="dia", larguraSlot=112, margem=24, gap=mostra?28:0;
        const periodosVisuais=mostra?compactarLacunas(periodos):periodos;
        const itens=periodosVisuais.map(p=>({...p,previsao:false}));
        if(mostra)itens.push({k:previsao.amanha,rotulo:fmtData(previsao.amanha),valor:previsao.valor,previsao:true});
        const visivel=$("grafico-scroll").clientWidth||300;
        const largura=Math.max(visivel,itens.length*larguraSlot+gap+margem*2);
        const w=(largura-gap-margem*2)/Math.max(itens.length,1), yBase=192, altura=142;
        const max=itens.reduce((m,x)=>Math.max(m,x.valor??0),1);
        const svg=svgEl("svg",{width:largura,height:248,viewBox:"0 0 "+largura+" 248",role:"img","aria-label":"Valores em reais por período, histórico azul e previsão verde"});
        svg.append(svgEl("line",{x1:margem/2,x2:largura-margem/2,y1:yBase,y2:yBase,stroke:"#c7d5e1","stroke-width":1}));
        const pontos=[];
        itens.forEach((p,i)=>{
            const x=margem+(i+.5)*w+(p.previsao?gap:0),y=yBase-(p.valor??0)/max*altura, bw=Math.min(74,w*.62);
            if(p.previsao){
                const sep=margem+i*w+gap/2;
                svg.append(svgEl("line",{x1:sep,x2:sep,y1:26,y2:yBase,stroke:"#8097ab","stroke-dasharray":"5 5","stroke-width":1.5}));
            }
            if(p.valor!==null){
                svg.append(svgEl("rect",{x:x-bw/2,y,width:bw,height:yBase-y,rx:3,fill:p.previsao?"#087b58":"#1766bb","data-tipo":p.previsao?"previsao":"historico"}));
                if(!p.previsao)pontos.push([x,y,i]);
            }
            if(p.valor===null && !p.previsao){
                const lacuna=p.dias>1;
                const marcador=svgEl("g",{"data-tipo":"lacuna","aria-label":lacuna?p.dias+" dias sem registros, de "+fmtData(p.k)+" a "+fmtData(p.fim):"Sem registro: "+p.rotulo});
                marcador.append(svgEl("title",{},lacuna?p.dias+" dias sem registros · "+fmtData(p.k)+" a "+fmtData(p.fim):"Sem registro: "+p.rotulo));
                marcador.append(svgEl("line",{x1:x-23,x2:x+23,y1:yBase-5,y2:yBase-5,stroke:"#90a3b4","stroke-width":2,"stroke-dasharray":"3 5","stroke-linecap":"round"}));
                marcador.append(svgEl("text",{x,y:yBase-39,"text-anchor":"middle",class:"rotulo-ausente"},lacuna?p.dias+" dias":"Sem registro"));
                if(lacuna)marcador.append(svgEl("text",{x,y:yBase-24,"text-anchor":"middle",class:"rotulo-ausente"},"sem registros"));
                svg.append(marcador);
                if(lacuna&&p.k.slice(0,4)!==p.fim.slice(0,4)){
                    svg.append(svgEl("text",{x,y:yBase+19,"text-anchor":"middle",class:"rotulo-ausente"},fmtData(p.k)+"–"));
                    svg.append(svgEl("text",{x,y:yBase+34,"text-anchor":"middle",class:"rotulo-ausente"},fmtData(p.fim)));
                }else svg.append(svgEl("text",{x,y:yBase+20,"text-anchor":"middle"},lacuna?rotuloLacuna(p):p.rotulo));
            }else{
                svg.append(svgEl("text",{x,y:p.valor===null?yBase-10:y-12,"text-anchor":"middle",class:p.valor===null?"rotulo-ausente":"rotulo-valor"},p.valor===null?"Sem estimativa":fmtDinheiro(p.valor)));
                svg.append(svgEl("text",{x,y:yBase+20,"text-anchor":"middle"},p.rotulo));
            }
            if(p.previsao)svg.append(svgEl("text",{x,y:yBase+39,"text-anchor":"middle",class:"rotulo-previsao"},"Previsão"));
        });
        // Pontilhado liga apenas observações históricas contíguas.
        for(let i=1;i<pontos.length;i++){
            const [x1,y1,j1]=pontos[i-1], [x2,y2,j2]=pontos[i];
            if(j2===j1+1)svg.append(svgEl("line",{x1,y1,x2,y2,stroke:"#12477f","stroke-width":2,"stroke-dasharray":"2 5","stroke-linecap":"round","data-tipo":"tendencia"}));
        }
        $("grafico").replaceChildren(svg);
        $("legenda-previsao").hidden=!mostra;
        const rolagem=largura>visivel+1?" Deslize para visualizar todas as barras.":"";
        $("grafico-hint").textContent=mostra?"Valores por dia. Intervalos sem registros são compactados, sem representar zero."+rolagem:"Valores históricos por "+({mes:"mês",trimestre:"trimestre",ano:"ano"}[grupo])+". A previsão permanece no painel verde."+rolagem;
    }
    function datasValidas(){
        if(!dataValida(inicio.value)||!dataValida(fim.value)||inicio.value>fim.value||fim.value>hoje||inicio.value<inicio.min){
            aviso("Selecione um intervalo válido: de "+fmtData(inicio.min)+" até "+fmtData(hoje)+".",true);return false;
        }
        return true;
    }
    function atualizarPrevisao() {
        if (!base) return;
        prev = prever(base, hoje, curso.value);
        $("data-previsao").textContent = "Amanhã · " + fmtData(prev.amanha);
        painel("p", prev);
        const alternativa = prev.fallback
            ? ` A média geral foi usada em ${prev.fallback} combinação(ões).`
            : " Quando falta histórico semanal, aplica-se a média geral.";
        const atividade = base.tipo_dados === "real_local"
            ? " A versão real prioriza os últimos 90 dias e exige pelo menos um registro nos últimos 365 dias para cada combinação."
            : "";
        $("metodo").textContent = "A previsão usa a média histórica por dia da semana, curso e refeição." + alternativa + atividade;
    }
    function atualizarHistorico(){
        if(!base)return;
        if(!datasValidas()){
            $("periodo-historico").textContent="Intervalo inválido";
            painel("h",resumir(base,[],curso.value));
            grafico([],prev);
            return;
        }
        const h=historico(base,inicio.value,fim.value,curso.value,grupo);
        $("periodo-historico").textContent=fmtData(inicio.value)+" a "+fmtData(fim.value);
        painel("h",h);grafico(h.periodos,prev);
        const cobertura="Base sintética disponível de "+fmtData(base.inicio)+" a "+fmtData(base.fim)+".";
        aviso(cobertura+" "+(h.n===null?"Nenhum registro no intervalo selecionado.":h.dias+" dia(s) com registros no intervalo.")+" Ausência de registro não representa zero.");
    }
    curso.addEventListener("change",()=>{atualizarPrevisao();atualizarHistorico();});
    for(const campo of [inicio,fim])campo.addEventListener("change",atualizarHistorico);
    document.querySelectorAll("[data-grupo]").forEach(b=>b.addEventListener("click",()=>{
        grupo=b.dataset.grupo;document.querySelectorAll("[data-grupo]").forEach(x=>x.setAttribute("aria-pressed",String(x===b)));atualizarHistorico();
    }));
    // Quando a página atravessa meia-noite, recalcula a previsão no horário
    // local e atualiza limites; preserva um intervalo escolhido pelo usuário.
    function atualizarRelogio(){
        const novo=iso(new Date());if(novo===ultimaData)return;
        const padrao=intervaloPadrao(hoje,base),eraPadrao=inicio.value===padrao[0]&&fim.value===padrao[1];
        hoje=ultimaData=novo;inicio.max=fim.max=hoje;
        if(eraPadrao)[inicio.value,fim.value]=intervaloPadrao(hoje,base);
        if(base){const minData=base.inicio<inicio.value?base.inicio:inicio.value;inicio.min=fim.min=minData;}
        atualizarPrevisao();atualizarHistorico();
    }
    document.addEventListener("visibilitychange",()=>{if(!document.hidden)atualizarRelogio();});
    setInterval(atualizarRelogio,30000);
    (async()=>{
        try{
            const r=await fetch("historico-demo.json",{cache:"no-cache"});if(!r.ok)throw Error("Arquivo histórico indisponível.");
            base=validarBase(await r.json());
            const [inicioInicial, fimInicial] = intervaloPadrao(hoje);
            if (inicio.value === inicioInicial && fim.value === fimInicial) {
                [inicio.value, fim.value] = intervaloPadrao(hoje, base);
            }
            // Intervalo pode começar antes da cobertura da base: não inventa dados.
            const minData=base.inicio<inicio.value?base.inicio:inicio.value;
            inicio.min=fim.min=minData;
            for(const c of base.cursos){const op=el("option","",c.nome.replace(/^CURSO_TECNICO_([A-F])$/,"Curso técnico $1"));op.value=c.id;curso.append(op);}
            curso.disabled=false;atualizarPrevisao();atualizarHistorico();
        }catch(e){aviso("Não foi possível carregar o histórico sintético. Gere historico-demo.json e recarregue a página.",true);console.error(e);}
    })();
}
