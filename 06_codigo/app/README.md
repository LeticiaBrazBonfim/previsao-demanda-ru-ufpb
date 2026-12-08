# RU Analytics — Planejamento do RU

Projeto acadêmico da Equipe 02 de Ciência de Dados para Negócios da Universidade Federal da Paraíba (UFPB). Documentação revisada em 08/12/2026.

**Demonstração pública:** https://ruanalytics.onrender.com/

## Objetivo

Apoiar o planejamento do Restaurante Universitário mediante a consulta de acessos registrados de estudantes dos cursos técnicos e a estimativa de acessos para o dia seguinte. Não se trata de um sistema oficial da UFPB.

## Como utilizar

1. Selecione um curso ou mantenha **Todos os cursos**. Essa escolha afeta os dois painéis.
2. Defina as datas inicial e final no filtro **Período do histórico**. A demonstração sintética começa nos últimos 30 dias, incluindo hoje. A versão real local começa na primeira data do arquivo e vai até a última data disponível. A data final não pode ultrapassar hoje.
3. Em **Dados Históricos**, escolha **Dia, Mês, Trimestre ou Ano**. O agrupamento altera apenas o gráfico temporal Valor Total (R$). Os indicadores de acessos e valor total e os detalhamentos por curso e refeição somam todo o intervalo do calendário original. Não existe um filtro adicional de período.
4. Consulte a previsão de amanhã, indicada em verde. A data da previsão segue o horário local do navegador. O calendário histórico e seu agrupamento não alteram essa previsão.

O painel azul mostra acessos registrados e valores monetários simulados. O verde mostra acessos estimados e os correspondentes valores simulados. Nos detalhamentos por curso e refeição, as barras representam quantidades de acessos, e as categorias são ordenadas pelo valor em R$, do maior para o menor, no intervalo histórico selecionado e na previsão.

O gráfico **Valor Total (R$)** apresenta os períodos históricos em ordem cronológica, com valores visíveis e linha pontilhada restrita ao histórico. No modo Dia, a previsão aparece como última barra verde, após um separador. Nos demais modos, a previsão permanece apenas no painel verde. Dias ou períodos sem registros são identificados como ausência de informação, nunca como demanda zero. Lacunas consecutivas podem ser compactadas no gráfico diário sem modificar os totais.

## Metodologia

Para cada combinação curso × refeição, a aplicação calcula a média dos acessos diários observados no mesmo dia da semana da previsão, utilizando os registros disponíveis até hoje. Quando não há histórico daquele dia da semana, utiliza a média geral da combinação. Sem histórico suficiente, não apresenta estimativa para a combinação. A quantidade é arredondada por combinação e depois somada, de modo que os detalhamentos sejam coerentes com os totais.

Na versão real, uma combinação de curso e código de refeição entra na previsão se tiver pelo menos um registro nos 365 dias anteriores à data prevista. Para cada combinação elegível, a estimativa segue esta ordem:

1. Média dos acessos observados no mesmo dia da semana nos 90 dias anteriores à previsão.
2. Média geral dos mesmos 90 dias, se a janela tiver registros em outros dias da semana.
3. Média do histórico disponível até a véspera, com preferência pelo mesmo dia da semana, se a janela de 90 dias estiver vazia.

Combinações sem atividade recente continuam visíveis quando o intervalo histórico inclui seus registros. A demonstração sintética usa as médias do histórico disponível até a véspera.

Datas diferentes que correspondem ao mesmo dia da semana podem apresentar a mesma quantidade estimada quando o histórico e as combinações elegíveis permanecem iguais.

A interface executa uma média histórica, não Ridge nem Random Forest. Na E06 consolidada, Ridge foi selecionado na validação (MAE 1,703), seguido por Random Forest (MAE 1,859). O teste de 2026 não foi avaliado naquela entrega. A média histórica foi adotada no MVP pela transparência, simplicidade e possibilidade de execução no navegador, não por uma superioridade preditiva comprovada. As métricas da E06 não devem ser atribuídas ao MVP.

### Valores monetários

A demonstração usa custos unitários simulados: café da manhã R$ 5, almoço R$ 12 e jantar R$ 10. O valor é a soma das quantidades multiplicadas pelos respectivos custos unitários. Não representa preço praticado, receita, subsídio, gasto observado ou custo contratual do RU.

## Dados e cobertura

A demonstração pública utiliza exclusivamente dados sintéticos. O arquivo `historico-demo.json` contém agregações por data, curso e refeição geradas de `data/catraca_ru.csv`: 224.880 tentativas registradas, incluindo eventos negados, em 39.812 combinações observadas, de 01/01/2019 a 14/11/2026. Os seis cursos são fictícios.

A unidade é acesso registrado, não necessariamente refeição servida nem estudante único. A base é fixa; a previsão não constitui atualização dos dados institucionais. Datas após o término da cobertura podem ficar sem histórico.

## Executar localmente

A partir da pasta `06_codigo/` do projeto acadêmico, com os dados sintéticos disponíveis:

    python src/gerar_historico_mvp.py
    python -m http.server 8000 --bind 127.0.0.1 --directory app

Acesse http://127.0.0.1:8000. Se desejar apenas executar o JSON sintético já gerado, basta iniciar o servidor.

Na cópia independente de publicação, onde index.html está na raiz, execute:

    python -m http.server 8000 --bind 127.0.0.1 --directory .

## Estrutura

| Arquivo | Função |
|---|---|
| index.html | Estrutura e componentes da página |
| styles.css | Identidade visual, responsividade e gráficos |
| app.js | Filtros, agregações, estimativas, valores e renderização |
| historico-demo.json | Histórico sintético agregado usado pelo painel |
| medias-demo.json | Médias sintéticas da versão anterior, mantidas para rastreabilidade; não utilizadas pelo painel atual |
| assets/ | Logotipo e imagem ilustrativa |

## Validação

Na versão anterior, foram verificadas 196 médias sintéticas e 436 médias reais sem divergências. Esses testes conferem a matemática das médias daquela versão; não medem erro preditivo futuro.

O gerador do painel atualizado reconciliou os acessos sintéticos com a fonte. A correção final foi conferida localmente em 07/12/2026: 32 cenários combinaram quatro agrupamentos, dois filtros de curso e quatro intervalos. Os totais históricos permaneceram iguais ao alternar o agrupamento; a ordenação monetária, o título e a independência da previsão foram preservados.

A versão real local filtra `restaurante_campus = 3` antes de agregar, seguindo o recorte exploratório do notebook consolidado. A correspondência desse código com o RU de Bananeiras depende de confirmação institucional. A versão real preserva os códigos e rótulos de refeição da fonte e reconcilia o total de acessos com as linhas desse recorte. A validação funcional com dados reais é uma etapa separada.

Os detalhamentos do histórico e da previsão real exibem Café (`1` e `4`), Almoço (`2` e `5`), Jantar (`3` e `6`) e Lanche Noturno (`7` e `8`). Cada linha soma os acessos e os valores simulados dos dois códigos. A previsão continua calculada por curso e código, com arredondamento antes da soma por tipo de refeição.

## Publicação, privacidade e limitações

A demonstração é hospedada como site estático no Render, a partir do repositório independente `kaiovitormr/ru-analytics-mvp`, branch main. O commit público `beaeb11` corresponde a uma revisão intermediária. A correção final dos totais por período foi testada localmente; o commit e a publicação dessa revisão devem ser confirmados no histórico efetivo.

Somente arquivos da demonstração sintética devem ser publicados. Dados reais brutos, processados, JSON derivados e evidências sensíveis permanecem em ambiente autorizado, fora do versionamento e da publicação. A versão local real deve ser servida exclusivamente em 127.0.0.1.

A previsão não confirma a abertura, capacidade ou nível de serviço do RU. Não considera diretamente feriados, calendário acadêmico ou fatores externos. A ausência de registro não comprova ausência de procura. Os valores monetários são simulados e a validação matemática não comprova precisão futura.

O cabeçalho utiliza imagem ilustrativa gerada por IA. O ChatGPT apoiou o desenvolvimento, a documentação e os testes, sujeitos à revisão da equipe.
