# Produto e funcionamento — seção para o relatório final

**Responsável:** Kaio Vitor (kaiovitormr) | Equipe 02 | Revisão: 08/12/2026

O RU Analytics é um protótipo de apoio ao planejamento do Restaurante Universitário, voltado aos acessos registrados de estudantes dos cursos técnicos. A aplicação reúne, em uma única interface, o histórico disponível e uma estimativa para o dia seguinte, permitindo consultar quantidades de acessos e cenários de valor monetário por curso e refeição.

O painel histórico, em azul, possui um filtro de período com datas inicial e final e permite agrupar os registros por dia, mês, trimestre ou ano. O agrupamento é aplicado apenas ao gráfico temporal, dentro das datas do calendário original. Os indicadores gerais e os detalhamentos por curso e refeição somam todo o intervalo selecionado, sem um seletor adicional nem gráficos repetidos por período. O painel de previsão, em verde, mantém como referência o dia seguinte à data local do navegador, independentemente das alterações no calendário e agrupamento históricos. Somente o filtro de curso é compartilhado pelos dois painéis.

Os detalhamentos são ordenados pelo valor monetário, do maior para o menor, enquanto as barras representam quantidades de acessos. Já o gráfico “Valor Total (R$)” mantém a ordem cronológica dos períodos históricos; no agrupamento diário, acrescenta a previsão em verde após um separador. A ausência de registros é explicitada, sem imputação de consumo zero.

O método operacional da interface é a média histórica dos acessos diários observados para cada curso, refeição e dia da semana. Quando não existem observações daquele dia da semana, utiliza-se a média geral da combinação. Sem histórico suficiente, não se emite uma estimativa para essa combinação. O arredondamento ocorre por combinação, e as estimativas são somadas para preservar a consistência dos indicadores. A escolha é voltada à transparência e à facilidade de utilização no navegador. Não corresponde à execução do Ridge ou do Random Forest. Na validação consolidada da E06, Ridge apresentou MAE de 1,703, contra 1,859 do Random Forest; essas métricas não descrevem a precisão do MVP.

Na versão real, só entram na previsão combinações de curso e código de refeição com registro nos 365 dias anteriores. A média prioriza o mesmo dia da semana nos últimos 90 dias, depois usa a média geral da janela e recorre ao histórico até a véspera quando a janela está vazia. O filtro de histórico abre com toda a cobertura disponível no arquivo. Os detalhamentos dos dois painéis agrupam os códigos em Café, Almoço, Jantar e Lanche Noturno.

Os indicadores monetários correspondem à multiplicação das quantidades por custos unitários simulados por refeição. Não são despesas, receitas ou custos institucionais observados. Os acessos registrados também não equivalem necessariamente a refeições servidas ou estudantes distintos. O protótipo não confirma funcionamento, capacidade ou demanda efetiva do restaurante.

A aplicação foi desenvolvida com HTML, CSS e JavaScript e utiliza dados agregados em JSON produzidos por Python. A demonstração pública, hospedada no Render, utiliza apenas dados sintéticos. A versão interna pode ser preparada com os dados reais em um ambiente autorizado, isolado da publicação e do controle de versão. A versão interna usa o mesmo recorte exploratório do notebook consolidado (`restaurante_campus = 3`) e preserva os códigos e rótulos de refeição da fonte. A correspondência do código com o RU de Bananeiras depende de confirmação institucional.

**Validação do produto.** A versão anterior teve 196 médias sintéticas e 436 médias reais verificadas matematicamente. O histórico sintético do painel atualizado reconciliou 224.880 registros em 39.812 combinações observadas. Em 07/12/2026, foram conferidos localmente 32 cenários envolvendo agrupamento, intervalo e curso, com preservação dos totais ao alterar apenas o agrupamento, da previsão de amanhã, da ordenação por valor e do título do gráfico. O gerador da versão real local verifica a soma dos acessos no recorte selecionado. Essas verificações não demonstram precisão em dados futuros nem homologação institucional.

Demonstração: https://ruanalytics.onrender.com/

*Nota de integração: texto preparado antes do Demo Day de 10/12/2026. A equipe deve incorporar apenas feedback e evidências de validação institucional efetivamente obtidos até a entrega de 13/12/2026.*
