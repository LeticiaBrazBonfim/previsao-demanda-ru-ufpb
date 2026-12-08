# Documentação do produto — Entrega 8

**RU Analytics | Equipe 02 — UFPB**
**Responsável:** Kaio Vitor (kaiovitormr)
**Revisão:** 08/12/2026

## 1. Finalidade e fluxo de uso

O produto auxilia o gestor a consultar os acessos registrados e a estimar os acessos de amanhã, dentro do recorte de estudantes dos cursos técnicos. A interface separa histórico (azul) de previsão (verde), evitando confundir observações com estimativas.

| Controle | Histórico | Previsão |
|---|---|---|
| Curso (inicial: Todos os cursos) | Filtra a população | Filtra a população |
| Calendário inicial/final | Restringe todos os indicadores históricos às datas selecionadas | Não altera |
| Agrupar por Dia, Mês, Trimestre ou Ano | Agrupa somente o gráfico temporal Valor Total (R$) | Não altera |

Os indicadores e os dois detalhamentos históricos somam todo o intervalo escolhido, com uma barra por categoria. Não há seletor extra de período. Os detalhamentos e as categorias do painel de previsão são classificados por valor monetário decrescente. As barras dos detalhamentos representam acessos. O gráfico “Valor Total (R$)” preserva a ordem cronológica e a tendência pontilhada histórica; no modo Dia, apresenta a previsão como última barra verde.

## 2. Arquitetura e reprodução

```mermaid
flowchart TD
    A[CSV sintético] --> B[Gerador Python]
    B --> C[JSON sintético agregado]
    C --> D[Interface HTML CSS JS]
    D --> E[Painel histórico]
    D --> F[Previsão de amanhã]
    D --> G[Render: demonstração pública]
```

O código do MVP fica em `06_codigo/app/`. O script `06_codigo/src/gerar_historico_mvp.py` agrega o mock por data, curso e refeição, preservando somente combinações observadas. O resultado é `06_codigo/app/historico-demo.json`. O JavaScript filtra, agrega, calcula as médias, ordena e renderiza os indicadores sem depender de um servidor Python para inferência. A geração das bases é uma etapa separada.

A previsão utiliza a média dos acessos diários observados para o mesmo dia da semana por curso e refeição. A alternativa é a média geral da combinação quando falta histórico semanal. Sem observações, a ausência de estimativa deve ser informada. Os resultados inteiros são somados por curso e refeição. O MVP não executa os modelos Ridge ou Random Forest avaliados na E06.

Na versão real local, cada combinação de curso e código de refeição precisa de pelo menos um registro nos 365 dias anteriores à previsão. Para as combinações elegíveis, calcula-se primeiro a média do mesmo dia da semana nos 90 dias anteriores. Se faltarem observações desse dia da semana, mas houver registros na janela, usa-se a média geral dos 90 dias. Se não houver registros nos 90 dias, aplica-se a média do histórico até a véspera, com preferência pelo mesmo dia da semana. O arredondamento ocorre por combinação antes de somar os resultados. A demonstração sintética continua usando o histórico disponível até a véspera para calcular a média.

Para a demonstração pública, os custos unitários são simulados: café da manhã R$ 5, almoço R$ 12 e jantar R$ 10. Os valores são calculados pela multiplicação das respectivas quantidades e não indicam gastos ou preços oficiais.

### Demonstração sintética local

A partir de `06_codigo/`:

    python src/gerar_historico_mvp.py
    python -m http.server 8000 --bind 127.0.0.1 --directory app

Acesse http://127.0.0.1:8000. A publicação independente contém os arquivos da aplicação diretamente na raiz, com site estático no Render, branch main.

### Versão real restrita

O processo exige acesso autorizado aos arquivos reais em `.dados_locais/bruto/real/` e à base agregada local. A partir de `06_codigo/`:

    python src/gerar_base_acessos_ru_real.py
    python src/preparar_mvp_real_local.py
    git check-ignore -v .dados_locais/processado/mvp_real_local/historico-real.json
    git ls-files .dados_locais
    python -m http.server 8020 --bind 127.0.0.1 --directory .dados_locais/processado/mvp_real_local

Execute o primeiro comando para regenerar a base se o CSV local ainda não existir ou tiver sido gerado sem `restaurante_campus`. O MVP filtra o código `3` antes de agregar, seguindo o recorte exploratório do notebook consolidado. A correspondência desse código com o RU de Bananeiras depende de confirmação institucional. Os códigos e rótulos de refeição são preservados, inclusive quando dois códigos recebem o mesmo custo de simulação. O custo simulado dos códigos `7` e `8` é de R$ 5,00 por padrão e pode ser ajustado com `--custo-lanche`.

Acesse http://127.0.0.1:8020. O filtro histórico abre entre a primeira e a última data disponível no arquivo, com a data de hoje como limite superior. Nos dois painéis, o detalhamento agrupa Café (`1` e `4`), Almoço (`2` e `5`), Jantar (`3` e `6`) e Lanche Noturno (`7` e `8`). O agrupamento soma quantidades e valores simulados no painel. Os códigos originais permanecem no JSON e no cálculo das médias. Mantenha a cópia local e seu JSON fora do versionamento e da publicação.

## 3. Registro de validação

| Verificação | Resultado registrado | Evidência |
|---|---|---|
| Médias da demonstração anterior | 196/196 aprovadas | Saída de src/validar_mvp_demo.py |
| Médias reais locais da versão anterior | 436/436 aprovadas | Saída de src/validar_mvp.py, após correção do caminho |
| Histórico sintético atualizado | Agregação reconciliada | 224.880 registros; 39.812 combinações observadas |
| Agrupamentos Dia, Mês, Trimestre, Ano | Conferidos em 32 cenários locais (4 agrupamentos × 2 filtros de curso × 4 intervalos) | Testes de consistência e gravação de 07/12 |
| Calendário original sem seletor extra | Conferido | Interface final conferida localmente |
| Ordenação decrescente em R$, título e previsão independente do agrupamento | Conferidos | Interface final e gravação de 07/12 |
| Base real do painel novo | O script reconcilia o total com o CSV filtrado pelo restaurante `3` | Saída de `src/preparar_mvp_real_local.py` |
| Previsão real com janela recente | Comparação retrospectiva com a média do histórico completo e janelas de 90, 180 e 365 dias. A rotina usa somente registros disponíveis até a véspera de cada data avaliada | Erro absoluto médio e viés por curso e dia observado. Resultados detalhados em `docs_agente/validacao_mvp_real.md`, de uso interno |
| Interface real atualizada | Não registrada como validação funcional integral | A reconciliação não substitui teste visual e funcional com dados reais |
| Acurácia futura do MVP | Não demonstrada por esses testes | Necessita avaliação temporal apropriada |
| Feedback do Demo Day e devolutiva | A registrar após 10/12 | Responsabilidade coletiva |

Exemplo reproduzível da demonstração em 07/12/2026: todos os cursos, intervalo de 03/11/2026 a 07/12/2026, 1.324 acessos históricos e R$ 12.799 em valores simulados, previsão para 08/12/2026 de 109 acessos e R$ 1.048. Os indicadores, os detalhamentos consolidados e a previsão permaneceram iguais ao alternar os agrupamentos; somente o gráfico temporal foi reagrupado. Na previsão, 54 acessos de almoço × R$ 12, 25 de jantar × R$ 10 e 30 de café × R$ 5 totalizam R$ 1.048. Todos esses números são da demonstração sintética; a previsão é dependente da data e do histórico.

## 4. Publicação e proteção de dados

- Site: https://ruanalytics.onrender.com/
- Repositório independente: https://github.com/kaiovitormr/ru-analytics-mvp
- Branch de publicação: main.
- Revisão intermediária publicada: `beaeb11` — fix(mvp): agrupa detalhamentos pelo calendario original.
- Correção final dos totais conferida localmente em 07/12/2026; a publicação e o SHA dessa revisão devem ser confirmados.

Publicar apenas os arquivos estáticos e JSON sintéticos. Os dados reais, agregados reais, resultados sensíveis e as respectivas capturas permanecem locais. Antes de empacotar o código da Entrega 8, conferir os arquivos versionados e usar a cópia da tag final do repositório acadêmico, não uma cópia indiscriminada da pasta de trabalho.

## 5. Limites e continuidade

O protótipo não é sistema oficial, não confirma abertura do RU e não comprova capacidade operacional. Ausência de registro não significa demanda zero. A série sintética termina em 14/11/2026, de modo que datas posteriores podem mostrar ausência de histórico. Os valores financeiros são cenários simulados. A precisão do modelo de demonstração em dados futuros não pode ser inferida dos testes de consistência.

Os ajustes de feedback do Demo Day devem ser documentados após a apresentação. A imagem de cabeçalho é ilustrativa, gerada por IA; o uso de IA no código, testes e documentação foi submetido à revisão humana.
